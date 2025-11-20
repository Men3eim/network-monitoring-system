# 📡 Network Testing Documentation

## Overview

This document explains how the network testing system works, what metrics are measured, and the methodology behind the tests. The system is designed specifically for VoIP quality monitoring in a multi-ISP environment with load balancing.

---

## 🎯 Testing Objectives

The system tests your network to ensure:
1. **VoIP Call Quality**: Low jitter, packet loss, and latency for voice calls
2. **ISP Line Health**: Identify which ISP lines are performing well
3. **Load Balancer Performance**: Ensure load balancers are functioning correctly
4. **Network Stability**: Detect connectivity issues and failures
5. **Service Availability**: Verify VoIP services (Zoho Voice, zdialer) are reachable

---

## 📊 What Gets Tested

### 1. ISP Line Testing

Each configured router/ISP line is tested for:

#### **A. Speed Test (via speedtest-cli)**
- **Download Speed** (Mbps)
  - Measures: Maximum download bandwidth
  - Threshold: < 10 Mbps = Warning, < 3 Mbps = Critical
  - Method: Uses speedtest.net servers via Python `speedtest` module
  
- **Upload Speed** (Mbps)
  - Measures: Maximum upload bandwidth
  - Threshold: < 5 Mbps = Warning, < 1.5 Mbps = Critical
  - Method: Upload test to speedtest.net servers
  
- **Ping/Latency** (ms)
  - Measures: Round-trip time to speedtest server
  - Method: Calculated during speed test initialization

#### **B. Stability Test (via ping)**
- **Average Latency** (ms)
  - Measures: Mean round-trip time over multiple pings
  - Method: 10 pings to test servers (8.8.8.8, 1.1.1.1, 208.67.222.222)
  - Threshold: > 100ms = Warning, > 200ms = Critical
  
- **Jitter** (ms)
  - Measures: Variation in packet arrival times (critical for VoIP)
  - Calculation: Average absolute difference between consecutive ping latencies
  - Formula: `jitter = mean(|latency[i] - latency[i-1]|)` for i=1 to n
  - Threshold: > 30ms = Warning, > 60ms = Critical
  - **Why it matters**: High jitter causes choppy audio, robotic voice
  
- **Packet Loss** (%)
  - Measures: Percentage of packets that don't receive a response
  - Calculation: `(lost_packets / total_packets) * 100`
  - Threshold: > 2% = Warning, > 4% = Critical
  - **Why it matters**: Packet loss causes audio dropouts, missed words
  
- **Min/Max Latency** (ms)
  - Measures: Best and worst case latency
  - Used for: Understanding latency variance

#### **C. Health Status Determination**

Each ISP line is assigned a health status based on combined metrics:

**HEALTHY** (Green):
- Download ≥ 7 Mbps (70% of threshold)
- Upload ≥ 3.5 Mbps (70% of threshold)
- Jitter ≤ 30ms
- Packet Loss ≤ 2%
- Latency ≤ 100ms

**WARNING** (Yellow):
- Download < 7 Mbps OR
- Upload < 3.5 Mbps OR
- Jitter > 30ms OR
- Packet Loss > 2% OR
- Latency > 100ms

**CRITICAL** (Red):
- Download < 3 Mbps (30% of threshold) OR
- Upload < 1.5 Mbps (30% of threshold) OR
- Jitter > 60ms (2x threshold) OR
- Packet Loss > 4% (2x threshold) OR
- Speed test failed completely

---

### 2. Load Balancer Testing

The system tests both load balancers in your two-tier setup:

#### **Primary Load Balancer (10.10.10.1)**
- **Connectivity**: Ping tests to verify reachability
- **Latency**: Average response time
- **Packet Loss**: Percentage of failed pings
- **Jitter**: Variation in response times
- **Method**: 10 ping tests with 0.1s intervals

#### **Secondary Load Balancer (192.168.0.1)**
- Same metrics as primary
- Tests connection between secondary and primary LB

**Load Balancer Health Thresholds:**
- **Healthy**: Packet loss < 2%, Latency < 10ms, Jitter < 5ms
- **Warning**: Packet loss 2-5%, Latency 10-20ms, Jitter 5-10ms
- **Critical**: Packet loss > 5%, Latency > 20ms, Jitter > 10ms

---

### 3. VoIP Service Testing

Tests connectivity to VoIP service providers:

#### **Zoho Voice**
- **SIP Server**: sip.zoho.com
- **SIP Port**: 5060
- **Test Method**:
  1. DNS resolution time
  2. TCP connection test to SIP port
  3. Connection time measurement

