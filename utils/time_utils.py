# ============================================================
# SysVigilant — Time Utilities
# ============================================================

from datetime import datetime

def now_str() -> str:
    """Returns current timestamp as formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def now_timestamp() -> float:
    """Returns current Unix timestamp."""
    return datetime.now().timestamp()

def format_timestamp(ts: str) -> str:
    """Formats a stored timestamp for display."""
    try:
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y  %H:%M:%S")
    except Exception:
        return ts