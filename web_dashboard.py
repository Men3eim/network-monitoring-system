#!/usr/bin/env python3
"""
Real-time Web Dashboard for Network Monitoring
Access at http://localhost:5000
"""

from flask import Flask, render_template, jsonify, request
import json
import asyncio
from datetime import datetime
import threading
import os
import sys

# Import the monitoring system
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from network_monitor import NetworkMonitoringSystem
from network_discovery import NetworkDiscovery
from advanced_diagnostics import ComprehensiveDiagnostics
from report_generator import NetworkReportGenerator

app = Flask(__name__)

# Global state
monitoring_data = {
    'isp_results': [],
    'voip_results': {},
    'last_update': None,
    'alerts': [],
    'test_count': 0
}

monitor = None


def run_monitoring_loop():
    """Background thread for monitoring"""
    global monitor, monitoring_data
    
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    monitor = NetworkMonitoringSystem(config_file)
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    async def monitoring_task():
        while True:
            try:
                # Test all ISP lines
                tasks = [m.run_tests() for m in monitor.isp_monitors]
                await asyncio.gather(*tasks)
                
                # Test VoIP services
                voip_results = await monitor.voip_tester.test_all_services()
                
                # Get summaries
                isp_results = [m.get_summary() for m in monitor.isp_monitors]
                
                # Calculate alerts
                alerts = []
                for result in isp_results:
                    if result['health'] == 'CRITICAL':
                        if result['avg_packet_loss'] > 2:
                            alerts.append({
                                'type': 'packet_loss',
                                'severity': 'critical',
                                'message': f"{result['isp']} ({result['router_name']}): HIGH PACKET LOSS {result['avg_packet_loss']:.1f}%"
                            })
                        if result['avg_jitter'] > 30:
                            alerts.append({
                                'type': 'jitter',
                                'severity': 'critical',
                                'message': f"{result['isp']} ({result['router_name']}): HIGH JITTER {result['avg_jitter']:.1f}ms"
                            })
                
                for service_name, result in voip_results.items():
                    if result['status'] == 'CRITICAL':
                        alerts.append({
                            'type': 'voip',
                            'severity': 'critical',
                            'message': f"{service_name.upper()}: CONNECTION FAILED"
                        })
                
                # Update global state
                monitoring_data['isp_results'] = isp_results
                monitoring_data['voip_results'] = voip_results
                monitoring_data['last_update'] = datetime.now().isoformat()
                monitoring_data['alerts'] = alerts
                monitoring_data['test_count'] += 1
                
                await asyncio.sleep(monitor.config['monitoring']['ping_interval'])
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                await asyncio.sleep(5)
    
    loop.run_until_complete(monitoring_task())


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """API endpoint for current status"""
    return jsonify(monitoring_data)


@app.route('/api/detailed')
def get_detailed():
    """Get detailed per-server metrics"""
    if not monitor:
        return jsonify({'error': 'Monitor not initialized'})
    
    detailed_data = []
    for isp_monitor in monitor.isp_monitors:
        router_data = {
            'router': isp_monitor.config,
            'servers': {}
        }
        
        for server, metrics in isp_monitor.metrics.items():
            router_data['servers'][server] = {
                'latencies': list(metrics.latencies),
                'min_latency': metrics.min_latency if metrics.min_latency != float('inf') else 0,
                'max_latency': metrics.max_latency,
                'avg_latency': metrics.avg_latency,
                'jitter': metrics.last_jitter,
                'packet_loss': metrics.get_packet_loss_percentage(),
                'total_packets': metrics.total_packets,
                'lost_packets': metrics.packet_loss
            }
        
        detailed_data.append(router_data)
    
    return jsonify(detailed_data)


@app.route('/api/recommendations')
def get_recommendations():
    """Get load balancer recommendations"""
    isp_results = monitoring_data['isp_results']
    
    healthy_isps = [r for r in isp_results if r['health'] == 'HEALTHY']
    warning_isps = [r for r in isp_results if r['health'] == 'WARNING']
    critical_isps = [r for r in isp_results if r['health'] == 'CRITICAL']
    
    # Sort healthy ISPs by jitter (best for VoIP)
    healthy_isps.sort(key=lambda x: x['avg_jitter'])
    
    return jsonify({
        'disable': critical_isps,
        'recommended': healthy_isps[:3],
        'caution': warning_isps
    })


@app.route('/api/network/discover')
def discover_network():
    """Discover network changes"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    discovery = NetworkDiscovery(config_file)
    summary = discovery.get_network_summary()
    return jsonify(summary)


@app.route('/api/network/changes')
def check_network_changes():
    """Check for network configuration changes"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    discovery = NetworkDiscovery(config_file)
    changes = discovery.detect_changes()
    return jsonify({'changes': changes, 'timestamp': datetime.now().isoformat()})


