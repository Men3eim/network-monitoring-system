# 🌐 Network Monitoring System - Complete Setup Guide

## Overview
Advanced network monitoring solution for VoIP quality testing across multiple ISP lines, floors, and routers.

## Features
✅ **Real-time ISP Line Monitoring** - Track latency, jitter, and packet loss for each router
✅ **Instant Jitter Detection** - Identify which ISP is causing call quality issues
✅ **Packet Loss Tracking** - Real-time detection of packet drops
✅ **Floor-by-Floor Monitoring** - Monitor all 3 floors separately
✅ **VoIP Connectivity Tests** - SIP/RTP checks for Zoho Voice & zdialer
✅ **Load Balancer Recommendations** - Automatic suggestions for optimal routing
✅ **Web Dashboard** - Beautiful real-time monitoring interface
✅ **CLI Interface** - Terminal-based monitoring with color coding

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies
```bash
cd "/Users/am5520012001gmail.com/internet test"
pip3 install -r requirements.txt
```

### Step 2: Configure Your Network
Edit `config.json` with your actual network settings:

```json
{
  "routers": [
    {
      "id": "router-1",
      "name": "Floor 1 - Main Router",
      "ip": "192.168.1.1",          // ← Change to your router's IP
      "gateway": "10.0.0.1",         // ← Change to your ISP gateway
      "isp": "WE (Te Data)",         // ← Your ISP name
      "floor": 1,
      "enabled": true
    }
    // ... add all 5 routers
  ]
}
```

### Step 3: Run Terminal Monitor
```bash
python3 network_monitor.py
```

### Step 4: Run Web Dashboard (Recommended)
```bash
python3 web_dashboard.py
```
Then open: **http://localhost:5000**

---

## 📋 Detailed Configuration

### Finding Your Router Information

#### 1. Find Router IP
```bash
# On Mac/Linux
netstat -nr | grep default

# Or
ifconfig | grep "inet "
```

#### 2. Find ISP Gateway
```bash
# Test connection through specific interface
traceroute -i en0 8.8.8.8
```

#### 3. Identify Your ISPs
Common Egyptian ISPs:
- **WE (Te Data)** - Most common in Alexandria
- **Vodafone Egypt**
- **Orange Egypt**
- **Etisalat Egypt**
- **Noor DSL**

### Complete config.json Example

```json
{
  "company": {
    "name": "Your Company Name",
    "location": "Alexandria, Egypt",
    "floors": 3
  },
  "routers": [
    {
      "id": "router-1",
      "name": "Floor 1 - Reception Router",
      "ip": "192.168.1.1",
      "gateway": "41.X.X.X",
      "isp": "WE (Te Data)",
      "floor": 1,
      "enabled": true
    },
    {
      "id": "router-2",
      "name": "Floor 1 - Backup Router",
      "ip": "192.168.2.1",
      "gateway": "197.X.X.X",
      "isp": "Vodafone Egypt",
      "floor": 1,
      "enabled": true
    },
    {
      "id": "router-3",
      "name": "Floor 2 - Main Router",
      "ip": "192.168.3.1",
      "gateway": "41.X.X.X",
      "isp": "WE (Te Data)",
      "floor": 2,
      "enabled": true
    },
    {
      "id": "router-4",
      "name": "Floor 3 - Customer Service Router",
      "ip": "192.168.4.1",
      "gateway": "197.X.X.X",
      "isp": "Orange Egypt",
      "floor": 3,
      "enabled": true
    },
    {
      "id": "router-5",
      "name": "Floor 3 - Backup Router",
      "ip": "192.168.5.1",
      "gateway": "156.X.X.X",
      "isp": "Etisalat Egypt",
      "floor": 3,
      "enabled": true
    }
  ],
  "voip_services": {
    "zoho_voice": {
      "sip_server": "sip.zoho.com",
      "sip_port": 5060,
      "rtp_port_range": [10000, 20000]
    },
    "zdialer": {
      "sip_server": "sip.zdialer.com",
      "sip_port": 5060,
      "rtp_port_range": [10000, 20000]
    }
  },
  "monitoring": {
    "ping_interval": 5,
    "jitter_threshold": 30,
    "packet_loss_threshold": 2,
    "latency_threshold": 100,
    "test_servers": [
      "8.8.8.8",
      "1.1.1.1",
      "208.67.222.222"
    ]
  }
}
```

