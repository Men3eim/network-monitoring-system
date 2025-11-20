# 🔬 Advanced Troubleshooting Guide

## Understanding Where Problems Occur

Your network has **4 main sections** where issues can happen:

```
🌐 ISP Lines → 🔀 Load Balancer → 📡 Access Points → 💻 VoIP Clients
```

---

## 🎯 Problem Location Guide

### 1️⃣ **BEFORE Load Balancer** (Internal Network)

**What it means:** Issue is in YOUR local network, before traffic reaches the load balancer

**Symptoms:**
- Latency > 5ms before load balancer
- High jitter in local network
- Access points responding slowly

**Common Causes:**
- ❌ Bad network cable
- ❌ Switch overload or failure
- ❌ Too many hops in internal network
- ❌ Access point congestion

**How to Fix:**
1. Check physical cables (especially between floors)
2. Verify switches are not overloaded
3. Test access point connectivity
4. Reduce network hops if possible
5. Check for local network congestion

**Who to Contact:** Your IT team or network admin

---

### 2️⃣ **AT Load Balancer** (The Bottleneck)

**What it means:** Load balancer itself is the problem

**Symptoms:**
- High latency (> 10ms) at load balancer hop
- Packet loss at load balancer
- High jitter from load balancer

**Common Causes:**
- ❌ Load balancer CPU overload
- ❌ Too much traffic for hardware capacity
- ❌ Misconfigured routing rules
- ❌ Memory exhaustion
- ❌ Too many concurrent connections

**How to Fix:**
1. Check load balancer CPU & memory usage
2. Review traffic distribution settings
3. Optimize routing rules (disable bad ISP lines)
4. Consider upgrading load balancer hardware
5. Implement QoS (Quality of Service) rules
6. Reduce number of active connections

**Load Balancer Configuration Tips:**
```
✅ Set health check interval: 10 seconds
✅ Enable automatic failover
✅ Configure weight-based routing (good ISPs = higher weight)
✅ Set maximum connections per ISP
✅ Enable packet priority for VoIP (ports 5060-5061, 10000-20000)
```

**Who to Contact:** Your IT team (load balancer admin)

---

### 3️⃣ **AFTER Load Balancer** (ISP Path)

**What it means:** Issue is with your ISP's routing, outside your control

**Symptoms:**
- High latency after load balancer
- Jitter increasing on ISP hops
- Packet loss on specific ISP
- Different performance per ISP

**Common Causes:**
- ❌ ISP routing issues
- ❌ ISP network congestion (peak hours)
- ❌ International routing problems
- ❌ ISP gateway overload
- ❌ Poor ISP infrastructure

**How to Fix:**
1. Contact ISP with specific data:
   - Show traceroute results
   - Provide exact hop where latency spikes
   - Give time windows when issues occur
2. Disable problematic ISP in load balancer
3. Route VoIP traffic through best-performing ISP
4. Consider switching ISP if persistent
5. Ask ISP about QoS/business line upgrades

**What to Tell ISP:**
> "Our monitoring shows your line (Gateway: X.X.X.X) has [metric] of [value]ms at hop [N] during [time], affecting our VoIP quality. Traceroute data attached. Please investigate."

**Who to Contact:** Your ISP support (WE: 111, Vodafone: 888, Orange: 110)

---

### 4️⃣ **ACCESS POINTS** (WiFi/Floor Distribution)

**What it means:** Issue is at access points serving each floor

**Symptoms:**
- Specific floor has issues
- WiFi interference
- Some rooms work, others don't
- Access point reachability issues

**Common Causes:**
- ❌ Access point overload (too many clients)
- ❌ WiFi interference (2.4GHz congestion)
- ❌ Poor access point placement
- ❌ Weak WiFi signal in some rooms
- ❌ Access point configuration issues

**How to Fix:**
1. Check access point load (clients per AP)
2. Switch to 5GHz if on 2.4GHz (less interference)
3. Adjust access point channels to avoid overlap
4. Add more access points if overloaded
5. Use wired connections for VoIP phones if possible
6. Enable QoS on access points for VoIP priority

**Ideal Setup:**
```
Floor 1: 1-2 access points (depending on size)
Floor 2: 1-2 access points
Floor 3: 1-2 access points

Total: 3-6 access points for 3 floors
```

**Who to Contact:** Your IT team (WiFi admin)

---

## 🔬 How to Use Path Analysis

### Step 1: Run Path Analysis

In dashboard → **🔬 Path Analysis** tab → Click **"Run Path Analysis"**

### Step 2: Check Load Balancer Health

Look at the **Load Balancer Analysis** section:

- **Healthy (Green):** < 5ms latency, < 2% loss
- **Warning (Yellow):** 5-10ms latency, 2-5% loss
- **Critical (Red):** > 10ms latency, > 5% loss

### Step 3: Check ISP Path Breakdown

For each ISP, you'll see:

| Metric | Meaning | Good Value |
|--------|---------|------------|
| **Before LB** | Local network delay | < 5ms |
| **At LB** | Load balancer processing | < 10ms |
| **After LB (ISP)** | ISP routing latency | < 50ms (Egypt to EU) |
| **Total ISP Path** | Complete ISP latency | < 60ms |

