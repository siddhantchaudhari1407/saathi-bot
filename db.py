"""
db.py  –  SQLite persistence for Saathi via aiosqlite.
Tables:
  users      – per-user settings (language, voice, name, last_seen)
  reminders  – scheduled reminders
"""

import aiosqlite
import asyncio
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

DB_PATH = "saathi.db"


async def init_db() -> None:
    """Create tables if they don't exist."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id     INTEGER PRIMARY KEY,
                username    TEXT,
                first_name  TEXT,
                user_name   TEXT,          -- name the user told us to call them
                language    TEXT DEFAULT 'auto',
                voice_on    INTEGER DEFAULT 1,
                last_seen   TEXT,
                name_asked  INTEGER DEFAULT 0,
                language_msg_id INTEGER DEFAULT 0
            )
            """
        )
        # Ensure language_msg_id column exists if table already existed
        try:
            await db.execute("ALTER TABLE users ADD COLUMN language_msg_id INTEGER DEFAULT 0")
            await db.commit()
        except Exception:
            pass
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                remind_at   TEXT NOT NULL,   -- HH:MM (24h)
                what        TEXT NOT NULL,
                language    TEXT DEFAULT 'en',
                active      INTEGER DEFAULT 1,
                created_at  TEXT
            )
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS medicines (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL,
                name         TEXT NOT NULL,
                dosage       TEXT DEFAULT '',
                timing       TEXT NOT NULL,
                instructions TEXT DEFAULT '',
                active       INTEGER DEFAULT 1,
                created_at   TEXT
            )
            """
        )
        await db.commit()
    logger.info("Database initialised.")



# ── Users ────────────────────────────────────────────────────────

async def get_user(user_id: int) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def upsert_user(user_id: int, **kwargs) -> None:
    """Insert or update a user row. Pass only the fields you want to set."""
    kwargs["last_seen"] = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        existing = await db.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,))
        row = await existing.fetchone()
        if row:
            sets = ", ".join(f"{k}=?" for k in kwargs)
            vals = list(kwargs.values()) + [user_id]
            await db.execute(f"UPDATE users SET {sets} WHERE user_id=?", vals)
        else:
            kwargs["user_id"] = user_id
            cols = ", ".join(kwargs.keys())
            placeholders = ", ".join("?" for _ in kwargs)
            await db.execute(f"INSERT INTO users ({cols}) VALUES ({placeholders})", list(kwargs.values()))
        await db.commit()


async def get_last_seen(user_id: int) -> datetime | None:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT last_seen FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            if row and row[0]:
                try:
                    return datetime.fromisoformat(row[0])
                except ValueError:
                    return None
    return None


async def reset_user(user_id: int) -> None:
    """
    Reset user session/preferences for language re-selection.
    PRESERVES language_msg_id, all scheduled medicines and active medicine reminders.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET language='auto', name_asked=0 WHERE user_id=?",
            (user_id,),
        )
        await db.commit()
    logger.info("Reset user %s session (language_msg_id, medicines and reminders preserved).", user_id)


# ── Reminders ────────────────────────────────────────────────────

async def add_reminder(user_id: int, remind_at: str, what: str, language: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO reminders (user_id, remind_at, what, language, created_at) VALUES (?,?,?,?,?)",
            (user_id, remind_at, what, language, datetime.now(timezone.utc).isoformat()),
        )
        await db.commit()
        return cur.lastrowid


async def get_active_reminders() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM reminders WHERE active=1") as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]


async def deactivate_reminder(reminder_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE reminders SET active=0 WHERE id=?", (reminder_id,))
        await db.commit()


# ── Medicines ────────────────────────────────────────────────────

async def add_medicine(user_id: int, name: str, timing: str, dosage: str = "", instructions: str = "") -> int:
    """Add a medicine record for the user."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """
            INSERT INTO medicines (user_id, name, timing, dosage, instructions, active, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
            """,
            (user_id, name, timing, dosage, instructions, datetime.now(timezone.utc).isoformat()),
        )
        await db.commit()
        return cur.lastrowid


async def get_user_medicines(user_id: int) -> list[dict]:
    """Retrieve all active medicines for the user."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM medicines WHERE user_id=? AND active=1 ORDER BY timing ASC, id ASC",
            (user_id,),
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]


async def delete_medicine(med_id: int, user_id: int) -> bool:
    """Soft delete a medicine by ID for the specific user."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "UPDATE medicines SET active=0 WHERE id=? AND user_id=?",
            (med_id, user_id),
        )
        await db.commit()
        return cur.rowcount > 0


async def delete_medicine_by_name(user_id: int, name: str) -> bool:
    """Soft delete a medicine matching name (case-insensitive substring)."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "UPDATE medicines SET active=0 WHERE user_id=? AND active=1 AND LOWER(name) LIKE ?",
            (user_id, f"%{name.lower().strip()}%"),
        )
        await db.commit()
        return cur.rowcount > 0


async def clear_user_medicines(user_id: int) -> None:
    """Soft delete all medicines for a user."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE medicines SET active=0 WHERE user_id=?", (user_id,))
        await db.commit()

