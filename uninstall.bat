@echo off
:: ============================================================
:: SysVigilant — Windows Uninstaller
:: ============================================================

title SysVigilant Uninstaller
color 0C

echo.
echo ============================================
echo   SysVigilant Uninstaller
echo ============================================
echo.

set APP_DIR=%~dp0

:: confirm
set /p CONFIRM=Are you sure you want to uninstall SysVigilant? (y/N): 
if /i "%CONFIRM%" neq "y" (
    echo Uninstall cancelled.
    pause
    exit /b 0
)

:: remove desktop shortcut
set SHORTCUT=%USERPROFILE%\Desktop\SysVigilant.lnk
if exist "%SHORTCUT%" (
    del /f /q "%SHORTCUT%"
    echo [OK] Desktop shortcut removed
)

:: remove run.bat
if exist "%APP_DIR%run.bat" (
    del /f /q "%APP_DIR%run.bat"
    echo [OK] run.bat removed
)

:: remove virtual environment
if exist "%APP_DIR%venv" (
    echo [->] Removing virtual environment...
    rmdir /s /q "%APP_DIR%venv"
    echo [OK] Virtual environment removed
)

:: ask about logs and database
echo.
set /p DELDATA=Delete logs and database? (y/N): 
if /i "%DELDATA%"=="y" (
    if exist "%APP_DIR%logs"     rmdir /s /q "%APP_DIR%logs"
    if exist "%APP_DIR%database" rmdir /s /q "%APP_DIR%database"
    echo [OK] Logs and database removed
) else (
    echo [--] Logs and database kept
)

echo.
echo ============================================
echo   SysVigilant uninstalled successfully
echo ============================================
echo.
pause
```

---

## Make them work on Windows

Both files are already `.bat` — user just right clicks and runs as Administrator. That's it.
```
install.bat    → right click → Run as Administrator
uninstall.bat  → right click → Run as Administrator