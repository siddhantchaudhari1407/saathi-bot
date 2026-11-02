"""
handlers/message.py  –  Core message handling for Saathi (Text + Voice + App Buttons + Recipe / Reel Chef).

Features:
  1. Session auto-reset after 15 min inactivity.
  2. OTP security filter.
  3. App Selection Buttons:
     - Cab/Auto: [🟢 Ola] [⬛ Uber] [🟡 Rapido]
     - Food: [🔴 Zomato] [🟠 Swiggy]
     - Groceries: [🟡 Blinkit] [🛒 Instamart]
     - Recipes: [🍲 पाककृती / Recipe]
  4. Recipe & Reel Section:
     - Extracts recipe from Instagram/YouTube Reel links or dish names
     - Lists all ingredients (साहित्य) + measurements
     - Step-by-step cooking method (कृती)
     - Grandma cooking tips
     - Button to download recipe as PDF!
  5. Voice + Text for all responses.
"""

import logging
import re
import urllib.parse
from datetime import datetime, timezone, timedelta

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

import db
from services import gemini as gemini_svc
from services.tts import text_to_voice
from services.reminders import schedule_reminder
from services.documents import make_photos_pdf
from services.session import (
    is_session_expired,
    execute_reset,
    refresh_session_timeout,
)
from prompts import (
    APP_LINKS,
    NEXT_LABEL,
    REPEAT_LABEL,
    REMINDER_CONFIRM,
    DEFAULT_APP_STEPS,
)
from welcome import (
    OTP_WARNING,
    GENERIC_ERROR,
    CAB_CHOICE_TEXT,
    FOOD_CHOICE_TEXT,
    GROCERY_CHOICE_TEXT,
    RECIPE_PROMPT_TEXT,
    MEDICINE_PROMPT_TEXT,
    PHOTO_PDF_PROMPT_TEXT,
    PHOTO_PDF_DONE,
    SERVICE_MENU_BUTTONS,
    RECIPE_MENU_BUTTONS,
    MEDICINE_MENU_BUTTONS,
    MEDICINE_EDIT_BUTTONS,
    MEDICINE_ADD_PROMPT,
    OPEN_APP_LABEL,
    SET_ALARM_BUTTON_LABEL,
)
from handlers.start import send_new_user_welcome

logger = logging.getLogger(__name__)

_OTP_KEYWORDS = ["otp", "password", "पासवर्ड", "ओटीपी", "cvv", "pin", "पिन", "account number"]


def _has_otp_content(text: str) -> bool:
    lower = text.lower()
    return any(kw in lower for kw in _OTP_KEYWORDS)


def _contains_reel_or_video_url(text: str) -> bool:
    """Check if message contains a link to Instagram Reel, YouTube Shorts, etc."""
    lower = text.lower()
    return any(domain in lower for domain in [
        "instagram.com/reel",
        "instagram.com/p/",
        "instagram.com/share",
        "youtube.com/shorts",
        "youtu.be",
        "youtube.com/watch",
        "facebook.com/reel",
        "facebook.com/share",
        "tiktok.com",
    ])


def build_phone_alarm_link(title: str, timing_str: str, details: str = "", recurring: bool = False) -> str:
    """Generate a 1-tap Google Calendar / phone alarm link.
    Opens directly in Android/iOS calendar apps to save the reminder/alarm with sound.
    """
    try:
        m = re.search(r"(\d{1,2})[:.](\d{2})", str(timing_str))
        if m:
            hour = int(m.group(1))
            minute = int(m.group(2))
        else:
            parts = str(timing_str).strip().split(":")
            hour = int(parts[0])
            minute = int(parts[1]) if len(parts) > 1 else 0
    except Exception:
        hour, minute = 8, 0

    ist_tz = timezone(timedelta(hours=5, minutes=30))
    now_ist = datetime.now(ist_tz)
    alarm_ist = now_ist.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if alarm_ist <= now_ist:
        alarm_ist += timedelta(days=1)

    alarm_utc = alarm_ist.astimezone(timezone.utc)
    end_utc = alarm_utc + timedelta(minutes=15)

    start_fmt = alarm_utc.strftime("%Y%m%dT%H%M%SZ")
    end_fmt = end_utc.strftime("%Y%m%dT%H%M%SZ")

    text_param = urllib.parse.quote(f"⏰ {title}")
    details_param = urllib.parse.quote(details or f"Reminder: {title}")

    url = f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={text_param}&dates={start_fmt}/{end_fmt}&details={details_param}"
    if recurring:
        url += "&recur=RRULE:FREQ=DAILY"
    return url


def get_cab_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Buttons for cab apps (Max 3 buttons per message)."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🟢 Ola", callback_data="app_ola"),
            InlineKeyboardButton("⬛ Uber", callback_data="app_uber"),
            InlineKeyboardButton("🟡 Rapido", callback_data="app_rapido"),
        ]
    ])


def get_food_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Buttons for food apps (2 buttons)."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔴 Zomato", callback_data="app_zomato"),
            InlineKeyboardButton("🟠 Swiggy", callback_data="app_swiggy"),
        ]
    ])


def get_grocery_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Buttons for grocery apps (2 buttons)."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🟡 Blinkit", callback_data="app_blinkit"),
            InlineKeyboardButton("🛒 Instamart", callback_data="app_instamart"),
        ]
    ])