#### **zdialer**
- **SIP Server**: sip.zdialer.com
- **SIP Port**: 5060
- **Test Method**: Same as Zoho Voice

**VoIP Service Status:**
- **HEALTHY**: Connection successful, DNS < 50ms, Connection < 100ms
- **CRITICAL**: Connection failed, DNS timeout, or connection timeout

---

### 4. Network Path Analysis

Advanced diagnostics test the complete network path:

#### **Traceroute Analysis**
- Tests path from each router to destination
- Identifies where latency occurs:
  - **Before Load Balancer**: Internal network issue
  - **At Load Balancer**: Load balancer bottleneck
  - **After Load Balancer**: ISP or external network issue

#### **Hop-by-Hop Latency**
- Measures latency at each network hop
- Identifies bottlenecks in the path

---

## 🔬 Testing Methodology

### Test Execution Flow

```
1. Load Configuration (config.json)
   ↓
2. For each enabled router:
   a. Route traffic through router (if possible)
   b. Run stability test (10 pings to test servers)
   c. Run speed test (download/upload)
   d. Calculate metrics (jitter, packet loss, latency)
   e. Determine health status
   ↓
3. Test load balancers:
   a. Ping primary LB (10.10.10.1)
   b. Ping secondary LB (192.168.0.1)
   c. Calculate metrics
   ↓
4. Test VoIP services:
   a. DNS lookup for each SIP server
   b. TCP connection test to SIP port
   c. Measure connection time
   ↓
5. Generate results and recommendations
```

### Test Servers Used

The system uses multiple test servers for redundancy:

1. **8.8.8.8** (Google DNS)
   - Purpose: Primary stability testing
   - Why: Reliable, globally distributed

2. **1.1.1.1** (Cloudflare DNS)
   - Purpose: Secondary stability testing
   - Why: Fast, reliable alternative

3. **208.67.222.222** (OpenDNS)
   - Purpose: Tertiary stability testing
   - Why: Additional redundancy

4. **Speedtest.net Servers**
   - Purpose: Bandwidth measurement
   - Selection: Automatically selects best server based on location

---

## 📈 Metrics Calculation Details

### Jitter Calculation

Jitter is the most critical metric for VoIP quality. It measures the variation in packet arrival times.

**Formula:**
```
jitter = mean(|latency[i] - latency[i-1]|) for i = 1 to n
```

**Example:**
- Ping 1: 20ms
- Ping 2: 25ms → difference: |25-20| = 5ms
- Ping 3: 22ms → difference: |22-25| = 3ms
- Ping 4: 28ms → difference: |28-22| = 6ms
- Jitter = (5 + 3 + 6) / 3 = 4.67ms

**Why it matters:**
- Low jitter (< 30ms): Smooth audio
- High jitter (> 30ms): Choppy, robotic audio
- Very high jitter (> 60ms): Unusable for calls

### Packet Loss Calculation

**Formula:**
```
packet_loss_percentage = (lost_packets / total_packets) * 100
```

**Example:**
- 10 pings sent
- 2 pings failed (no response)
- Packet loss = (2/10) * 100 = 20%

**Impact:**
- 0-1%: Excellent, imperceptible
- 1-2%: Good, minor issues
- 2-5%: Noticeable audio dropouts
- > 5%: Severe quality degradation

### Latency Calculation

**Average Latency:**
```
avg_latency = sum(all_latencies) / count(successful_pings)
```

**Min/Max Latency:**
- Min: Lowest recorded latency
- Max: Highest recorded latency
- Range: Max - Min (indicates stability)

---

## ⚙️ Configuration-Based Testing

### Test Intervals

Configured in `config.json`:

- **Monitoring Interval**: 5 seconds (default)
  - How often stability tests run
  - Location: `monitoring.ping_interval`

- **Speed Test Interval**: 15 minutes (default)
  - How often full speed tests run
  - Location: `speed_test.interval_minutes`

### Thresholds

All thresholds are configurable in `config.json`:

```json
{
  "monitoring": {
    "jitter_threshold": 30,        // ms
    "packet_loss_threshold": 2,    // %
    "latency_threshold": 100        // ms
  },
  "speed_test": {
    "download_threshold_mbps": 10,  // Mbps
    "upload_threshold_mbps": 5     // Mbps
  }
}
```

---

## 🎯 Testing Modes

### 1. Real-Time Monitoring Mode

**File**: `network_monitor.py`

**What it does:**
- Continuously tests all ISP lines every 5 seconds
- Tests VoIP services
- Displays live dashboard
- Generates alerts for critical issues

