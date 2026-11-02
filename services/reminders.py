"""
services/reminders.py  –  Reminder scheduling for Saathi.
Uses PTB's JobQueue (APScheduler) plus SQLite persistence.
"""

import logging
from datetime import datetime, time as dtime, timezone, timedelta

from telegram.ext import Application

from db import get_active_reminders, deactivate_reminder
from prompts import REMINDER_FIRE

logger = logging.getLogger(__name__)


async def send_reminder(context) -> None:
    """JobQueue callback – fires when a reminder is due."""
    job = context.job
    data = job.data  # {"user_id": int, "what": str, "language": str, "reminder_id": int}

    user_id = data["user_id"]
    what = data["what"]
    language = data.get("language", "hi")
    reminder_id = data.get("reminder_id")

    text = REMINDER_FIRE.get(language, REMINDER_FIRE["en"]).format(what=what)

    # Send voice reminder (voice-first)
    from services.tts import text_to_voice
    voice_buf = text_to_voice(text, language)
    if voice_buf:
        await context.bot.send_voice(chat_id=user_id, voice=voice_buf)
    else:
        await context.bot.send_message(chat_id=user_id, text=text)

    # Deactivate after firing (one-shot reminder)
    if reminder_id:
        await deactivate_reminder(reminder_id)
    logger.info("Fired reminder %s for user %s", reminder_id, user_id)


IST = timezone(timedelta(hours=5, minutes=30))


def schedule_reminder(
    app: Application,
    user_id: int,
    remind_at_str: str,   # "HH:MM" 24h IST
    what: str,
    language: str,
    reminder_id: int,
) -> bool:
    """
    Schedule a one-shot reminder job using the job queue in Indian Standard Time (IST).
    Returns True if scheduled, False if invalid.
    """
    try:
        parts = remind_at_str.strip().split(":")
        hour = int(parts[0])
        minute = int(parts[1]) if len(parts) > 1 else 0
    except (ValueError, IndexError):
        logger.error("Invalid remind_at format: %s", remind_at_str)
        return False

    now_ist = datetime.now(IST)
    fire_dt = now_ist.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if fire_dt <= now_ist:
        fire_dt += timedelta(days=1)   # Schedule for tomorrow if time already passed today in IST

    app.job_queue.run_once(
        send_reminder,
        when=fire_dt,
        data={
            "user_id": user_id,
            "what": what,
            "language": language,
            "reminder_id": reminder_id,
        },
        name=f"reminder_{reminder_id}",
        chat_id=user_id,
        user_id=user_id,
    )
    logger.info("Scheduled IST reminder %s for user %s at %s IST", reminder_id, user_id, fire_dt)
    return True


async def restore_reminders(app: Application) -> None:
    """
    Called at startup: reload active reminders from DB and re-schedule them.
    """
    reminders = await get_active_reminders()
    count = 0
    for r in reminders:
        scheduled = schedule_reminder(
            app=app,
            user_id=r["user_id"],
            remind_at_str=r["remind_at"],
            what=r["what"],
            language=r.get("language", "hi"),
            reminder_id=r["id"],
        )
        if scheduled:
            count += 1
    logger.info("Restored %d reminders from DB.", count)
