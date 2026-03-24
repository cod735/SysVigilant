# ============================================================
# SysVigilant — File Diff Engine
# Shows exactly what changed inside a text file
# ============================================================

import difflib
import os
from utils.logger import get_logger

log = get_logger("diff")

MAX_FILE_SIZE = 1024 * 1024     # 1MB — skip diff for larger files
MAX_DIFF_LINES = 50             # max lines to store in database


def read_file_lines(filepath: str) -> list:
    """Safely reads file lines. Returns empty list on failure."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.readlines()
    except Exception:
        return []


def is_text_file(filepath: str) -> bool:
    """Returns True if file is likely a text file."""
    text_extensions = [
        ".txt", ".py", ".sh", ".conf", ".cfg", ".ini",
        ".log", ".json", ".xml", ".yaml", ".yml",
        ".env", ".service", ".html", ".css", ".js",
        ".bat", ".md", ".csv",
    ]
    _, ext = os.path.splitext(filepath.lower())
    return ext in text_extensions


def compute_diff(old_lines: list, new_lines: list, filepath: str) -> str:
    """
    Computes unified diff between old and new file content.
    Returns diff string truncated to MAX_DIFF_LINES.
    """
    try:
        diff = list(difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"before: {os.path.basename(filepath)}",
            tofile=f"after:  {os.path.basename(filepath)}",
            lineterm=""
        ))

        if not diff:
            return ""

        # truncate if too long
        if len(diff) > MAX_DIFF_LINES:
            diff = diff[:MAX_DIFF_LINES]
            diff.append(f"... (truncated at {MAX_DIFF_LINES} lines)")

        return "\n".join(diff)

    except Exception as e:
        log.error(f"Diff error — {e}")
        return ""


def get_diff(filepath: str, old_content: list = None) -> str:
    """
    Main diff function.
    Reads current file and computes diff against old_content.
    Returns empty string if file is binary or too large.
    """
    if not is_text_file(filepath):
        return ""

    try:
        size = os.path.getsize(filepath)
        if size > MAX_FILE_SIZE:
            return ""
    except Exception:
        return ""

    new_lines = read_file_lines(filepath)
    old_lines = old_content or []

    return compute_diff(old_lines, new_lines, filepath)