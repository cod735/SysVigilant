#!/bin/bash
# ============================================================
# SysVigilant — Linux Installer
# ============================================================

set -e

APP_NAME="SysVigilant"
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVICE_FILE="$APP_DIR/sysvigilant.service"
SYSTEMD_DIR="/etc/systemd/system"
PYTHON="python3"
VENV_DIR="$APP_DIR/venv"

echo ""
echo "============================================"
echo "  $APP_NAME Installer"
echo "============================================"
echo ""

# check python
if ! command -v $PYTHON &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.12+"
    exit 1
fi

echo "✅ Python found: $($PYTHON --version)"

# create venv
echo "→ Creating virtual environment..."
$PYTHON -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

# install dependencies
echo "→ Installing dependencies..."
pip install --upgrade pip --quiet
pip install -r "$APP_DIR/requirements.txt" --quiet

echo "✅ Dependencies installed"

# create logs and database directories
mkdir -p "$APP_DIR/logs"
mkdir -p "$APP_DIR/database"
mkdir -p "$APP_DIR/assets"

echo "✅ Directories created"

# initialize database
echo "→ Initializing database..."
cd "$APP_DIR"
$PYTHON -c "from database.db import initialize_db; initialize_db()"
echo "✅ Database initialized"

# create desktop launcher
DESKTOP_FILE="$HOME/Desktop/SysVigilant.desktop"
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=SysVigilant
Comment=File Integrity Monitor
Exec=$VENV_DIR/bin/python $APP_DIR/main.py
Icon=$APP_DIR/assets/icon.png
Terminal=false
Categories=Security;System;
EOF
chmod +x "$DESKTOP_FILE"
echo "✅ Desktop launcher created"

# write systemd service
cat > "$APP_DIR/sysvigilant.service" << EOF
[Unit]
Description=SysVigilant File Integrity Monitor
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
ExecStart=$VENV_DIR/bin/python $APP_DIR/main.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "============================================"
echo "  Installation Complete!"
echo "============================================"
echo ""
echo "  Run now:       python3 main.py"
echo "  Desktop icon:  ~/Desktop/SysVigilant"
echo ""
echo "  To install as system service (optional):"
echo "  sudo cp sysvigilant.service /etc/systemd/system/"
echo "  sudo systemctl enable sysvigilant"
echo "  sudo systemctl start sysvigilant"
echo ""