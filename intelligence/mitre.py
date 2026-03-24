# ============================================================
# SysVigilant — MITRE ATT&CK Mapping
# ============================================================

MITRE_MAP = [
    {"paths": ["/etc/passwd", "/etc/shadow"],  "events": ["MODIFIED"],  "id": "T1136", "name": "Create Account"},
    {"paths": ["/etc/sudoers"],                "events": ["MODIFIED"],  "id": "T1548", "name": "Abuse Elevation Control"},
    {"paths": ["/bin", "/usr/bin", "/usr/sbin"],"events": ["MODIFIED"], "id": "T1574", "name": "Hijack Execution Flow"},
    {"paths": ["/var/log"],                    "events": ["DELETED"],   "id": "T1070", "name": "Indicator Removal"},
    {"paths": ["/etc/ssh", "/root/.ssh"],      "events": ["MODIFIED", "CREATED"], "id": "T1098", "name": "Account Manipulation"},
    {"paths": ["/etc/cron"],                   "events": ["MODIFIED", "CREATED"], "id": "T1053", "name": "Scheduled Task"},
    {"paths": ["/tmp"],                        "events": ["CREATED"],   "id": "T1059", "name": "Command and Scripting"},
]

DEFAULT = {"id": "T1565", "name": "Data Manipulation"}

def get_mitre_tag(filepath: str, event_type: str) -> dict:
    """Returns MITRE ATT&CK tag for a file event."""
    for rule in MITRE_MAP:
        for path in rule["paths"]:
            if filepath.startswith(path) and event_type in rule["events"]:
                return {"id": rule["id"], "name": rule["name"]}
    return DEFAULT