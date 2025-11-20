#!/usr/bin/env python3
"""
Advanced Network Monitoring System for VoIP Quality
Monitors ISP lines, detects jitter, packet loss, and connectivity issues
"""

import asyncio
import json
import time
import statistics
import socket
import subprocess
import platform
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from collections import deque
import os
import sys

try:
    from ping3 import ping
    import psutil
    from colorama import Fore, Style, init
    from tabulate import tabulate
except ImportError:
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", 
                          "ping3", "psutil", "colorama", "tabulate"])
    from ping3 import ping
    import psutil
    from colorama import Fore, Style, init
    from tabulate import tabulate

init(autoreset=True)


class NetworkMetrics:
    """Store and calculate network metrics"""
    
    def __init__(self, window_size=20):
        self.latencies = deque(maxlen=window_size)
        self.packet_loss = 0
        self.total_packets = 0
        self.last_jitter = 0
        self.min_latency = float('inf')
        self.max_latency = 0
        self.avg_latency = 0
        
    def add_latency(self, latency: Optional[float]):
        """Add latency measurement"""
        self.total_packets += 1
        
        if latency is None:
            self.packet_loss += 1
        else:
            self.latencies.append(latency)
            self.min_latency = min(self.min_latency, latency)
            self.max_latency = max(self.max_latency, latency)
            
            if len(self.latencies) >= 2:
                # Calculate jitter (average deviation between consecutive packets)
                diffs = [abs(self.latencies[i] - self.latencies[i-1]) 
                        for i in range(1, len(self.latencies))]
                self.last_jitter = statistics.mean(diffs) if diffs else 0
                
            self.avg_latency = statistics.mean(self.latencies) if self.latencies else 0
    
    def get_packet_loss_percentage(self) -> float:
        """Calculate packet loss percentage"""
        if self.total_packets == 0:
            return 0
        return (self.packet_loss / self.total_packets) * 100
    
    def get_health_status(self, jitter_threshold=30, loss_threshold=2, latency_threshold=100) -> str:
        """Determine health status based on metrics"""
        loss_pct = self.get_packet_loss_percentage()
        
        if loss_pct > loss_threshold or self.last_jitter > jitter_threshold or self.avg_latency > latency_threshold:
            return "CRITICAL"
        elif loss_pct > loss_threshold/2 or self.last_jitter > jitter_threshold/2 or self.avg_latency > latency_threshold/2:
            return "WARNING"
        else:
            return "HEALTHY"


class ISPMonitor:
    """Monitor individual ISP line"""
    
    def __init__(self, router_config: Dict, test_servers: List[str]):
        self.config = router_config
        self.test_servers = test_servers
        self.metrics = {server: NetworkMetrics() for server in test_servers}
        self.last_update = None
        
    async def test_connection(self, server: str, timeout: float = 2.0) -> Optional[float]:
        """Test connection to a server and return latency in ms"""
        try:
            # Convert timeout to seconds and measure latency
            result = ping(server, timeout=timeout, unit='ms')
            return result if result is not None else None
        except Exception as e:
            return None
    
    async def run_tests(self) -> Dict:
        """Run all connectivity tests"""
        results = {}
        
        for server in self.test_servers:
            latency = await self.test_connection(server)
            self.metrics[server].add_latency(latency)
            
            results[server] = {
                'latency': latency,
                'jitter': self.metrics[server].last_jitter,
                'packet_loss': self.metrics[server].get_packet_loss_percentage(),
                'avg_latency': self.metrics[server].avg_latency,
                'health': self.metrics[server].get_health_status()
            }
        
        self.last_update = datetime.now()
        return results
    
    def get_overall_health(self) -> str:
        """Get overall health status for this ISP"""
        statuses = [metric.get_health_status() for metric in self.metrics.values()]
        
        if "CRITICAL" in statuses:
            return "CRITICAL"
        elif "WARNING" in statuses:
            return "WARNING"
        else:
            return "HEALTHY"
    
    def get_summary(self) -> Dict:
        """Get summary statistics"""
        all_latencies = []
        all_jitters = []
        all_loss = []
        
        for metric in self.metrics.values():
            if metric.latencies:
                all_latencies.extend(metric.latencies)
            all_jitters.append(metric.last_jitter)
            all_loss.append(metric.get_packet_loss_percentage())
        
        return {
            'router_id': self.config['id'],
            'router_name': self.config['name'],
            'isp': self.config['isp'],
            'floor': self.config['floor'],
            'avg_latency': statistics.mean(all_latencies) if all_latencies else 0,
            'avg_jitter': statistics.mean(all_jitters) if all_jitters else 0,
            'avg_packet_loss': statistics.mean(all_loss) if all_loss else 0,
            'health': self.get_overall_health(),
            'last_update': self.last_update
        }


