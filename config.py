# ============================================================
# SysVigilant — Configuration File
# Edit this file to customize SysVigilant behavior
# ============================================================

import os

# ─── App Info ───────────────────────────────────────────────
APP_NAME        = "SysVigilant"
APP_VERSION     = "1.0.0"
APP_AUTHOR      = "Abbas Khan"
APP_GITHUB      = "https://github.com/cod735"

# ─── Database ───────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DB_PATH         = os.path.join(BASE_DIR, "database", "sysvigilant.db")

# ─── Hashing ────────────────────────────────────────────────
HASH_ALGORITHM  = "sha256"          # options: sha256, md5, sha512

# ─── Monitoring ─────────────────────────────────────────────
POLL_INTERVAL        = 60           # seconds — polling fallback interval
BASELINE_AUTO_SAVE   = True         # auto save baseline after creation
MONITOR_ON_STARTUP   = True         # start monitoring when app launches

# ─── Anomaly Detection ──────────────────────────────────────
ANOMALY_FILE_COUNT   = 10           # number of files changed
ANOMALY_TIME_WINDOW  = 30           # within this many seconds = escalate

# ─── VirusTotal ─────────────────────────────────────────────
VT_ENABLED      = False             # set True after adding API key
VT_API_KEY      = ""                # paste your VirusTotal API key here
VT_REQUEST_DELAY = 15               # seconds between VT requests (free tier)
VT_MIN_SEVERITY  = "MEDIUM"         # only check VT for MEDIUM and above

# ─── Monitored Paths — Linux ────────────────────────────────
LINUX_MONITOR_PATHS = [
    "/etc",
    "/bin",
    "/usr/bin",
    "/usr/sbin",
    "/var/log",
    "/home",
    "/tmp",
    "/root",
]

# ─── Monitored Paths — Windows ──────────────────────────────
WINDOWS_MONITOR_PATHS = [
    "C:\\Windows\\System32",
    "C:\\Windows\\SysWOW64",
    "C:\\Users",
    "C:\\ProgramData",
    "C:\\Temp",
]

# ─── Exclusion List — Linux ─────────────────────────────────
LINUX_EXCLUSIONS = [
    "/var/log/syslog",
    "/var/log/journal",
    "/proc",
    "/sys",
    "/dev",
    "/home/abbaskhan/Desktop/SysVigilant/logs",
    "/home/abbaskhan/Desktop/SysVigilant/database",
    "/home/abbaskhan/snap",
    "/home/abbaskhan/.cache",
    "/home/abbaskhan/.mozilla",
]

# ─── Exclusion List — Windows ───────────────────────────────
WINDOWS_EXCLUSIONS = [
    "C:\\Windows\\Temp",
    "C:\\Windows\\Prefetch",
]

# ─── Severity — Directory Mapping ───────────────────────────
CRITICAL_PATHS = [
    "/etc/passwd", "/etc/sudoers", "/etc/shadow",
    "/bin", "/usr/bin", "/usr/sbin",
    "C:\\Windows\\System32",
]

HIGH_PATHS = [
    "/var/log", "/etc/ssh", "/etc/cron",
    "C:\\Windows\\SysWOW64",
]

MEDIUM_PATHS = [
    "/home", "/root",
    "C:\\Users",
]

# ─── GUI Settings ───────────────────────────────────────────
WINDOW_WIDTH        = 1200
WINDOW_HEIGHT       = 750
WINDOW_MIN_WIDTH    = 900
WINDOW_MIN_HEIGHT   = 600
THEME               = "dark"        # dark or light
COLOR_PRIMARY       = "#00B4D8"     # electric blue
COLOR_ACCENT        = "#0077B6"     # deep blue
COLOR_BG            = "#0D1117"     # dark background
COLOR_SIDEBAR       = "#161B22"     # sidebar background
COLOR_CARD          = "#1C2128"     # card background
COLOR_TEXT          = "#E6EDF3"     # main text
COLOR_CRITICAL      = "#FF4444"     # critical alert red
COLOR_HIGH          = "#FF8800"     # high alert orange
COLOR_MEDIUM        = "#FFD700"     # medium alert yellow
COLOR_LOW           = "#00CC66"     # low alert green

# ─── REST API ────────────────────────────────────────────────
API_ENABLED     = True
API_HOST        = "127.0.0.1"
API_PORT        = 5002

# ─── Notifications ──────────────────────────────────────────
NOTIFY_ENABLED       = True
NOTIFY_MIN_SEVERITY  = "HIGH"       # only notify for HIGH and CRITICAL