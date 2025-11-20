@echo off
REM Stop and remove the Windows scheduled task

echo =========================================================================
echo          Stop Network Speed Monitor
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

REM Check if task exists
schtasks /query /tn "NetworkSpeedMonitor" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] No scheduled task found with name "NetworkSpeedMonitor"
    echo The task may have been already removed or never created.
    pause
    exit /b 0
)

echo Removing scheduled task "NetworkSpeedMonitor"...
schtasks /delete /tn "NetworkSpeedMonitor" /f

if %errorlevel% equ 0 (
    echo.
    echo [SUCCESS] Scheduled task removed successfully!
    echo.
    echo The speed monitoring task has been stopped and removed.
    echo No more automatic tests will run.
    echo.
    echo To start it again, run: run_windows_scheduler.bat
) else (
    echo.
    echo [ERROR] Failed to remove scheduled task
    echo.
    echo Try manually:
    echo   1. Open Task Scheduler (Win+R, type: taskschd.msc)
    echo   2. Find "NetworkSpeedMonitor"
    echo   3. Right-click and Delete
)

echo.
pause

