"""
services/session.py  –  Session lifecycle and automatic reset for Saathi.
Automatically resets session after 15 minutes of inactivity.
"""

import asyncio
import logging
from datetime import datetime, timezone, timedelta
from telegram import Update
from telegram.ext import ContextTypes

import db

logger = logging.getLogger(__name__)

SESSION_TIMEOUT_MINUTES = 15  # Reset after 15 minutes of inactivity


async def clear_recent_messages(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    from_msg_id: int | None = None,
    stop_msg_id: int | None = None,
    limit: int = 40,
    keep_msg_ids: set[int] | None = None,
) -> int:
    """
    Delete recent messages backwards from from_msg_id.
    Stops immediately if it reaches messages older than 48 hours ("can't be deleted for everyone").
    Never deletes any message ID present in keep_msg_ids.
    """
    if not from_msg_id:
        return 0

    keep = keep_msg_ids or set()
    start = from_msg_id
    floor = max(1, start - limit)
    if stop_msg_id and stop_msg_id > 0:
        floor = max(floor, stop_msg_id)

    deleted_count = 0
    consecutive_failures = 0
    for msg_id in range(start, floor - 1, -1):
        if msg_id in keep:
            continue
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=msg_id)
            deleted_count += 1
            consecutive_failures = 0
        except Exception as exc:
            err_str = str(exc).lower()
            if "can't be deleted for everyone" in err_str or "too old" in err_str:
                logger.info("Reached messages older than 48 hours at msg_id %s; stopping backwards deletion.", msg_id)
                break
            consecutive_failures += 1
            if consecutive_failures >= 10:
                break

    return deleted_count


async def execute_reset(
    context: ContextTypes.DEFAULT_TYPE,
    user_id: int,
    chat_id: int,
    from_msg_id: int | None = None,
    username: str = "",
    first_name: str = "",
) -> None:
    """
    Perform reset when user says /reset:
    - Recent conversation messages are deleted.
    - Sends fresh language selection message with the full 4-language intro & buttons.
    - Wipes in-memory user data.
    - Resets DB user session/language preference to 'auto' (preserving scheduled medicines).
    """
    from handlers.start import send_new_user_welcome

    # Retrieve tracked old language message id to delete it cleanly if possible
    user_data = await db.get_user(user_id)
    old_lang_msg_id = (user_data or {}).get("language_msg_id") or 0
    if not old_lang_msg_id:
        old_lang_msg_id = context.bot_data.get(f"lang_msg_{chat_id}") or 0

    # 1. Delete recent conversation messages
    if from_msg_id:
        await clear_recent_messages(
            context=context,
            chat_id=chat_id,
            from_msg_id=from_msg_id,
            limit=40,
        )

    # 2. Try to remove the previous language message so we don't leave duplicates
    if old_lang_msg_id and old_lang_msg_id > 0:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=old_lang_msg_id)
        except Exception:
            pass

    # 3. Always send a fresh, clickable language message at the current bottom of the chat
    new_lang_id = await send_new_user_welcome(
        context, chat_id=chat_id, user_id=user_id, send_voice_greeting=False
    )
    if new_lang_id:
        context.bot_data[f"lang_msg_{chat_id}"] = new_lang_id
        await db.upsert_user(user_id, language_msg_id=new_lang_id)

    # 4. Wipe in-memory user data
    if hasattr(context, "user_data") and context.user_data is not None:
        context.user_data.clear()
    if hasattr(context, "application") and context.application and context.application.user_data.get(user_id):
        context.application.user_data[user_id].clear()

    # 5. Reset DB user language preference to 'auto' (medicines & reminders are preserved)
    await db.reset_user(user_id)
    await db.upsert_user(user_id, username=username, first_name=first_name)

    logger.info("Reset complete for user %s: recent messages deleted and fresh language onboarding active.", user_id)


async def auto_reset_job_callback(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Fired by PTB JobQueue after 15 minutes of silence."""
    data = context.job.data
    user_id = data["user_id"]
    chat_id = data["chat_id"]
    last_msg_id = data.get("last_msg_id")

    logger.info("Auto-reset timer fired for user %s (session timeout).", user_id)
    await execute_reset(
        context=context,
        user_id=user_id,
        chat_id=chat_id,
        from_msg_id=last_msg_id,
    )


def refresh_session_timeout(
    context: ContextTypes.DEFAULT_TYPE,
    user_id: int,
    chat_id: int,
    msg_id: int | None = None,
) -> None:
    """Reschedule the auto-reset timer for 15 minutes from now."""
    if not context.job_queue:
        return

    job_name = f"auto_reset_{user_id}"
    existing_jobs = context.job_queue.get_jobs_by_name(job_name)
    for j in existing_jobs:
        j.schedule_removal()

    context.job_queue.run_once(
        auto_reset_job_callback,
        when=SESSION_TIMEOUT_MINUTES * 60,
        name=job_name,
        data={
            "user_id": user_id,
            "chat_id": chat_id,
            "last_msg_id": msg_id,
        },
    )


async def is_session_expired(user_id: int) -> bool:
    """Check if last seen was more than SESSION_TIMEOUT_MINUTES ago."""
    last_seen = await db.get_last_seen(user_id)
    if not last_seen:
        return False
    now = datetime.now(timezone.utc)
    return (now - last_seen) > timedelta(minutes=SESSION_TIMEOUT_MINUTES)
