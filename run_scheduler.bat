@echo off
REM Run the speed test scheduler (tests every 15 minutes)
REM This keeps running until you close it

cd /d "%~dp0"

echo =========================================================================
echo          Network Speed Monitor - Scheduler
echo =========================================================================
echo.
echo Starting automated speed tests (every 15 minutes)...
echo.
echo This window must stay open for monitoring to continue.
echo Press Ctrl+C to stop monitoring.
echo.
echo =========================================================================
echo.

python speed_monitor_scheduler.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Scheduler failed to start
    pause
)

