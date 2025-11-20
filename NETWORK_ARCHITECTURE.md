# 🏗️ Your Network Architecture

## Overview

You have a **two-tier load balancer setup** for maximum reliability and performance.

---

## 🌐 Network Topology

```
                        INTERNET
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐         ┌────▼────┐        ┌────▼────┐
   │ ISP 1   │         │ ISP 2   │        │ ISP 3   │
   │ WAN     │         │WAN/LAN1 │        │WAN/LAN2 │
   └────┬────┘         └────┬────┘        └────┬────┘
   192.168.0.1        192.168.4.1       192.168.70.1
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                   ┌────────▼────────┐
                   │  SECONDARY LB   │
                   │  192.168.0.1    │
                   │ (Acts as Router)│
                   └────────┬────────┘
                            │
                   ┌────────▼────────┐
                   │   PRIMARY LB    │
                   │   10.10.10.1    │
                   │ (Main LB)       │
                   └────────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐         ┌────▼────┐        ┌────▼────┐
   │Floor 1  │         │Floor 2  │        │Floor 3  │
   │Access   │         │Access   │        │Access   │
   │Points   │         │Points   │        │Points   │
   └─────────┘         └─────────┘        └─────────┘
        │                   │                   │
    VoIP Clients        VoIP Clients      VoIP Clients
```

---

## 📊 Your Current Configuration

### ISP Connections

| Interface | IP Address | Gateway | ISP | Status |
|-----------|------------|---------|-----|--------|
| **WAN** | 192.168.0.116 | 192.168.0.1 | Primary ISP | Link Up ✅ |
| **WAN/LAN1** | 192.168.4.14 | 192.168.4.1 | Secondary ISP | Link Up ✅ |
| **WAN/LAN2** | 192.168.70.11 | 192.168.70.1 | Tertiary ISP | Link Up ✅ |
| **SFP WAN** | 0.0.0.0 | 0.0.0.0 | Fiber (Not Connected) | Link Down ❌ |

### Load Balancers

| Device | IP Address | Role | Purpose |
|--------|------------|------|---------|
| **Secondary LB** | 192.168.0.1 | Router/LB | Aggregates 3 ISP lines |
| **Primary LB** | 10.10.10.1 | Main LB | Distributes to internal network |

---

## 🔍 How Your Network Works

### Data Flow for Outgoing Traffic (e.g., VoIP Call)

```
VoIP Phone (Floor 2)
    ↓
Access Point
    ↓
PRIMARY Load Balancer (10.10.10.1)
    ↓
SECONDARY Load Balancer (192.168.0.1)
    ↓
Selects best ISP line based on:
    - Health status
    - Current load
    - Quality metrics
    ↓
ISP Gateway (192.168.0.1 OR 192.168.4.1 OR 192.168.70.1)
    ↓
INTERNET
    ↓
Zoho Voice / zdialer servers
```

---

## 🎯 Load Balancing Strategy

### Two-Tier Benefits

**Secondary LB (192.168.0.1):**
- ✅ Handles ISP failover
- ✅ Load balances between 3 ISP lines
- ✅ Monitors ISP health
- ✅ Fast failover (no single point of failure)

**Primary LB (10.10.10.1):**
- ✅ Distributes traffic to floors/access points
- ✅ QoS for VoIP priority
- ✅ Session management
- ✅ Internal network optimization

### Advantages of This Setup

1. **Redundancy**: If secondary LB fails, primary can still route
2. **Performance**: Each LB handles specific tasks
3. **Scalability**: Easy to add more ISPs to secondary LB
4. **Flexibility**: Can optimize each tier independently

---

## 🔬 Where Problems Can Occur

With your two-tier setup, issues can happen at **5 locations**:

### 1️⃣ **ISP Lines** (Before Secondary LB)
```
Problem: ISP has routing issues
Symptoms: High latency to ISP gateway
Fix: Contact ISP or failover to different line
```

### 2️⃣ **Secondary LB** (192.168.0.1)
```
Problem: Secondary LB overloaded
Symptoms: High latency at 192.168.0.1, packet loss
Fix: Optimize routing rules, check CPU/memory
```

### 3️⃣ **Between LBs** (192.168.0.1 → 10.10.10.1)
```
Problem: Link between load balancers
Symptoms: Latency spike between hops
Fix: Check cable, switch, or network path
```

### 4️⃣ **Primary LB** (10.10.10.1)
```
Problem: Primary LB overloaded
Symptoms: High latency at 10.10.10.1
Fix: Optimize configuration, check resources
```

### 5️⃣ **Internal Network** (After Primary LB)
```
Problem: Access points or switches
Symptoms: Specific floor has issues
Fix: Check access points, cables, switches
```

