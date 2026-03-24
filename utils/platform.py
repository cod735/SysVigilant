# ============================================================
# SysVigilant — Platform Detection
# Detects Linux vs Windows and returns correct paths/settings
# ============================================================

import sys
import os
import config

def get_os() -> str:
    """Returns 'linux' or 'windows'."""
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"

def get_monitor_paths() -> list:
    """Returns monitored paths for the current OS."""
    if get_os() == "windows":
        return config.WINDOWS_MONITOR_PATHS
    return config.LINUX_MONITOR_PATHS

def get_exclusions() -> list:
    """Returns exclusion list for the current OS."""
    if get_os() == "windows":
        return config.WINDOWS_EXCLUSIONS
    return config.LINUX_EXCLUSIONS

def get_service_name() -> str:
    """Returns service name for current OS."""
    return "sysvigilant"

def is_linux() -> bool:
    return get_os() == "linux"

def is_windows() -> bool:
    return get_os() == "windows"

def get_home_dir() -> str:
    """Returns home directory for current OS."""
    return os.path.expanduser("~")

def get_app_data_dir() -> str:
    """Returns app data directory for current OS."""
    if is_windows():
        return os.path.join(os.environ.get("APPDATA", ""), "SysVigilant")
    return os.path.join(get_home_dir(), ".sysvigilant")