def get_recipe_menu_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Buttons for popular sample recipes in user's selected language."""
    items = RECIPE_MENU_BUTTONS.get(lang, RECIPE_MENU_BUTTONS["en"])
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(label, callback_data=cb) for label, cb in items]
    ])


def get_medicine_menu_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Buttons for medicine: Add Medicine with custom IST Time and View Medicine List."""
    items = MEDICINE_MENU_BUTTONS.get(lang, MEDICINE_MENU_BUTTONS["en"])
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(label, callback_data=cb) for label, cb in items]
    ])


get_medicine_preset_markup = get_medicine_menu_markup


async def format_medicine_list_response(user_id: int, lang: str) -> tuple[str, InlineKeyboardMarkup]:
    """Build user's active medicine list text and interactive edit buttons. NO PDF."""
    medicines = await db.get_user_medicines(user_id)
    edit_labels = MEDICINE_EDIT_BUTTONS.get(lang, MEDICINE_EDIT_BUTTONS["en"])

    if not medicines:
        empty_texts = {
            "mr": "💊 सध्या तुमच्या यादीत कोणतेही औषध नोंदवलेले नाही.\nखाली *नवीन औषध जोडा* बटण दाबा किंवा मला बोलून सांगा! (उदा. 'सकाळी ८ वाजता बीपीची १ गोळी जोडा')",
            "hi": "💊 आपकी लिस्ट में अभी कोई दवाई नहीं है।\nनीचे *नई दवाई जोड़ें* दबाएं या बोलकर बताएं! (जैसे 'सुबह 8 बजे बीपी की 1 गोली जोड़ दो')",
            "en": "💊 You currently have no medicines saved in your list.\nTap *Add Medicine* below or simply speak to me! (e.g. 'Add BP tablet 1 pill at 8 am')",
            "gu": "💊 તમારી યાદીમાં હાલમાં કોઈ દવા નથી.\nનીચે *નવી દવા ઉમેરો* દબાવો અથવા મને બોલીને કહો!",
        }
        text = empty_texts.get(lang, empty_texts["en"])
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(edit_labels["add"], callback_data="med_add_prompt")]
        ])
        return text, markup

    headers = {
        "mr": "📋 *तुमच्या रोजच्या औषधांची यादी (My Daily Medicines):*\n",
        "hi": "📋 *आपकी दैनिक दवाईयों की सूची (My Daily Medicines):*\n",
        "en": "📋 *Your Daily Medicines Schedule:*\n",
        "gu": "📋 *તમારી દૈનિક દવાની યાદી:*\n",
    }
    lines = [headers.get(lang, headers["en"])]
    delete_buttons = []

    for idx, m in enumerate(medicines, start=1):
        dosage_part = f" ({m['dosage']})" if m.get("dosage") else ""
        instr_part = f" — {m['instructions']}" if m.get("instructions") else ""
        lines.append(f"{idx}. 💊 *{m['name']}*{dosage_part}\n    ⏰ *{m['timing']} IST*{instr_part}")
        delete_buttons.append(
            InlineKeyboardButton(f"❌ {idx}. {m['name'][:10]}", callback_data=f"med_del_{m['id']}")
        )

    button_rows = []
    for i in range(0, len(delete_buttons), 2):
        button_rows.append(delete_buttons[i:i + 2])

    button_rows.append([
        InlineKeyboardButton(edit_labels["add"], callback_data="med_add_prompt"),
        InlineKeyboardButton(edit_labels["clear"], callback_data="med_clear_all"),
    ])

    return "\n\n".join(lines), InlineKeyboardMarkup(button_rows)




