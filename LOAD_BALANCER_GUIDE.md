# 🔧 Load Balancer Configuration Guide

## Overview
This guide helps you configure your load balancer for optimal VoIP call quality based on real-time network metrics.

---

## 🎯 Your Situation

- **Location**: Alexandria, Egypt
- **Bandwidth**: 100 Mbps down / 7 Mbps up
- **Routers**: 5 (across 3 floors)
- **Use Case**: Customer service with VoIP calls (Zoho Voice, zdialer)
- **Problem**: Call quality issues due to jitter and packet loss

---

## 📊 VoIP Requirements

### Bandwidth Per Call
- **G.711 codec**: ~87 Kbps per call (typical)
- **G.729 codec**: ~31 Kbps per call (compressed)

### Your Capacity
With 7 Mbps upload (56 Mbps):
- **G.711**: ~640 concurrent calls (theoretical)
- **G.729**: ~1,800 concurrent calls (theoretical)
- **Realistic**: 200-300 concurrent calls (accounting for overhead)

**Conclusion**: Bandwidth is NOT your problem. Jitter and routing are.

---

## 🔍 What Causes Call Quality Issues

### 1. Jitter (Primary Culprit)
- **Definition**: Variation in packet arrival time
- **Effect**: Choppy audio, robotic voice
- **Threshold**: > 30ms = noticeable issues

### 2. Packet Loss
- **Definition**: Dropped packets
- **Effect**: Audio cuts out, missed words
- **Threshold**: > 2% = unacceptable

### 3. Latency
- **Definition**: Round-trip delay
- **Effect**: Conversation overlap, delays
- **Threshold**: > 150ms = noticeable

---

## 🏗️ Load Balancer Architecture

### Current Setup (Assumed)
```
Internet (5 ISP Lines)
         ↓
   Load Balancer
         ↓
   Internal Network
         ↓
   3 Floors / 5 Routers
         ↓
   VoIP Clients
```

### Recommended Setup
```
Internet (5 ISP Lines)
         ↓
   Load Balancer (with health checks)
         ├─→ VoIP Traffic Pool (best lines)
         ├─→ General Traffic Pool (all healthy lines)
         └─→ Backup Pool (warning lines)
         ↓
   Internal Network (QoS enabled)
         ↓
   VoIP Clients
```

---

## ⚙️ Configuration by Platform

### Option 1: pfSense (Recommended)

#### Step 1: Create Gateway Groups

**Navigate to**: System → Routing → Gateway Groups

**Group 1: VoIP_Primary**
```
Name: VoIP_Primary
Description: Best lines for VoIP (low jitter)

Gateways:
- Tier 1: ISP1_GW (if healthy)
- Tier 1: ISP2_GW (if healthy)
- Tier 2: ISP3_GW (if healthy - backup)

Trigger Level: Packet Loss or High Latency
```

**Group 2: VoIP_Backup**
```
Name: VoIP_Backup
Description: Backup lines for VoIP

Gateways:
- Tier 1: ISP4_GW (if healthy)
- Tier 1: ISP5_GW (if healthy)

Trigger Level: Packet Loss or High Latency
```

**Group 3: General_Traffic**
```
Name: General_Traffic
Description: All healthy lines

Gateways:
- Tier 1: All ISPs (if healthy)

Load Balance: Yes
Weight: Equal
```

#### Step 2: Configure Health Checks

**Navigate to**: System → Routing → Gateways

**For each gateway, set**:
```
Monitor IP: 8.8.8.8 (or 1.1.1.1)
Alert Interval: 10 seconds
Probe Interval: 1 second
Loss Interval: 5 seconds

Latency Thresholds:
- High: 100ms
- Low: 50ms

Packet Loss Thresholds:
- High: 2%
- Low: 1%

Data Payload: 10 packets
```

#### Step 3: Create Firewall Rules

**Navigate to**: Firewall → Rules → LAN

**Rule 1: Route VoIP to Best Lines**
```
Action: Pass
Protocol: UDP
Source: VoIP_Subnet (or any)
Destination: any
Destination Port: 5060-5061, 10000-20000

Advanced Options:
→ Gateway: VoIP_Primary
→ Description: Route VoIP through best ISP lines
```