---

## 💡 Recommended Configuration

### Secondary Load Balancer (192.168.0.1)

**Primary Task**: ISP Line Management

```
Configuration:
✅ Algorithm: Weighted Round-Robin
✅ Weights based on ISP quality:
   - Best ISP (lowest jitter): Weight 10
   - Medium ISP: Weight 5
   - Backup ISP: Weight 2

✅ Health Checks:
   - Interval: 5 seconds
   - Timeout: 2 seconds
   - Failure threshold: 3 consecutive fails

✅ Failover:
   - Automatic: Enabled
   - Failback delay: 60 seconds
```

### Primary Load Balancer (10.10.10.1)

**Primary Task**: Internal Traffic Distribution

```
Configuration:
✅ VoIP Priority:
   - SIP (UDP 5060-5061): Highest priority
   - RTP (UDP 10000-20000): Highest priority
   - Other traffic: Normal priority

✅ QoS Rules:
   - VoIP traffic: 50% guaranteed bandwidth
   - Minimum latency queue for VoIP

✅ Distribution:
   - Floor-based routing if needed
   - Session persistence for active calls
```

---

## 🔧 Optimal Settings

### For VoIP Quality

**Secondary LB:**
```
1. Enable automatic ISP failover
2. Set jitter threshold: 30ms
3. Set packet loss threshold: 2%
4. Monitor every ISP every 5 seconds
5. Disable ISP automatically if threshold exceeded
```

**Primary LB:**
```
1. Enable QoS for ports 5060-5061 (SIP)
2. Enable QoS for ports 10000-20000 (RTP)
3. Set VoIP traffic priority to HIGHEST
4. Enable session persistence
5. Configure health checks for access points
```

---

## 📊 Monitoring Strategy

### What to Monitor

**At Secondary LB:**
- ISP line quality (jitter, loss, latency)
- Failover events
- ISP utilization percentage
- Health check failures

**At Primary LB:**
- Internal latency
- Access point connectivity
- VoIP session count
- Bandwidth utilization per floor

**End-to-End:**
- Total latency (client → internet)
- Call quality metrics
- Packet loss across entire path

---

## 🎯 Path Analysis Interpretation

When you run **Path Analysis**, here's what each hop means:

```
Hop 1: Local network → Primary LB (10.10.10.1)
  Expected: < 5ms
  Problem if high: Internal network issue

Hop 2: Primary LB → Secondary LB (192.168.0.1)
  Expected: < 5ms
  Problem if high: Link between LBs or secondary LB overload

Hop 3+: Secondary LB → ISP Gateway → Internet
  Expected: < 50ms total
  Problem if high: ISP routing issue
```

---

## 🚨 Troubleshooting Guide

### High Latency at Secondary LB (192.168.0.1)

**Possible Causes:**
1. Too many ISP lines failing health checks
2. CPU overload from too many connections
3. Misconfigured routing rules
4. ISP lines saturated

**Solutions:**
1. Check ISP line health individually
2. Reduce active connections per ISP
3. Review routing algorithm (try different method)
4. Upgrade secondary LB hardware if needed

### High Latency at Primary LB (10.10.10.1)

**Possible Causes:**
1. Too many concurrent VoIP sessions
2. Access points flooding with traffic
3. No QoS configured for VoIP
4. CPU/memory exhaustion

**Solutions:**
1. Implement strict QoS for VoIP
2. Limit non-VoIP traffic during peak hours
3. Add more access points to distribute load
4. Upgrade primary LB if handling > 100 concurrent calls

---

## 📞 Escalation Path

### When Issues Occur:

**Step 1: Identify Location**
Run Path Analysis to see where latency spike occurs

**Step 2: Take Action**

| Location | Action | Contact |
|----------|--------|---------|
| ISP Lines | Failover + Call ISP | ISP Support |
| Secondary LB | Check config + logs | IT Team |
| Between LBs | Check cable/switch | IT Team |
| Primary LB | Check config + QoS | IT Team |
| Access Points | Check per floor | IT Team |

---

## 🎉 Expected Performance

With proper configuration:

### Good Metrics:
- **Secondary LB latency**: 2-5ms
- **Primary LB latency**: 2-5ms
- **Between LBs**: 1-3ms
- **ISP path**: 30-50ms (Egypt to Europe)
- **Total end-to-end**: < 60ms

### Call Quality:
- **Jitter**: < 20ms (excellent)
- **Packet Loss**: < 1% (excellent)
- **MOS Score**: 4.0-4.5 (excellent)

---

**Your two-tier load balancer setup is enterprise-grade! With proper configuration, you should have excellent call quality and automatic failover.** 🚀