### Step 4: Identify Problem Location

The system will tell you:

🎯 **Problem Located: BEFORE_LOAD_BALANCER**
- Fix: Check your internal network

🎯 **Problem Located: AT_LOAD_BALANCER**
- Fix: Optimize or upgrade load balancer

🎯 **Problem Located: AFTER_LOAD_BALANCER**
- Fix: Contact ISP with data

🎯 **Problem Located: ISP_PATH**
- Fix: ISP routing issue, contact them

### Step 5: Follow Recommendations

Dashboard provides specific actions:

✅ Exact problem description
✅ Recommended fix
✅ Who to contact
✅ Impact assessment

---

## 📊 Real Examples

### Example 1: Load Balancer Overload

**Symptoms:**
```
Load Balancer: 🔴 CRITICAL
- Packet Loss: 8%
- Avg Latency: 45ms
- Jitter: 25ms

Problem: AT_LOAD_BALANCER
```

**Root Cause:** Load balancer can't handle traffic volume

**Solution:**
1. Disable worst-performing ISP to reduce load
2. Check load balancer CPU (probably > 80%)
3. Optimize routing rules
4. Consider hardware upgrade

---

### Example 2: ISP Routing Issue

**Symptoms:**
```
WE Line 1 (Floor 1):
- Before LB: 2ms ✅
- At LB: 8ms ✅  
- After LB: 125ms 🔴
- ISP Path: 125ms 🔴

Problem: AFTER_LOAD_BALANCER - ISP routing issue
```

**Root Cause:** WE is having routing problems

**Solution:**
1. Call WE: 111 or 19777
2. Provide: Gateway IP, time of issues, traceroute data
3. Meanwhile: Route VoIP through other ISPs
4. Monitor for improvement

---

### Example 3: Access Point Congestion

**Symptoms:**
```
Floor 2 has call quality issues
Floor 1 & 3 are fine
All ISPs show healthy
Load balancer healthy
```

**Root Cause:** Floor 2 access point overloaded

**Solution:**
1. Check number of clients on Floor 2 AP
2. Add second access point if > 25 clients
3. Switch to 5GHz WiFi
4. Use wired connection for heavy VoIP users

---

## 🎯 Quick Diagnostic Flowchart

```
Call Quality Issues?
    ↓
Run Path Analysis
    ↓
┌─────────────────────┐
│ Load Balancer OK?  │
└─────────────────────┘
    ↓ NO              ↓ YES
    ↓                  ↓
Fix Load Balancer  Check ISP Paths
                       ↓
               ┌──────────────────┐
               │ Before LB > 5ms? │
               └──────────────────┘
                   ↓ YES       ↓ NO
                   ↓           ↓
              Fix Internal  Check ISP
              Network       After LB
                               ↓
                       ┌──────────────────┐
                       │ After LB > 50ms? │
                       └──────────────────┘
                           ↓ YES    ↓ NO
                           ↓        ↓
                      Contact ISP  Check
                                  Access Points
```

---

## 💡 Pro Tips

### For Load Balancer

1. **Enable Health Checks:**
   - Test interval: 5-10 seconds
   - Failure threshold: 3 consecutive fails
   - Use ping + TCP port tests

2. **VoIP Priority:**
   ```
   Priority 1: UDP ports 5060-5061 (SIP)
   Priority 1: UDP ports 10000-20000 (RTP)
   Priority 2: All other traffic
   ```

3. **Failover Settings:**
   - Automatic failover: Enabled
   - Failback delay: 60 seconds (prevent flapping)
   - Backup routes: At least 2 ISPs

### For ISPs

1. **Best ISPs in Egypt for VoIP:**
   - WE (Te Data): Most stable, best for business
   - Vodafone: Good backup
   - Orange: Variable quality
   - Etisalat: Good international routing

2. **Peak Hours to Monitor:**
   - 9-11 AM: Business peak
   - 8 PM - 12 AM: Residential peak (affects quality)

### For Access Points

1. **Optimal Settings:**
   - Channel width: 20MHz (less interference)
   - Band: 5GHz preferred for VoIP
   - Maximum clients: 25 per AP
   - QoS: WMM enabled

---

## 🆘 Emergency Troubleshooting

### Immediate Actions When Calls Are Failing:

**1. Quick Check (30 seconds):**
```bash
cd "/Users/am5520012001gmail.com/internet test"
python3 quick_test.py
```

**2. Identify Worst ISP:**
Look for highest jitter line

**3. Disable in Load Balancer:**
Immediately remove that ISP from VoIP routing

**4. Run Path Analysis:**
Determine if it's ISP or internal issue

**5. Contact Appropriate Team:**
- Internal issue → IT team
- ISP issue → ISP support with data

---

## 📞 Contact Reference

### Egyptian ISP Support:
- **WE (Te Data)**: 111 or 19777
- **Vodafone Egypt**: 888
- **Orange Egypt**: 110
- **Etisalat Misr**: 777

### What to Provide ISPs:
1. Gateway IP address
2. Exact time of issues (with timezone)
3. Traceroute output
4. Jitter/loss percentages from monitoring
5. Duration of problem

---

**Remember:** The Path Analysis tool shows you **exactly** where the problem is, so you know who to contact and what to fix!

