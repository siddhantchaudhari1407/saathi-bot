"""
handlers/start.py  –  /start command and new-user onboarding for Saathi (Voice-First).
"""

import logging
from datetime import datetime, timezone, timedelta

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

import db
from welcome import (
    WELCOME_NEW_COMBINED,
    WELCOME_NEW,
    WELCOME_BACK,
    CAPABILITIES,
)
from services.tts import text_to_voice

logger = logging.getLogger(__name__)


def get_language_markup() -> InlineKeyboardMarkup:
    """Return inline keyboard with language options."""
    keyboard = [
        [
            InlineKeyboardButton("🟠 मराठी", callback_data="lang_mr"),
            InlineKeyboardButton("🔵 हिंदी", callback_data="lang_hi"),
        ],
        [
            InlineKeyboardButton("🟢 English", callback_data="lang_en"),
            InlineKeyboardButton("🟡 ગુજરાતી", callback_data="lang_gu"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def send_new_user_welcome(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    user_id: int | None = None,
    send_voice_greeting: bool = True,
) -> int:
    """Send voice-first onboarding: robust permanent language buttons + spoken greeting."""
    markup = get_language_markup()

    welcome_text = WELCOME_NEW_COMBINED

    # 1. Send dedicated text message with clickable language buttons (never deleted, always working)
    msg = await context.bot.send_message(
        chat_id=chat_id,
        text=welcome_text,
        reply_markup=markup,
    )
    msg_id = msg.message_id
    context.bot_data[f"lang_msg_{chat_id}"] = msg_id
    if user_id:
        await db.upsert_user(user_id, language_msg_id=msg_id)

    # 2. Companion voice greeting (if requested)
    if send_voice_greeting:
        voice_buf = text_to_voice(WELCOME_NEW["mr"], "mr")
        if voice_buf:
            await context.bot.send_voice(
                chat_id=chat_id,
                voice=voice_buf,
            )

    return msg_id


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat_id = update.effective_chat.id

    existing = await db.get_user(user.id)

    if not existing:
        # Brand-new user
        await db.upsert_user(
            user.id,
            username=user.username or "",
            first_name=user.first_name or "",
        )
        await send_new_user_welcome(context, chat_id=chat_id, user_id=user.id)
    else:
        # Returning user: if language is not yet chosen, show language buttons
        lang = existing.get("language", "auto")
        if lang == "auto":
            await send_new_user_welcome(context, chat_id=chat_id, user_id=user.id)
            return
        lang = existing.get("language", "auto")
        if lang == "auto":
            lang = "hi"

        last_seen = await db.get_last_seen(user.id)
        now = datetime.now(timezone.utc)
        is_long_absence = (
            last_seen is None or (now - last_seen) > timedelta(minutes=15)
        )

        name_part = f", {existing['user_name']}" if existing.get("user_name") else ""
        text = WELCOME_BACK.get(lang, WELCOME_BACK["hi"]).format(name_part=name_part)

        voice_buf = text_to_voice(text, lang)
        if voice_buf:
            await context.bot.send_voice(chat_id=chat_id, voice=voice_buf)
        else:
            await context.bot.send_message(chat_id=chat_id, text=text)

        await db.upsert_user(user.id)
