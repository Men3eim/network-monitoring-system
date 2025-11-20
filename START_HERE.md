# 🚀 START HERE - Quick Start Guide

## Welcome! Let's get your network monitoring up and running in 5 minutes.

---

## ⚡ Super Quick Start

### Step 1: Install (2 minutes)
Open Terminal and run:
```bash
cd "/Users/am5520012001gmail.com/internet test"
./install.sh
```

Or manually:
```bash
pip3 install -r requirements.txt
```

### Step 2: Configure (2 minutes)
Edit the configuration file with your network details:
```bash
nano config.json
```

**What to change:**
- Router IPs (192.168.X.X)
- ISP names (WE, Vodafone, etc.)
- Gateway IPs (your ISP's gateway)

**Don't know your router info?** Run this:
```bash
netstat -nr | grep default
```

### Step 3: Test (1 minute)
Run your first test:
```bash
python3 quick_test.py
```

---

## 📊 What You'll See

The test will show you:
- ✅ **Healthy lines** - Use these for VoIP calls
- ⚠️ **Warning lines** - Monitor these closely
- 🚨 **Critical lines** - Disable these in your load balancer

---

## 🎯 Three Ways to Monitor

### Option 1: Quick Test (Fastest)
```bash
python3 quick_test.py
```
**Use when**: You want a quick snapshot of your network health

### Option 2: Terminal Monitor (Real-time)
```bash
python3 network_monitor.py
```
**Use when**: You're actively troubleshooting call quality issues

### Option 3: Web Dashboard (Best)
```bash
python3 web_dashboard.py
```
Then open: **http://localhost:5000**

**Use when**: You want 24/7 monitoring with a beautiful interface

---

## 🆘 Common Issues

### "Permission denied" error
```bash
sudo python3 quick_test.py
```

### "Module not found" error
```bash
pip3 install --upgrade -r requirements.txt
```

### "Can't find config.json"
Make sure you're in the right directory:
```bash
cd "/Users/am5520012001gmail.com/internet test"
```

---

## 📖 Need More Help?

- **Setup Guide**: Read `SETUP_GUIDE.md` for detailed instructions
- **Load Balancer**: Read `LOAD_BALANCER_GUIDE.md` for configuration
- **README**: Read `README.md` for overview

---

## ✅ Your First Day Checklist

- [ ] Install dependencies (`./install.sh`)
- [ ] Edit config.json with your router IPs
- [ ] Run quick test (`python3 quick_test.py`)
- [ ] Verify all 5 routers show up
- [ ] Note which ISP has the lowest jitter
- [ ] Start web dashboard (`python3 web_dashboard.py`)
- [ ] Share dashboard URL with IT team
- [ ] Configure load balancer (see LOAD_BALANCER_GUIDE.md)

---

## 🎯 Your Goal

By the end of today, you should:
1. ✅ See all 5 routers monitored
2. ✅ Know which ISP is best for VoIP (lowest jitter)
3. ✅ Have a dashboard running
4. ✅ Be ready to configure your load balancer

---

## 💡 Pro Tips

1. **Run quick_test every morning** before customer service starts
2. **Keep web dashboard open** on a dedicated monitor
3. **Check metrics during call quality issues** to identify the problem ISP
4. **Document patterns** - which ISP fails at what time
5. **Share specific metrics with your ISP** when reporting issues

---

## 🎉 Success!

Once you see your dashboard with all routers showing health status, you're done!

**Next step**: Configure your load balancer to route VoIP traffic through the healthiest lines (see LOAD_BALANCER_GUIDE.md)

---

**Questions? Check the other documentation files or run the monitoring system and see what it shows!**

Good luck! 🚀

