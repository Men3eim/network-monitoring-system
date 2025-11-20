@echo off
REM Run a single speed test
REM This script runs one speed test and saves the results

cd /d "%~dp0"

echo =========================================================================
echo          Running Network Speed Test
echo =========================================================================
echo.

python speed_test.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Speed test failed
    echo Check the error message above
    pause
    exit /b 1
)

echo.
echo =========================================================================
echo          Speed Test Complete
echo =========================================================================
echo.
echo Results saved in: data\speed_test_*.json
echo.
pause