class VoIPTester:
    """Test VoIP connectivity to SIP/RTP servers"""
    
    def __init__(self, voip_config: Dict):
        self.config = voip_config
        
    async def test_sip_connectivity(self, service_name: str, service_config: Dict) -> Dict:
        """Test SIP server connectivity"""
        server = service_config['sip_server']
        port = service_config['sip_port']
        
        try:
            # Test DNS resolution
            start = time.time()
            ip = socket.gethostbyname(server)
            dns_time = (time.time() - start) * 1000
            
            # Test TCP connection to SIP port
            start = time.time()
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((ip, port))
            conn_time = (time.time() - start) * 1000
            sock.close()
            
            sip_reachable = (result == 0)
            
            return {
                'service': service_name,
                'server': server,
                'ip': ip,
                'dns_time': round(dns_time, 2),
                'connection_time': round(conn_time, 2),
                'reachable': sip_reachable,
                'status': 'HEALTHY' if sip_reachable else 'CRITICAL'
            }
        except Exception as e:
            return {
                'service': service_name,
                'server': server,
                'error': str(e),
                'reachable': False,
                'status': 'CRITICAL'
            }
    
    async def test_all_services(self) -> Dict:
        """Test all VoIP services"""
        results = {}
        
        for service_name, service_config in self.config.items():
            results[service_name] = await self.test_sip_connectivity(service_name, service_config)
        
        return results


