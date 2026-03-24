# ============================================================
# SysVigilant — Baseline Engine
# Scans directories and builds the baseline snapshot
# ============================================================

import os
from utils.logger import get_logger
from utils.platform import get_monitor_paths, get_exclusions
from utils.time_utils import now_str
from core.hasher import compute_hash, get_file_size, get_file_owner
from database.baseline_db import insert_file, clear_all, get_total_count
from database.db import initialize_db

log = get_logger("baseline")


def is_excluded(filepath: str, exclusions: list) -> bool:
    """Returns True if filepath matches any exclusion."""
    for excl in exclusions:
        if filepath.startswith(excl):
            return True
    return False


def scan_directory(path: str, exclusions: list) -> list:
    """
    Recursively scans a directory.
    Returns list of (filepath, hash, size, owner) tuples.
    """
    results = []

    if not os.path.exists(path):
        log.warning(f"Path does not exist — {path}")
        return results

    for root, dirs, files in os.walk(path):
        # skip excluded directories
        dirs[:] = [
            d for d in dirs
            if not is_excluded(os.path.join(root, d), exclusions)
        ]

        for filename in files:
            filepath = os.path.join(root, filename)

            if is_excluded(filepath, exclusions):
                continue

            file_hash = compute_hash(filepath)
            if file_hash is None:
                continue

            size  = get_file_size(filepath)
            owner = get_file_owner(filepath)
            results.append((filepath, file_hash, size, owner))

    return results


def build_baseline(callback=None) -> int:
    """
    Full baseline build — scans all monitored paths.
    Optional callback(current, total, filepath) for progress updates.
    Returns total files added.
    """
    initialize_db()
    clear_all()

    paths      = get_monitor_paths()
    exclusions = get_exclusions()

    log.info(f"Building baseline — scanning {len(paths)} paths")

    all_files = []
    for path in paths:
        log.info(f"Scanning — {path}")
        files = scan_directory(path, exclusions)
        all_files.extend(files)
        log.info(f"Found {len(files)} files in {path}")

    total = len(all_files)
    log.info(f"Total files found — {total}")

    for i, (filepath, file_hash, size, owner) in enumerate(all_files):
        insert_file(filepath, file_hash, size, owner)
        if callback:
            callback(i + 1, total, filepath)

    log.info(f"Baseline complete — {total} files stored")
    return total


def rebuild_baseline(callback=None) -> int:
    """Alias for build_baseline — full rebuild."""
    log.warning("Rebuilding baseline from scratch")
    return build_baseline(callback)


def get_baseline_count() -> int:
    """Returns number of files currently in baseline."""
    return get_total_count()