**Rule 2: General Traffic**
```
Action: Pass
Protocol: any
Source: any
Destination: any

Advanced Options:
→ Gateway: General_Traffic
→ Description: Balance all other traffic
```

#### Step 4: QoS Configuration

**Navigate to**: Firewall → Traffic Shaper → Limiters

**Create Limiter: VoIP_Priority**
```
Bandwidth: 100% (unlimited)
Mask: None
Queue Management: CoDel (recommended for VoIP)
Description: Priority for VoIP traffic
```

**Navigate to**: Firewall → Rules → Floating

**Create Floating Rule**:
```
Action: Match
Quick: Yes
Interface: WAN
Protocol: UDP
Destination Port: 5060-5061, 10000-20000

Advanced Options:
→ In/Out: out
→ Set Priority: 7 (highest)
→ Set Queue: VoIP_Priority
```

---

### Option 2: MikroTik RouterOS

#### Step 1: Create Mangle Rules

```bash
/ip firewall mangle

# Mark VoIP connections
add chain=prerouting protocol=udp dst-port=5060-5061 \
    action=mark-connection new-connection-mark=voip-conn \
    comment="Mark SIP connections"

add chain=prerouting connection-mark=voip-conn \
    action=mark-packet new-packet-mark=voip-packet

add chain=prerouting protocol=udp dst-port=10000-20000 \
    action=mark-connection new-connection-mark=voip-conn \
    comment="Mark RTP connections"

add chain=prerouting connection-mark=voip-conn \
    action=mark-packet new-packet-mark=voip-packet

# Mark VoIP routing
add chain=prerouting connection-mark=voip-conn \
    action=mark-routing new-routing-mark=voip-route \
    comment="Route VoIP through best line"
```

#### Step 2: Create Routes

```bash
/ip route

# Primary VoIP route (use your best ISP gateway)
add dst-address=0.0.0.0/0 gateway=ISP1_GATEWAY \
    routing-mark=voip-route distance=1 \
    check-gateway=ping comment="VoIP Primary Route"

# Backup VoIP route
add dst-address=0.0.0.0/0 gateway=ISP2_GATEWAY \
    routing-mark=voip-route distance=2 \
    check-gateway=ping comment="VoIP Backup Route"

# Default routes (round-robin for general traffic)
add dst-address=0.0.0.0/0 gateway=ISP1_GATEWAY \
    distance=1 check-gateway=ping

add dst-address=0.0.0.0/0 gateway=ISP2_GATEWAY \
    distance=1 check-gateway=ping

add dst-address=0.0.0.0/0 gateway=ISP3_GATEWAY \
    distance=1 check-gateway=ping
```

#### Step 3: QoS Queue

```bash
/queue tree

# Priority queue for VoIP
add name=voip-queue parent=global packet-mark=voip-packet \
    priority=1 queue=pcq-upload-default \
    comment="VoIP Priority Queue"
```

#### Step 4: Health Checks

```bash
/tool netwatch

# Monitor primary VoIP gateway
add host=ISP1_GATEWAY interval=5s timeout=2s \
    up-script="/ip route enable [find comment=\"VoIP Primary Route\"]" \
    down-script="/ip route disable [find comment=\"VoIP Primary Route\"]" \
    comment="Check ISP1"

# Monitor backup VoIP gateway
add host=ISP2_GATEWAY interval=5s timeout=2s \
    up-script="/ip route enable [find comment=\"VoIP Backup Route\"]" \
    down-script="/ip route disable [find comment=\"VoIP Backup Route\"]" \
    comment="Check ISP2"
```

---

### Option 3: Cisco IOS

#### Step 1: Configure Track Objects

```cisco
! Track primary ISP
track 1 ip sla 1 reachability
delay down 10 up 5

! Track backup ISP
track 2 ip sla 2 reachability
delay down 10 up 5

! Configure SLA monitoring
ip sla 1
 icmp-echo 8.8.8.8 source-interface GigabitEthernet0/0
 frequency 5
 timeout 2000
 threshold 100

ip sla 2
 icmp-echo 8.8.8.8 source-interface GigabitEthernet0/1
 frequency 5
 timeout 2000
 threshold 100

ip sla schedule 1 life forever start-time now
ip sla schedule 2 life forever start-time now
```

