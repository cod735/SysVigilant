# ============================================================
# SysVigilant — Process Attribution
# Identifies which process and user changed a file
# ============================================================

import psutil
import os
from utils.logger import get_logger

log = get_logger("attribution")


def get_file_processes(filepath: str) -> list:
    """
    Returns list of processes currently accessing the file.
    Each entry is a dict with pid, name, username.
    """
    matches = []
    try:
        for proc in psutil.process_iter(["pid", "name", "username", "open_files"]):
            try:
                open_files = proc.info.get("open_files") or []
                for f in open_files:
                    if f.path == filepath:
                        matches.append({
                            "pid":      proc.info["pid"],
                            "name":     proc.info["name"],
                            "username": proc.info["username"] or "unknown",
                        })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    except Exception as e:
        log.error(f"Attribution error — {e}")

    return matches


def get_primary_process(filepath: str) -> dict:
    """
    Returns the most likely process responsible for a file change.
    Falls back to unknown if nothing found.
    """
    procs = get_file_processes(filepath)
    if procs:
        return procs[0]
    return {
        "pid":      0,
        "name":     "unknown",
        "username": "unknown",
    }


def get_current_user() -> str:
    """Returns the current logged-in username."""
    try:
        return psutil.Process(os.getpid()).username()
    except Exception:
        return "unknown"


def is_suspicious_process(process_name: str) -> bool:
    """
    Returns True if process name looks suspicious.
    Legitimate system processes are whitelisted.
    """
    legitimate = [
        "systemd", "bash", "sh", "python3", "apt", "dpkg",
        "vim", "nano", "cp", "mv", "chmod", "chown",
        "svchost.exe", "explorer.exe", "winlogon.exe",
        "services.exe", "lsass.exe",
    ]
    return process_name.lower() not in legitimate