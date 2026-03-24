# ============================================================
# SysVigilant — Desktop Notifications
# Cross-platform desktop alerts using plyer
# ============================================================

import config
from utils.logger import get_logger

log = get_logger("notify")


def send_notification(title: str, message: str, severity: str = "LOW"):
    """
    Send a desktop notification.
    Only fires for HIGH and CRITICAL by default.
    """
    if not config.NOTIFY_ENABLED:
        return

    levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    min_level = config.NOTIFY_MIN_SEVERITY

    if levels.index(severity) < levels.index(min_level):
        return

    try:
        from plyer import notification
        notification.notify(
            title=f"SysVigilant  —  {severity}",
            message=message[:256],
            app_name="SysVigilant",
            timeout=6,
        )
        log.info(f"Notification sent — {severity}: {title}")

    except Exception as e:
        log.warning(f"Notification failed — {e}")


def notify_alert(alert: dict):
    """
    Send notification for a fired alert.
    Called automatically when alert is stored.
    """
    severity = alert.get("severity", "LOW")
    filepath = alert.get("filepath", "")
    event    = alert.get("event_type", "")

    # truncate long paths
    if len(filepath) > 60:
        filepath = "..." + filepath[-57:]

    title   = f"{event}  detected"
    message = f"{filepath}"

    send_notification(title, message, severity)