#### Step 2: Policy-Based Routing for VoIP

```cisco
! Create ACL for VoIP traffic
ip access-list extended VOIP-TRAFFIC
 permit udp any any range 5060 5061
 permit udp any any range 10000 20000

! Create route-map
route-map VOIP-ROUTE permit 10
 match ip address VOIP-TRAFFIC
 set ip next-hop verify-availability ISP1_GATEWAY 1 track 1
 set ip next-hop verify-availability ISP2_GATEWAY 2 track 2

! Apply to interface
interface GigabitEthernet0/2
 ip policy route-map VOIP-ROUTE
```

#### Step 3: QoS Configuration

```cisco
! Create class-map for VoIP
class-map match-all VOIP-CLASS
 match access-group name VOIP-TRAFFIC

! Create policy-map
policy-map VOIP-POLICY
 class VOIP-CLASS
  priority percent 50
  set dscp ef
 class class-default
  fair-queue

! Apply policy
interface GigabitEthernet0/0
 service-policy output VOIP-POLICY
```

---

### Option 4: Ubiquiti EdgeRouter

#### Step 1: Configure Load Balance Groups

```bash
configure

# Create load balance group for general traffic
set load-balance group LB_GENERAL interface eth0 route-test type ping \
    target 8.8.8.8
set load-balance group LB_GENERAL interface eth1 route-test type ping \
    target 8.8.8.8
set load-balance group LB_GENERAL interface eth2 route-test type ping \
    target 8.8.8.8

# Set health check parameters
set load-balance group LB_GENERAL interface eth0 route-test interval 5
set load-balance group LB_GENERAL interface eth0 route-test failure-count 3
```

#### Step 2: Policy-Based Routing for VoIP

```bash
# Create policy route for VoIP
set firewall modify VOIP-ROUTE rule 10 description "VoIP to best line"
set firewall modify VOIP-ROUTE rule 10 protocol udp
set firewall modify VOIP-ROUTE rule 10 destination port 5060-5061,10000-20000
set firewall modify VOIP-ROUTE rule 10 modify table 1

# Create routing table for VoIP
set protocols static table 1 route 0.0.0.0/0 next-hop ISP1_GATEWAY

# Apply to LAN interface
set interfaces ethernet eth3 firewall in modify VOIP-ROUTE
```

#### Step 3: QoS

```bash
# Create traffic policy for VoIP
set traffic-policy shaper VOIP-SHAPER bandwidth 10mbit
set traffic-policy shaper VOIP-SHAPER class 10 match voip-traffic \
    ip dscp ef
set traffic-policy shaper VOIP-SHAPER class 10 priority 7

# Apply policy
set interfaces ethernet eth0 traffic-policy out VOIP-SHAPER
```

---

## 🔄 Integration with Monitoring System

### Automated Configuration Updates

Use the monitoring system's recommendations to update your load balancer:

1. **Run monitoring**:
```bash
python3 quick_test.py
```

2. **Get recommendations**:
- ⛔ Disable: ISPs showing as CRITICAL
- ✅ Use: ISPs showing as HEALTHY with lowest jitter
- ⚠️ Backup: ISPs showing as WARNING

3. **Update load balancer**:
- Disable gateways for CRITICAL ISPs
- Set HEALTHY ISPs with lowest jitter as Tier 1
- Set WARNING ISPs as Tier 2 (backup)

### Example Workflow

**Morning Check**:
```bash
python3 quick_test.py
```

**Output shows**:
```
✅ ISP1 (WE): Jitter 12ms - HEALTHY
⚠️  ISP2 (Vodafone): Jitter 35ms - WARNING
🚨 ISP3 (Orange): Jitter 78ms - CRITICAL
✅ ISP4 (Etisalat): Jitter 18ms - HEALTHY
✅ ISP5 (Noor): Jitter 15ms - HEALTHY
```

**Actions**:
1. **Disable ISP3** in load balancer (CRITICAL)
2. **Set VoIP Primary**: ISP5, ISP4, ISP1 (in order of jitter)
3. **Set VoIP Backup**: ISP2
4. **Notify team**: ISP3 has issues, contact provider

---

## 📈 Performance Tuning

### Monitoring Intervals

