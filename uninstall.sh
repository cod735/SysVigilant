#!/bin/bash
# ============================================================
# SysVigilant — Linux Uninstaller
# ============================================================

APP_NAME="SysVigilant"
APP_DIR="$(cd "$(dirname "$0")" && pwd)"

echo ""
echo "============================================"
echo "  $APP_NAME Uninstaller"
echo "============================================"
echo ""

# stop service if running
if systemctl is-active --quiet sysvigilant 2>/dev/null; then
    echo "→ Stopping service..."
    sudo systemctl stop sysvigilant
    sudo systemctl disable sysvigilant
    sudo rm -f /etc/systemd/system/sysvigilant.service
    sudo systemctl daemon-reload
    echo "✅ Service stopped and removed"
fi

# remove desktop launcher
if [ -f "$HOME/Desktop/SysVigilant.desktop" ]; then
    rm -f "$HOME/Desktop/SysVigilant.desktop"
    echo "✅ Desktop launcher removed"
fi

# remove venv
if [ -d "$APP_DIR/venv" ]; then
    rm -rf "$APP_DIR/venv"
    echo "✅ Virtual environment removed"
fi

# remove logs and database (ask first)
read -p "Delete logs and database? (y/N): " confirm
if [[ "$confirm" == "y" || "$confirm" == "Y" ]]; then
    rm -rf "$APP_DIR/logs"
    rm -rf "$APP_DIR/database"
    echo "✅ Logs and database removed"
fi

echo ""
echo "✅ SysVigilant uninstalled successfully"
echo ""