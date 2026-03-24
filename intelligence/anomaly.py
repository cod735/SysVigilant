# ============================================================
# SysVigilant — Anomaly Detection
# Detects mass file changes in a short time window
# ============================================================

import time
import config
from utils.logger import get_logger

log = get_logger("anomaly")

class AnomalyDetector:
    """Tracks file change frequency and flags anomalies."""

    def __init__(self):
        self.events = []

    def record(self, filepath: str):
        """Record a file change event."""
        now = time.time()
        self.events.append(now)
        # clean old events outside window
        self.events = [
            t for t in self.events
            if now - t <= config.ANOMALY_TIME_WINDOW
        ]

    def is_anomaly(self) -> bool:
        """Returns True if too many changes in time window."""
        if len(self.events) >= config.ANOMALY_FILE_COUNT:
            log.warning(
                f"Anomaly — {len(self.events)} changes "
                f"in {config.ANOMALY_TIME_WINDOW}s"
            )
            return True
        return False