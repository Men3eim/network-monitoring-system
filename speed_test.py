#!/usr/bin/env python3
"""
Internet Speed Test Module
Measures download/upload speeds and stability metrics for each ISP line
"""

import json
import subprocess
import time
import statistics
from datetime import datetime
from typing import Dict, List, Optional
import re
import sys
import os

try:
    from colorama import Fore, Style, init
    from tabulate import tabulate
    from ping3 import ping
except ImportError:
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", 
                          "colorama", "tabulate", "ping3"])
    from colorama import Fore, Style, init
    from tabulate import tabulate
    from ping3 import ping

init(autoreset=True)


class SpeedTestRunner:
    """Run speed tests for ISP lines"""
    
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.speed_config = self.config.get('speed_test', {})
        self.routers = [r for r in self.config['routers'] if r['enabled']]
        
    def check_speedtest_installed(self) -> bool:
        """Check if speedtest-cli is installed"""
        try:
            result = subprocess.run(['speedtest-cli', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def install_speedtest(self):
        """Install speedtest-cli"""
        print(f"{Fore.YELLOW}Installing speedtest-cli...{Style.RESET_ALL}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", 
                                 "speedtest-cli==2.1.3"])
            print(f"{Fore.GREEN}✓ speedtest-cli installed successfully{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}✗ Failed to install speedtest-cli: {e}{Style.RESET_ALL}")
            raise
    
    def measure_stability(self, target_ip: str = "8.8.8.8", num_pings: int = 10) -> Dict:
        """Measure network stability using ping tests"""
        latencies = []
        packet_loss = 0
        
        print(f"   Testing stability with {num_pings} pings to {target_ip}...")
        
        for i in range(num_pings):
            try:
                result = ping(target_ip, timeout=2, unit='ms')
                if result is not None:
                    latencies.append(result)
                else:
                    packet_loss += 1
            except Exception:
                packet_loss += 1
            
            # Small delay between pings
            if i < num_pings - 1:
                time.sleep(0.2)
        
        # Calculate metrics
        if latencies:
            avg_latency = statistics.mean(latencies)
            min_latency = min(latencies)
            max_latency = max(latencies)
            
            # Calculate jitter (average deviation between consecutive packets)
            if len(latencies) >= 2:
                jitter_values = [abs(latencies[i] - latencies[i-1]) 
                               for i in range(1, len(latencies))]
                jitter = statistics.mean(jitter_values)
            else:
                jitter = 0
        else:
            avg_latency = 0
            min_latency = 0
            max_latency = 0
            jitter = 0
        
        packet_loss_pct = (packet_loss / num_pings) * 100
        
        return {
            'avg_latency_ms': round(avg_latency, 2),
            'min_latency_ms': round(min_latency, 2),
            'max_latency_ms': round(max_latency, 2),
            'jitter_ms': round(jitter, 2),
            'packet_loss_pct': round(packet_loss_pct, 2),
            'packets_sent': num_pings,
            'packets_received': num_pings - packet_loss
        }
    
    def run_speedtest(self, server_id: Optional[str] = None) -> Optional[Dict]:
        """Run speedtest using Python module"""
        try:
            print(f"   Running speed test (this may take 30-60 seconds)...")
            
            # Import speedtest module
            import speedtest
            
            # Initialize speedtest client
            st = speedtest.Speedtest()
            
            # Get best server (or specific server if provided)
            if server_id:
                st.get_servers([server_id])
            else:
                st.get_best_server()
            
            # Run download test
            download_bps = st.download()
            
            # Run upload test
            upload_bps = st.upload()
            
            # Get results
            results = st.results.dict()
            
            return {
                'download_mbps': round(download_bps / 1_000_000, 2),
                'upload_mbps': round(upload_bps / 1_000_000, 2),
                'ping_ms': round(results['ping'], 2),
                'server_name': results['server']['name'],
                'server_location': f"{results['server']['country']}, {results['server']['sponsor']}",
                'isp': results['client']['isp'],
                'timestamp': results['timestamp']
            }
                
        except ImportError:
            print(f"{Fore.RED}   speedtest module not found. Installing...{Style.RESET_ALL}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "speedtest-cli"])
            return self.run_speedtest(server_id)
        except Exception as e:
            print(f"{Fore.RED}   Speed test error: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
            return None
    
    def test_router(self, router_config: Dict) -> Dict:
        """Test a specific router/ISP line"""
        print(f"\n{Fore.CYAN}Testing {router_config['name']} ({router_config['isp']}){Style.RESET_ALL}")
        print("=" * 70)
        
        start_time = datetime.now()
        
        # Measure stability first (faster)
        stability = self.measure_stability(
            target_ip=self.config['monitoring']['test_servers'][0]
        )
        
        # Run speed test
        speed_result = self.run_speedtest()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Determine health status
        health_status = self.determine_health(speed_result, stability)
        
        result = {
            'router_id': router_config['id'],
            'router_name': router_config['name'],
            'isp': router_config['isp'],
            'floor': router_config['floor'],
            'ip': router_config['ip'],
            'gateway': router_config['gateway'],
            'test_timestamp': start_time.isoformat(),
            'test_duration_seconds': round(duration, 2),
            'speed_test': speed_result or {},
            'stability': stability,
            'health_status': health_status,
            'success': speed_result is not None
        }
        
        # Display immediate results
        self.display_test_result(result)
        
        return result
    
    def determine_health(self, speed_result: Optional[Dict], stability: Dict) -> str:
        """Determine overall health status"""
        if not speed_result:
            return "CRITICAL"
        
        download_threshold = self.speed_config.get('download_threshold_mbps', 10)
        upload_threshold = self.speed_config.get('upload_threshold_mbps', 5)
        jitter_threshold = self.config['monitoring']['jitter_threshold']
        loss_threshold = self.config['monitoring']['packet_loss_threshold']
        
        # Check for critical conditions
        if (speed_result['download_mbps'] < download_threshold * 0.3 or
            speed_result['upload_mbps'] < upload_threshold * 0.3 or
            stability['packet_loss_pct'] > loss_threshold * 2 or
            stability['jitter_ms'] > jitter_threshold * 2):
            return "CRITICAL"
        
        # Check for warning conditions
        if (speed_result['download_mbps'] < download_threshold * 0.7 or
            speed_result['upload_mbps'] < upload_threshold * 0.7 or
            stability['packet_loss_pct'] > loss_threshold or
            stability['jitter_ms'] > jitter_threshold):
            return "WARNING"
        
        return "HEALTHY"
    
    def display_test_result(self, result: Dict):
        """Display test result in a formatted way"""
        status = result['health_status']
        status_color = {
            'HEALTHY': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'CRITICAL': Fore.RED
        }.get(status, Fore.WHITE)
        
        print(f"\n{status_color}Status: {status}{Style.RESET_ALL}")
        
        if result['success']:
            speed = result['speed_test']
            stability = result['stability']
            
            print(f"\n📊 Speed Test Results:")
            print(f"   Download: {Fore.CYAN}{speed['download_mbps']} Mbps{Style.RESET_ALL}")
            print(f"   Upload:   {Fore.CYAN}{speed['upload_mbps']} Mbps{Style.RESET_ALL}")
            print(f"   Ping:     {speed['ping_ms']} ms")
            print(f"   Server:   {speed['server_name']}")
            
            print(f"\n📡 Stability Metrics:")
            print(f"   Avg Latency:  {stability['avg_latency_ms']} ms")
            print(f"   Jitter:       {stability['jitter_ms']} ms")
            print(f"   Packet Loss:  {stability['packet_loss_pct']}%")
            print(f"   Packets:      {stability['packets_received']}/{stability['packets_sent']}")
        else:
            print(f"{Fore.RED}✗ Speed test failed{Style.RESET_ALL}")
    
    def test_all_routers(self) -> List[Dict]:
        """Test all enabled routers"""
        if not self.check_speedtest_installed():
            self.install_speedtest()
        
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"    INTERNET SPEED & STABILITY TEST")
        print(f"    {self.config['company']['name']}")
        print(f"    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}{Style.RESET_ALL}\n")
        
        results = []
        
        for router in self.routers:
            try:
                result = self.test_router(router)
                results.append(result)
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Test interrupted by user{Style.RESET_ALL}")
                break
            except Exception as e:
                print(f"{Fore.RED}Error testing {router['name']}: {e}{Style.RESET_ALL}")
                results.append({
                    'router_id': router['id'],
                    'router_name': router['name'],
                    'isp': router['isp'],
                    'error': str(e),
                    'success': False,
                    'test_timestamp': datetime.now().isoformat()
                })
        
        # Display summary
        self.display_summary(results)
        
        return results
    
    def display_summary(self, results: List[Dict]):
        """Display summary of all tests"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"    TEST SUMMARY")
        print(f"{'='*70}{Style.RESET_ALL}\n")
        
        table_data = []
        for result in results:
            if result['success']:
                speed = result['speed_test']
                stability = result['stability']
                status_color = {
                    'HEALTHY': Fore.GREEN,
                    'WARNING': Fore.YELLOW,
                    'CRITICAL': Fore.RED
                }.get(result['health_status'], Fore.WHITE)
                
                table_data.append([
                    f"Floor {result['floor']}",
                    result['isp'],
                    f"{speed['download_mbps']} Mbps",
                    f"{speed['upload_mbps']} Mbps",
                    f"{stability['jitter_ms']} ms",
                    f"{stability['packet_loss_pct']}%",
                    f"{status_color}{result['health_status']}{Style.RESET_ALL}"
                ])
            else:
                table_data.append([
                    f"Floor {result['floor']}",
                    result['isp'],
                    "N/A",
                    "N/A",
                    "N/A",
                    "N/A",
                    f"{Fore.RED}FAILED{Style.RESET_ALL}"
                ])
        
        headers = ["Floor", "ISP", "Download", "Upload", "Jitter", "Loss", "Status"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    def save_results(self, results: List[Dict], filename: Optional[str] = None):
        """Save test results to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"data/speed_test_{timestamp}.json"
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump({
                'test_date': datetime.now().isoformat(),
                'company': self.config['company'],
                'results': results
            }, f, indent=2)
        
        print(f"\n{Fore.GREEN}✓ Results saved to {filename}{Style.RESET_ALL}")


def main():
    """Main entry point"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    
    if not os.path.exists(config_file):
        print(f"{Fore.RED}❌ Configuration file not found: {config_file}{Style.RESET_ALL}")
        return
    
    tester = SpeedTestRunner(config_file)
    results = tester.test_all_routers()
    tester.save_results(results)
    
    # Export to Google Sheets
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    if config.get('google_sheets', {}).get('enabled'):
        try:
            from google_sheets_integration import export_to_google
            export_to_google(results, config_file)
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️  Google Sheets export failed: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    main()

