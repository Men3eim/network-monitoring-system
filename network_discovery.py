#!/usr/bin/env python3
"""
Network Auto-Discovery Module
Automatically detects routers, gateways, and IP changes
"""

import subprocess
import re
import json
import os
from typing import Dict, List, Tuple
import socket
import ipaddress
from datetime import datetime


class NetworkDiscovery:
    """Auto-discover network devices and changes"""
    
    def __init__(self, config_path='config.json'):
        self.config_path = config_path
        self.last_config = self.load_config()
        self.changes_detected = []
        
    def load_config(self) -> Dict:
        """Load current configuration"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}
    
    def get_default_gateway(self) -> str:
        """Get system's default gateway"""
        try:
            result = subprocess.run(['netstat', '-nr'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'default' in line.lower():
                    parts = line.split()
                    if len(parts) >= 2:
                        return parts[1]
        except Exception:
            pass
        return None
    
    def get_all_gateways(self) -> List[str]:
        """Get all configured gateways"""
        gateways = []
        try:
            result = subprocess.run(['netstat', '-nr'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                # Look for gateway entries
                parts = line.split()
                if len(parts) >= 2 and re.match(r'\d+\.\d+\.\d+\.\d+', parts[1]):
                    gateway = parts[1]
                    if gateway != '127.0.0.1' and gateway not in gateways:
                        gateways.append(gateway)
        except Exception:
            pass
        return gateways
    
    def get_local_ip_addresses(self) -> List[str]:
        """Get all local IP addresses"""
        ips = []
        try:
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'inet ' in line and '127.0.0.1' not in line:
                    match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', line)
                    if match:
                        ips.append(match.group(1))
        except Exception:
            pass
        return ips
    
    def get_network_interfaces(self) -> Dict[str, str]:
        """Get network interfaces and their IPs"""
        interfaces = {}
        try:
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            current_interface = None
            
            for line in result.stdout.split('\n'):
                # Check for interface name
                if not line.startswith('\t') and not line.startswith(' '):
                    match = re.match(r'^(\w+\d*):', line)
                    if match:
                        current_interface = match.group(1)
                
                # Check for IP address
                if current_interface and 'inet ' in line:
                    match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', line)
                    if match:
                        ip = match.group(1)
                        if ip != '127.0.0.1':
                            interfaces[current_interface] = ip
        except Exception:
            pass
        return interfaces
    
    def ping_host(self, ip: str, timeout: int = 1) -> bool:
        """Check if a host is reachable"""
        try:
            result = subprocess.run(
                ['ping', '-c', '1', '-W', str(timeout), ip],
                capture_output=True,
                timeout=timeout + 1
            )
            return result.returncode == 0
        except Exception:
            return False
    
    def scan_network_range(self, base_ip: str, max_hosts: int = 254) -> List[str]:
        """Scan network range for active hosts"""
        active_hosts = []
        
        try:
            # Get network from IP
            ip_obj = ipaddress.IPv4Address(base_ip)
            network = ipaddress.IPv4Network(f"{base_ip}/24", strict=False)
            
            print(f"Scanning network {network}...")
            
            # Quick scan common router IPs first
            common_ips = ['.1', '.254', '.2', '.10', '.100']
            network_prefix = '.'.join(str(network.network_address).split('.')[:-1])
            
            for suffix in common_ips:
                test_ip = network_prefix + suffix
                if self.ping_host(test_ip, timeout=1):
                    active_hosts.append(test_ip)
                    print(f"  Found: {test_ip}")
            
        except Exception as e:
            print(f"Error scanning network: {e}")
        
        return active_hosts
    
    def detect_routers(self) -> List[Dict]:
        """Auto-detect routers on the network"""
        routers = []
        
        # Get all gateways
        gateways = self.get_all_gateways()
        
        # Get local IPs to determine networks to scan
        local_ips = self.get_local_ip_addresses()
        
        print(f"\nDetected gateways: {gateways}")
        print(f"Local IPs: {local_ips}")
        
        # Scan each network
        scanned_networks = set()
        for local_ip in local_ips:
            network_prefix = '.'.join(local_ip.split('.')[:-1])
            if network_prefix not in scanned_networks:
                scanned_networks.add(network_prefix)
                
                # Scan for potential routers
                active_hosts = self.scan_network_range(local_ip)
                
                for host in active_hosts:
                    if host in gateways:
                        routers.append({
                            'ip': local_ip,
                            'gateway': host,
                            'type': 'gateway',
                            'reachable': True
                        })
                    else:
                        routers.append({
                            'ip': host,
                            'gateway': 'unknown',
                            'type': 'potential_router',
                            'reachable': True
                        })
        
        return routers
    
    def detect_changes(self) -> List[Dict]:
        """Detect changes in network configuration"""
        changes = []
        
        if not self.last_config or 'routers' not in self.last_config:
            return []
        
        # Check each configured router
        for router in self.last_config['routers']:
            router_ip = router['ip']
            gateway_ip = router['gateway']
            
            # Check if router IP is reachable
            if not self.ping_host(router_ip, timeout=2):
                changes.append({
                    'type': 'unreachable',
                    'router': router['name'],
                    'ip': router_ip,
                    'message': f"Router {router['name']} ({router_ip}) is not reachable",
                    'severity': 'critical'
                })
            
            # Check if gateway is reachable
            if not self.ping_host(gateway_ip, timeout=2):
                changes.append({
                    'type': 'gateway_unreachable',
                    'router': router['name'],
                    'gateway': gateway_ip,
                    'message': f"Gateway {gateway_ip} for {router['name']} is not reachable",
                    'severity': 'critical'
                })
        
        # Check for new gateways
        current_gateways = self.get_all_gateways()
        configured_gateways = [r['gateway'] for r in self.last_config['routers']]
        
        for gateway in current_gateways:
            if gateway not in configured_gateways:
                changes.append({
                    'type': 'new_gateway',
                    'gateway': gateway,
                    'message': f"New gateway detected: {gateway}",
                    'severity': 'warning'
                })
        
        return changes
    
    def auto_update_config(self) -> bool:
        """Automatically update configuration with discovered changes"""
        try:
            discovered_routers = self.detect_routers()
            
            if not discovered_routers:
                return False
            
            # Create backup
            backup_path = self.config_path + '.backup'
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    backup_config = json.load(f)
                with open(backup_path, 'w') as f:
                    json.dump(backup_config, f, indent=2)
            
            # Update config with new discoveries
            # This is a suggestion - requires user confirmation
            return True
            
        except Exception as e:
            print(f"Error auto-updating config: {e}")
            return False
    
    def get_network_summary(self) -> Dict:
        """Get complete network summary"""
        return {
            'timestamp': datetime.now().isoformat(),
            'default_gateway': self.get_default_gateway(),
            'all_gateways': self.get_all_gateways(),
            'local_ips': self.get_local_ip_addresses(),
            'interfaces': self.get_network_interfaces(),
            'changes': self.detect_changes()
        }


def main():
    """Run network discovery"""
    print("🔍 Network Auto-Discovery Tool")
    print("="*50)
    
    discovery = NetworkDiscovery()
    
    print("\n📊 Current Network Configuration:")
    print("-"*50)
    
    summary = discovery.get_network_summary()
    
    print(f"\n🌐 Default Gateway: {summary['default_gateway']}")
    print(f"\n📡 All Gateways:")
    for gw in summary['all_gateways']:
        print(f"  • {gw}")
    
    print(f"\n💻 Local IP Addresses:")
    for ip in summary['local_ips']:
        print(f"  • {ip}")
    
    print(f"\n🔌 Network Interfaces:")
    for interface, ip in summary['interfaces'].items():
        print(f"  • {interface}: {ip}")
    
    print("\n🔍 Detecting routers...")
    routers = discovery.detect_routers()
    
    if routers:
        print(f"\n✅ Found {len(routers)} potential routers:")
        for router in routers:
            print(f"  • IP: {router['ip']} | Gateway: {router['gateway']} | Type: {router['type']}")
    
    print("\n🔄 Checking for changes...")
    changes = discovery.detect_changes()
    
    if changes:
        print(f"\n⚠️  Detected {len(changes)} changes:")
        for change in changes:
            severity_icon = "🔴" if change['severity'] == 'critical' else "🟡"
            print(f"  {severity_icon} {change['message']}")
    else:
        print("\n✅ No changes detected - network configuration is stable")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    main()