class NetworkMonitoringSystem:
    """Main monitoring system"""
    
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.isp_monitors = []
        self.voip_tester = VoIPTester(self.config['voip_services'])
        self.test_servers = self.config['monitoring']['test_servers']
        
        # Initialize monitors for each router
        for router in self.config['routers']:
            if router['enabled']:
                monitor = ISPMonitor(router, self.test_servers)
                self.isp_monitors.append(monitor)
        
        self.start_time = datetime.now()
        self.test_count = 0
        
    def get_status_color(self, status: str) -> str:
        """Get color for status"""
        colors = {
            'HEALTHY': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'CRITICAL': Fore.RED
        }
        return colors.get(status, Fore.WHITE)
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if platform.system() != 'Windows' else 'cls')
    
    def display_header(self):
        """Display monitoring header"""
        print(f"{Fore.CYAN}{'='*80}")
        print(f"{Fore.CYAN}    ADVANCED NETWORK & VoIP MONITORING SYSTEM")
        print(f"{Fore.CYAN}    {self.config['company']['name']} - {self.config['company']['location']}")
        print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
        print(f"\n⏰ Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📊 Test Cycles: {self.test_count}")
        print(f"🔄 Last Update: {datetime.now().strftime('%H:%M:%S')}\n")
    
    def display_isp_summary(self, results: List[Dict]):
        """Display ISP monitoring summary"""
        print(f"\n{Fore.CYAN}📡 ISP LINE HEALTH STATUS{Style.RESET_ALL}")
        print("="*80)
        
        table_data = []
        for result in results:
            status = result['health']
            color = self.get_status_color(status)
            
            table_data.append([
                f"Floor {result['floor']}",
                result['router_name'],
                result['isp'],
                f"{color}{status}{Style.RESET_ALL}",
                f"{result['avg_latency']:.1f}ms",
                f"{result['avg_jitter']:.1f}ms",
                f"{result['avg_packet_loss']:.1f}%"
            ])
        
        headers = ["Floor", "Router", "ISP", "Status", "Avg Latency", "Avg Jitter", "Packet Loss"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    def display_voip_status(self, voip_results: Dict):
        """Display VoIP connectivity status"""
        print(f"\n{Fore.CYAN}📞 VoIP SERVICE CONNECTIVITY{Style.RESET_ALL}")
        print("="*80)
        
        table_data = []
        for service_name, result in voip_results.items():
            if 'error' not in result:
                status = result['status']
                color = self.get_status_color(status)
                
                table_data.append([
                    service_name.upper(),
                    result['server'],
                    result['ip'],
                    f"{color}{status}{Style.RESET_ALL}",
                    f"{result['dns_time']:.1f}ms",
                    f"{result['connection_time']:.1f}ms"
                ])
            else:
                table_data.append([
                    service_name.upper(),
                    result['server'],
                    "N/A",
                    f"{Fore.RED}ERROR{Style.RESET_ALL}",
                    "N/A",
                    "N/A"
                ])
        
        headers = ["Service", "Server", "IP", "Status", "DNS Time", "Connect Time"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    def display_alerts(self, results: List[Dict], voip_results: Dict):
        """Display critical alerts"""
        alerts = []
        
        # Check ISP issues
        for result in results:
            if result['health'] == 'CRITICAL':
                if result['avg_packet_loss'] > 2:
                    alerts.append(f"🚨 {result['isp']} ({result['router_name']}): HIGH PACKET LOSS {result['avg_packet_loss']:.1f}%")
                if result['avg_jitter'] > 30:
                    alerts.append(f"🚨 {result['isp']} ({result['router_name']}): HIGH JITTER {result['avg_jitter']:.1f}ms")
                if result['avg_latency'] > 100:
                    alerts.append(f"🚨 {result['isp']} ({result['router_name']}): HIGH LATENCY {result['avg_latency']:.1f}ms")
        
        # Check VoIP issues
        for service_name, result in voip_results.items():
            if result['status'] == 'CRITICAL':
                alerts.append(f"🚨 {service_name.upper()}: CONNECTION FAILED")
        
        if alerts:
            print(f"\n{Fore.RED}⚠️  CRITICAL ALERTS{Style.RESET_ALL}")
            print("="*80)
            for alert in alerts:
                print(f"{Fore.RED}{alert}{Style.RESET_ALL}")
    
    def display_recommendations(self, results: List[Dict]):
        """Display load balancer recommendations"""
        print(f"\n{Fore.CYAN}💡 LOAD BALANCER RECOMMENDATIONS{Style.RESET_ALL}")
        print("="*80)
        
        # Sort ISPs by health
        healthy_isps = [r for r in results if r['health'] == 'HEALTHY']
        warning_isps = [r for r in results if r['health'] == 'WARNING']
        critical_isps = [r for r in results if r['health'] == 'CRITICAL']
        
        if critical_isps:
            print(f"\n{Fore.RED}⛔ DISABLE THESE LINES:{Style.RESET_ALL}")
            for isp in critical_isps:
                print(f"   - {isp['isp']} ({isp['router_name']})")
        
        if healthy_isps:
            print(f"\n{Fore.GREEN}✅ USE THESE LINES FOR VOIP:{Style.RESET_ALL}")
            # Sort by jitter (most important for VoIP)
            healthy_isps.sort(key=lambda x: x['avg_jitter'])
            for i, isp in enumerate(healthy_isps[:3], 1):
                print(f"   {i}. {isp['isp']} ({isp['router_name']}) - Jitter: {isp['avg_jitter']:.1f}ms")
        
        if warning_isps:
            print(f"\n{Fore.YELLOW}⚠️  USE WITH CAUTION:{Style.RESET_ALL}")
            for isp in warning_isps:
                print(f"   - {isp['isp']} ({isp['router_name']})")
    
    async def run_monitoring_cycle(self):
        """Run one complete monitoring cycle"""
        # Test all ISP lines
        tasks = [monitor.run_tests() for monitor in self.isp_monitors]
        await asyncio.gather(*tasks)
        
        # Test VoIP services
        voip_results = await self.voip_tester.test_all_services()
        
        # Get summaries
        isp_results = [monitor.get_summary() for monitor in self.isp_monitors]
        
        self.test_count += 1
        
        # Display results
        self.clear_screen()
        self.display_header()
        self.display_isp_summary(isp_results)
        self.display_voip_status(voip_results)
        self.display_alerts(isp_results, voip_results)
        self.display_recommendations(isp_results)
        
        print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
        print(f"Next update in {self.config['monitoring']['ping_interval']} seconds... (Press Ctrl+C to stop)")
    
    async def start(self):
        """Start monitoring"""
        print(f"{Fore.GREEN}🚀 Starting Network Monitoring System...{Style.RESET_ALL}\n")
        
        try:
            while True:
                await self.run_monitoring_cycle()
                await asyncio.sleep(self.config['monitoring']['ping_interval'])
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}🛑 Monitoring stopped by user{Style.RESET_ALL}")
            print(f"Total test cycles completed: {self.test_count}")


async def main():
    """Main entry point"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    
    if not os.path.exists(config_file):
        print(f"{Fore.RED}❌ Configuration file not found: {config_file}{Style.RESET_ALL}")
        print(f"Please edit config.json with your router and network settings.")
        return
    
    monitor = NetworkMonitoringSystem(config_file)
    await monitor.start()


if __name__ == "__main__":
    asyncio.run(main())

