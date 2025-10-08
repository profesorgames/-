from __future__ import annotations
import sqlite3
from typing import Optional
from datetime import datetime
from config import settings

_CONN: sqlite3.Connection | None = None

def get_conn() -> sqlite3.Connection:
    global _CONN
    if _CONN is None:
        _CONN = sqlite3.connect(settings.DATABASE_PATH, check_same_thread=False)
        _CONN.row_factory = sqlite3.Row
        init_db(_CONN)
    return _CONN

def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        city TEXT,
        lat REAL,
        lon REAL,
        send_time TEXT,
        is_subscribed INTEGER DEFAULT 0,
        created_at TEXT,
        updated_at TEXT
    );
    """)
    conn.commit()

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"

def upsert_user(user_id: int) -> None:
    conn = get_conn()
    conn.execute("""
    INSERT INTO users (user_id, created_at, updated_at)
    VALUES (?, ?, ?)
    ON CONFLICT(user_id) DO UPDATE SET updated_at=excluded.updated_at;
    """, (user_id, now_iso(), now_iso()))
    conn.commit()

def set_city(user_id: int, city: str, lat: float, lon: float) -> None:
    conn = get_conn()
    conn.execute("""
    UPDATE users SET city=?, lat=?, lon=?, updated_at=?
    WHERE user_id=?;
    """, (city, lat, lon, now_iso(), user_id))
    conn.commit()

def set_time(user_id: int, hhmm: str) -> None:
    conn = get_conn()
    conn.execute("""
    UPDATE users SET send_time=?, updated_at=?
    WHERE user_id=?;
    """, (hhmm, now_iso(), user_id))
    conn.commit()

def set_subscribed(user_id: int, flag: int) -> None:
    conn = get_conn()
    conn.execute("""
    UPDATE users SET is_subscribed=?, updated_at=?
    WHERE user_id=?;
    """, (flag, now_iso(), user_id))
    conn.commit()

def get_user(user_id: int) -> Optional[sqlite3.Row]:
    conn = get_conn()
    cur = conn.execute("SELECT * FROM users WHERE user_id=?;", (user_id,))
    return cur.fetchone()

def iter_subscribed():
    conn = get_conn()
    cur = conn.execute("SELECT * FROM users WHERE is_subscribed=1;")
    return cur.fetchall()
