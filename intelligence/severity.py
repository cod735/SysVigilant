# ============================================================
# SysVigilant — Severity Scoring
# ============================================================

import config

def get_severity(filepath: str, event_type: str) -> str:
    """Returns severity level for a file event."""

    for path in config.CRITICAL_PATHS:
        if filepath.startswith(path):
            return "CRITICAL"

    for path in config.HIGH_PATHS:
        if filepath.startswith(path):
            if event_type == "DELETED":
                return "CRITICAL"
            return "HIGH"

    for path in config.MEDIUM_PATHS:
        if filepath.startswith(path):
            return "MEDIUM"

    if event_type == "DELETED":
        return "MEDIUM"
    if event_type == "CREATED":
        return "LOW"

    return "LOW"