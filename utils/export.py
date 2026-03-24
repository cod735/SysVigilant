# ============================================================
# SysVigilant — Export Utility
# Export alerts to CSV for compliance reporting
# ============================================================

import csv
import os
from utils.logger import get_logger
from utils.time_utils import now_str
from database.alerts import get_all_alerts

log = get_logger("export")


def export_alerts_csv(output_path: str = None, limit: int = 1000) -> str:
    """
    Export all alerts to a CSV file.
    Returns the path of the created file.
    """
    if not output_path:
        timestamp   = now_str().replace(":", "-").replace(" ", "_")
        filename    = f"sysvigilant_alerts_{timestamp}.csv"
        output_path = os.path.join(os.path.expanduser("~"), filename)

    alerts = get_all_alerts(limit=limit)

    if not alerts:
        log.warning("No alerts to export")
        return ""

    fields = [
        "id", "timestamp", "filepath", "event_type",
        "severity", "owner", "process_name", "process_pid",
        "mitre_id", "mitre_name", "vt_result",
        "hash_before", "hash_after", "file_size",
    ]

    try:
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(alerts)

        log.info(f"Exported {len(alerts)} alerts to {output_path}")
        return output_path

    except Exception as e:
        log.error(f"Export error — {e}")
        return ""


def get_export_stats() -> dict:
    """Returns quick stats for export summary."""
    alerts = get_all_alerts(limit=10000)
    return {
        "total":    len(alerts),
        "critical": sum(1 for a in alerts if a["severity"] == "CRITICAL"),
        "high":     sum(1 for a in alerts if a["severity"] == "HIGH"),
        "medium":   sum(1 for a in alerts if a["severity"] == "MEDIUM"),
        "low":      sum(1 for a in alerts if a["severity"] == "LOW"),
    }