# 🌐 Advanced Network & VoIP Monitoring System

**Complete solution for monitoring ISP lines, detecting jitter, and ensuring VoIP call quality**

---

## 🎯 What This Does

This system helps you:
- ✅ **Instantly identify which ISP line is causing jitter** during VoIP calls
- ✅ **Detect packet loss in real-time** across all routers
- ✅ **Monitor each floor separately** (3 floors, 5 routers)
- ✅ **Test SIP/RTP connectivity** to Zoho Voice and zdialer
- ✅ **Get automatic load balancer recommendations**
- ✅ **Beautiful web dashboard** for real-time monitoring

Perfect for customer service teams experiencing call quality issues!

---

## 🚀 Quick Start (3 Steps)

### 1. Install
```bash
pip3 install -r requirements.txt
```

### 2. Configure
Edit `config.json` with your router IPs and ISP information.

### 3. Run
```bash
# Quick test (one-time check)
python3 quick_test.py

# Continuous monitoring (terminal)
python3 network_monitor.py

# Web dashboard (recommended)
python3 web_dashboard.py
# Then open: http://localhost:5000
```

---

## 📊 What You'll See

### Terminal Monitor
Real-time color-coded display showing:
- Latency, jitter, and packet loss for each ISP
- VoIP service connectivity status
- Critical alerts for problem lines
- Load balancer recommendations

### Web Dashboard
Beautiful browser-based interface with:
- Live updating metrics
- Per-floor and per-router monitoring
- Automatic health status
- Best line recommendations for VoIP

---

## 🎓 Understanding the Metrics

### Jitter (Most Important for VoIP)
- **< 20ms**: Excellent - Perfect for calls
- **20-30ms**: Good - Acceptable quality
- **30-50ms**: Warning - Noticeable issues
- **> 50ms**: Critical - Poor call quality

### Packet Loss
- **< 1%**: Excellent
- **1-2%**: Good
- **> 2%**: Critical - Causes dropped calls

### Latency
- **< 50ms**: Excellent
- **50-100ms**: Good
- **> 100ms**: Warning - Delay noticeable

---

## 📁 Files Included

| File | Purpose |
|------|---------|
| `network_monitor.py` | Main monitoring script (terminal) |
| `web_dashboard.py` | Web-based dashboard server |
| `quick_test.py` | Fast one-time diagnostic test |
| `config.json` | Your network configuration |
| `requirements.txt` | Python dependencies |
| `SETUP_GUIDE.md` | Complete setup and configuration guide |

---

## 🔧 Configuration

### Edit `config.json`:

1. **Add your 5 routers**:
```json
{
  "id": "router-1",
  "name": "Floor 1 - Main Router",
  "ip": "192.168.1.1",      // Your router IP
  "gateway": "10.0.0.1",     // Your ISP gateway
  "isp": "WE (Te Data)",     // Your ISP name
  "floor": 1,
  "enabled": true
}
```

2. **Update VoIP servers** (if needed):
```json
"voip_services": {
  "zoho_voice": {
    "sip_server": "sip.zoho.com",
    "sip_port": 5060
  }
}
```

3. **Adjust thresholds** (optional):
```json
"monitoring": {
  "jitter_threshold": 30,        // Alert if jitter > 30ms
  "packet_loss_threshold": 2,    // Alert if loss > 2%
  "latency_threshold": 100       // Alert if latency > 100ms
}
```

---

## 💡 Load Balancer Recommendations

The system automatically tells you:

1. **⛔ Disable**: Lines with critical issues (high jitter/loss)
2. **✅ Use for VoIP**: Best performing lines (low jitter)
3. **⚠️ Use with Caution**: Lines with minor issues

### Recommended Load Balancer Setup:
- **Priority 1**: Healthy lines (jitter < 20ms)
- **Priority 2**: Warning lines (jitter 20-30ms)
- **Disabled**: Critical lines

---

## 🎯 Usage Scenarios

### Daily Morning Check
```bash
python3 quick_test.py
```
Get instant overview of network health.

### During Call Quality Issues
```bash
python3 network_monitor.py
```
Watch real-time metrics to identify problem ISP.

### 24/7 Monitoring
```bash
python3 web_dashboard.py
```
Keep dashboard open on a monitor for continuous visibility.

---

## 🚨 Troubleshooting

### "Permission denied" error:
```bash
sudo python3 network_monitor.py
```

### "Module not found" error:
```bash
pip3 install --upgrade -r requirements.txt
```

### Can't access web dashboard:
- Check firewall settings
- Try: `http://127.0.0.1:5000`
- Try different port: Edit `web_dashboard.py` line 149

### No data showing:
1. Verify router IPs in `config.json`
2. Test connectivity: `ping 192.168.1.1`
3. Check your Mac can reach the routers

---

## 📞 Working with Your IT Team

### Show Them:
1. The web dashboard: `http://localhost:5000`
2. The critical alerts section
3. The recommended ISP lines

### Tell Your ISP:
> "We're monitoring our business line and seeing high jitter (X ms) during business hours, affecting VoIP quality. Gateway IP: X.X.X.X. Please investigate."

---

## 🎉 Expected Results

With this system, you should:
- ✅ Identify problem ISPs within minutes
- ✅ Improve call quality by routing through best lines
- ✅ Have data to show ISPs when reporting issues
- ✅ Prevent call quality problems proactively

---

## 📖 Full Documentation

See **SETUP_GUIDE.md** for:
- Detailed configuration instructions
- Load balancer setup examples
- Advanced features
- ISP contact information
- Maintenance and automation

---

## 🏢 Your Setup

- **Location**: Alexandria, Egypt
- **Floors**: 3
- **Routers**: 5
- **Bandwidth**: 100Mb down / 7Mb up
- **VoIP Services**: Zoho Voice, zdialer
- **Team**: Customer service with call quality issues

---

## 🆘 Quick Help

| Problem | Solution |
|---------|----------|
| High jitter on one line | Disable that ISP in load balancer |
| All lines showing critical | Check internet connection, verify config.json |
| VoIP services unreachable | Check firewall, verify service URLs |
| Dashboard not updating | Restart web_dashboard.py |

---

## 📈 Monitoring Tips

1. **Run quick test every morning** before customer service starts
2. **Keep web dashboard open** during business hours
3. **Check metrics during peak times** (when calls increase)
4. **Document patterns** (which ISP fails at what time)
5. **Contact ISPs with specific data** (jitter/loss percentages)

---

## ✨ Features

- **Multi-ISP Support**: Monitor all 5 routers simultaneously
- **Real-time Updates**: 5-second refresh interval
- **Color-Coded Alerts**: Instant visual feedback
- **Floor-by-Floor**: Track each floor separately
- **VoIP Optimized**: Jitter detection for call quality
- **Load Balancer Smart**: Automatic routing recommendations
- **Zero Configuration**: Works out of the box after setup
- **Lightweight**: Runs on any Mac with Python 3

---

## 🔮 Next Steps

1. ✅ Install and configure (5 minutes)
2. ✅ Run quick test to verify setup
3. ✅ Share dashboard with IT team
4. ✅ Monitor for 1 week to identify patterns
5. ✅ Adjust load balancer based on recommendations
6. ✅ Contact ISPs with specific metrics

---

**Made with ❤️ for better VoIP call quality**

*Need help? Check SETUP_GUIDE.md for detailed instructions!*

