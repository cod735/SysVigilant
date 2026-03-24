@echo off
:: ============================================================
:: SysVigilant — Windows Installer
:: ============================================================

title SysVigilant Installer
color 0A

echo.
echo ============================================
echo   SysVigilant Installer
echo ============================================
echo.

:: check python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.12+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do echo [OK] %%i found

:: set paths
set APP_DIR=%~dp0
set VENV_DIR=%APP_DIR%venv

:: create virtual environment
echo.
echo [->] Creating virtual environment...
python -m venv "%VENV_DIR%"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment created

:: activate and install dependencies
echo [->] Installing dependencies...
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip --quiet
pip install -r "%APP_DIR%requirements.txt" --quiet
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

:: create required directories
if not exist "%APP_DIR%logs"     mkdir "%APP_DIR%logs"
if not exist "%APP_DIR%database" mkdir "%APP_DIR%database"
if not exist "%APP_DIR%assets"   mkdir "%APP_DIR%assets"
echo [OK] Directories created

:: initialize database
echo [->] Initializing database...
cd /d "%APP_DIR%"
python -c "from database.db import initialize_db; initialize_db()"
echo [OK] Database initialized

:: create desktop shortcut
echo [->] Creating desktop shortcut...
set SHORTCUT=%USERPROFILE%\Desktop\SysVigilant.lnk
set PYTHON_EXE=%VENV_DIR%\Scripts\python.exe
set TARGET=%APP_DIR%main.py

powershell -Command ^
  "$ws = New-Object -ComObject WScript.Shell; ^
   $s = $ws.CreateShortcut('%SHORTCUT%'); ^
   $s.TargetPath = '%PYTHON_EXE%'; ^
   $s.Arguments = '%TARGET%'; ^
   $s.WorkingDirectory = '%APP_DIR%'; ^
   $s.Description = 'SysVigilant File Integrity Monitor'; ^
   $s.Save()"

echo [OK] Desktop shortcut created

:: create run script
echo @echo off > "%APP_DIR%run.bat"
echo cd /d "%APP_DIR%" >> "%APP_DIR%run.bat"
echo call venv\Scripts\activate.bat >> "%APP_DIR%run.bat"
echo python main.py >> "%APP_DIR%run.bat"
echo [OK] run.bat created

echo.
echo ============================================
echo   Installation Complete!
echo ============================================
echo.
echo   Run now:        double-click run.bat
echo   Desktop icon:   SysVigilant on Desktop
echo.
echo   REST API will be available at:
echo   http://127.0.0.1:5002
echo.
pause