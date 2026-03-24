# ============================================================
# SysVigilant — Alerts Database Operations
# ============================================================

from database.db import get_connection
from utils.logger import get_logger

log = get_logger("alerts_db")


def insert_alert(alert: dict) -> int:
    """Insert a new alert. Returns new alert ID."""
    conn = get_connection()
    try:
        cursor = conn.execute("""
            INSERT INTO alerts (
                timestamp, filepath, event_type, severity,
                hash_before, hash_after, file_size, owner,
                process_name, process_pid, mitre_id, mitre_name,
                vt_result, vt_checked, diff_content
            ) VALUES (
                :timestamp, :filepath, :event_type, :severity,
                :hash_before, :hash_after, :file_size, :owner,
                :process_name, :process_pid, :mitre_id, :mitre_name,
                :vt_result, :vt_checked, :diff_content
            )
        """, alert)
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        log.error(f"Insert alert error — {e}")
        return -1
    finally:
        conn.close()


def get_all_alerts(limit: int = 100) -> list:
    """Returns most recent alerts."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_alert_by_id(alert_id: int) -> dict | None:
    """Returns single alert by ID."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM alerts WHERE id = ?", (alert_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_alerts_by_severity(severity: str) -> list:
    """Returns alerts filtered by severity."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM alerts WHERE severity = ? ORDER BY id DESC",
            (severity,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_today_count() -> int:
    """Returns number of alerts fired today."""
    conn = get_connection()
    try:
        from utils.time_utils import now_str
        today = now_str()[:10]
        row = conn.execute(
            "SELECT COUNT(*) FROM alerts WHERE timestamp LIKE ?",
            (f"{today}%",)
        ).fetchone()
        return row[0] if row else 0
    finally:
        conn.close()


def acknowledge_alert(alert_id: int):
    """Marks alert as acknowledged."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE alerts SET acknowledged = 1 WHERE id = ?", (alert_id,)
        )
        conn.commit()
    finally:
        conn.close()


def get_total_count() -> int:
    """Returns total alert count."""
    conn = get_connection()
    try:
        row = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()
        return row[0] if row else 0
    finally:
        conn.close()