**Use case**: Ongoing monitoring, troubleshooting

### 2. Speed Test Mode

**File**: `speed_test.py`

**What it does:**
- Runs comprehensive speed and stability tests
- Tests all enabled routers
- Saves results to JSON
- Optionally exports to Google Sheets

**Use case**: Scheduled testing, before/after comparisons

### 3. Advanced Diagnostics Mode

**File**: `advanced_diagnostics.py`

**What it does:**
- Performs traceroute analysis
- Tests load balancer health
- Analyzes network path
- Identifies problem locations

**Use case**: Deep troubleshooting, identifying bottlenecks

### 4. Web Dashboard Mode

**File**: `web_dashboard.py`

**What it does:**
- Provides web interface (http://localhost:5000)
- Real-time status updates
- Historical data visualization
- Report generation

**Use case**: User-friendly monitoring, sharing with team

---

## 📋 Test Data Structure

### ISP Line Test Result

```json
{
  "router_id": "router-1",
  "router_name": "WAN - Primary ISP",
  "isp": "WAN Primary",
  "floor": 1,
  "ip": "192.168.0.116",
  "gateway": "192.168.0.1",
  "test_timestamp": "2024-11-14T20:09:42",
  "test_duration_seconds": 45.2,
  "speed_test": {
    "download_mbps": 85.3,
    "upload_mbps": 6.8,
    "ping_ms": 12.5,
    "server_name": "Cairo Server",
    "isp": "WAN Primary"
  },
  "stability": {
    "avg_latency_ms": 15.2,
    "min_latency_ms": 12.1,
    "max_latency_ms": 18.5,
    "jitter_ms": 2.3,
    "packet_loss_pct": 0.0,
    "packets_sent": 10,
    "packets_received": 10
  },
  "health_status": "HEALTHY",
  "success": true
}
```

### Load Balancer Test Result

```json
{
  "load_balancer": {
    "architecture": "two-tier",
    "primary": {
      "ip": "10.10.10.1",
      "packet_loss": 0.0,
      "avg_latency": 2.5,
      "jitter": 0.8,
      "health": "healthy"
    },
    "secondary": {
      "ip": "192.168.0.1",
      "packet_loss": 0.0,
      "avg_latency": 3.1,
      "jitter": 1.2,
      "health": "healthy"
    }
  }
}
```

### VoIP Service Test Result

```json
{
  "voip_services": {
    "zoho_voice": {
      "service": "zoho_voice",
      "server": "sip.zoho.com",
      "ip": "104.16.123.45",
      "dns_time": 12.3,
      "connection_time": 45.6,
      "reachable": true,
      "status": "HEALTHY"
    }
  }
}
```

---

## 🔍 How Tests Are Performed

### Stability Test (Ping Test)

1. **Setup**: Configure routing to use specific router/ISP
2. **Execution**: Send 10 ICMP ping packets to test server
3. **Timing**: 0.2 second delay between pings
4. **Timeout**: 2 seconds per ping
5. **Collection**: Record latency for each successful ping
6. **Calculation**: 
   - Average latency from all successful pings
   - Jitter from consecutive ping differences
   - Packet loss from failed pings

### Speed Test

1. **Setup**: Configure routing to use specific router/ISP
2. **Server Selection**: Automatically find best speedtest.net server
3. **Download Test**: Measure maximum download bandwidth
4. **Upload Test**: Measure maximum upload bandwidth
5. **Duration**: Typically 30-60 seconds per test
6. **Results**: Download/upload speeds in Mbps, ping time

### Load Balancer Test

1. **Method**: Ping test to load balancer IP
2. **Count**: 10 pings per load balancer
3. **Interval**: 0.1 seconds between pings
4. **Metrics**: Latency, packet loss, jitter
5. **Analysis**: Determine if LB is bottleneck

### VoIP Service Test

1. **DNS Resolution**: Look up SIP server hostname
2. **Connection Test**: Attempt TCP connection to SIP port (5060)
3. **Timing**: Measure DNS lookup time and connection time
4. **Result**: Success/failure, timing metrics

---

## 📊 Report Generation

### Snapshot System

The system can save "snapshots" of network state:

1. **Before Snapshot**: Network state before changes
2. **After Snapshot**: Network state after changes
3. **Comparison**: Generate PDF report comparing before/after

### Report Contents

1. **Executive Summary**
   - Overall performance changes
   - Key improvements/degradations
   - Health status summary

2. **Network Health Overview**
   - Pie charts showing health distribution
   - Before vs After comparison

3. **Detailed Metrics**
   - ISP line comparison tables
   - Jitter, latency, packet loss charts
   - Load balancer performance

4. **Recommendations**
   - Which ISP lines to disable
   - Which lines to prioritize for VoIP
   - Load balancer configuration suggestions

---

## 🎓 Understanding Test Results

### What Good Results Look Like

**HEALTHY ISP Line:**
- Download: > 10 Mbps
- Upload: > 5 Mbps
- Jitter: < 30ms (ideally < 10ms)
- Packet Loss: < 1%
- Latency: < 50ms (ideally < 30ms)

**HEALTHY Load Balancer:**
- Latency: < 5ms
- Packet Loss: 0%
- Jitter: < 2ms

**HEALTHY VoIP Service:**
- DNS Time: < 50ms
- Connection Time: < 100ms
- Status: Reachable

### What Bad Results Mean

**High Jitter (> 30ms):**
- **Cause**: Network congestion, routing issues, ISP problems
- **Impact**: Choppy audio, robotic voice
- **Action**: Contact ISP, disable line for VoIP, check routing

**High Packet Loss (> 2%):**
- **Cause**: Network congestion, hardware failure, ISP issues
- **Impact**: Audio dropouts, missed words
- **Action**: Check cables, contact ISP, failover to backup line

**High Latency (> 100ms):**
- **Cause**: Long routing path, ISP issues, congestion
- **Impact**: Conversation delays, overlap
- **Action**: Check routing, contact ISP, optimize path

**Slow Speed (< thresholds):**
- **Cause**: ISP throttling, congestion, hardware issues
- **Impact**: Poor call quality, dropped calls
- **Action**: Contact ISP, check hardware, verify configuration

---

## 🔧 Technical Implementation

### Dependencies

- **ping3**: ICMP ping functionality
- **speedtest-cli**: Bandwidth testing
- **psutil**: System resource monitoring
- **matplotlib**: Chart generation
- **reportlab**: PDF report generation
- **flask**: Web dashboard
- **colorama**: Terminal colors
- **tabulate**: Formatted tables

### Network Routing

The system tests each ISP line by:
1. Configuring routing rules (if possible)
2. Running tests through that specific route
3. Measuring metrics
4. Restoring default routing

**Note**: On some systems, routing changes may require administrator privileges.

### Async Testing

The monitoring system uses Python `asyncio` for:
- Concurrent testing of multiple ISP lines
- Non-blocking ping operations
- Efficient resource usage

---

## 📝 Best Practices

### When to Run Tests

1. **Before Making Changes**: Take a "before" snapshot
2. **After Making Changes**: Take an "after" snapshot
3. **Regular Monitoring**: Run continuous monitoring during business hours
4. **Troubleshooting**: Run advanced diagnostics when issues occur
5. **Scheduled Testing**: Run speed tests every 15-30 minutes

### Interpreting Results

1. **Look for Patterns**: Consistent issues indicate real problems
2. **Compare ISPs**: Identify which lines perform best
3. **Check Load Balancer**: High latency at LB indicates bottleneck
4. **Monitor Trends**: Track improvements/degradations over time
5. **Use Recommendations**: System provides actionable suggestions

### Taking Action

1. **Critical Issues**: Disable problematic ISP lines immediately
2. **Warning Issues**: Monitor closely, prepare for failover
3. **Healthy Lines**: Prioritize for VoIP traffic
4. **Load Balancer Issues**: Check configuration, optimize rules
5. **VoIP Service Issues**: Contact service provider

---

## 🚨 Alerts and Notifications

The system generates alerts for:

- **Critical Health Status**: ISP line marked as CRITICAL
- **High Packet Loss**: > 2% packet loss
- **High Jitter**: > 30ms jitter
- **High Latency**: > 100ms latency
- **VoIP Service Failure**: Cannot connect to SIP server
- **Load Balancer Issues**: High latency or packet loss at LB

---

## 📚 Additional Resources

- **NETWORK_ARCHITECTURE.md**: Your network setup details
- **LOAD_BALANCER_GUIDE.md**: Load balancer configuration
- **TROUBLESHOOTING_GUIDE.md**: Problem-solving guide
- **REPORTING_GUIDE.md**: How to generate reports

---

## 🔄 Continuous Improvement

The testing system is designed to:
- Learn from historical data
- Adapt thresholds based on your network
- Provide actionable recommendations
- Track improvements over time

---

**Last Updated**: November 2024  
**Version**: 1.0  
**Maintained By**: Network Monitoring System

