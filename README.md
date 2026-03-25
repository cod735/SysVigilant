# SysVigilant

**Real-time File Integrity Monitor for Linux and Windows**

SysVigilant watches your file system 24/7, detects unauthorized
changes using SHA-256 hashing, and alerts security teams through
a professional desktop GUI with MITRE ATT&CK intelligence.

## 📊 Dashboard Preview

![SysVigilant Dashboard](screenshots/dashboard.png)
---

## Features

- Real-time event-driven monitoring via OS kernel (inotify / ReadDirectoryChangesW)
- SHA-256 file hashing with polling fallback
- Automatic severity scoring — LOW / MEDIUM / HIGH / CRITICAL
- MITRE ATT&CK technique tagging per alert
- VirusTotal hash lookup integration
- Process and user attribution per file change
- Behavioral anomaly detection — mass change escalation
- Tamper protection — monitors its own files
- Cross-platform — Linux and Windows
- Professional desktop GUI built with CustomTkinter
- REST API for SIEM integration
- CSV export for compliance reporting
- systemd service support (Linux)

---

## Tech Stack

| Component       | Technology          |
|----------------|---------------------|
| Language        | Python 3.12         |
| GUI             | CustomTkinter       |
| File Monitoring | watchdog            |
| Hashing         | hashlib (built-in)  |
| Process Info    | psutil              |
| Database        | SQLite              |
| Threat Intel    | VirusTotal API      |
| REST API        | Flask               |
| Packaging       | PyInstaller         |

---

## Installation

### Linux
```bash
git clone https://github.com/cod735/SysVigilant
cd SysVigilant
pip install -r requirements.txt
python3 main.py
```

### Windows
```bash
git clone https://github.com/cod735/SysVigilant
cd SysVigilant
pip install -r requirements.txt
python main.py
```

---

## REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/status | Monitor health and stats |
| GET | /api/alerts | All alerts (limit, severity filter) |
| GET | /api/alerts/:id | Single alert detail |
| POST | /api/alerts/:id/acknowledge | Acknowledge alert |
| GET | /api/baseline | All baseline files |
| POST | /api/baseline/trust | Trust a file |
| POST | /api/baseline/remove | Remove from baseline |
| POST | /api/baseline/rebuild | Rebuild full baseline |
| GET | /api/summary | Severity breakdown summary |

---

## MITRE ATT&CK Coverage

| Technique | ID | Trigger |
|---|---|---|
| Create Account | T1136 | /etc/passwd modified |
| Hijack Execution Flow | T1574 | /bin modified |
| Indicator Removal | T1070 | /var/log deleted |
| Account Manipulation | T1098 | SSH keys modified |
| Scheduled Task | T1053 | Cron jobs modified |
| Command and Scripting | T1059 | New file in /tmp |
| Data Manipulation | T1565 | Default fallback |

---

## Project Structure
```
SysVigilant/
├── core/          # Monitoring engine
├── intelligence/  # Severity, MITRE, VT, anomaly
├── database/      # SQLite operations
├── gui/           # Desktop GUI
├── api/           # REST API
├── notifications/ # Desktop alerts
├── utils/         # Helpers
└── tests/         # Unit tests
```

---

## Developer

**Abbas Khan**
GitHub: [github.com/cod735](https://github.com/cod735)

---

## License

MIT License
