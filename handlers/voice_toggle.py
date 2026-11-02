"""
handlers/voice_toggle.py  –  /voice on|off command for Saathi (Voice-First).
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes

import db
from welcome import VOICE_ON, VOICE_OFF
from services.tts import text_to_voice

logger = logging.getLogger(__name__)


async def voice_toggle_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    args = context.args
    if args:
        arg = args[0].lower()
        if arg in ("on", "चालू", "सुरु"):
            voice_on = 1
        elif arg in ("off", "बंद"):
            voice_on = 0
        else:
            voice_on = 1
    else:
        current = (user or {}).get("voice_on", 1)
        voice_on = 0 if current else 1

    await db.upsert_user(user_id, voice_on=voice_on)

    msg = VOICE_ON.get(lang, VOICE_ON["en"]) if voice_on else VOICE_OFF.get(lang, VOICE_OFF["en"])
    voice_buf = text_to_voice(msg, lang)
    if voice_buf:
        await context.bot.send_voice(chat_id=update.effective_chat.id, voice=voice_buf)
    else:
        await update.message.reply_text(msg)
