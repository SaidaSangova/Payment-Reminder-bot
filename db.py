import os
import sqlite3
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()

TIMEZONE = ZoneInfo(os.getenv("TIMEZONE", "Europe/Riga"))
DB_PATH = os.path.join(os.path.dirname(__file__), "reminders.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS reminders (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    amount       REAL    NOT NULL CHECK (amount > 0),
    currency     TEXT    NOT NULL DEFAULT 'EUR',
    payer        TEXT    NOT NULL DEFAULT 'Me',
    day_of_month INTEGER NOT NULL CHECK (day_of_month BETWEEN 1 AND 28),
    remind_time  TEXT    NOT NULL DEFAULT '09:00',
    active       INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS payments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    reminder_id INTEGER NOT NULL REFERENCES reminders(id) ON DELETE CASCADE,
    period      TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'paid', 'unpaid')),
    marked_at   TEXT,
    UNIQUE (reminder_id, period)
);
"""


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row  # lets us use row["title"]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = connect()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()