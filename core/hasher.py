# ============================================================
# SysVigilant — File Hasher
# Computes SHA-256 / MD5 / SHA-512 hash for any file
# ============================================================

import hashlib
import os
import config
from utils.logger import get_logger

log = get_logger("hasher")

def compute_hash(filepath: str, algorithm: str = None) -> str | None:
    """
    Compute hash of a file.
    Returns hex string or None if file unreadable.
    """
    algo = algorithm or config.HASH_ALGORITHM

    if not os.path.isfile(filepath):
        return None

    try:
        h = hashlib.new(algo)
        with open(filepath, "rb") as f:
            while chunk := f.read(8192):
                h.update(chunk)
        return h.hexdigest()

    except PermissionError:
        log.warning(f"Permission denied — {filepath}")
        return None

    except Exception as e:
        log.error(f"Hash error on {filepath} — {e}")
        return None


def hash_changed(filepath: str, stored_hash: str) -> bool:
    """
    Returns True if file hash differs from stored hash.
    """
    current = compute_hash(filepath)
    if current is None:
        return False
    return current != stored_hash


def get_file_size(filepath: str) -> int:
    """Returns file size in bytes or 0 if unreadable."""
    try:
        return os.path.getsize(filepath)
    except Exception:
        return 0


def get_file_owner(filepath: str) -> str:
    """Returns file owner username."""
    try:
        import pwd
        stat = os.stat(filepath)
        return pwd.getpwuid(stat.st_uid).pw_name
    except Exception:
        return "unknown"