# ============================================================
# SysVigilant — Tamper Protection
# Monitors SysVigilant's own critical files
# If someone tampers with the tool itself — alert fires
# ============================================================

import os
import threading
import time
from utils.logger import get_logger
from utils.time_utils import now_str
from core.hasher import compute_hash
from database.alerts import insert_alert

log = get_logger("tamper")

# Files we protect — SysVigilant's own critical files
PROTECTED_FILES = [
    "main.py",
    "config.py",
    "core/monitor.py",
    "core/baseline.py",
    "core/hasher.py",
    "database/db.py",
    "database/alerts.py",
    "database/baseline_db.py",
    "intelligence/severity.py",
    "intelligence/mitre.py",
]

CHECK_INTERVAL = 30     # check every 30 seconds


class TamperProtection:
    """
    Watches SysVigilant's own files.
    Fires CRITICAL alert if any are modified or deleted.
    """

    def __init__(self, base_dir: str, alert_callback=None):
        self.base_dir       = base_dir
        self.alert_callback = alert_callback
        self.running        = False
        self._thread        = None
        self._hashes        = {}

    def _build_own_hashes(self):
        """Compute initial hashes of all protected files."""
        for rel_path in PROTECTED_FILES:
            full_path = os.path.join(self.base_dir, rel_path)
            h = compute_hash(full_path)
            if h:
                self._hashes[full_path] = h
                log.info(f"Tamper baseline set — {rel_path}")

    def _check_own_files(self):
        """Check protected files against stored hashes."""
        for full_path, stored_hash in list(self._hashes.items()):

            # file deleted
            if not os.path.exists(full_path):
                log.critical(f"TAMPER DETECTED — file deleted: {full_path}")
                self._fire_alert(full_path, "DELETED", stored_hash, None)
                del self._hashes[full_path]
                continue

            # file modified
            current_hash = compute_hash(full_path)
            if current_hash and current_hash != stored_hash:
                log.critical(f"TAMPER DETECTED — file modified: {full_path}")
                self._fire_alert(full_path, "MODIFIED", stored_hash, current_hash)
                self._hashes[full_path] = current_hash

    def _fire_alert(self, filepath, event_type, hash_before, hash_after):
        """Fire a CRITICAL tamper alert."""
        alert = {
            "timestamp":    now_str(),
            "filepath":     filepath,
            "event_type":   event_type,
            "severity":     "CRITICAL",
            "hash_before":  hash_before or "",
            "hash_after":   hash_after  or "",
            "file_size":    0,
            "owner":        "unknown",
            "process_name": "unknown",
            "process_pid":  0,
            "mitre_id":     "T1565",
            "mitre_name":   "Data Manipulation",
            "vt_result":    -1,
            "vt_checked":   0,
            "diff_content": "[TAMPER ALERT — SysVigilant file modified]",
        }
        insert_alert(alert)

        if self.alert_callback:
            self.alert_callback(alert)

    def _run_loop(self):
        while self.running:
            try:
                self._check_own_files()
            except Exception as e:
                log.error(f"Tamper check error — {e}")
            time.sleep(CHECK_INTERVAL)

    def start(self):
        self._build_own_hashes()
        self.running = True
        self._thread = threading.Thread(
            target=self._run_loop,
            daemon=True,
            name="TamperProtection"
        )
        self._thread.start()
        log.info("Tamper protection started")

    def stop(self):
        self.running = False
        log.info("Tamper protection stopped")