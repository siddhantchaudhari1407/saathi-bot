"""
bot.py  –  Saathi Telegram Bot entry point.

Run:
    python bot.py
"""

import asyncio
import collections
import logging
import os
import sys
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

# Fix Unicode on Windows consoles (cp1252 → UTF-8)
try:
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from dotenv import load_dotenv
from telegram import Update
from telegram.request import HTTPXRequest
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

load_dotenv()

# ── Logging setup ─────────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

_RECENT_LOGS = collections.deque(maxlen=60)

class _MemoryLogHandler(logging.Handler):
    def emit(self, record):
        try:
            msg = self.format(record)
            _RECENT_LOGS.append(msg)
        except Exception:
            pass

memory_handler = _MemoryLogHandler()
memory_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_DIR / "saathi.log", encoding="utf-8"),
        memory_handler,
    ],
)
logger = logging.getLogger(__name__)

# ── Import handlers ───────────────────────────────────────────────
from handlers.start import start_handler
from handlers.language import language_command, language_callback
from handlers.voice_toggle import voice_toggle_command
from handlers.help import help_command
from handlers.reset import reset_command
from handlers.message import (
    handle_text,
    handle_voice,
    handle_video,
    handle_photo,
    step_callback,
    category_callback,
    app_select_callback,
    recipe_sample_callback,
    medicine_time_callback,
    medicine_list_callback,
    medicine_delete_callback,
    medicine_clear_all_callback,
    medicine_add_prompt_callback,
)
from db import init_db, get_user
from services.reminders import restore_reminders
from welcome import GENERIC_ERROR


async def post_init(application: Application) -> None:
    """Called after the bot is initialised but before polling starts."""
    await init_db()
    await restore_reminders(application)
    bot_info = await application.bot.get_me()
    logger.info("✅ Saathi is running as @%s (%s)", bot_info.username, bot_info.first_name)
    print(f"✅ Saathi is running as @{bot_info.username}")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Global error handler: log error and inform user kindly."""
    logger.error("Exception while handling an update: %s", context.error, exc_info=context.error)

    if isinstance(update, Update) and update.effective_chat:
        try:
            user_id = update.effective_user.id if update.effective_user else None
            lang = "hi"
            if user_id:
                user = await get_user(user_id)
                if user and user.get("language") and user["language"] != "auto":
                    lang = user["language"]
            error_msg = GENERIC_ERROR.get(lang, GENERIC_ERROR["en"])
            await context.bot.send_message(chat_id=update.effective_chat.id, text=error_msg)
        except Exception as e:
            logger.error("Failed to send error message to user: %s", e)


class _HealthCheckHandler(BaseHTTPRequestHandler):
    """HTTP handler for cloud healthchecks and remote diagnostics."""
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        if self.path.startswith("/logs") or self.path.startswith("/status"):
            logs_text = "\n".join(_RECENT_LOGS) if _RECENT_LOGS else "No logs recorded yet."
            self.wfile.write(f"=== Saathi Live Diagnostic Logs ===\n{logs_text}\n".encode("utf-8"))
        else:
            self.wfile.write(b"Saathi Bot is running 24/7!\n")

    def log_message(self, format, *args):
        pass  # keep logs clean


def start_healthcheck_server() -> None:
    """Start HTTP server if PORT environment variable is set by cloud platform."""
    port_str = os.getenv("PORT")
    if not port_str:
        return
    try:
        port = int(port_str)
        server = HTTPServer(("0.0.0.0", port), _HealthCheckHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        logger.info("✅ Cloud healthcheck HTTP server listening on port %d", port)
    except Exception as exc:
        logger.warning("Could not bind healthcheck server on port %s: %s", port_str, exc)


def start_keep_alive_ping() -> None:
    """Self-ping every 10 minutes to prevent Render free instance from idling/sleeping."""
    import urllib.request
    import time

    url = os.getenv("RENDER_EXTERNAL_URL") or "https://saathi-bot.onrender.com/"

    def _ping_loop():
        time.sleep(30)  # Wait for startup
        while True:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "SaathiKeepAlive/1.0"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    if resp.status == 200:
                        logger.info("Keep-alive self-ping 200 OK to %s", url)
            except Exception as e:
                logger.debug("Keep-alive ping exception: %s", e)
            time.sleep(600)  # Ping every 10 minutes

    thread = threading.Thread(target=_ping_loop, daemon=True)
    thread.start()
    logger.info("✅ Keep-alive self-ping thread started (target: %s)", url)


def main() -> None:
    token = os.getenv("TELEGRAM_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_TOKEN or TELEGRAM_BOT_TOKEN is not set.")
        sys.exit(1)

    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        logger.error("GEMINI_API_KEY is not set.")
        sys.exit(1)

    req = HTTPXRequest(
        connection_pool_size=10,
        read_timeout=30.0,
        write_timeout=30.0,
        connect_timeout=30.0,
        pool_timeout=30.0,
        http_version="1.1",
    )

    app = (
        Application.builder()
        .token(token)
        .request(req)
        .get_updates_request(req)
        .post_init(post_init)
        .build()
    )

    # ── Register handlers ─────────────────────────────────────────

    # Commands
    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("language", language_command))
    app.add_handler(CommandHandler("voice", voice_toggle_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset_command))

    # Callback queries (inline buttons)
    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^lang_"))
    app.add_handler(CallbackQueryHandler(category_callback, pattern=r"^cat_"))
    app.add_handler(CallbackQueryHandler(app_select_callback, pattern=r"^app_"))
    app.add_handler(CallbackQueryHandler(recipe_sample_callback, pattern=r"^recipe_sample_"))
    app.add_handler(CallbackQueryHandler(medicine_time_callback, pattern=r"^med_time_"))
    app.add_handler(CallbackQueryHandler(medicine_list_callback, pattern=r"^med_list$"))
    app.add_handler(CallbackQueryHandler(medicine_delete_callback, pattern=r"^med_del_\d+$"))
    app.add_handler(CallbackQueryHandler(medicine_clear_all_callback, pattern=r"^med_clear_all$"))
    app.add_handler(CallbackQueryHandler(medicine_add_prompt_callback, pattern=r"^med_add_prompt$"))
    app.add_handler(CallbackQueryHandler(step_callback, pattern=r"^step_(next|repeat)_\d+$"))

    # Messages
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.VIDEO | filters.VIDEO_NOTE, handle_video))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Error handling
    app.add_error_handler(error_handler)

    # Start cloud healthcheck server if PORT is set
    start_healthcheck_server()
    start_keep_alive_ping()

    # ── Start polling ─────────────────────────────────────────────
    logger.info("Starting Saathi bot in polling mode …")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