**For Health Checks**:
- **Probe Interval**: 5 seconds (balance between responsiveness and overhead)
- **Failure Count**: 3 consecutive failures (avoid flapping)
- **Recovery Count**: 3 consecutive successes

**For Route Changes**:
- **Delay Down**: 10 seconds (quick failover)
- **Delay Up**: 30 seconds (prevent flapping)

### Buffer Sizes

For VoIP quality, adjust buffer sizes:

**pfSense**:
```
System → Advanced → Networking
TCP Send Space: 65535
TCP Receive Space: 65535
UDP Checksum Offloading: Disable (for VoIP)
```

**MikroTik**:
```bash
/queue tree
set [find name=voip-queue] max-limit=10M burst-limit=0 \
    burst-threshold=0 burst-time=0s
```

---

## 🎯 Egyptian ISP-Specific Tips

### Common ISPs in Alexandria

#### 1. WE (Te Data)
- **Pros**: Most stable, best infrastructure
- **Cons**: Can have congestion during peak hours (8 PM - 12 AM)
- **Best for**: Primary VoIP line
- **Tip**: Ask for "Business Premium" for better routing

#### 2. Vodafone Egypt
- **Pros**: Good mobile network, decent landline
- **Cons**: Variable quality, jitter can spike
- **Best for**: Backup line
- **Tip**: Request "QoS enabled" for business

#### 3. Orange Egypt
- **Pros**: Competitive pricing
- **Cons**: Less consistent than WE
- **Best for**: General traffic, not primary VoIP
- **Tip**: Monitor closely during business hours

#### 4. Etisalat Egypt
- **Pros**: Often good international routing
- **Cons**: Smaller coverage
- **Best for**: VoIP if testing shows good metrics
- **Tip**: Good for Europe/UAE calls

#### 5. Noor DSL
- **Pros**: Budget-friendly
- **Cons**: Can have capacity issues
- **Best for**: Backup only
- **Tip**: Use for non-critical traffic

### Peak Hours to Monitor
- **Morning**: 9 AM - 11 AM (business start)
- **Afternoon**: 2 PM - 4 PM (post-lunch)
- **Evening**: 8 PM - 12 AM (residential peak, affects quality)

---

## ✅ Verification Checklist

After configuration, verify:

- [ ] All ISP gateways are being monitored
- [ ] VoIP traffic is correctly identified (ports 5060-5061, 10000-20000)
- [ ] VoIP traffic routes through lowest-jitter lines
- [ ] Health checks trigger failover (test by unplugging cable)
- [ ] QoS is active (check with `show queue` or equivalent)
- [ ] Monitoring system shows accurate health status
- [ ] Make a test call and verify quality
- [ ] Document configuration for IT team

---

## 🚀 Quick Reference Commands

### Check Current Routes (Linux/Mac)
```bash
netstat -rn
traceroute 8.8.8.8
```

### Test Specific Gateway
```bash
ping -I eth0 8.8.8.8
```

### Check Firewall Rules
```bash
# pfSense
pfctl -sr

# MikroTik
/ip firewall filter print

# iptables
iptables -L -v -n
```

### Monitor Real-Time Traffic
```bash
# tcpdump for VoIP
tcpdump -i any 'udp port 5060 or (udp portrange 10000-20000)'

# Monitor specific ISP interface
tcpdump -i eth0 -n
```

---

## 📞 When to Contact ISP

Contact your ISP when monitoring shows:

1. **Consistent high jitter** (> 30ms) for > 1 hour
2. **Packet loss** > 2% sustained
3. **Latency spikes** > 150ms regularly
4. **Pattern issues** (same time every day)

**What to tell them**:
> "Our business monitoring shows your line (Gateway: X.X.X.X) has [metric] of [value] during [time period], affecting our VoIP quality. Can you investigate?"

**Data to provide**:
- Gateway IP
- Specific times of issues
- Jitter/loss percentages
- Traceroute results

---

## 🎉 Expected Results

After proper configuration:

- ✅ **VoIP calls** always use lowest-jitter lines
- ✅ **Automatic failover** when line quality degrades
- ✅ **No manual intervention** needed for routing
- ✅ **Better call quality** for customer service
- ✅ **Data-driven ISP discussions** with specific metrics

---

**Need help?** Refer to SETUP_GUIDE.md for monitoring system setup!