---

## 📊 Understanding the Results

### Health Status

| Status | Meaning | Action |
|--------|---------|--------|
| 🟢 **HEALTHY** | All metrics within normal range | Use for VoIP calls |
| 🟡 **WARNING** | Some metrics elevated | Monitor closely |
| 🔴 **CRITICAL** | Poor quality, affecting calls | Disable from load balancer |

### VoIP Quality Metrics

#### Jitter (Most Important for VoIP)
- **< 20ms**: Excellent
- **20-30ms**: Good
- **30-50ms**: Acceptable
- **> 50ms**: Poor call quality

#### Packet Loss
- **< 1%**: Excellent
- **1-2%**: Good
- **2-5%**: Noticeable quality issues
- **> 5%**: Unacceptable

#### Latency
- **< 50ms**: Excellent
- **50-100ms**: Good
- **100-150ms**: Noticeable delay
- **> 150ms**: Poor experience

---

## 🔧 Load Balancer Configuration

### Recommended Settings

Based on your 7MB upload speed across 5 lines:

#### 1. **Priority-Based Routing** (Best for VoIP)
```
Priority 1: Lines with jitter < 20ms
Priority 2: Lines with jitter 20-30ms
Priority 3: Backup lines (warning status)
Disabled: Critical status lines
```

#### 2. **Weighted Round-Robin**
```
Healthy lines: Weight = 10
Warning lines: Weight = 3
Critical lines: Weight = 0 (disabled)
```

#### 3. **Quality-Based Failover**
```
If jitter > 30ms for 30 seconds → Switch to backup
If packet loss > 2% for 30 seconds → Switch to backup
If latency > 100ms for 30 seconds → Switch to backup
```

### Load Balancer Configuration Example

For **pfSense** or **EdgeRouter**:

```bash
# Create gateway groups
# Group 1: Primary VoIP (lowest jitter)
Tier 1: router-1 (if healthy)
Tier 1: router-2 (if healthy)

# Group 2: Backup VoIP
Tier 2: router-3 (if healthy)
Tier 2: router-4 (if healthy)

# Group 3: Data/Browsing
All healthy lines with equal weight

# Health Check Settings
Interval: 10 seconds
Packet Loss: > 2% = Down
Latency: > 100ms = Down
```

For **Mikrotik**:
```
/ip firewall mangle
add chain=prerouting protocol=udp dst-port=10000-20000 \
    action=mark-routing new-routing-mark=voip-route \
    comment="Route VoIP through best line"

/ip route
add dst-address=0.0.0.0/0 gateway=<best-gateway-ip> \
    routing-mark=voip-route check-gateway=ping
```

---

## 🎯 Daily Usage

### Morning Check (5 minutes)
1. Open web dashboard: http://localhost:5000
2. Check for critical alerts
3. Verify all routers are healthy
4. Note any recommendations

### During Issues
1. Open terminal monitor for detailed view
2. Identify which ISP has high jitter/loss
3. Check VoIP service connectivity
4. Follow load balancer recommendations

### Weekly Review
1. Review historical trends
2. Contact ISP if persistent issues
3. Adjust load balancer weights

---

## 🚨 Troubleshooting

### Issue: "Permission Denied" Error
```bash
# Run with sudo for ICMP ping access
sudo python3 network_monitor.py
```

### Issue: "Module Not Found"
```bash
# Reinstall dependencies
pip3 install --upgrade -r requirements.txt
```

