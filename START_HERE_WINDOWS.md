# 🎯 START HERE - Windows Setup (24/7 Monitoring Every 15 Minutes)

## 📦 What You Have

✅ Complete network speed monitoring system for Windows  
✅ Tests every 15 minutes automatically (like cron)  
✅ Runs 24/7 in background  
✅ Tests all 3 ISP connections  
✅ Saves results locally + optional cloud export  

---

## 🚀 3-Step Setup (Takes 5 Minutes)

### Step 1️⃣: Install Python

**Download Python**: https://www.python.org/downloads/

**During installation**:
- ✅ **CHECK**: "Add Python to PATH" 
- Click "Install Now"

**Verify**:
```cmd
python --version
```
Should show: `Python 3.x.x`

---

### Step 2️⃣: Run Setup Script

**Copy all these files to your Windows PC** (use USB, network share, or upload)

Then on Windows PC:
1. Open the folder
2. **Double-click**: `setup_windows.bat`
3. Wait for installation to complete

This installs all packages and creates folders.

---

### Step 3️⃣: Enable Automatic Testing

1. **Right-click**: `run_windows_scheduler.bat`
2. Select: **"Run as administrator"**
3. Click **"Yes"** when prompted
4. Wait for "SUCCESS" message

**Done!** 🎉

---

## ✅ Verify It's Working

After 15 minutes, check:

```cmd
dir data\speed_test_*.json
```

You should see new files every 15 minutes!

---

## 📁 Files to Copy to Windows PC

### ✅ Essential Files (Required)

**Batch Scripts** (Windows executables):
- `setup_windows.bat` ← Run FIRST
- `run_windows_scheduler.bat` ← Setup automatic testing
- `stop_windows_scheduler.bat` ← Stop automatic testing
- `run_speed_test.bat` ← Run single test
- `run_scheduler.bat` ← Manual continuous testing

**Python Scripts**:
- `speed_test.py` ← Main testing module
- `speed_monitor_scheduler.py` ← Scheduler
- `zoho_sheets_integration.py` ← Cloud export (optional)

**Configuration**:
- `config.json` ← Your ISP settings
- `requirements.txt` ← Package list

### 📖 Documentation (Recommended)

- `README_WINDOWS.md` ← **Start here!**
- `WINDOWS_QUICK_START.txt` ← Quick reference
- `WINDOWS_SETUP_GUIDE.md` ← Detailed guide
- `WINDOWS_FILES_SUMMARY.txt` ← Files overview
- `ZOHO_SHEETS_SETUP.md` ← Cloud export setup
- `SPEED_TEST_GUIDE.md` ← Understanding results

---

## 🎯 How the Automatic Testing Works

1. **Windows Task Scheduler** = Windows version of cron
2. Runs `speed_test.py` every 15 minutes
3. Tests all 3 ISP connections
4. Saves results to `data\` folder
5. Exports to Zoho Sheets (if configured)
6. Repeats forever, even after restart
7. No windows or popups

---

## 📊 What You'll Get

### Every 15 Minutes:
```
data\speed_test_20251117_153401.json
data\speed_test_20251117_154500.json
data\speed_test_20251117_160000.json
```

### Each file contains:
- Download/Upload speeds
- Ping, Jitter, Packet Loss
- Health status (HEALTHY/WARNING/CRITICAL)
- Test server, timestamp, duration

### Optional: Zoho Sheets
- All data exported to cloud spreadsheet
- Easy sharing and analysis
- Charts and reports

---

## ⚙️ Configuration

Your current `config.json` has 3 ISPs:
- WAN Primary (Floor 1)
- WAN/LAN1 (Floor 2)
- WAN/LAN2 (Floor 3)

**Change test interval**:
```json
"speed_test": {
  "interval_minutes": 15  // Change to 5, 10, 30, 60
}
```

After changing, recreate the scheduled task.

---

## 🖥️ Keep PC Running 24/7

**Disable Sleep**:
1. Settings → System → Power & sleep
2. Set both to **Never**

**Disable Hibernation**:
```cmd
powercfg /hibernate off
```

---

## 💡 Quick Commands

```cmd
# Check if running
schtasks /query /tn "NetworkSpeedMonitor"

# Run test now (don't wait)
schtasks /run /tn "NetworkSpeedMonitor"

# View results
dir data\speed_test_*.json

# View latest result (formatted)
python -m json.tool data\speed_test_20251117_153401.json

# Open Task Scheduler GUI
taskschd.msc
```

---

## 🔧 Troubleshooting

### Python not found
→ Reinstall with "Add to PATH" checked

### Module errors
→ Run: `pip install -r requirements.txt`

### Permission denied
→ Right-click → "Run as administrator"

### No results appearing
→ Disable sleep mode
→ Check Task Scheduler (taskschd.msc)
→ Run manually: `run_speed_test.bat`

---

## ☁️ Zoho Sheets (Optional)

To enable cloud export:
1. Read `ZOHO_SHEETS_SETUP.md`
2. Get credentials from https://api-console.zoho.com/
3. Update `config.json`
4. Test: `python zoho_sheets_integration.py`

**Works fine without Zoho** - all data saved locally!

---

## 📚 Documentation Guide

| File | When to Read |
|------|-------------|
| **README_WINDOWS.md** | Main guide, start here |
| **WINDOWS_QUICK_START.txt** | Quick reference card |
| **WINDOWS_SETUP_GUIDE.md** | Detailed 20-page guide |
| **ZOHO_SHEETS_SETUP.md** | Cloud export setup |
| **SPEED_TEST_GUIDE.md** | Understanding results |

---

## ✅ Success Checklist

After setup, you should have:

- [x] Python installed with PATH
- [x] `setup_windows.bat` completed successfully
- [x] Single test works (`run_speed_test.bat`)
- [x] Scheduled task created (check taskschd.msc)
- [x] Sleep mode disabled
- [x] After 15 min: New files in `data\` folder
- [x] Files continue appearing every 15 minutes

---

## 🎉 Summary

### You Now Have:
✅ Automated speed testing every 15 minutes  
✅ All 3 ISP connections monitored  
✅ Results saved locally (JSON files)  
✅ Optional cloud export (Zoho Sheets)  
✅ 24/7 operation  
✅ Background execution  
✅ Auto-restart after reboot  

### Your PC is now a professional network monitoring station! 🚀📊

---

## 🆘 Need Help?

1. **Quick problems**: Check `WINDOWS_QUICK_START.txt`
2. **Detailed setup**: Read `WINDOWS_SETUP_GUIDE.md`
3. **Test manually**: Run `run_speed_test.bat` to see errors
4. **Check logs**: `type logs\speed_monitor.log`

---

## 📞 Quick Support

**Python not recognized**:
→ https://www.python.org/downloads/ (check "Add to PATH")

**Packages won't install**:
→ `pip install speedtest-cli colorama tabulate schedule requests`

**Task not running**:
→ Disable sleep, check Task Scheduler (taskschd.msc)

---

**Ready? Start with Step 1! 👆**

Transfer the files to Windows and run `setup_windows.bat`!

Happy Monitoring! 🎯📊

