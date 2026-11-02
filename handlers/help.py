"""
handlers/help.py  –  /help command handler for Saathi.
"""

import logging
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

import db
from welcome import HELP_TEXT
from services.tts import text_to_voice

logger = logging.getLogger(__name__)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user = await db.get_user(user_id)
    lang = (user or {}).get("language", "auto")
    if lang == "auto":
        lang = "hi"

    msg = HELP_TEXT.get(lang, HELP_TEXT["en"])
    await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