@app.route('/api/diagnostics/advanced')
def run_advanced_diagnostics():
    """Run advanced path diagnostics"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    diagnostics = ComprehensiveDiagnostics(config_file)
    
    # Run async code synchronously
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        report = loop.run_until_complete(diagnostics.run_complete_diagnostic())
        return jsonify(report)
    finally:
        loop.close()


# Report Generation Routes
report_generator = NetworkReportGenerator()


@app.route('/api/report/save-snapshot', methods=['POST'])
def save_snapshot():
    """Save current network state as snapshot"""
    try:
        label = request.json.get('label', 'manual_snapshot')
        data = monitoring_data
        
        filename = report_generator.save_snapshot(data, label)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'label': label,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/report/list-snapshots')
def list_snapshots():
    """List all available snapshots"""
    snapshots = report_generator.list_snapshots()
    return jsonify({'snapshots': snapshots})


@app.route('/api/report/generate', methods=['POST'])
def generate_report():
    """Generate PDF report"""
    try:
        before_file = request.json.get('before')
        after_file = request.json.get('after')
        
        if not before_file or not after_file:
            return jsonify({'success': False, 'error': 'Missing before/after snapshots'}), 400
        
        pdf_file = report_generator.generate_pdf_report(before_file, after_file)
        
        return jsonify({
            'success': True,
            'pdf_file': pdf_file,
            'download_url': f'/download/{os.path.basename(pdf_file)}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/download/<filename>')
def download_report(filename):
    """Download generated report"""
    from flask import send_file
    filepath = os.path.join(report_generator.data_dir, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True, download_name=filename)
    return "File not found", 404


def create_html_template():
    """Create HTML template for dashboard"""
    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    os.makedirs(template_dir, exist_ok=True)
    
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Network Monitoring Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1600px;
            margin: 0 auto;
        }
        
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        .tab-button {
            background: white;
            border: none;
            padding: 15px 30px;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        
        .tab-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(0,0,0,0.15);
        }
        
        .tab-button.active {
            background: #667eea;
            color: white;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 20px;
        }
        
        h1 {
            color: #333;
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .update-time {
            color: #666;
            font-size: 0.9em;
        }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .card {
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .card h2 {
            color: #333;
            margin-bottom: 15px;
            font-size: 1.3em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        .status-healthy {
            color: #10b981;
            font-weight: bold;
        }
        
        .status-warning {
            color: #f59e0b;
            font-weight: bold;
        }
        
        .status-critical {
            color: #ef4444;
            font-weight: bold;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #e5e7eb;
        }
        
        .metric:last-child {
            border-bottom: none;
        }
        
        .metric-label {
            color: #666;
            font-weight: 500;
        }
        
        .metric-value {
            color: #333;
            font-weight: bold;
        }
        
        .alert {
            background: #fee2e2;
            border-left: 4px solid #ef4444;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
        }
        
        .alert-critical {
            background: #fee2e2;
            border-color: #ef4444;
        }
        
        .alert-warning {
            background: #fef3c7;
            border-color: #f59e0b;
        }
        
        .recommendation {
            background: #f3f4f6;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 10px;
        }
        
        .recommendation h3 {
            font-size: 1em;
            margin-bottom: 10px;
            color: #333;
        }
        
        .router-item {
            background: white;
            padding: 10px;
            margin-bottom: 8px;
            border-radius: 5px;
            border-left: 3px solid #667eea;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        
        .refresh-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #10b981;
            border-radius: 50%;
            margin-left: 10px;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        
        .floor-badge {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.8em;
            margin-right: 8px;
        }
        
        .voip-status {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 15px;
            background: #f9fafb;
            border-radius: 8px;
            margin-bottom: 10px;
        }
        
        .voip-name {
            font-weight: bold;
            color: #333;
        }
        
        .voip-details {
            font-size: 0.9em;
            color: #666;
        }
        
        .advanced-metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .metric-box {
            background: #f9fafb;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        
        .metric-box h4 {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 8px;
        }
        
        .metric-box .value {
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }
        
        .server-test {
            background: white;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 10px;
            border-left: 3px solid #10b981;
        }
        
        .server-test.warning {
            border-left-color: #f59e0b;
        }
        
        .server-test.critical {
            border-left-color: #ef4444;
        }
        
        .server-name {
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }
        
        .mini-metrics {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }
        
        .mini-metric {
            display: flex;
            flex-direction: column;
        }
        
        .mini-metric-label {
            font-size: 0.75em;
            color: #666;
            text-transform: uppercase;
        }
        
        .mini-metric-value {
            font-size: 1em;
            font-weight: bold;
            color: #333;
        }
        
        .chart-container {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 15px;
            height: 250px;
        }
        
        .latency-bar {
            background: #e5e7eb;
            height: 20px;
            border-radius: 10px;
            position: relative;
            margin: 5px 0;
            overflow: hidden;
        }
        
        .latency-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #10b981, #f59e0b, #ef4444);
            border-radius: 10px;
            transition: width 0.3s;
        }
        
        .problem-indicator {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: bold;
            margin-left: 5px;
        }
        
        .problem-indicator.jitter {
            background: #fef3c7;
            color: #92400e;
        }
        
        .problem-indicator.loss {
            background: #fee2e2;
            color: #991b1b;
        }
        
        .problem-indicator.latency {
            background: #dbeafe;
            color: #1e40af;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌐 Network Monitoring Dashboard</h1>
            <p class="update-time">
                Last Update: <span id="lastUpdate">Loading...</span>
                <span class="refresh-indicator"></span>
            </p>
            <p class="update-time">Test Cycles: <span id="testCount">0</span></p>
        </div>
        
        <div class="tabs">
            <button class="tab-button active" onclick="switchTab('overview')">📊 Overview</button>
            <button class="tab-button" onclick="switchTab('detailed')">🔍 Detailed Analysis</button>
            <button class="tab-button" onclick="switchTab('diagnostics')">🩺 Diagnostics</button>
            <button class="tab-button" onclick="switchTab('pathanalysis')">🔬 Path Analysis</button>
            <button class="tab-button" onclick="switchTab('reports')">📄 Reports</button>
            <button class="tab-button" onclick="switchTab('network')">🔄 Network Discovery</button>
        </div>
        
        <div id="alerts-section"></div>
        
        <div id="overview-tab" class="tab-content active">
        
        <div class="grid">
            <div class="card">
                <h2>📡 ISP Lines Status</h2>
                <div id="isp-status">
                    <div class="loading">Loading...</div>
                </div>
            </div>
            
            <div class="card">
                <h2>📞 VoIP Services</h2>
                <div id="voip-status">
                    <div class="loading">Loading...</div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>💡 Load Balancer Recommendations</h2>
            <div id="recommendations">
                <div class="loading">Loading...</div>
            </div>
        </div>
        </div>
        
        <div id="detailed-tab" class="tab-content">
            <div class="card">
                <h2>🔍 Detailed Per-Router Analysis</h2>
                <div id="detailed-analysis">
                    <div class="loading">Loading...</div>
                </div>
            </div>
        </div>
        
        <div id="diagnostics-tab" class="tab-content">
            <div class="card">
                <h2>🩺 Network Diagnostics</h2>
                <div id="diagnostics-info">
                    <div class="loading">Loading...</div>
                </div>
            </div>
        </div>
        
        <div id="pathanalysis-tab" class="tab-content">
            <div class="card">
                <h2>🔬 Advanced Path Analysis</h2>
                <p style="color: #666; margin-bottom: 15px;">
                    Traces the exact path: <strong>ISP → Load Balancer → Access Points</strong>
                    <br>Identifies if issues are BEFORE or AFTER the load balancer
                </p>
                <button onclick="runPathAnalysis()" style="background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; font-weight: bold; margin-bottom: 20px;">
                    🔬 Run Path Analysis
                </button>
                <div id="path-analysis-results">
                    <div class="loading">Click "Run Path Analysis" to trace network paths</div>
                </div>
            </div>
        </div>
        
        <div id="reports-tab" class="tab-content">
            <div class="card">
                <h2>📄 Comprehensive Reports</h2>
                <p style="color: #666; margin-bottom: 20px;">
                    Generate professional PDF reports with before/after comparisons, charts, and detailed analysis
                </p>
                
                <div style="background: #f3f4f6; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <h3 style="margin-bottom: 15px;">Step 1: Save Snapshots</h3>
                    <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 10px;">
                        <input type="text" id="snapshot-label" placeholder="Enter label (e.g., before_optimization)" 
                               style="flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 5px;">
                        <button onclick="saveSnapshot()" style="background: #10b981; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-weight: bold;">
                            💾 Save Current State
                        </button>
                    </div>
                    <div style="font-size: 0.9em; color: #666;">
                        💡 Tip: Save a "before" snapshot, make changes to your network, then save an "after" snapshot
                    </div>
                </div>
                
                <div style="background: #fff; padding: 20px; border: 2px solid #e5e7eb; border-radius: 8px; margin-bottom: 20px;">
                    <h3 style="margin-bottom: 15px;">Step 2: Generate Report</h3>
                    <div id="snapshots-list">
                        <div class="loading">Loading snapshots...</div>
                    </div>
                    <button onclick="generateReport()" id="generate-report-btn" style="background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; font-weight: bold; margin-top: 15px;" disabled>
                        📑 Generate PDF Report
                    </button>
                </div>
                
                <div id="report-status" style="margin-top: 20px;"></div>
            </div>
        </div>
        
        <div id="network-tab" class="tab-content">
            <div class="card">
                <h2>🔄 Network Auto-Discovery</h2>
                <p style="color: #666; margin-bottom: 15px;">
                    Automatically detects network changes, new routers, and IP address changes
                </p>
                <button onclick="runDiscovery()" style="background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; font-weight: bold; margin-bottom: 20px;">
                    🔍 Run Discovery Now
                </button>
                <div id="discovery-results">
                    <div class="loading">Click "Run Discovery Now" to scan your network</div>
                </div>
            </div>
            
            <div class="card" style="margin-top: 20px;">
                <h2>⚠️ Network Changes Monitor</h2>
                <p style="color: #666; margin-bottom: 15px;">
                    Monitors for IP changes and connectivity issues
                </p>
                <div id="network-changes">
                    <div class="loading">Checking for changes...</div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function switchTab(tabName) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            
            // Remove active class from all buttons
            document.querySelectorAll('.tab-button').forEach(btn => {
                btn.classList.remove('active');
            });
            
            // Show selected tab
            document.getElementById(tabName + '-tab').classList.add('active');
            event.target.classList.add('active');
        }
        
        function updateDashboard() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    // Update timestamp
                    if (data.last_update) {
                        const date = new Date(data.last_update);
                        document.getElementById('lastUpdate').textContent = date.toLocaleString();
                    }
                    document.getElementById('testCount').textContent = data.test_count;
                    
                    // Update alerts
                    const alertsSection = document.getElementById('alerts-section');
                    if (data.alerts && data.alerts.length > 0) {
                        alertsSection.innerHTML = '<div class="card">' +
                            '<h2>⚠️ Critical Alerts</h2>' +
                            data.alerts.map(alert => 
                                `<div class="alert alert-${alert.severity}">${alert.message}</div>`
                            ).join('') +
                            '</div>';
                    } else {
                        alertsSection.innerHTML = '';
                    }
                    
                    // Update ISP status
                    const ispStatus = document.getElementById('isp-status');
                    if (data.isp_results && data.isp_results.length > 0) {
                        ispStatus.innerHTML = data.isp_results.map(isp => `
                            <div class="router-item">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                                    <div>
                                        <span class="floor-badge">Floor ${isp.floor}</span>
                                        <strong>${isp.isp}</strong>
                                    </div>
                                    <span class="status-${isp.health.toLowerCase()}">${isp.health}</span>
                                </div>
                                <div style="font-size: 0.9em; color: #666;">
                                    ${isp.router_name}
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Latency</span>
                                    <span class="metric-value">${isp.avg_latency.toFixed(1)}ms</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Jitter</span>
                                    <span class="metric-value">${isp.avg_jitter.toFixed(1)}ms</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Packet Loss</span>
                                    <span class="metric-value">${isp.avg_packet_loss.toFixed(1)}%</span>
                                </div>
                            </div>
                        `).join('');
                    }
                    
                    // Update VoIP status
                    const voipStatus = document.getElementById('voip-status');
                    if (data.voip_results) {
                        const voipHtml = Object.entries(data.voip_results).map(([service, result]) => `
                            <div class="voip-status">
                                <div>
                                    <div class="voip-name">${service.toUpperCase()}</div>
                                    <div class="voip-details">${result.server}</div>
                                    ${result.dns_time ? `<div class="voip-details">DNS: ${result.dns_time}ms | Connect: ${result.connection_time}ms</div>` : ''}
                                </div>
                                <span class="status-${result.status.toLowerCase()}">${result.status}</span>
                            </div>
                        `).join('');
                        voipStatus.innerHTML = voipHtml || '<div class="loading">No data</div>';
                    }
                });
            
            fetch('/api/recommendations')
                .then(response => response.json())
                .then(data => {
                    const recommendations = document.getElementById('recommendations');
                    let html = '';
                    
                    if (data.disable && data.disable.length > 0) {
                        html += '<div class="recommendation">' +
                            '<h3>⛔ Disable These Lines:</h3>' +
                            data.disable.map(isp => 
                                `<div style="color: #ef4444; padding: 5px 0;">• ${isp.isp} (${isp.router_name})</div>`
                            ).join('') +
                            '</div>';
                    }
                    
                    if (data.recommended && data.recommended.length > 0) {
                        html += '<div class="recommendation">' +
                            '<h3>✅ Recommended for VoIP:</h3>' +
                            data.recommended.map((isp, i) => 
                                `<div style="color: #10b981; padding: 5px 0;">${i+1}. ${isp.isp} (${isp.router_name}) - Jitter: ${isp.avg_jitter.toFixed(1)}ms</div>`
                            ).join('') +
                            '</div>';
                    }
                    
                    if (data.caution && data.caution.length > 0) {
                        html += '<div class="recommendation">' +
                            '<h3>⚠️ Use with Caution:</h3>' +
                            data.caution.map(isp => 
                                `<div style="color: #f59e0b; padding: 5px 0;">• ${isp.isp} (${isp.router_name})</div>`
                            ).join('') +
                            '</div>';
                    }
                    
                    recommendations.innerHTML = html || '<div class="loading">No recommendations yet</div>';
                });
            
            // Update detailed analysis
            fetch('/api/detailed')
                .then(response => response.json())
                .then(data => {
                    const detailedDiv = document.getElementById('detailed-analysis');
                    
                    if (data.error) {
                        detailedDiv.innerHTML = '<div class="loading">Collecting data...</div>';
                        return;
                    }
                    
                    let html = '';
                    data.forEach(routerData => {
                        const router = routerData.router;
                        html += `<div class="card" style="margin-bottom: 20px;">
                            <h3>${router.name} - ${router.isp}</h3>
                            <p style="color: #666; font-size: 0.9em; margin-bottom: 15px;">
                                Floor ${router.floor} | IP: ${router.ip} | Gateway: ${router.gateway}
                            </p>
                            
                            <h4 style="margin-top: 15px; margin-bottom: 10px;">Test Server Results:</h4>`;
                        
                        for (const [server, metrics] of Object.entries(routerData.servers)) {
                            const avgLat = metrics.avg_latency;
                            const jitter = metrics.jitter;
                            const loss = metrics.packet_loss;
                            
                            let statusClass = '';
                            if (loss > 2 || jitter > 30 || avgLat > 100) statusClass = 'critical';
                            else if (loss > 1 || jitter > 15 || avgLat > 50) statusClass = 'warning';
                            
                            const problems = [];
                            if (jitter > 30) problems.push('<span class="problem-indicator jitter">HIGH JITTER</span>');
                            if (loss > 2) problems.push('<span class="problem-indicator loss">PACKET LOSS</span>');
                            if (avgLat > 100) problems.push('<span class="problem-indicator latency">HIGH LATENCY</span>');
                            
                            html += `<div class="server-test ${statusClass}">
                                <div class="server-name">📡 ${server} ${problems.join(' ')}</div>
                                <div class="mini-metrics">
                                    <div class="mini-metric">
                                        <span class="mini-metric-label">Avg Latency</span>
                                        <span class="mini-metric-value">${avgLat.toFixed(1)}ms</span>
                                    </div>
                                    <div class="mini-metric">
                                        <span class="mini-metric-label">Min/Max</span>
                                        <span class="mini-metric-value">${metrics.min_latency.toFixed(1)} / ${metrics.max_latency.toFixed(1)}ms</span>
                                    </div>
                                    <div class="mini-metric">
                                        <span class="mini-metric-label">Jitter</span>
                                        <span class="mini-metric-value">${jitter.toFixed(1)}ms</span>
                                    </div>
                                    <div class="mini-metric">
                                        <span class="mini-metric-label">Packet Loss</span>
                                        <span class="mini-metric-value">${loss.toFixed(1)}%</span>
                                    </div>
                                    <div class="mini-metric">
                                        <span class="mini-metric-label">Packets</span>
                                        <span class="mini-metric-value">${metrics.total_packets - metrics.lost_packets}/${metrics.total_packets}</span>
                                    </div>
                                </div>
                                
                                <div style="margin-top: 10px;">
                                    <div style="font-size: 0.8em; color: #666; margin-bottom: 3px;">Latency Range (0-150ms):</div>
                                    <div class="latency-bar">
                                        <div class="latency-bar-fill" style="width: ${Math.min((avgLat/150)*100, 100)}%"></div>
                                    </div>
                                </div>
                            </div>`;
                        }
                        
                        html += '</div>';
                    });
                    
                    detailedDiv.innerHTML = html;
                })
                .catch(err => console.error('Error fetching detailed data:', err));
            
            // Update diagnostics
            updateDiagnostics();
        }
        
        function updateDiagnostics() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    const diagDiv = document.getElementById('diagnostics-info');
                    
                    let html = '<div class="advanced-metrics">';
                    
                    // Overall statistics
                    if (data.isp_results && data.isp_results.length > 0) {
                        const allJitters = data.isp_results.map(r => r.avg_jitter);
                        const allLatencies = data.isp_results.map(r => r.avg_latency);
                        const allLoss = data.isp_results.map(r => r.avg_packet_loss);
                        
                        const avgJitter = allJitters.reduce((a,b) => a+b, 0) / allJitters.length;
                        const maxJitter = Math.max(...allJitters);
                        const minJitter = Math.min(...allJitters);
                        
                        const avgLatency = allLatencies.reduce((a,b) => a+b, 0) / allLatencies.length;
                        const maxLatency = Math.max(...allLatencies);
                        const minLatency = Math.min(...allLatencies);
                        
                        const avgLoss = allLoss.reduce((a,b) => a+b, 0) / allLoss.length;
                        const maxLoss = Math.max(...allLoss);
                        
                        html += `
                        <div class="metric-box">
                            <h4>Average Jitter Across All Lines</h4>
                            <div class="value">${avgJitter.toFixed(1)}ms</div>
                            <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                                Range: ${minJitter.toFixed(1)} - ${maxJitter.toFixed(1)}ms
                            </div>
                        </div>
                        
                        <div class="metric-box">
                            <h4>Average Latency Across All Lines</h4>
                            <div class="value">${avgLatency.toFixed(1)}ms</div>
                            <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                                Range: ${minLatency.toFixed(1)} - ${maxLatency.toFixed(1)}ms
                            </div>
                        </div>
                        
                        <div class="metric-box">
                            <h4>Average Packet Loss</h4>
                            <div class="value">${avgLoss.toFixed(2)}%</div>
                            <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                                Highest: ${maxLoss.toFixed(2)}%
                            </div>
                        </div>
                        
                        <div class="metric-box">
                            <h4>Total Test Cycles</h4>
                            <div class="value">${data.test_count}</div>
                            <div style="font-size: 0.8em; color: #666; margin-top: 5px;">
                                ${(data.test_count * 5 / 60).toFixed(1)} minutes uptime
                            </div>
                        </div>
                        `;
                    }
                    
                    html += '</div>';
                    
                    // Problem analysis
                    html += '<div class="card" style="margin-top: 20px;"><h3>🔍 Problem Analysis</h3>';
                    
                    if (data.isp_results) {
                        const healthyCount = data.isp_results.filter(r => r.health === 'HEALTHY').length;
                        const warningCount = data.isp_results.filter(r => r.health === 'WARNING').length;
                        const criticalCount = data.isp_results.filter(r => r.health === 'CRITICAL').length;
                        
                        html += `<div style="margin: 15px 0;">
                            <div style="margin-bottom: 10px;">
                                <strong>Network Health Distribution:</strong>
                            </div>
                            <div style="display: flex; gap: 20px;">
                                <div>✅ Healthy: <strong>${healthyCount}</strong> lines</div>
                                <div>⚠️ Warning: <strong>${warningCount}</strong> lines</div>
                                <div>🚨 Critical: <strong>${criticalCount}</strong> lines</div>
                            </div>
                        </div>`;
                        
                        // Identify specific problems
                        html += '<div style="margin-top: 20px;"><strong>Identified Issues:</strong></div><ul style="margin-left: 20px; margin-top: 10px;">';
                        
                        let issuesFound = false;
                        data.isp_results.forEach(result => {
                            if (result.avg_jitter > 30) {
                                html += `<li style="margin-bottom: 8px;">🔴 <strong>${result.isp}</strong> (Floor ${result.floor}): High jitter ${result.avg_jitter.toFixed(1)}ms - Causing choppy audio in calls</li>`;
                                issuesFound = true;
                            }
                            if (result.avg_packet_loss > 2) {
                                html += `<li style="margin-bottom: 8px;">🔴 <strong>${result.isp}</strong> (Floor ${result.floor}): Packet loss ${result.avg_packet_loss.toFixed(1)}% - Causing dropped calls</li>`;
                                issuesFound = true;
                            }
                            if (result.avg_latency > 100) {
                                html += `<li style="margin-bottom: 8px;">🟡 <strong>${result.isp}</strong> (Floor ${result.floor}): High latency ${result.avg_latency.toFixed(1)}ms - Noticeable delay in conversations</li>`;
                                issuesFound = true;
                            }
                        });
                        
                        if (!issuesFound) {
                            html += '<li>✅ No significant issues detected! All lines are performing well.</li>';
                        }
                        
                        html += '</ul></div>';
                    }
                    
                    // VoIP specific analysis
                    html += '<div class="card" style="margin-top: 20px;"><h3>📞 VoIP Call Quality Assessment</h3>';
                    
                    if (data.isp_results) {
                        html += '<table style="width: 100%; border-collapse: collapse; margin-top: 15px;">';
                        html += '<tr style="background: #f3f4f6;"><th style="padding: 10px; text-align: left;">ISP</th><th>Jitter Score</th><th>Loss Score</th><th>Overall Quality</th></tr>';
                        
                        data.isp_results.forEach(result => {
                            const jitterScore = result.avg_jitter < 20 ? '🟢 Excellent' : result.avg_jitter < 30 ? '🟡 Good' : '🔴 Poor';
                            const lossScore = result.avg_packet_loss < 1 ? '🟢 Excellent' : result.avg_packet_loss < 2 ? '🟡 Good' : '🔴 Poor';
                            const overall = result.health === 'HEALTHY' ? '✅ Suitable for VoIP' : result.health === 'WARNING' ? '⚠️ Use with caution' : '❌ Not recommended';
                            
                            html += `<tr style="border-bottom: 1px solid #e5e7eb;">
                                <td style="padding: 10px;"><strong>${result.isp}</strong> (Floor ${result.floor})</td>
                                <td style="padding: 10px; text-align: center;">${jitterScore}</td>
                                <td style="padding: 10px; text-align: center;">${lossScore}</td>
                                <td style="padding: 10px; text-align: center;">${overall}</td>
                            </tr>`;
                        });
                        
                        html += '</table></div>';
                    }
                    
                    diagDiv.innerHTML = html;
                });
        }
        
        // Run discovery function
        function runDiscovery() {
            const resultsDiv = document.getElementById('discovery-results');
            resultsDiv.innerHTML = '<div class="loading">🔍 Scanning network... This may take a moment...</div>';
            
            fetch('/api/network/discover')
                .then(response => response.json())
                .then(data => {
                    let html = '<div class="advanced-metrics">';
                    
                    html += `<div class="metric-box">
                        <h4>Default Gateway</h4>
                        <div class="value" style="font-size: 1.2em;">${data.default_gateway || 'Not found'}</div>
                    </div>`;
                    
                    html += `<div class="metric-box">
                        <h4>Total Gateways</h4>
                        <div class="value">${data.all_gateways ? data.all_gateways.length : 0}</div>
                    </div>`;
                    
                    html += `<div class="metric-box">
                        <h4>Local IPs</h4>
                        <div class="value">${data.local_ips ? data.local_ips.length : 0}</div>
                    </div>`;
                    
                    html += `<div class="metric-box">
                        <h4>Network Interfaces</h4>
                        <div class="value">${data.interfaces ? Object.keys(data.interfaces).length : 0}</div>
                    </div>`;
                    
                    html += '</div>';
                    
                    // Gateway list
                    if (data.all_gateways && data.all_gateways.length > 0) {
                        html += '<div style="margin-top: 20px;"><h3>📡 Detected Gateways:</h3>';
                        data.all_gateways.forEach(gw => {
                            html += `<div class="router-item">
                                <strong>${gw}</strong>
                                <div style="font-size: 0.9em; color: #666; margin-top: 5px;">
                                    Gateway IP - Add to config.json if not already configured
                                </div>
                            </div>`;
                        });
                        html += '</div>';
                    }
                    
                    // Local IPs
                    if (data.local_ips && data.local_ips.length > 0) {
                        html += '<div style="margin-top: 20px;"><h3>💻 Local IP Addresses:</h3>';
                        data.local_ips.forEach(ip => {
                            html += `<div class="router-item">
                                <strong>${ip}</strong>
                                <div style="font-size: 0.9em; color: #666; margin-top: 5px;">
                                    Use this IP to monitor from this interface
                                </div>
                            </div>`;
                        });
                        html += '</div>';
                    }
                    
                    // Interfaces
                    if (data.interfaces && Object.keys(data.interfaces).length > 0) {
                        html += '<div style="margin-top: 20px;"><h3>🔌 Network Interfaces:</h3>';
                        for (const [iface, ip] of Object.entries(data.interfaces)) {
                            html += `<div class="router-item">
                                <strong>${iface}</strong>: ${ip}
                                <div style="font-size: 0.9em; color: #666; margin-top: 5px;">
                                    Active interface
                                </div>
                            </div>`;
                        }
                        html += '</div>';
                    }
                    
                    html += `<div style="margin-top: 20px; padding: 15px; background: #f3f4f6; border-radius: 8px;">
                        <strong>💡 Tip:</strong> If you see new gateways that aren't in your config.json, 
                        add them to ensure complete monitoring coverage.
                    </div>`;
                    
                    resultsDiv.innerHTML = html;
                })
                .catch(err => {
                    resultsDiv.innerHTML = '<div class="alert">Error running discovery. Please try again.</div>';
                    console.error('Discovery error:', err);
                });
        }
        
        // Check for network changes
        function checkNetworkChanges() {
            fetch('/api/network/changes')
                .then(response => response.json())
                .then(data => {
                    const changesDiv = document.getElementById('network-changes');
                    
                    if (!data.changes || data.changes.length === 0) {
                        changesDiv.innerHTML = '<div style="padding: 20px; text-align: center; color: #10b981;">✅ No network changes detected. All configured routers are reachable.</div>';
                        return;
                    }
                    
                    let html = '<div style="margin-top: 15px;">';
                    
                    data.changes.forEach(change => {
                        const severityClass = change.severity === 'critical' ? 'alert-critical' : 'alert-warning';
                        const icon = change.severity === 'critical' ? '🔴' : '🟡';
                        
                        html += `<div class="alert ${severityClass}">
                            ${icon} <strong>${change.type.replace(/_/g, ' ').toUpperCase()}</strong>
                            <div style="margin-top: 5px;">${change.message}</div>
                        </div>`;
                    });
                    
                    html += '</div>';
                    
                    html += `<div style="margin-top: 20px; padding: 15px; background: #fef3c7; border-radius: 8px; border-left: 4px solid #f59e0b;">
                        <strong>⚠️ Action Required:</strong> Network changes detected. 
                        Check your router connections and update config.json if IPs have changed.
                    </div>`;
                    
                    changesDiv.innerHTML = html;
                })
                .catch(err => {
                    console.error('Error checking changes:', err);
                });
        }
        
        // Run path analysis
        function runPathAnalysis() {
            const resultsDiv = document.getElementById('path-analysis-results');
            resultsDiv.innerHTML = '<div class="loading">🔬 Running advanced path analysis... This will take 30-60 seconds...</div>';
            
            fetch('/api/diagnostics/advanced')
                .then(response => response.json())
                .then(data => {
                    let html = '';
                    
                    // Summary box
                    const summaryColor = data.summary.overall_health === 'critical' ? '#fee2e2' : 
                                       data.summary.overall_health === 'warning' ? '#fef3c7' : '#d1fae5';
                    const summaryIcon = data.summary.overall_health === 'critical' ? '🔴' : 
                                      data.summary.overall_health === 'warning' ? '🟡' : '🟢';
                    
                    html += `<div style="background: ${summaryColor}; padding: 20px; border-radius: 10px; margin-bottom: 20px;">
                        <h3>${summaryIcon} Overall Network Health: ${data.summary.overall_health.toUpperCase()}</h3>
                        <div style="margin-top: 10px;">
                            <strong>Total Issues Found:</strong> ${data.summary.total_issues}<br>
                            <strong>Critical Issues:</strong> ${data.summary.critical_issues}<br>
                            <strong>Load Balancer Health:</strong> ${data.summary.load_balancer_health.toUpperCase()}
                        </div>
                    </div>`;
                    
                    // Load Balancer Section
                    html += '<div class="card" style="margin-bottom: 20px;"><h3>🔀 Load Balancer Analysis</h3>';
                    html += '<div class="advanced-metrics">';
                    
                    const lb = data.load_balancer;
                    html += `
                        <div class="metric-box">
                            <h4>Health Status</h4>
                            <div class="value" style="color: ${lb.health === 'critical' ? '#ef4444' : lb.health === 'warning' ? '#f59e0b' : '#10b981'}">
                                ${lb.health.toUpperCase()}
                            </div>
                        </div>
                        <div class="metric-box">
                            <h4>Packet Loss</h4>
                            <div class="value">${lb.packet_loss.toFixed(1)}%</div>
                        </div>
                        <div class="metric-box">
                            <h4>Avg Latency</h4>
                            <div class="value">${lb.avg_latency ? lb.avg_latency.toFixed(1) + 'ms' : 'N/A'}</div>
                        </div>
                        <div class="metric-box">
                            <h4>Jitter</h4>
                            <div class="value">${lb.jitter ? lb.jitter.toFixed(1) + 'ms' : 'N/A'}</div>
                        </div>
                    `;
                    html += '</div>';
                    
                    if (lb.issue) {
                        html += `<div class="alert alert-${lb.health === 'critical' ? 'critical' : 'warning'}" style="margin-top: 15px;">
                            ⚠️ <strong>Issue Detected:</strong> ${lb.issue}
                        </div>`;
                    }
                    html += '</div>';
                    
                    // ISP Path Analysis
                    if (data.isp_paths && data.isp_paths.length > 0) {
                        html += '<div class="card" style="margin-bottom: 20px;"><h3>📡 ISP Path Analysis</h3>';
                        
                        data.isp_paths.forEach(path => {
                            const problem = path.problem_location;
                            const router = path.router;
                            
                            html += `<div class="router-item" style="margin-bottom: 20px;">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                                    <div>
                                        <strong>${router.isp}</strong> <span class="floor-badge">Floor ${router.floor}</span>
                                    </div>
                                    <div style="font-size: 0.9em; color: #666;">${path.total_hops} hops</div>
                                </div>`;
                            
                            // Latency breakdown
                            const breakdown = path.latency_breakdown;
                            html += `<div class="mini-metrics">
                                <div class="mini-metric">
                                    <span class="mini-metric-label">Before LB</span>
                                    <span class="mini-metric-value">${breakdown.before_load_balancer.toFixed(1)}ms</span>
                                </div>
                                <div class="mini-metric">
                                    <span class="mini-metric-label">At LB</span>
                                    <span class="mini-metric-value">${breakdown.at_load_balancer.toFixed(1)}ms</span>
                                </div>
                                <div class="mini-metric">
                                    <span class="mini-metric-label">After LB (ISP)</span>
                                    <span class="mini-metric-value">${breakdown.after_load_balancer.toFixed(1)}ms</span>
                                </div>
                                <div class="mini-metric">
                                    <span class="mini-metric-label">Total ISP Path</span>
                                    <span class="mini-metric-value">${breakdown.isp_path.toFixed(1)}ms</span>
                                </div>
                            </div>`;
                            
                            // Problem location indicator
                            if (problem && problem.location !== 'unknown') {
                                const problemColor = problem.severity === 'critical' ? '#fee2e2' : '#fef3c7';
                                html += `<div style="margin-top: 15px; padding: 12px; background: ${problemColor}; border-radius: 8px;">
                                    <strong>🎯 Problem Located:</strong> ${problem.location.replace(/_/g, ' ').toUpperCase()}<br>
                                    <div style="margin-top: 5px;">${problem.description}</div>
                                </div>`;
                            }
                            
                            html += '</div>';
                        });
                        
                        html += '</div>';
                    }
                    
                    // Recommendations
                    if (data.recommendations && data.recommendations.length > 0) {
                        html += '<div class="card"><h3>💡 Recommended Actions</h3>';
                        
                        data.recommendations.forEach((rec, idx) => {
                            const priority_color = rec.priority === 'high' ? '#fee2e2' : '#fef3c7';
                            const priority_icon = rec.priority === 'high' ? '🔴' : '🟡';
                            
                            html += `<div style="background: ${priority_color}; padding: 15px; border-radius: 8px; margin-bottom: 15px; border-left: 4px solid ${rec.priority === 'high' ? '#ef4444' : '#f59e0b'};">
                                <div style="font-weight: bold; margin-bottom: 8px;">
                                    ${priority_icon} ${idx + 1}. ${rec.location.replace(/_/g, ' ').toUpperCase()}
                                </div>
                                ${rec.isp ? `<div style="font-size: 0.9em; margin-bottom: 5px;"><strong>ISP:</strong> ${rec.isp} (Floor ${rec.floor})</div>` : ''}
                                <div style="margin: 8px 0;"><strong>Issue:</strong> ${rec.issue}</div>
                                <div style="margin: 8px 0; background: white; padding: 10px; border-radius: 5px;">
                                    <strong>✅ Action:</strong> ${rec.action}
                                </div>
                                <div style="font-size: 0.9em; color: #666;"><strong>Impact:</strong> ${rec.impact}</div>
                            </div>`;
                        });
                        
                        html += '</div>';
                    } else {
                        html += '<div class="card"><h3>✅ All Systems Normal</h3><p>No issues detected in the network path.</p></div>';
                    }
                    
                    // Visual diagram
                    html += `<div class="card" style="margin-top: 20px;">
                        <h3>📊 Network Path Visualization</h3>
                        <div style="padding: 20px; background: #f9fafb; border-radius: 8px; font-family: monospace;">
                            <div style="text-align: center; margin-bottom: 30px;">
                                <div style="font-size: 1.2em; font-weight: bold; margin-bottom: 10px;">Your Network Architecture</div>
                            </div>
                            
                            <div style="display: flex; align-items: center; justify-content: space-around; flex-wrap: wrap;">
                                <div style="text-align: center; margin: 10px;">
                                    <div style="background: #dbeafe; padding: 20px; border-radius: 10px; border: 3px solid #3b82f6;">
                                        <div style="font-size: 2em;">🌐</div>
                                        <div style="font-weight: bold; margin-top: 10px;">ISP Lines</div>
                                        <div style="font-size: 0.8em; color: #666;">(WE, Vodafone, etc.)</div>
                                    </div>
                                </div>
                                
                                <div style="font-size: 2em; color: #666;">→</div>
                                
                                <div style="text-align: center; margin: 10px;">
                                    <div style="background: ${data.load_balancer.health === 'healthy' ? '#d1fae5' : '#fee2e2'}; padding: 20px; border-radius: 10px; border: 3px solid ${data.load_balancer.health === 'healthy' ? '#10b981' : '#ef4444'};">
                                        <div style="font-size: 2em;">🔀</div>
                                        <div style="font-weight: bold; margin-top: 10px;">Load Balancer</div>
                                        <div style="font-size: 0.8em; color: #666;">${data.load_balancer.load_balancer_ip}</div>
                                        <div style="font-size: 0.8em; margin-top: 5px; color: ${data.load_balancer.health === 'healthy' ? '#059669' : '#dc2626'};">
                                            ${data.load_balancer.health.toUpperCase()}
                                        </div>
                                    </div>
                                </div>
                                
                                <div style="font-size: 2em; color: #666;">→</div>
                                
                                <div style="text-align: center; margin: 10px;">
                                    <div style="background: #e0e7ff; padding: 20px; border-radius: 10px; border: 3px solid #6366f1;">
                                        <div style="font-size: 2em;">📡</div>
                                        <div style="font-weight: bold; margin-top: 10px;">Access Points</div>
                                        <div style="font-size: 0.8em; color: #666;">(3 Floors)</div>
                                    </div>
                                </div>
                                
                                <div style="font-size: 2em; color: #666;">→</div>
                                
                                <div style="text-align: center; margin: 10px;">
                                    <div style="background: #fef3c7; padding: 20px; border-radius: 10px; border: 3px solid #f59e0b;">
                                        <div style="font-size: 2em;">💻</div>
                                        <div style="font-weight: bold; margin-top: 10px;">Clients</div>
                                        <div style="font-size: 0.8em; color: #666;">(VoIP Phones)</div>
                                    </div>
                                </div>
                            </div>
                            
                            <div style="margin-top: 30px; padding: 15px; background: white; border-radius: 8px;">
                                <strong>💡 Understanding the Path:</strong>
                                <ul style="margin-top: 10px; margin-left: 20px; line-height: 1.8;">
                                    <li><strong>Before Load Balancer:</strong> Internal network latency (should be < 5ms)</li>
                                    <li><strong>At Load Balancer:</strong> Processing time (should be < 10ms)</li>
                                    <li><strong>After Load Balancer:</strong> ISP routing and internet path (varies by ISP)</li>
                                </ul>
                            </div>
                        </div>
                    </div>`;
                    
                    resultsDiv.innerHTML = html;
                })
                .catch(err => {
                    resultsDiv.innerHTML = '<div class="alert alert-critical">Error running path analysis. Make sure you have necessary permissions (may need sudo).</div>';
                    console.error('Path analysis error:', err);
                });
        }
        
        // Report generation functions
        let selectedBefore = null;
        let selectedAfter = null;
        
        function saveSnapshot() {
            const label = document.getElementById('snapshot-label').value || 'manual_snapshot';
            
            fetch('/api/report/save-snapshot', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({label: label})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(`✅ Snapshot saved: ${data.label}`);
                    document.getElementById('snapshot-label').value = '';
                    loadSnapshots();
                } else {
                    alert(`❌ Error: ${data.error}`);
                }
            })
            .catch(err => {
                alert('Error saving snapshot');
                console.error(err);
            });
        }
        
        function loadSnapshots() {
            fetch('/api/report/list-snapshots')
                .then(response => response.json())
                .then(data => {
                    const listDiv = document.getElementById('snapshots-list');
                    const snapshots = data.snapshots;
                    
                    if (snapshots.length === 0) {
                        listDiv.innerHTML = '<div style="color: #666;">No snapshots saved yet. Save your first snapshot above!</div>';
                        return;
                    }
                    
                    let html = '<table style="width: 100%; border-collapse: collapse;">';
                    html += '<tr style="background: #f3f4f6;"><th style="padding: 10px;">Select</th><th>Label</th><th>Date/Time</th><th>Use As</th></tr>';
                    
                    snapshots.forEach((snap, idx) => {
                        const date = new Date(snap.timestamp);
                        html += `<tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; text-align: center;">${idx + 1}</td>
                            <td style="padding: 10px;"><strong>${snap.label}</strong></td>
                            <td style="padding: 10px;">${date.toLocaleString()}</td>
                            <td style="padding: 10px;">
                                <button onclick="selectSnapshot('${snap.filepath}', 'before')" style="margin-right: 5px; padding: 5px 10px; background: #ef4444; color: white; border: none; border-radius: 4px; cursor: pointer;">Before</button>
                                <button onclick="selectSnapshot('${snap.filepath}', 'after')" style="padding: 5px 10px; background: #10b981; color: white; border: none; border-radius: 4px; cursor: pointer;">After</button>
                            </td>
                        </tr>`;
                    });
                    
                    html += '</table>';
                    
                    html += '<div style="margin-top: 15px; padding: 10px; background: #fef3c7; border-radius: 5px;">';
                    html += `<div><strong>Selected BEFORE:</strong> <span id="selected-before" style="color: #ef4444;">None</span></div>`;
                    html += `<div><strong>Selected AFTER:</strong> <span id="selected-after" style="color: #10b981;">None</span></div>`;
                    html += '</div>';
                    
                    listDiv.innerHTML = html;
                })
                .catch(err => console.error('Error loading snapshots:', err));
        }
        
        function selectSnapshot(filepath, type) {
            if (type === 'before') {
                selectedBefore = filepath;
                document.getElementById('selected-before').textContent = filepath.split('/').pop();
            } else {
                selectedAfter = filepath;
                document.getElementById('selected-after').textContent = filepath.split('/').pop();
            }
            
            // Enable generate button if both selected
            if (selectedBefore && selectedAfter) {
                document.getElementById('generate-report-btn').disabled = false;
            }
        }
        
        function generateReport() {
            if (!selectedBefore || !selectedAfter) {
                alert('Please select both BEFORE and AFTER snapshots');
                return;
            }
            
            const statusDiv = document.getElementById('report-status');
            statusDiv.innerHTML = '<div class="loading">🔄 Generating comprehensive PDF report... This may take 30-60 seconds...</div>';
            
            fetch('/api/report/generate', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    before: selectedBefore,
                    after: selectedAfter
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    statusDiv.innerHTML = `
                        <div style="background: #d1fae5; padding: 20px; border-radius: 8px; border-left: 4px solid #10b981;">
                            <h3 style="color: #059669; margin-bottom: 10px;">✅ Report Generated Successfully!</h3>
                            <p style="margin-bottom: 15px;">Your comprehensive network performance report is ready.</p>
                            <a href="${data.download_url}" download style="display: inline-block; background: #667eea; color: white; padding: 12px 24px; border-radius: 8px; text-decoration: none; font-weight: bold;">
                                📥 Download PDF Report
                            </a>
                            <div style="margin-top: 15px; font-size: 0.9em; color: #666;">
                                Report includes: Executive summary, performance charts, detailed metrics, and recommendations
                            </div>
                        </div>
                    `;
                } else {
                    statusDiv.innerHTML = `<div class="alert alert-critical">❌ Error: ${data.error}</div>`;
                }
            })
            .catch(err => {
                statusDiv.innerHTML = '<div class="alert alert-critical">Error generating report. Check console for details.</div>';
                console.error('Report generation error:', err);
            });
        }
        
        // Load snapshots when reports tab is opened
        document.querySelectorAll('.tab-button').forEach(btn => {
            btn.addEventListener('click', function() {
                if (this.textContent.includes('Reports')) {
                    loadSnapshots();
                }
            });
        });
        
        // Check for changes every 30 seconds
        checkNetworkChanges();
        setInterval(checkNetworkChanges, 30000);
        
        // Update every 5 seconds
        updateDashboard();
        setInterval(updateDashboard, 5000);
    </script>
</body>
</html>"""
    
    with open(os.path.join(template_dir, 'dashboard.html'), 'w') as f:
        f.write(html_content)


def main():
    """Start web dashboard"""
    print("🚀 Starting Web Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8080")
    print("🔄 Starting background monitoring...")
    
    # Create HTML template
    create_html_template()
    
    # Start monitoring thread
    monitor_thread = threading.Thread(target=run_monitoring_loop, daemon=True)
    monitor_thread.start()
    
    # Start Flask app
    app.run(host='0.0.0.0', port=8080, debug=False)


if __name__ == '__main__':
    main()

