"""
handlers/language.py  –  /language command and language-picker callback (Voice & Text with App Buttons).
"""

import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

import db
from welcome import (
    LANGUAGE_PROMPT,
    LANGUAGE_SET_CONFIRM,
    ASK_NAME,
    SERVICE_MENU_TEXT,
    SERVICE_MENU_BUTTONS,
)
from services.tts import text_to_voice
from services.session import refresh_session_timeout

logger = logging.getLogger(__name__)

LANG_OPTIONS = [
    ("🔄 Auto", "lang_auto"),
    ("🟠 मराठी", "lang_mr"),
    ("🔵 हिंदी", "lang_hi"),
    ("🟢 English", "lang_en"),
    ("🟡 ગુજરાતી", "lang_gu"),
]


def get_service_menu_markup(lang: str = "en") -> InlineKeyboardMarkup:
    """Category buttons in user's selected language: max 3 buttons per row."""
    buttons = SERVICE_MENU_BUTTONS.get(lang, SERVICE_MENU_BUTTONS["en"])
    row1 = [InlineKeyboardButton(label, callback_data=cb) for label, cb in buttons[:3]]
    row2 = [InlineKeyboardButton(label, callback_data=cb) for label, cb in buttons[3:6]]
    return InlineKeyboardMarkup([row1, row2])


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = await db.get_user(update.effective_user.id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    prompt = LANGUAGE_PROMPT.get(lang, LANGUAGE_PROMPT["hi"])

    keyboard = [
        [InlineKeyboardButton(label, callback_data=cb)]
        for label, cb in LANG_OPTIONS
    ]
    msg = await update.message.reply_text(
        prompt, reply_markup=InlineKeyboardMarkup(keyboard)
    )
    await db.upsert_user(update.effective_user.id, language_msg_id=msg.message_id)
    context.bot_data[f"lang_msg_{update.effective_chat.id}"] = msg.message_id


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    data = query.data  # e.g. "lang_mr"
    _, lang_code = data.split("_", 1)

    user_id = query.from_user.id
    chat_id = query.message.chat_id

    # Track this message as the language selection message
    if query.message:
        await db.upsert_user(user_id, language=lang_code, language_msg_id=query.message.message_id)
        context.bot_data[f"lang_msg_{chat_id}"] = query.message.message_id
    else:
        await db.upsert_user(user_id, language=lang_code)

    effective_lang = lang_code if lang_code != "auto" else "hi"

    # Pick confirmation text
    if lang_code == "auto":
        confirm = LANGUAGE_SET_CONFIRM["auto"].get(effective_lang, LANGUAGE_SET_CONFIRM["auto"]["hi"])
    else:
        confirm = LANGUAGE_SET_CONFIRM.get(lang_code, LANGUAGE_SET_CONFIRM["en"])

    # If first time, ask name gently
    user_data = await db.get_user(user_id)
    ask = ""
    if user_data and not user_data.get("name_asked"):
        ask = "\n" + ASK_NAME.get(effective_lang, ASK_NAME["en"])
        await db.upsert_user(user_id, name_asked=1)

    spoken_text = f"{confirm}{ask}".strip()

    # DO NOT delete query.message so user's message/onboarding history remains visible.

    # 1. Send confirmation text
    await context.bot.send_message(chat_id=chat_id, text=spoken_text)

    # 2. Send confirmation voice
    voice_buf = text_to_voice(spoken_text, effective_lang)
    if voice_buf:
        await context.bot.send_voice(chat_id=chat_id, voice=voice_buf)

    # 3. Present Service Menu buttons localized to effective_lang
    menu_text = SERVICE_MENU_TEXT.get(effective_lang, SERVICE_MENU_TEXT["en"])
    await context.bot.send_message(
        chat_id=chat_id,
        text=menu_text,
        reply_markup=get_service_menu_markup(effective_lang),
    )

    # Refresh session timeout
    refresh_session_timeout(context, user_id, chat_id)
