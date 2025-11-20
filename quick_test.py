#!/usr/bin/env python3
"""
Quick Network Test - Fast single-run diagnostic
Use this for immediate network checking
"""

import asyncio
import json
import sys
from datetime import datetime
from colorama import Fore, Style, init
from tabulate import tabulate

# Import monitoring system
from network_monitor import NetworkMonitoringSystem

init(autoreset=True)


async def run_quick_test():
    """Run a quick one-time test"""
    print(f"\n{Fore.CYAN}{'='*80}")
    print(f"🚀 QUICK NETWORK DIAGNOSTIC TEST")
    print(f"{'='*80}{Style.RESET_ALL}\n")
    print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    monitor = NetworkMonitoringSystem(config_file)
    
    print(f"{Fore.YELLOW}Running tests on {len(monitor.isp_monitors)} routers...{Style.RESET_ALL}\n")
    
    # Run tests
    tasks = [m.run_tests() for m in monitor.isp_monitors]
    await asyncio.gather(*tasks)
    
    voip_results = await monitor.voip_tester.test_all_services()
    isp_results = [m.get_summary() for m in monitor.isp_monitors]
    
    # Display results
    print(f"{Fore.CYAN}📡 ISP LINE RESULTS{Style.RESET_ALL}")
    print("="*80)
    
    table_data = []
    problem_lines = []
    best_line = None
    best_jitter = float('inf')
    
    for result in isp_results:
        status = result['health']
        color = monitor.get_status_color(status)
        
        # Find problems
        if status == 'CRITICAL':
            problem_lines.append(result)
        
        # Find best line
        if status == 'HEALTHY' and result['avg_jitter'] < best_jitter:
            best_jitter = result['avg_jitter']
            best_line = result
        
        table_data.append([
            f"Floor {result['floor']}",
            result['router_name'][:30],
            result['isp'],
            f"{color}{status}{Style.RESET_ALL}",
            f"{result['avg_latency']:.1f}ms",
            f"{result['avg_jitter']:.1f}ms",
            f"{result['avg_packet_loss']:.1f}%"
        ])
    
    headers = ["Floor", "Router", "ISP", "Status", "Latency", "Jitter", "Loss"]
    print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    # VoIP results
    print(f"\n{Fore.CYAN}📞 VoIP CONNECTIVITY{Style.RESET_ALL}")
    print("="*80)
    
    voip_table = []
    voip_problems = []
    
    for service_name, result in voip_results.items():
        if 'error' not in result:
            status = result['status']
            color = monitor.get_status_color(status)
            
            if status == 'CRITICAL':
                voip_problems.append(service_name)
            
            voip_table.append([
                service_name.upper(),
                result['server'],
                f"{color}{status}{Style.RESET_ALL}",
                f"{result['dns_time']:.1f}ms",
                f"{result['connection_time']:.1f}ms"
            ])
        else:
            voip_problems.append(service_name)
            voip_table.append([
                service_name.upper(),
                result['server'],
                f"{Fore.RED}ERROR{Style.RESET_ALL}",
                "N/A",
                "N/A"
            ])
    
    headers = ["Service", "Server", "Status", "DNS Time", "Connect Time"]
    print(tabulate(voip_table, headers=headers, tablefmt="grid"))
    
    # Summary and Recommendations
    print(f"\n{Fore.CYAN}{'='*80}")
    print("📋 SUMMARY & RECOMMENDATIONS")
    print(f"{'='*80}{Style.RESET_ALL}\n")
    
    if problem_lines:
        print(f"{Fore.RED}🚨 CRITICAL ISSUES DETECTED:{Style.RESET_ALL}")
        for line in problem_lines:
            print(f"{Fore.RED}   ⚠️  {line['isp']} ({line['router_name']}){Style.RESET_ALL}")
            if line['avg_packet_loss'] > 2:
                print(f"      → High packet loss: {line['avg_packet_loss']:.1f}%")
            if line['avg_jitter'] > 30:
                print(f"      → High jitter: {line['avg_jitter']:.1f}ms")
            if line['avg_latency'] > 100:
                print(f"      → High latency: {line['avg_latency']:.1f}ms")
        print(f"\n{Fore.RED}   ACTION: Disable these lines in your load balancer!{Style.RESET_ALL}\n")
    
    if voip_problems:
        print(f"{Fore.RED}🚨 VoIP CONNECTION PROBLEMS:{Style.RESET_ALL}")
        for service in voip_problems:
            print(f"{Fore.RED}   ⚠️  {service.upper()} is unreachable{Style.RESET_ALL}")
        print()
    
    if best_line:
        print(f"{Fore.GREEN}✅ BEST LINE FOR VOIP CALLS:{Style.RESET_ALL}")
        print(f"{Fore.GREEN}   🏆 {best_line['isp']} ({best_line['router_name']}){Style.RESET_ALL}")
        print(f"      → Jitter: {best_line['avg_jitter']:.1f}ms")
        print(f"      → Latency: {best_line['avg_latency']:.1f}ms")
        print(f"      → Packet Loss: {best_line['avg_packet_loss']:.1f}%")
        print(f"\n{Fore.GREEN}   ACTION: Route VoIP traffic through this line!{Style.RESET_ALL}\n")
    
    # Overall health
    healthy_count = sum(1 for r in isp_results if r['health'] == 'HEALTHY')
    warning_count = sum(1 for r in isp_results if r['health'] == 'WARNING')
    critical_count = sum(1 for r in isp_results if r['health'] == 'CRITICAL')
    
    print(f"{Fore.CYAN}📊 OVERALL NETWORK HEALTH:{Style.RESET_ALL}")
    print(f"   {Fore.GREEN}✅ Healthy:{Style.RESET_ALL} {healthy_count}/{len(isp_results)} lines")
    print(f"   {Fore.YELLOW}⚠️  Warning:{Style.RESET_ALL} {warning_count}/{len(isp_results)} lines")
    print(f"   {Fore.RED}🚨 Critical:{Style.RESET_ALL} {critical_count}/{len(isp_results)} lines")
    
    if critical_count == 0 and voip_problems == []:
        print(f"\n{Fore.GREEN}🎉 All systems operational! Your network is healthy.{Style.RESET_ALL}")
    elif critical_count > len(isp_results) / 2:
        print(f"\n{Fore.RED}⚠️  WARNING: More than half of your lines have issues!{Style.RESET_ALL}")
        print(f"{Fore.RED}   Contact your ISPs immediately.{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
    print(f"\n💡 Tip: Run 'python3 network_monitor.py' for continuous monitoring")
    print(f"💡 Tip: Run 'python3 web_dashboard.py' for web-based dashboard\n")


if __name__ == "__main__":
    try:
        asyncio.run(run_quick_test())
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Test interrupted by user{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}")
        print(f"Make sure config.json is properly configured.")
        sys.exit(1)

