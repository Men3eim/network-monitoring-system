# Windows Setup Guide - Network Speed Monitoring

Complete guide for setting up automated network speed monitoring on Windows PC running 24/7.

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Running Tests](#running-tests)
4. [Automatic Scheduling (Every 15 Minutes)](#automatic-scheduling-every-15-minutes)
5. [Managing the Scheduled Task](#managing-the-scheduled-task)
6. [Viewing Results](#viewing-results)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

1. **Windows 10 or Windows 11** (Windows Server also works)
2. **Python 3.7 or higher**
   - Download from: https://www.python.org/downloads/
   - ⚠️ **IMPORTANT**: Check "Add Python to PATH" during installation
   - After installing, verify by opening Command Prompt and typing:
     ```cmd
     python --version
     ```

3. **Internet Connection**
   - Required for speed tests
   - Must have access to all ISP lines you want to test

### Recommended

- **Administrator privileges** - Required for setting up scheduled tasks
- **Keep PC running 24/7** - For continuous monitoring
- **Disable sleep/hibernate** - Ensure PC doesn't sleep

---

## Initial Setup

### Step 1: Download and Extract Files

1. Copy all files to your Windows PC
2. Extract to a folder like: `C:\NetworkMonitoring\`
3. Make sure all files are in the same folder

### Step 2: Run Setup Script

1. Open the folder in File Explorer
2. **Double-click** `setup_windows.bat`
3. Wait for the setup to complete

The setup will:
- ✅ Check Python installation
- ✅ Install required packages
- ✅ Create necessary folders (`data\`, `logs\`)
- ✅ Verify configuration
- ✅ Test Zoho Sheets connection (if configured)

**If you see any errors**, check the [Troubleshooting](#troubleshooting) section.

### Step 3: Update Configuration

Edit `config.json` in Notepad or any text editor:

```json
{
  "company": {
    "name": "Your Company",
    "location": "Alexandria, Egypt",
    "floors": 3
  },
  "routers": [
    {
      "id": "router-1",
      "name": "WAN - Primary ISP",
      "ip": "192.168.0.116",
      "gateway": "192.168.0.1",
      "isp": "WAN Primary",
      "floor": 1,
      "enabled": true
    }
  ],
  "speed_test": {
    "enabled": true,
    "interval_minutes": 15
  }
}
```

---

## Running Tests

### Option 1: Run a Single Test

**Double-click:** `run_speed_test.bat`

This will:
- Test all enabled ISP connections
- Display results in a console window
- Save results to `data\speed_test_TIMESTAMP.json`

Takes about 2-3 minutes per ISP connection.

### Option 2: Run Manual Monitoring (Keep Window Open)

**Double-click:** `run_scheduler.bat`

This will:
- Keep running tests every 15 minutes
- Show live output in console
- Continue until you close the window or press Ctrl+C

**Pros**: See what's happening in real-time  
**Cons**: Console window must stay open

### Option 3: Automatic Scheduled Task (Recommended for 24/7)

See next section.

---

## Automatic Scheduling (Every 15 Minutes)

This is the **recommended method** for 24/7 monitoring on a Windows PC.

### Setup Automatic Scheduling

1. **Right-click** `run_windows_scheduler.bat`
2. Select **"Run as administrator"**
3. Click **Yes** when prompted for permission
4. Wait for confirmation message

The script will:
- ✅ Create a Windows scheduled task named "NetworkSpeedMonitor"
- ✅ Configure it to run every 15 minutes
- ✅ Run in background (no console window)
- ✅ Start automatically after PC restart
- ✅ Continue running even when you're logged out

### What Happens Next?

- First test runs immediately (or wait 15 minutes)
- Tests repeat every 15 minutes automatically
- Results saved to `data\` folder
- Exported to Zoho Sheets (if configured)
- Logs saved to `logs\` folder

### Verify It's Working

After 15 minutes:

```cmd
dir data\speed_test_*.json
```

You should see new JSON files appearing every 15 minutes.

---

## Managing the Scheduled Task

### Check Task Status

**Option A: Using Command Prompt**

```cmd
schtasks /query /tn "NetworkSpeedMonitor" /fo LIST /v
```

**Option B: Using Task Scheduler GUI**

1. Press `Win + R`
2. Type: `taskschd.msc`
3. Press Enter
4. Look for "NetworkSpeedMonitor" in the task list

### Run Task Manually (Test It Now)

```cmd
schtasks /run /tn "NetworkSpeedMonitor"
```

### Disable Task Temporarily

```cmd
schtasks /change /tn "NetworkSpeedMonitor" /disable
```

### Enable Task Again

```cmd
schtasks /change /tn "NetworkSpeedMonitor" /enable
```

### Stop and Remove Task

**Double-click:** `stop_windows_scheduler.bat` (Run as administrator)

Or manually:

```cmd
schtasks /delete /tn "NetworkSpeedMonitor" /f
```

---

## Viewing Results

### View Saved Test Files

Open File Explorer and navigate to the `data\` folder.

You'll see files like:
```
speed_test_20251117_153401.json
speed_test_20251117_154500.json
speed_test_20251117_160000.json
```

### View Latest Results (Pretty Format)

Open Command Prompt in the folder and run:

```cmd
python -m json.tool data\speed_test_20251117_153401.json
```

Replace the filename with your latest file.

### View Results in Zoho Sheets

If Zoho Sheets is configured, open your spreadsheet:
- https://sheet.zoho.com/

All test results are automatically exported there!

### View Logs

```cmd
type logs\speed_monitor.log
```

Or open `logs\speed_monitor.log` in Notepad.

---

## Configuration Options

### Change Test Interval

Edit `config.json`:

```json
"speed_test": {
  "interval_minutes": 15  // Change to 5, 10, 30, 60, etc.
}
```

**Common intervals:**
- `5` - Every 5 minutes (very frequent, more bandwidth usage)
- `10` - Every 10 minutes
- `15` - Every 15 minutes (recommended)
- `30` - Every 30 minutes
- `60` - Every hour

**After changing, recreate the scheduled task:**
1. Run `stop_windows_scheduler.bat` (as admin)
2. Run `run_windows_scheduler.bat` (as admin)

### Change Speed Thresholds

```json
"speed_test": {
  "download_threshold_mbps": 10,
  "upload_threshold_mbps": 5
}
```

Tests below these speeds will show as WARNING or CRITICAL.

### Disable Specific ISP Lines

```json
"routers": [
  {
    "id": "router-1",
    "name": "WAN - Primary ISP",
    "enabled": false  // Change to false to skip
  }
]
```

---

## Zoho Sheets Setup (Optional)

For cloud export and sharing, see: `ZOHO_SHEETS_SETUP.md`

Quick steps:
1. Get Zoho API credentials
2. Update `config.json` with credentials
3. Test: `python zoho_sheets_integration.py`

**Note**: Monitoring works without Zoho - data is always saved locally!

---

## Troubleshooting

### Python Not Found

**Error**: `'python' is not recognized as an internal or external command`

**Solution**:
1. Install Python from https://www.python.org/downloads/
2. **Check "Add Python to PATH"** during installation
3. Restart Command Prompt
4. Test: `python --version`

### Module Not Found Errors

**Error**: `ModuleNotFoundError: No module named 'speedtest'`

**Solution**:
```cmd
pip install -r requirements.txt
```

Or install specific packages:
```cmd
pip install speedtest-cli colorama tabulate ping3 schedule requests
```

### Permission Denied

**Error**: Access denied when creating scheduled task

**Solution**:
- Right-click the `.bat` file
- Select "Run as administrator"

### Task Not Running

**Check if task exists:**
```cmd
schtasks /query /tn "NetworkSpeedMonitor"
```

**Check task history:**
1. Open Task Scheduler (`taskschd.msc`)
2. Find "NetworkSpeedMonitor"
3. Click "History" tab
4. Look for errors

**Common issues:**
- PC went to sleep (disable sleep mode)
- Python not in PATH
- Wrong working directory
- File permissions

### Speed Test Fails

**Error**: Speed test returns errors or timeouts

**Solution**:
1. Check internet connection
2. Try manual test: `python speed_test.py`
3. Check firewall settings
4. Install speedtest-cli: `pip install --upgrade speedtest-cli`

### No Results Appearing

**Check these:**

1. **Is task running?**
   ```cmd
   schtasks /query /tn "NetworkSpeedMonitor"
   ```

2. **Check data folder:**
   ```cmd
   dir data\
   ```

3. **Run test manually:**
   ```cmd
   python speed_test.py
   ```

4. **Check logs:**
   ```cmd
   type logs\speed_monitor.log
   ```

### Firewall Blocking

**Issue**: Windows Firewall may block Python

**Solution**:
1. Allow Python through firewall
2. Or temporarily disable firewall to test
3. Add exception for Python executable

---

## Keep PC Running 24/7

### Disable Sleep Mode

1. Open **Settings**
2. Go to **System** → **Power & sleep**
3. Set both to **Never**:
   - Screen: Never
   - Sleep: Never

### Prevent Hibernation

Open Command Prompt as Administrator:
```cmd
powercfg /hibernate off
```

### Keep PC Awake

1. Install program like "Caffeine" or "Don't Sleep"
2. Or create PowerShell script to prevent sleep

### Handle Power Outages

Consider:
- UPS (Uninterruptible Power Supply)
- Configure BIOS to auto-power-on after power loss
- Enable "Wake on AC" in BIOS

---

## Performance Impact

### Resource Usage

- **CPU**: 1-5% during tests, 0% idle
- **RAM**: ~50-100 MB
- **Disk**: ~10 MB per day (for logs and results)
- **Network**: ~100-500 MB per test

### 24/7 Statistics

Running every 15 minutes:
- **Tests per day**: 96 per ISP
- **Tests per month**: ~2,880 per ISP
- **Data storage**: ~30 MB per month
- **Bandwidth usage**: ~50-100 GB per month

---

## Advanced Configuration

### Change to Every 30 Minutes

Edit `run_windows_scheduler.bat` and change:
```batch
/mo 15
```
to:
```batch
/mo 30
```

Or recreate task with different interval.

### Run at Specific Times Only

Use Task Scheduler GUI:
1. Open `taskschd.msc`
2. Find "NetworkSpeedMonitor"
3. Edit triggers
4. Set specific time ranges

### Multiple Schedules

Create separate tasks for different schedules:
- Peak hours: Every 5 minutes
- Off-peak: Every 30 minutes
- Weekends: Every hour

---

## Backup and Maintenance

### Backup Results

Regularly copy the `data\` folder to:
- External hard drive
- Cloud storage (OneDrive, Google Drive)
- Network share

### Clean Old Data

Delete old JSON files to save space:
```cmd
REM Delete files older than 30 days
forfiles /p "data" /s /m speed_test_*.json /d -30 /c "cmd /c del @path"
```

### Archive to ZIP

```cmd
powershell Compress-Archive -Path data\* -DestinationPath backup\data_backup_2025-11.zip
```

---

## Quick Reference

### Files Overview

```
📁 NetworkMonitoring/
├── 📄 setup_windows.bat              ← Run this FIRST
├── 📄 run_speed_test.bat             ← Run single test
├── 📄 run_scheduler.bat              ← Manual monitoring
├── 📄 run_windows_scheduler.bat      ← Setup automatic (as admin)
├── 📄 stop_windows_scheduler.bat     ← Stop automatic (as admin)
├── 📄 config.json                    ← Configuration
├── 📄 speed_test.py                  ← Speed test module
├── 📄 speed_monitor_scheduler.py     ← Scheduler script
├── 📄 zoho_sheets_integration.py     ← Cloud export
├── 📁 data/                          ← Test results
├── 📁 logs/                          ← Log files
└── 📄 WINDOWS_SETUP_GUIDE.md         ← This file
```

### Command Cheat Sheet

```cmd
REM Setup
setup_windows.bat

REM Run single test
run_speed_test.bat

REM Setup automatic (every 15 min)
run_windows_scheduler.bat (as admin)

REM Check if running
schtasks /query /tn "NetworkSpeedMonitor"

REM Run now
schtasks /run /tn "NetworkSpeedMonitor"

REM Stop automatic
stop_windows_scheduler.bat (as admin)

REM View results
dir data\speed_test_*.json

REM View logs
type logs\speed_monitor.log
```

---

## FAQ

### Q: Do I need to keep a window open?

**A**: No! Once you set up the scheduled task, it runs in the background automatically.

### Q: Will it work after PC restart?

**A**: Yes! The scheduled task starts automatically with Windows.

### Q: Can I close all windows?

**A**: Yes, the scheduled task runs even when all programs are closed.

### Q: Does it work when logged out?

**A**: Yes, as long as the PC is powered on.

### Q: How do I know it's working?

**A**: Check the `data\` folder for new JSON files every 15 minutes.

### Q: Can I change the interval?

**A**: Yes, edit `config.json` and recreate the scheduled task.

### Q: Do I need Zoho Sheets?

**A**: No, it's optional. Data is always saved locally.

### Q: How much bandwidth does it use?

**A**: About 100-500 MB per test, so ~50-100 GB per month for 3 ISPs every 15 minutes.

### Q: Can I test only during work hours?

**A**: Yes, edit the scheduled task in Task Scheduler to set specific times.

### Q: What if my PC restarts?

**A**: The scheduled task will automatically resume after restart.

---

## Support

If you have issues:

1. Check this guide's troubleshooting section
2. Run `python speed_test.py` manually to test
3. Check logs in `logs\` folder
4. Verify Python is installed correctly
5. Make sure you ran as administrator

---

## Summary

### Setup (One Time)

1. ✅ Install Python (with PATH)
2. ✅ Run `setup_windows.bat`
3. ✅ Edit `config.json` if needed
4. ✅ Right-click `run_windows_scheduler.bat` → Run as administrator

### That's It!

Your PC will now:
- Test all ISP connections every 15 minutes
- Save results locally
- Export to Zoho Sheets (if configured)
- Continue running 24/7
- Resume after restart
- Work even when logged out

---

**Happy Monitoring! 🚀📊**

For questions or issues, see the troubleshooting section or check the logs.

