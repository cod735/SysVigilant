# ============================================================
# SysVigilant — Real-Time Monitor
# Event-driven file system monitoring using watchdog
# ============================================================

import os
import threading
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from utils.logger import get_logger
from utils.platform import get_monitor_paths, get_exclusions
from utils.time_utils import now_str
from core.hasher import compute_hash, get_file_size, get_file_owner
from core.attribution import get_primary_process
from core.diff import get_diff, read_file_lines
from database.baseline_db import get_file, insert_file, delete_file
from database.alerts import insert_alert
from intelligence.severity import get_severity
from intelligence.mitre import get_mitre_tag
from intelligence.anomaly import AnomalyDetector

log = get_logger("monitor")


class SysVigilantHandler(FileSystemEventHandler):
    """Handles all file system events from watchdog."""

    def __init__(self, alert_callback=None):
        super().__init__()
        self.exclusions     = get_exclusions()
        self.alert_callback = alert_callback
        self.anomaly        = AnomalyDetector()

    def is_excluded(self, filepath: str) -> bool:
        for excl in self.exclusions:
            if filepath.startswith(excl):
                return True
        return False

    def handle_event(self, event_type: str, filepath: str):
        """Core event handler — called for all change types."""
        if self.is_excluded(filepath):
            return

        log.info(f"{event_type} detected — {filepath}")

        # get baseline entry
        baseline_entry = get_file(filepath)
        hash_before    = baseline_entry["hash"] if baseline_entry else None
        hash_after     = compute_hash(filepath) if event_type != "DELETED" else None
        old_lines      = []

        # get diff for modified text files
        diff_content = ""
        if event_type == "MODIFIED" and hash_before and hash_after:
            if hash_before != hash_after:
                diff_content = get_diff(filepath)

        # process attribution
        proc          = get_primary_process(filepath)
        process_name  = proc["name"]
        process_pid   = proc["pid"]
        owner         = get_file_owner(filepath) if event_type != "DELETED" else "unknown"
        file_size     = get_file_size(filepath)   if event_type != "DELETED" else 0

        # intelligence
        severity      = get_severity(filepath, event_type)
        mitre         = get_mitre_tag(filepath, event_type)

        # anomaly check — escalate if mass changes detected
        self.anomaly.record(filepath)
        if self.anomaly.is_anomaly():
            if severity not in ("CRITICAL",):
                severity = "HIGH"
            log.warning(f"Anomaly detected — mass file changes in short window")

        # build alert dict
        alert = {
            "timestamp":    now_str(),
            "filepath":     filepath,
            "event_type":   event_type,
            "severity":     severity,
            "hash_before":  hash_before or "",
            "hash_after":   hash_after  or "",
            "file_size":    file_size,
            "owner":        owner,
            "process_name": process_name,
            "process_pid":  process_pid,
            "mitre_id":     mitre["id"],
            "mitre_name":   mitre["name"],
            "vt_result":    -1,
            "vt_checked":   0,
            "diff_content": diff_content,
        }

        # store alert
        insert_alert(alert)

        # update baseline
        if event_type == "CREATED" and hash_after:
            insert_file(filepath, hash_after, file_size, owner)
        elif event_type == "MODIFIED" and hash_after:
            from database.baseline_db import update_hash
            update_hash(filepath, hash_after, file_size)
        elif event_type == "DELETED":
            delete_file(filepath)

        # notify GUI
        if self.alert_callback:
            self.alert_callback(alert)

        log.info(f"Alert stored — {severity} | {event_type} | {filepath}")

    def on_modified(self, event):
        if not event.is_directory:
            self.event = event
            self.handle_event("MODIFIED", event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self.event = event
            self.handle_event("CREATED", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self.event = event
            self.handle_event("DELETED", event.src_path)


class FileMonitor:
    """Main monitor class — manages watchdog observer."""

    def __init__(self, alert_callback=None):
        self.observer       = None
        self.alert_callback = alert_callback
        self.running        = False
        self.paths          = get_monitor_paths()

    def start(self):
        """Starts the watchdog observer."""
        if self.running:
            log.warning("Monitor already running")
            return

        self.observer = Observer()
        handler       = SysVigilantHandler(self.alert_callback)

        for path in self.paths:
            if os.path.exists(path):
                self.observer.schedule(handler, path, recursive=True)
                log.info(f"Watching — {path}")
            else:
                log.warning(f"Path not found — {path}")

        self.observer.start()
        self.running = True
        log.info("Monitor started")

    def stop(self):
        """Stops the watchdog observer."""
        if self.observer and self.running:
            self.observer.stop()
            self.observer.join()
            self.running = False
            log.info("Monitor stopped")

    def is_running(self) -> bool:
        return self.running