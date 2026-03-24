# ============================================================
# SysVigilant — Baseline Database Operations
# Read / write / update / delete baseline entries
# ============================================================

from database.db import get_connection
from utils.logger import get_logger
from utils.time_utils import now_str

log = get_logger("baseline_db")


def insert_file(filepath: str, hash: str, size: int, owner: str):
    """Insert a new file into baseline."""
    conn = get_connection()
    try:
        conn.execute("""
            INSERT OR REPLACE INTO baseline
            (filepath, hash, size, owner, trusted, added_at)
            VALUES (?, ?, ?, ?, 1, ?)
        """, (filepath, hash, size, owner, now_str()))
        conn.commit()
    except Exception as e:
        log.error(f"Insert baseline error — {e}")
    finally:
        conn.close()


def get_all() -> list:
    """Returns all baseline entries."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM baseline").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_file(filepath: str) -> dict | None:
    """Returns a single baseline entry by filepath."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM baseline WHERE filepath = ?", (filepath,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_hash(filepath: str, new_hash: str, new_size: int):
    """Updates hash and size for an existing baseline entry."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE baseline SET hash = ?, size = ? WHERE filepath = ?
        """, (new_hash, new_size, filepath))
        conn.commit()
    except Exception as e:
        log.error(f"Update baseline error — {e}")
    finally:
        conn.close()


def delete_file(filepath: str):
    """Removes a file from baseline."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM baseline WHERE filepath = ?", (filepath,))
        conn.commit()
    except Exception as e:
        log.error(f"Delete baseline error — {e}")
    finally:
        conn.close()


def trust_file(filepath: str):
    """Marks a file as trusted in baseline."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE baseline SET trusted = 1 WHERE filepath = ?", (filepath,)
        )
        conn.commit()
    except Exception as e:
        log.error(f"Trust file error — {e}")
    finally:
        conn.close()


def get_total_count() -> int:
    """Returns total number of files in baseline."""
    conn = get_connection()
    try:
        row = conn.execute("SELECT COUNT(*) FROM baseline").fetchone()
        return row[0] if row else 0
    finally:
        conn.close()


def clear_all():
    """Clears entire baseline — used for reset."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM baseline")
        conn.commit()
        log.warning("Baseline cleared")
    finally:
        conn.close()