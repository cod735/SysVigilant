# ============================================================
# SysVigilant — Polling Scanner (Fallback)
# Rescans all baseline files every POLL_INTERVAL seconds
# ============================================================

import os
import threading
import time
import config

from utils.logger import get_logger
from utils.time_utils import now_str
from core.hasher import compute_hash, get_file_size, get_file_owner
from database.baseline_db import get_all, update_hash, delete_file
from database.alerts import insert_alert
from intelligence.severity import get_severity
from intelligence.mitre import get_mitre_tag

log = get_logger("scanner")


class PollingScanner:
    """
    Fallback polling scanner.
    Checks all baseline files every POLL_INTERVAL seconds.
    Catches anything watchdog might miss.
    """

    def __init__(self, alert_callback=None):
        self.alert_callback = alert_callback
        self.running        = False
        self._thread        = None

    def _scan_once(self):
        """Single pass — checks all baseline files for changes."""
        entries = get_all()
        log.info(f"Polling scan — checking {len(entries)} files")

        for entry in entries:
            filepath    = entry["filepath"]
            stored_hash = entry["hash"]

            # file deleted
            if not os.path.exists(filepath):
                alert = self._build_alert(filepath, "DELETED", stored_hash, None)
                insert_alert(alert)
                delete_file(filepath)
                if self.alert_callback:
                    self.alert_callback(alert)
                continue

            # file modified
            current_hash = compute_hash(filepath)
            if current_hash and current_hash != stored_hash:
                size  = get_file_size(filepath)
                owner = get_file_owner(filepath)
                update_hash(filepath, current_hash, size)

                alert = self._build_alert(
                    filepath, "MODIFIED", stored_hash, current_hash
                )
                insert_alert(alert)
                if self.alert_callback:
                    self.alert_callback(alert)

    def _build_alert(self, filepath, event_type, hash_before, hash_after) -> dict:
        severity = get_severity(filepath, event_type)
        mitre    = get_mitre_tag(filepath, event_type)
        return {
            "timestamp":    now_str(),
            "filepath":     filepath,
            "event_type":   event_type,
            "severity":     severity,
            "hash_before":  hash_before or "",
            "hash_after":   hash_after  or "",
            "file_size":    get_file_size(filepath),
            "owner":        get_file_owner(filepath),
            "process_name": "scanner",
            "process_pid":  0,
            "mitre_id":     mitre["id"],
            "mitre_name":   mitre["name"],
            "vt_result":    -1,
            "vt_checked":   0,
            "diff_content": "",
        }

    def _run_loop(self):
        """Main polling loop."""
        while self.running:
            try:
                self._scan_once()
            except Exception as e:
                log.error(f"Polling scan error — {e}")
            time.sleep(config.POLL_INTERVAL)

    def start(self):
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(
            target=self._run_loop,
            daemon=True,
            name="PollingScanner"
        )
        self._thread.start()
        log.info(f"Polling scanner started — interval: {config.POLL_INTERVAL}s")

    def stop(self):
        self.running = False
        log.info("Polling scanner stopped")