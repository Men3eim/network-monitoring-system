@echo off
REM Network Speed Monitoring - Windows Setup Script
REM Run this script first to set up everything

echo =========================================================================
echo          Network Speed Monitoring - Windows Setup
echo =========================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python found:
python --version
echo.

REM Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip is not installed
    echo Please reinstall Python with pip enabled
    pause
    exit /b 1
)

echo [OK] pip found
echo.

REM Create directories
echo Creating directories...
if not exist "data" mkdir data
if not exist "logs" mkdir logs
echo [OK] Directories created
echo.

REM Install required packages
echo Installing required Python packages...
echo This may take a few minutes...
echo.

pip install --upgrade pip
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install some packages
    echo Trying to install essential packages individually...
    pip install colorama tabulate ping3 schedule speedtest-cli requests
)

echo.
echo [OK] Packages installed
echo.

REM Check if config.json exists
if not exist "config.json" (
    echo [ERROR] config.json not found!
    pause
    exit /b 1
)

echo [OK] config.json found
echo.

REM Check Zoho configuration
echo Checking Zoho Sheets configuration...
python -c "import json; config=json.load(open('config.json')); client_id=config.get('zoho_sheets',{}).get('client_id',''); print('CONFIGURED' if client_id and not client_id.startswith('YOUR_') else 'NOT_CONFIGURED')" > temp_zoho_check.txt
set /p ZOHO_STATUS=<temp_zoho_check.txt
del temp_zoho_check.txt

if "%ZOHO_STATUS%"=="NOT_CONFIGURED" (
    echo [WARNING] Zoho Sheets is not configured yet
    echo.
    echo To enable cloud export to Zoho Sheets:
    echo   1. Read ZOHO_SHEETS_SETUP.md
    echo   2. Get your Zoho API credentials
    echo   3. Update config.json
    echo   4. Run: python zoho_sheets_integration.py
    echo.
    echo Don't worry - the system will work without Zoho Sheets!
    echo All data will be saved locally in the 'data' folder.
) else (
    echo [OK] Zoho Sheets appears to be configured
    echo.
    echo Testing Zoho connection...
    python zoho_sheets_integration.py
)

echo.
echo =========================================================================
echo                     Setup Complete!
echo =========================================================================
echo.
echo Quick Start:
echo.
echo   1. Run a single test:
echo      python speed_test.py
echo.
echo   2. Start monitoring manually:
echo      python speed_monitor_scheduler.py
echo.
echo   3. Set up automatic monitoring (every 15 minutes):
echo      run_windows_scheduler.bat
echo.
echo Documentation:
echo   - README_SPEED_MONITORING.md  - Complete overview
echo   - WINDOWS_SETUP_GUIDE.md      - Windows-specific guide
echo   - ZOHO_SHEETS_SETUP.md        - Cloud export setup
echo.
echo =========================================================================
echo.
pause

