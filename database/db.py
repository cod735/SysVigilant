# ============================================================
# SysVigilant — Database Setup
# Creates SQLite database and all tables on first run
# ============================================================

import sqlite3
import os
import config
from utils.logger import get_logger

log = get_logger("database")

def get_connection() -> sqlite3.Connection:
    """Returns a SQLite connection."""
    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Creates all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Baseline table ──────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS baseline (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            filepath    TEXT UNIQUE NOT NULL,
            hash        TEXT NOT NULL,
            size        INTEGER DEFAULT 0,
            owner       TEXT DEFAULT 'unknown',
            trusted     INTEGER DEFAULT 1,
            added_at    TEXT NOT NULL
        )
    """)

    # ── Alerts table ────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp       TEXT NOT NULL,
            filepath        TEXT NOT NULL,
            event_type      TEXT NOT NULL,
            severity        TEXT NOT NULL,
            hash_before     TEXT,
            hash_after      TEXT,
            file_size       INTEGER DEFAULT 0,
            owner           TEXT DEFAULT 'unknown',
            process_name    TEXT DEFAULT 'unknown',
            process_pid     INTEGER DEFAULT 0,
            mitre_id        TEXT DEFAULT '',
            mitre_name      TEXT DEFAULT '',
            vt_result       INTEGER DEFAULT -1,
            vt_checked      INTEGER DEFAULT 0,
            diff_content    TEXT DEFAULT '',
            acknowledged    INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()
    log.info("Database initialized successfully")


def drop_all_tables():
    """Drops all tables — used for full reset."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS baseline")
    cursor.execute("DROP TABLE IF EXISTS alerts")
    conn.commit()
    conn.close()
    log.warning("All tables dropped")