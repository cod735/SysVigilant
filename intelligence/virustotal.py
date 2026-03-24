# ============================================================
# SysVigilant — VirusTotal Integration
# Checks file hashes against VirusTotal API
# ============================================================

import requests
import time
import threading
import queue
import config
from utils.logger import get_logger
from database.db import get_connection

log = get_logger("virustotal")

VT_URL = "https://www.virustotal.com/api/v3/files/{}"


def check_hash(file_hash: str) -> dict:
    """
    Queries VirusTotal for a file hash.
    Returns dict with malicious count and status.
    """
    if not config.VT_ENABLED or not config.VT_API_KEY:
        return {"status": "disabled", "malicious": -1}

    if not file_hash or file_hash == "":
        return {"status": "no_hash", "malicious": -1}

    try:
        url      = VT_URL.format(file_hash)
        headers  = {"x-apikey": config.VT_API_KEY}
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data       = response.json()
            stats      = data["data"]["attributes"]["last_analysis_stats"]
            malicious  = stats.get("malicious", 0)
            suspicious = stats.get("suspicious", 0)

            log.info(f"VT result — {file_hash[:16]}... malicious: {malicious}")
            return {
                "status":     "found",
                "malicious":  malicious,
                "suspicious": suspicious,
                "total":      sum(stats.values()),
            }

        elif response.status_code == 404:
            return {"status": "not_found", "malicious": 0}

        elif response.status_code == 429:
            log.warning("VT rate limit hit — backing off")
            return {"status": "rate_limited", "malicious": -1}

        else:
            log.error(f"VT API error — status {response.status_code}")
            return {"status": "error", "malicious": -1}

    except requests.exceptions.Timeout:
        log.error("VT request timed out")
        return {"status": "timeout", "malicious": -1}

    except Exception as e:
        log.error(f"VT check error — {e}")
        return {"status": "error", "malicious": -1}


def get_vt_badge(malicious: int) -> str:
    """Returns display badge text for VT result."""
    if malicious == -1:
        return "VT Skipped"
    if malicious == 0:
        return "VT Clean"
    if malicious <= 5:
        return f"VT Suspicious ({malicious})"
    return f"VT Malicious ({malicious})"


def get_vt_color(malicious: int) -> str:
    """Returns color for VT badge."""
    if malicious == -1:
        return config.COLOR_TEXT
    if malicious == 0:
        return config.COLOR_LOW
    if malicious <= 5:
        return config.COLOR_MEDIUM
    return config.COLOR_CRITICAL


def update_alert_vt(alert_id: int, malicious: int):
    """Updates alert record with VT result."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE alerts
            SET vt_result = ?, vt_checked = 1
            WHERE id = ?
        """, (malicious, alert_id))
        conn.commit()
    except Exception as e:
        log.error(f"VT update error — {e}")
    finally:
        conn.close()


class VTQueue:
    """
    Rate-limited queue for VT lookups.
    Processes one request every VT_REQUEST_DELAY seconds.
    """

    def __init__(self, result_callback=None):
        self._queue           = queue.Queue()
        self.result_callback  = result_callback
        self.running          = False
        self._thread          = None

    def submit(self, alert_id: int, file_hash: str, severity: str):
        """Add a file to the VT check queue."""
        if not config.VT_ENABLED:
            return

        # only check MEDIUM and above
        levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        if levels.index(severity) < levels.index(config.VT_MIN_SEVERITY):
            return

        self._queue.put({"alert_id": alert_id, "hash": file_hash})
        log.info(f"VT queued — alert {alert_id}")

    def _process(self):
        """Worker thread — processes queue with rate limiting."""
        while self.running:
            try:
                item = self._queue.get(timeout=1)
            except queue.Empty:
                continue

            result    = check_hash(item["hash"])
            malicious = result.get("malicious", -1)

            update_alert_vt(item["alert_id"], malicious)

            if self.result_callback:
                self.result_callback(item["alert_id"], malicious)

            # respect rate limit
            time.sleep(config.VT_REQUEST_DELAY)

    def start(self):
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(
            target=self._process,
            daemon=True,
            name="VTQueue"
        )
        self._thread.start()
        log.info("VT queue started")

    def stop(self):
        self.running = False
        log.info("VT queue stopped")