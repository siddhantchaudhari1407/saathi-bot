"""
handlers/reset.py  –  /reset command handler for Saathi.
Clears recent chat messages and resets user language/preference to initial onboarding.
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes

from services.session import execute_reset

logger = logging.getLogger(__name__)


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    chat_id = update.effective_chat.id
    current_msg_id = update.message.message_id if update.message else None

    await execute_reset(
        context=context,
        user_id=user.id,
        chat_id=chat_id,
        from_msg_id=current_msg_id,
        username=user.username or "",
        first_name=user.first_name or "",
    )
