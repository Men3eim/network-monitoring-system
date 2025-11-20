@echo off
REM Set up Windows Task Scheduler to run speed tests every 15 minutes
REM This script creates a scheduled task that runs automatically

echo =========================================================================
echo          Network Speed Monitor - Windows Task Scheduler Setup
echo =========================================================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] This script requires administrator privileges
    echo.
    echo Please:
    echo   1. Right-click this file
    echo   2. Select "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo [OK] Running with administrator privileges
echo.

REM Get the current directory
set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

REM Get Python path
for /f "delims=" %%i in ('where python') do set PYTHON_PATH=%%i

echo Configuration:
echo   Script Directory: %SCRIPT_DIR%
echo   Python Path: %PYTHON_PATH%
echo.

REM Create a VBS script to run Python hidden (no console window)
echo Creating hidden task runner...
echo Set WshShell = CreateObject("WScript.Shell") > "%SCRIPT_DIR%\run_hidden.vbs"
echo WshShell.Run """%PYTHON_PATH%"" ""%SCRIPT_DIR%\speed_test.py""", 0, True >> "%SCRIPT_DIR%\run_hidden.vbs"

REM Delete existing task if it exists
schtasks /query /tn "NetworkSpeedMonitor" >nul 2>&1
if %errorlevel% equ 0 (
    echo Removing existing scheduled task...
    schtasks /delete /tn "NetworkSpeedMonitor" /f >nul 2>&1
)

REM Create the scheduled task
echo.
echo Creating scheduled task...
echo   Task Name: NetworkSpeedMonitor
echo   Frequency: Every 15 minutes
echo   Run as: Current user
echo.

schtasks /create /tn "NetworkSpeedMonitor" /tr "wscript.exe \"%SCRIPT_DIR%\run_hidden.vbs\"" /sc minute /mo 15 /ru "%USERNAME%" /f

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to create scheduled task
    echo.
    echo Manual setup instructions:
    echo   1. Open Task Scheduler (taskschd.msc)
    echo   2. Create Basic Task
    echo   3. Name: NetworkSpeedMonitor
    echo   4. Trigger: Repeat task every 15 minutes
    echo   5. Action: Start a program
    echo   6. Program: %PYTHON_PATH%
    echo   7. Arguments: "%SCRIPT_DIR%\speed_test.py"
    echo   8. Start in: %SCRIPT_DIR%
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Scheduled task created successfully!
echo.
echo =========================================================================
echo          Task Configuration
echo =========================================================================
echo   Task Name:    NetworkSpeedMonitor
echo   Frequency:    Every 15 minutes
echo   Script:       %SCRIPT_DIR%\speed_test.py
echo   Logs:         %SCRIPT_DIR%\logs\
echo   Results:      %SCRIPT_DIR%\data\
echo.
echo The task will:
echo   - Run every 15 minutes automatically
echo   - Test all ISP connections
echo   - Save results locally
echo   - Export to Zoho Sheets (if configured)
echo   - Continue running even after restart
echo.
echo =========================================================================
echo          Management Commands
echo =========================================================================
echo.
echo To manage the scheduled task:
echo.
echo   View task:        schtasks /query /tn "NetworkSpeedMonitor" /fo LIST /v
echo   Run now:          schtasks /run /tn "NetworkSpeedMonitor"
echo   Disable:          schtasks /change /tn "NetworkSpeedMonitor" /disable
echo   Enable:           schtasks /change /tn "NetworkSpeedMonitor" /enable
echo   Delete:           schtasks /delete /tn "NetworkSpeedMonitor" /f
echo.
echo Or use Task Scheduler GUI:
echo   1. Press Win+R
echo   2. Type: taskschd.msc
echo   3. Find: NetworkSpeedMonitor
echo.
echo =========================================================================
echo.
echo The task is now active and will run every 15 minutes!
echo.
echo To verify it's working:
echo   1. Wait 15 minutes or run: schtasks /run /tn "NetworkSpeedMonitor"
echo   2. Check: dir data\speed_test_*.json
echo   3. View latest: python -m json.tool data\speed_test_*.json
echo.
pause