async def _ensure_new_user(
    user_id: int, tg_user, update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle first-ever message (without /start)."""
    await db.upsert_user(
        user_id,
        username=tg_user.username or "",
        first_name=tg_user.first_name or "",
    )
    chat_id = update.effective_chat.id
    await send_new_user_welcome(context, chat_id=chat_id)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle plain text messages."""
    tg_user = update.effective_user
    user_id = tg_user.id
    chat_id = update.effective_chat.id
    text = update.message.text or ""
    msg_id = update.message.message_id if update.message else None

    # Fast path: user typed reset (with or without slash, in any supported language)
    text_clean = text.strip().lower()
    if text_clean in ["reset", "/reset", "रिसेट", "रीसेट", "रीसेट करा", "पुन्हा सुरू करा", "रीसेट करो", "રીસેટ", "restart"]:
        logger.info("Reset requested via text by user %s", user_id)
        await execute_reset(
            context=context,
            user_id=user_id,
            chat_id=chat_id,
            from_msg_id=msg_id,
            username=tg_user.username or "",
            first_name=tg_user.first_name or "",
        )
        return

    # Check for session timeout (auto-reset if inactive)
    if await is_session_expired(user_id):
        logger.info("Session expired for user %s, auto-resetting session...", user_id)
        await execute_reset(
            context=context,
            user_id=user_id,
            chat_id=chat_id,
            from_msg_id=msg_id,
            username=tg_user.username or "",
            first_name=tg_user.first_name or "",
        )
        return

    user = await db.get_user(user_id)
    if not user:
        await _ensure_new_user(user_id, tg_user, update, context)
        user = await db.get_user(user_id)

    await db.upsert_user(user_id)
    refresh_session_timeout(context, user_id, chat_id, msg_id)

    lang = (user or {}).get("language", "auto")
    display_lang = lang if lang != "auto" else "hi"

    # OTP safety check - fast path
    if _has_otp_content(text):
        warning = OTP_WARNING.get(display_lang, OTP_WARNING["hi"])
        await _send_text_and_voice(context, chat_id, warning, display_lang)
        return

    # Check if user was waiting to add a medicine
    if context.user_data.pop(f"waiting_medicine_{user_id}", None):
        text = f"Add this medicine to my medicine list with Indian Standard Time (IST): {text}"

    # Check if a Reel / Cooking video link was sent
    if _contains_reel_or_video_url(text):
        reel_prompts = {
            "en": (
                f"The user shared this recipe Reel/video link: {text}. "
                "Identify what dish is being prepared and provide the COMPLETE recipe in English: "
                "1. Dish Name, 2. Complete ingredients list with exact measurements, "
                "3. Step-by-step detailed cooking instructions, 4. Grandma's cooking tips. "
                "Do NOT generate or suggest a PDF. Give the entire recipe directly in text."
            ),
            "hi": (
                f"यूजर ने यह रेसिपी रील/वीडियो लिंक साझा किया है: {text}। "
                "कृपया बताएं कि कौन सी डिश बन रही है और पूरी रेसिपी हिंदी में समझाएं: "
                "1. डिश का नाम, 2. सामग्री की पूरी सूची मात्रा के साथ, "
                "3. स्टेप-बाय-स्टेप पकाने की विधि, 4. उपयोगी कुकिंग टिप्स। "
                "कोई PDF न बनाएं, सब कुछ सीधे टेक्स्ट में विस्तार से बताएं।"
            ),
            "mr": (
                f"वापरकर्त्याने हा रेसिपी रील/व्हिडिओ लिंक पाठवला आहे: {text}. "
                "यात कोणता पदार्थ तयार केला आहे ते सांगा आणि संपूर्ण रेसिपी मराठीत द्या: "
                "१. पदार्थाचे नाव, २. साहित्याची अचूक यादी प्रमाणासह, "
                "३. सविस्तर कृती, ४. उपयुक्त टिप्स. "
                "कोणतीही PDF न सुचवता सर्व काही थेट टेक्स्टमध्ये सांगा."
            ),
            "gu": (
                f"આ રેસિપી રિલ/વિડિઓ લિંક છે: {text}. "
                "વાનગીનું નામ, સામગ્રી પ્રમાણ સાથે અને બનાવવાની સંપૂર્ણ રીત ગુજરાતીમાં સમજાવો. "
                "બધું સીધું ટેક્સ્ટમાં જ આપો."
            ),
        }
        text = reel_prompts.get(display_lang, reel_prompts["en"])

    await _process_and_reply(update, context, user, text=text)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle voice note messages."""
    tg_user = update.effective_user
    user_id = tg_user.id
    chat_id = update.effective_chat.id
    msg_id = update.message.message_id if update.message else None

    # Check for session timeout (auto-reset if inactive)
    if await is_session_expired(user_id):
        logger.info("Session expired for user %s, auto-resetting session...", user_id)
        await execute_reset(
            context=context,
            user_id=user_id,
            chat_id=chat_id,
            from_msg_id=msg_id,
            username=tg_user.username or "",
            first_name=tg_user.first_name or "",
        )
        return

    user = await db.get_user(user_id)
    if not user:
        await _ensure_new_user(user_id, tg_user, update, context)
        user = await db.get_user(user_id)

    await db.upsert_user(user_id)
    refresh_session_timeout(context, user_id, chat_id, msg_id)

    voice = update.message.voice
    if not voice:
        return

    # Download voice note bytes directly
    voice_file = await context.bot.get_file(voice.file_id)
    audio_bytes = await voice_file.download_as_bytearray()
    audio_bytes = bytes(audio_bytes)

    await _process_and_reply(update, context, user, audio_bytes=audio_bytes)


async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle sent or forwarded Reel video / video note."""
    tg_user = update.effective_user
    user_id = tg_user.id
    chat_id = update.effective_chat.id
    caption = update.message.caption or ""
    msg_id = update.message.message_id if update.message else None

    refresh_session_timeout(context, user_id, chat_id, msg_id)

    user = await db.get_user(user_id)
    if not user:
        await _ensure_new_user(user_id, tg_user, update, context)
        user = await db.get_user(user_id)

    lang = (user or {}).get("language", "auto")
    display_lang = lang if lang != "auto" else "hi"

    video_prompts = {
        "en": (
            f"The user sent a cooking Reel/video with caption: '{caption}'. "
            "Explain how the dish is made in English: 1. Dish Name, "
            "2. Complete ingredients list with exact measurements, "
            "3. Step-by-step detailed cooking instructions, 4. Helpful cooking tips. "
            "Do NOT generate or suggest a PDF. Give the entire recipe directly in text."
        ),
        "hi": (
            f"यूजर ने यह कुकिंग रील/वीडियो भेजा है, कैप्शन: '{caption}'। "
            "पूरी रेसिपी हिंदी में समझाएं: 1. डिश का नाम, 2. सामग्री मात्रा सहित, "
            "3. बनाने की विधि, 4. उपयोगी कुकिंग टिप्स। "
            "कोई PDF न बनाएं, सीधे टेक्स्ट में बताएं।"
        ),
        "mr": (
            f"वापरकर्त्याने हा कुकिंग रील/व्हिडिओ पाठवला आहे, कॅप्शन: '{caption}'. "
            "यात तयार केलेल्या पदार्थाची संपूर्ण पाककृती मराठीत सांगा: १. पदार्थाचे नाव, "
            "२. साहित्याची अचूक यादी प्रमाणासह, ३. सविस्तर कृती, ४. टिप्स. "
            "कोणतीही PDF न सुचवता सर्व काही थेट मजकुरात सांगा."
        ),
        "gu": (
            f"આ કુકિંગ રિલ/વિડિઓ છે, કૅપ્શન: '{caption}'. "
            "વાનગીનું નામ, સામગ્રી અને બનાવવાની રીત ગુજરાતીમાં સીધા ટેક્સ્ટમાં સમજાવો."
        ),
    }
    prompt = video_prompts.get(display_lang, video_prompts["en"])
    await _process_and_reply(update, context, user, text=prompt)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle uploaded photos (e.g. doctor's prescription, medical bills, receipts, documents).
    Convert them into a clean, multi-page A4 PDF and return directly to the user!
    """
    tg_user = update.effective_user
    user_id = tg_user.id
    chat_id = update.effective_chat.id
    msg_id = update.message.message_id if update.message else None

    refresh_session_timeout(context, user_id, chat_id, msg_id)

    user = await db.get_user(user_id)
    if not user:
        await _ensure_new_user(user_id, tg_user, update, context)
        user = await db.get_user(user_id)

    lang = (user or {}).get("language", "auto")
    display_lang = lang if lang != "auto" else "hi"

    photos = update.message.photo
    if not photos:
        return

    wait_text = {
        "en": "⏳ Creating PDF from your photo...",
        "hi": "⏳ फोटो से PDF बनाया जा रहा है...",
        "mr": "⏳ फोटो वरून PDF तयार करत आहे...",
        "gu": "⏳ ફોટામાંથી PDF બનાવાઈ રહી છે...",
    }
    wait_msg = await context.bot.send_message(
        chat_id=chat_id,
        text=wait_text.get(display_lang, wait_text["en"]),
    )

    try:
        largest_photo = photos[-1]
        photo_file = await context.bot.get_file(largest_photo.file_id)
        img_bytes = await photo_file.download_as_bytearray()

        pdf_buf = make_photos_pdf([bytes(img_bytes)], title="Prescription_Photo_Doc")
        fname = f"Photo_Document_{datetime.now().strftime('%d%m%Y_%H%M')}.pdf"

        caption_text = "📄 " + PHOTO_PDF_DONE.get(display_lang, PHOTO_PDF_DONE["en"])
        await context.bot.send_document(
            chat_id=chat_id,
            document=pdf_buf,
            filename=fname,
            caption=caption_text,
        )

        done_voice = PHOTO_PDF_DONE.get(display_lang, PHOTO_PDF_DONE["en"])
        voice_buf = text_to_voice(done_voice, display_lang)
        if voice_buf:
            await context.bot.send_voice(chat_id=chat_id, voice=voice_buf)

    except Exception as exc:
        logger.exception("Failed to convert photo to PDF: %s", exc)
        err = GENERIC_ERROR.get(display_lang, GENERIC_ERROR["en"])
        await _send_text_and_voice(context, chat_id, err, display_lang)
    finally:
        try:
            await wait_msg.delete()
        except Exception:
            pass




async def _process_and_reply(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    user: dict,
    text: str | None = None,
    audio_bytes: bytes | None = None,
) -> None:
    """
    Call Gemini with voice/text, parse intent, and send response with text + voice + buttons.
    """
    lang = (user or {}).get("language", "auto")
    user_name = (user or {}).get("user_name")
    display_lang = lang if lang != "auto" else "hi"
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    typing_msg = await context.bot.send_message(chat_id=chat_id, text="⏳")

    try:
        if audio_bytes:
            result = await gemini_svc.process_audio(
                audio_bytes=audio_bytes,
                mime_type="audio/ogg",
                forced_language=lang if lang != "auto" else None,
                user_name=user_name,
            )
        else:
            result = await gemini_svc.process_text(
                text=text,
                forced_language=lang if lang != "auto" else None,
                user_name=user_name,
            )
    except Exception as exc:
        logger.exception("Gemini call failed: %s", exc)
        try:
            await typing_msg.delete()
        except Exception:
            pass
        err = GENERIC_ERROR.get(display_lang, GENERIC_ERROR["en"])
        await _send_text_and_voice(context, chat_id, err, display_lang)
        return

    try:
        await typing_msg.delete()
    except Exception:
        pass

    # Update detected language if auto
    detected_lang = result.get("detected_language", display_lang)
    if lang == "auto":
        display_lang = detected_lang if detected_lang != "auto" else "hi"

    # Save name if captured
    if result.get("user_name") and not user_name:
        await db.upsert_user(user_id, user_name=result["user_name"])

    intent = result.get("intent", "general")
    reply_text = result.get("reply", "")

    # ── Dispatch by intent ────────────────────────────────────────

    # 1. Cab/Auto choice requested -> Show Ola, Uber, Rapido buttons
    if intent == "cab_choice":
        prompt_text = CAB_CHOICE_TEXT.get(display_lang, CAB_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, prompt_text, display_lang, reply_markup=get_cab_markup(display_lang))
        return

    # 2. Food choice requested -> Show Zomato, Swiggy buttons
    if intent == "food_choice":
        prompt_text = FOOD_CHOICE_TEXT.get(display_lang, FOOD_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, prompt_text, display_lang, reply_markup=get_food_markup(display_lang))
        return

    # 3. Grocery choice requested -> Show Blinkit, Instamart buttons
    if intent == "grocery_choice":
        prompt_text = GROCERY_CHOICE_TEXT.get(display_lang, GROCERY_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, prompt_text, display_lang, reply_markup=get_grocery_markup(display_lang))
        return

    # 4. Recipe / Reel cooking guidance
    if intent == "recipe":
        await _handle_recipe(context, result, display_lang, chat_id, user_id)
        return

    # 5. OTP security warning
    if intent == "otp_warning":
        warning = OTP_WARNING.get(display_lang, OTP_WARNING["hi"])
        await _send_text_and_voice(context, chat_id, warning, display_lang)
        return

    # 6. Direct App guidance
    if intent == "app_guidance":
        await _handle_app_guidance(context, result, display_lang, chat_id, user_id)
        return

    # 7. Medicine list view
    if intent == "medicine_list":
        text, markup = await format_medicine_list_response(user_id, display_lang)
        await _send_text_and_voice(context, chat_id, text, display_lang, reply_markup=markup)
        return

    # 8. Add medicine
    if intent == "medicine_add":
        name = result.get("medicine_name") or "Medicine"
        timing = result.get("medicine_time") or "08:00"
        dosage = result.get("medicine_dosage") or ""
        instructions = result.get("medicine_instructions") or ""
        await db.add_medicine(user_id, name, timing, dosage, instructions)
        what_remind = f"{name} {dosage}".strip()
        rem_id = await db.add_reminder(user_id, timing, what_remind, display_lang)
        schedule_reminder(context.application, user_id, timing, what_remind, display_lang, rem_id)
        list_text, markup = await format_medicine_list_response(user_id, display_lang)
        alarm_url = build_phone_alarm_link(
            title=name,
            timing_str=timing,
            details=f"Medicine: {name} {dosage} at {timing} IST\n{instructions}".strip(),
            recurring=True,
        )
        alarm_btn_label = SET_ALARM_BUTTON_LABEL.get(display_lang, SET_ALARM_BUTTON_LABEL["en"])
        new_keyboard = [[InlineKeyboardButton(alarm_btn_label, url=alarm_url)]] + list(markup.inline_keyboard)
        markup = InlineKeyboardMarkup(new_keyboard)
        confirm_intro = {
            "en": f"✅ Added *{name}* at {timing} IST! Here is your updated medicine list:\n\n",
            "hi": f"✅ *{name}* ({timing} IST) को लिस्ट में जोड़ दिया गया है! आपकी नई दवाई लिस्ट:\n\n",
            "mr": f"✅ *{name}* ({timing} IST) यादीत जोडले आहे! तुमची अद्ययावत औषध यादी:\n\n",
            "gu": f"✅ *{name}* ({timing} IST) યાદીમાં ઉમેરી દીધી છે! નવી દવાની યાદી:\n\n",
        }
        full_reply = f"{confirm_intro.get(display_lang, confirm_intro['en'])}{list_text}"
        await _send_text_and_voice(context, chat_id, full_reply, display_lang, reply_markup=markup)
        return

    # 9. Delete medicine
    if intent == "medicine_delete":
        name = result.get("medicine_name") or ""
        if name:
            await db.delete_medicine_by_name(user_id, name)
        list_text, markup = await format_medicine_list_response(user_id, display_lang)
        await _send_text_and_voice(context, chat_id, f"{reply_text}\n\n{list_text}", display_lang, reply_markup=markup)
        return

    # 10. Photo to PDF prompt
    if intent == "photo_pdf":
        prompt_text = PHOTO_PDF_PROMPT_TEXT.get(display_lang, PHOTO_PDF_PROMPT_TEXT["en"])
        await _send_text_and_voice(context, chat_id, prompt_text, display_lang)
        return

    # 11. General Reminder
    if intent == "reminder":
        await _handle_reminder(context, result, display_lang, chat_id, user_id)
        return

    # 12. General Q&A / conversational reply
    await _send_text_and_voice(context, chat_id, reply_text, display_lang)



async def _send_text_and_voice(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    text: str,
    lang: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Send text on screen with buttons AND a matching spoken voice note."""
    if not text:
        return

    # 1. Send clean readable text with buttons (with retry)
    for attempt in range(3):
        try:
            await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)
            break
        except Exception as exc:
            if attempt == 2:
                logger.error("Failed to send message to chat %s: %s", chat_id, exc)
            await asyncio.sleep(1.0)

    # 2. Send matching voice note
    voice_buf = text_to_voice(text, lang)
    if voice_buf:
        await context.bot.send_voice(chat_id=chat_id, voice=voice_buf)


async def _handle_recipe(
    context: ContextTypes.DEFAULT_TYPE,
    result: dict,
    lang: str,
    chat_id: int,
    user_id: int,
) -> None:
    """Send complete recipe breakdown (Dish, Ingredients, Method) in full text and voice note. No PDF."""
    reply_text = result.get("reply", "")
    await _send_text_and_voice(context, chat_id, reply_text, lang)


async def _handle_app_guidance(
    context: ContextTypes.DEFAULT_TYPE,
    result: dict,
    lang: str,
    chat_id: int,
    user_id: int,
) -> None:
    """Start step-by-step guidance for a specific app."""
    app_key = (result.get("app") or "").lower()
    steps = result.get("steps") or []

    # If steps not provided by Gemini, load default steps
    if not steps and app_key in DEFAULT_APP_STEPS:
        steps = DEFAULT_APP_STEPS[app_key].get(lang, DEFAULT_APP_STEPS[app_key].get("hi", []))

    if not steps:
        reply_text = result.get("reply", "")
        await _send_text_and_voice(context, chat_id, reply_text, lang)
        return

    context.user_data[f"steps_{user_id}"] = steps
    context.user_data[f"step_idx_{user_id}"] = 0
    context.user_data[f"step_lang_{user_id}"] = lang
    context.user_data[f"step_app_{user_id}"] = app_key

    step_text = f"1️⃣ {steps[0]}"

    buttons = []
    # Row 1: Direct link to open app
    if app_key in APP_LINKS:
        info = APP_LINKS[app_key]
        open_template = OPEN_APP_LABEL.get(lang, OPEN_APP_LABEL["en"])
        open_text = open_template.format(emoji=info["emoji"], app=info["display"])
        buttons.append([InlineKeyboardButton(open_text, url=info["url"])])

    # Row 2: Next and Repeat
    row = []
    if len(steps) > 1:
        next_label = NEXT_LABEL.get(lang, "Next ➡️")
        row.append(InlineKeyboardButton(next_label, callback_data=f"step_next_{user_id}"))
    repeat_label = REPEAT_LABEL.get(lang, "Repeat 🔁")
    row.append(InlineKeyboardButton(repeat_label, callback_data=f"step_repeat_{user_id}"))
    if row:
        buttons.append(row)

    markup = InlineKeyboardMarkup(buttons) if buttons else None
    await _send_text_and_voice(context, chat_id, step_text, lang, reply_markup=markup)


async def _handle_reminder(
    context: ContextTypes.DEFAULT_TYPE,
    result: dict,
    lang: str,
    chat_id: int,
    user_id: int,
) -> None:
    """Set reminder and confirm via text + voice."""
    remind_at = result.get("reminder_time")
    what = result.get("reminder_text", "")
    reply_text = result.get("reply", "")

    if not remind_at or not what:
        await _send_text_and_voice(context, chat_id, reply_text, lang)
        return

    from db import add_reminder
    reminder_id = await add_reminder(user_id, remind_at, what, lang)
    schedule_reminder(context.application, user_id, remind_at, what, lang, reminder_id)

    confirm = REMINDER_CONFIRM.get(lang, REMINDER_CONFIRM["en"]).format(
        time=f"{remind_at} IST", what=what
    )
    alarm_url = build_phone_alarm_link(
        title=what,
        timing_str=remind_at,
        details=f"Reminder: {what} at {remind_at} IST",
        recurring=False,
    )
    alarm_btn_label = SET_ALARM_BUTTON_LABEL.get(lang, SET_ALARM_BUTTON_LABEL["en"])
    markup = InlineKeyboardMarkup([[InlineKeyboardButton(alarm_btn_label, url=alarm_url)]])
    await _send_text_and_voice(context, chat_id, confirm, lang, reply_markup=markup)


# ── Category selection callback ───────────────────────────────────

async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle service category button presses (cab, food, grocery, recipe, medicine, photo_pdf)."""
    query = update.callback_query
    await query.answer()

    data = query.data  # cat_cab / cat_food / cat_grocery / cat_recipe / cat_medicine / cat_photo_pdf
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    # DO NOT delete query.message so the conversation history is kept intact.

    if data == "cat_cab":
        text = CAB_CHOICE_TEXT.get(lang, CAB_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang, reply_markup=get_cab_markup(lang))
    elif data == "cat_food":
        text = FOOD_CHOICE_TEXT.get(lang, FOOD_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang, reply_markup=get_food_markup(lang))
    elif data == "cat_grocery":
        text = GROCERY_CHOICE_TEXT.get(lang, GROCERY_CHOICE_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang, reply_markup=get_grocery_markup(lang))
    elif data == "cat_recipe":
        text = RECIPE_PROMPT_TEXT.get(lang, RECIPE_PROMPT_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang, reply_markup=get_recipe_menu_markup(lang))
    elif data == "cat_medicine":
        text = MEDICINE_PROMPT_TEXT.get(lang, MEDICINE_PROMPT_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang, reply_markup=get_medicine_menu_markup(lang))
    elif data == "cat_photo_pdf":
        text = PHOTO_PDF_PROMPT_TEXT.get(lang, PHOTO_PDF_PROMPT_TEXT["en"])
        await _send_text_and_voice(context, chat_id, text, lang)


# ── Medicine Callbacks (Add / List / Delete / Clear) ──────────────

async def medicine_time_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Schedule medicine reminder from preset button in user's language and save to DB."""
    query = update.callback_query
    await query.answer()

    data = query.data  # med_time_0800, med_time_1400, med_time_2100
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    presets = {
        "en": {
            "med_time_0800": ("08:00", "Morning Medicine"),
            "med_time_1400": ("14:00", "Afternoon Medicine"),
            "med_time_2100": ("21:00", "Night Medicine"),
        },
        "hi": {
            "med_time_0800": ("08:00", "सुबह की दवाई लेना"),
            "med_time_1400": ("14:00", "दोपहर की दवाई लेना"),
            "med_time_2100": ("21:00", "रात की दवाई लेना"),
        },
        "mr": {
            "med_time_0800": ("08:00", "सकाळचे औषध घेणे"),
            "med_time_1400": ("14:00", "दुपारचे औषध घेणे"),
            "med_time_2100": ("21:00", "रात्रीचे औषध घेणे"),
        },
        "gu": {
            "med_time_0800": ("08:00", "સવારની દવા લેવી"),
            "med_time_1400": ("14:00", "બપોરની દવા લેવી"),
            "med_time_2100": ("21:00", "રાતની દવા લેવી"),
        },
    }
    lang_presets = presets.get(lang, presets["en"])
    remind_at, what = lang_presets.get(data, ("08:00", "Medicine"))

    # Add to medicines table and schedule reminder
    await db.add_medicine(user_id=user_id, name=what, timing=remind_at)
    reminder_id = await db.add_reminder(user_id, remind_at, what, lang)
    schedule_reminder(context.application, user_id, remind_at, what, lang, reminder_id)

    confirm = REMINDER_CONFIRM.get(lang, REMINDER_CONFIRM["en"]).format(
        time=f"{remind_at} IST", what=what
    )
    list_text, markup = await format_medicine_list_response(user_id, lang)
    alarm_url = build_phone_alarm_link(
        title=what,
        timing_str=remind_at,
        details=f"Medicine: {what} at {remind_at} IST",
        recurring=True,
    )
    alarm_btn_label = SET_ALARM_BUTTON_LABEL.get(lang, SET_ALARM_BUTTON_LABEL["en"])
    new_keyboard = [[InlineKeyboardButton(alarm_btn_label, url=alarm_url)]] + list(markup.inline_keyboard)
    markup = InlineKeyboardMarkup(new_keyboard)
    full_msg = f"{confirm}\n\n{list_text}"
    await _send_text_and_voice(context, chat_id, full_msg, lang, reply_markup=markup)


async def medicine_list_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """View active medicines and management buttons (No PDF)."""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    list_text, markup = await format_medicine_list_response(user_id, lang)
    await _send_text_and_voice(context, chat_id, list_text, lang, reply_markup=markup)


async def medicine_delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle deleting a medicine item from list."""
    query = update.callback_query
    await query.answer()

    data = query.data  # med_del_<id>
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    try:
        med_id = int(data.replace("med_del_", ""))
        await db.delete_medicine(med_id, user_id)
    except Exception as exc:
        logger.warning("Failed to delete medicine %s: %s", data, exc)

    list_text, markup = await format_medicine_list_response(user_id, lang)
    await _send_text_and_voice(context, chat_id, list_text, lang, reply_markup=markup)


async def medicine_clear_all_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Clear all medicines from list."""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    await db.clear_user_medicines(user_id)
    list_text, markup = await format_medicine_list_response(user_id, lang)
    await _send_text_and_voice(context, chat_id, list_text, lang, reply_markup=markup)


async def medicine_add_prompt_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Prompt user to add a new medicine."""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    context.user_data[f"waiting_medicine_{user_id}"] = True
    prompt_text = MEDICINE_ADD_PROMPT.get(lang, MEDICINE_ADD_PROMPT["en"])
    await _send_text_and_voice(context, chat_id, prompt_text, lang)


# ── Recipe Sample Callbacks ───────────────────────────────────────

async def recipe_sample_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle popular sample recipe buttons in user's selected language. No PDF, full text."""
    query = update.callback_query
    await query.answer()

    data = query.data
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    # DO NOT delete query.message

    sample_prompts = {
        "en": {
            "recipe_sample_tea": "How to make Masala Chai (Tea)? Please explain the entire recipe in English: complete list of ingredients with exact measurements, step-by-step cooking instructions, and grandma's tips. Do not suggest a PDF.",
            "recipe_sample_khichdi": "How to make healthy Moong Dal Khichdi? Please explain the entire recipe in English: complete list of ingredients with exact measurements, step-by-step cooking instructions, and cooking tips. Do not suggest a PDF.",
            "recipe_sample_paneer": "How to make delicious Paneer Butter Masala? Please explain the entire recipe in English: complete list of ingredients with exact measurements, step-by-step cooking instructions, and cooking tips. Do not suggest a PDF.",
        },
        "hi": {
            "recipe_sample_tea": "मसाला चाय कैसे बनाएं? पूरी सामग्री मात्रा के साथ और क्रमबद्ध बनाने की विधि हिंदी में बताएं। कोई PDF न बनाएं, सीधे टेक्स्ट में बताएं।",
            "recipe_sample_khichdi": "पौष्टिक मूंग दाल खिचड़ी कैसे बनाएं? पूरी सामग्री मात्रा के साथ और क्रमबद्ध बनाने की विधि हिंदी में बताएं। कोई PDF न बनाएं, सीधे टेक्स्ट में बताएं।",
            "recipe_sample_paneer": "पनीर बटर मसाला कैसे बनाएं? पूरी सामग्री मात्रा के साथ और क्रमबद्ध बनाने की विधि हिंदी में बताएं। कोई PDF न बनाएं, सीधे टेक्स्ट में बताएं।",
        },
        "mr": {
            "recipe_sample_tea": "मसाला चहा कसा बनवायचा? लागणारे सर्व साहित्य अचूक प्रमाणानुसार आणि सविस्तर कृती मराठीत सांगा. PDF न देता थेट सर्व सांगा.",
            "recipe_sample_khichdi": "पौष्टिक मूग डाळ खिचडी कशी बनवायची? लागणारे सर्व साहित्य अचूक प्रमाणानुसार आणि सविस्तर कृती मराठीत सांगा. PDF न देता थेट सर्व सांगा.",
            "recipe_sample_paneer": "पनीर बटर मसाला कसा बनवायचा? लागणारे सर्व साहित्य अचूक प्रमाणानुसार आणि सविस्तर कृती मराठीत सांगा. PDF न देता थेट सर्व सांगा.",
        },
        "gu": {
            "recipe_sample_tea": "મસાલા ચા કેવી રીતે બનાવવી? સામગ્રી અને બનાવવાની સંપૂર્ણ રીત ગુજરાતીમાં સીધા ટેક્સ્ટમાં સમજાવો.",
            "recipe_sample_khichdi": "ખીચડી કેવી રીતે બનાવવી? સામગ્રી અને બનાવવાની સંપૂર્ણ રીત ગુજરાતીમાં સીધા ટેક્સ્ટમાં સમજાવો.",
            "recipe_sample_paneer": "પનીર શાક કેવી રીતે બનાવવી? સામગ્રી અને બનાવવાની સંપૂર્ણ રીત ગુજરાતીમાં સીધા ટેક્સ્ટમાં સમજાવો.",
        },
    }
    lang_prompts = sample_prompts.get(lang, sample_prompts["en"])
    user_query = lang_prompts.get(data, "Please share an easy and healthy recipe in full text.")
    await _process_and_reply(update, context, user, text=user_query)


# ── App selection callback ────────────────────────────────────────

async def app_select_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle specific app button presses (Ola, Uber, Rapido, Zomato, Swiggy, Blinkit, Instamart)."""
    query = update.callback_query
    await query.answer()

    data = query.data  # e.g. app_ola, app_uber
    app_key = data.replace("app_", "")
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    refresh_session_timeout(context, user_id, chat_id)

    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    # DO NOT delete query.message

    # Fetch pre-configured steps for this app
    steps = DEFAULT_APP_STEPS.get(app_key, {}).get(lang, DEFAULT_APP_STEPS.get(app_key, {}).get("hi", []))

    await _handle_app_guidance(
        context=context,
        result={"app": app_key, "steps": steps},
        lang=lang,
        chat_id=chat_id,
        user_id=user_id,
    )


# ── Step pagination callback ──────────────────────────────────────

async def step_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle Next / Repeat buttons for step-by-step guidance."""
    query = update.callback_query
    await query.answer()
    data = query.data

    parts = data.split("_")
    action = parts[1]
    target_user_id = int(parts[2])
    chat_id = query.message.chat_id

    refresh_session_timeout(context, target_user_id, chat_id)

    steps = context.user_data.get(f"steps_{target_user_id}", [])
    idx = context.user_data.get(f"step_idx_{target_user_id}", 0)
    lang = context.user_data.get(f"step_lang_{target_user_id}", "hi")
    app_key = context.user_data.get(f"step_app_{target_user_id}", "")

    if action == "next":
        idx = min(idx + 1, len(steps) - 1)
        context.user_data[f"step_idx_{target_user_id}"] = idx

    step_num = idx + 1
    step_text = f"{step_num}️⃣ {steps[idx]}"

    buttons = []
    # Row 1: Direct link to open app in user's selected language
    if app_key in APP_LINKS:
        info = APP_LINKS[app_key]
        open_template = OPEN_APP_LABEL.get(lang, OPEN_APP_LABEL["en"])
        open_text = open_template.format(emoji=info["emoji"], app=info["display"])
        buttons.append([InlineKeyboardButton(open_text, url=info["url"])])

    # Row 2: Next and Repeat
    row = []
    if idx < len(steps) - 1:
        next_label = NEXT_LABEL.get(lang, "Next ➡️")
        row.append(InlineKeyboardButton(next_label, callback_data=f"step_next_{target_user_id}"))
    repeat_label = REPEAT_LABEL.get(lang, "Repeat 🔁")
    row.append(InlineKeyboardButton(repeat_label, callback_data=f"step_repeat_{target_user_id}"))
    if row:
        buttons.append(row)

    markup = InlineKeyboardMarkup(buttons) if buttons else None

    # DO NOT delete query.message

    await _send_text_and_voice(context, chat_id, step_text, lang, reply_markup=markup)