### Issue: Can't Access Web Dashboard
```bash
# Check if port 5000 is available
lsof -i :5000

# Try different port
# Edit web_dashboard.py, change: app.run(port=5001)
```

### Issue: No Data Showing
1. Verify `config.json` has correct IPs
2. Ensure your Mac can reach the router IPs
3. Check firewall settings

---

## 📱 Working with Your IT Team

### Share This Information:

1. **Show them the dashboard**: http://your-mac-ip:5000
2. **Export configuration**: Share `config.json`
3. **Explain metrics**:
   - Jitter = variation in delay (enemy of VoIP)
   - Packet loss = dropped data
   - Latency = delay time

4. **Recommendations format**:
   - Disable: These lines are causing problems NOW
   - Recommended: Best for VoIP calls
   - Caution: Use for non-critical traffic

### Questions to Ask Your ISPs:

1. "We're seeing X ms jitter on your line during business hours"
2. "Can you check for congestion on gateway X.X.X.X?"
3. "What's your guaranteed latency for VoIP traffic?"
4. "Do you offer QoS (Quality of Service) for business customers?"

---

## 🔍 Advanced Features

### Run Specific Tests

**Test single router:**
```python
python3 -c "
from network_monitor import ISPMonitor
import asyncio

router = {
    'id': 'test',
    'name': 'Test Router',
    'ip': '192.168.1.1',
    'isp': 'Test ISP',
    'floor': 1
}

monitor = ISPMonitor(router, ['8.8.8.8'])
result = asyncio.run(monitor.run_tests())
print(result)
"
```

### Custom Alert Thresholds

Edit in `config.json`:
```json
"monitoring": {
  "jitter_threshold": 25,        // More sensitive
  "packet_loss_threshold": 1,    // More sensitive
  "latency_threshold": 80        // More sensitive
}
```

---

## 📈 Expected Results

With your current setup (100Mb down / 7Mb up):

### Good Network Health:
- **Latency**: 15-40ms (Egypt to EU servers)
- **Jitter**: 5-15ms
- **Packet Loss**: 0-0.5%
- **VoIP Quality**: Excellent

### Warning Signs:
- Jitter spikes > 30ms during calls
- Packet loss > 1% consistently
- Latency > 100ms to VoIP servers

### Your Bottleneck:
- **7MB upload** = ~56 Mbps
- Each concurrent call needs ~100 Kbps
- You can handle ~500+ concurrent calls (upload-limited)
- Issue is likely **jitter** not bandwidth

---

## 🎓 Next Steps

1. **Day 1**: Setup and configure
2. **Day 2-7**: Monitor patterns, identify problem times
3. **Week 2**: Adjust load balancer based on data
4. **Week 3**: Contact ISP with specific metrics
5. **Week 4**: Fine-tune QoS settings

---

## 📞 Need Help?

### Common Egyptian ISP Support:
- **WE (Te Data)**: 111 or 19777
- **Vodafone**: 888
- **Orange**: 110
- **Etisalat**: 777

### What to Tell Them:
> "We're experiencing high jitter (X ms) on our business line during peak hours, affecting VoIP call quality. Gateway IP: X.X.X.X. Can you investigate?"

---

## 🎉 Success Criteria

You'll know it's working when:
- ✅ Dashboard shows all routers
- ✅ You can identify problem ISPs immediately
- ✅ VoIP services show "HEALTHY"
- ✅ Load balancer uses best lines automatically
- ✅ Call quality improves

---

## 📝 Maintenance

### Run automatically on startup:
```bash
# Create launchd plist (Mac)
nano ~/Library/LaunchAgents/com.network.monitor.plist
```

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.network.monitor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/Users/am5520012001gmail.com/internet test/web_dashboard.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

```bash
launchctl load ~/Library/LaunchAgents/com.network.monitor.plist
```

---

Good luck! Your customer service team will thank you! 🎉📞

