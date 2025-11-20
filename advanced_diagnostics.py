#!/usr/bin/env python3
"""
Advanced Network Diagnostics
Identifies exactly where network issues occur in the chain:
ISP → Load Balancer → Access Points → Clients
"""

import subprocess
import re
import statistics
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import json
import asyncio


class PathAnalyzer:
    """Analyze network path and identify issue location"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.load_balancer_ip = config.get('load_balancer', {}).get('ip', '10.10.10.1')
        
    def traceroute_to_destination(self, destination: str, max_hops: int = 15) -> List[Dict]:
        """Perform traceroute and analyze each hop"""
        hops = []
        
        try:
            # Use traceroute with ICMP
            result = subprocess.run(
                ['traceroute', '-I', '-m', str(max_hops), '-q', '1', '-w', '2', destination],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            current_hop = 0
            for line in result.stdout.split('\n'):
                if not line.strip():
                    continue
                
                # Parse hop number
                hop_match = re.match(r'\s*(\d+)\s+', line)
                if hop_match:
                    current_hop = int(hop_match.group(1))
                    
                    # Parse IP and latency
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    latency_match = re.search(r'(\d+\.?\d*)\s*ms', line)
                    
                    hop_data = {
                        'hop': current_hop,
                        'ip': ip_match.group(1) if ip_match else None,
                        'latency': float(latency_match.group(1)) if latency_match else None,
                        'is_load_balancer': False,
                        'is_local': False,
                        'is_isp': False
                    }
                    
                    if hop_data['ip']:
                        # Classify the hop
                        if hop_data['ip'] == self.load_balancer_ip:
                            hop_data['is_load_balancer'] = True
                            hop_data['name'] = 'Load Balancer'
                        elif hop_data['ip'].startswith('192.168.') or hop_data['ip'].startswith('10.'):
                            hop_data['is_local'] = True
                            hop_data['name'] = 'Local Network'
                        else:
                            hop_data['is_isp'] = True
                            hop_data['name'] = 'ISP Hop'
                        
                        hops.append(hop_data)
                    
        except Exception as e:
            print(f"Traceroute error: {e}")
        
        return hops
    
    def analyze_path(self, destination: str) -> Dict:
        """Analyze complete path and identify problem location"""
        hops = self.traceroute_to_destination(destination)
        
        analysis = {
            'destination': destination,
            'total_hops': len(hops),
            'hops': hops,
            'load_balancer_hop': None,
            'problem_location': None,
            'latency_breakdown': {
                'before_load_balancer': 0,
                'at_load_balancer': 0,
                'after_load_balancer': 0,
                'isp_path': 0
            }
        }
        
        # Find load balancer position
        lb_position = None
        for i, hop in enumerate(hops):
            if hop.get('is_load_balancer'):
                lb_position = i
                analysis['load_balancer_hop'] = hop
                break
        
        # Calculate latency breakdown
        if lb_position is not None:
            # Before LB (should be minimal - local network)
            before_lb_hops = hops[:lb_position]
            if before_lb_hops:
                analysis['latency_breakdown']['before_load_balancer'] = sum(
                    h['latency'] for h in before_lb_hops if h['latency']
                )
            
            # At LB
            if hops[lb_position]['latency']:
                analysis['latency_breakdown']['at_load_balancer'] = hops[lb_position]['latency']
            
            # After LB (ISP path)
            after_lb_hops = hops[lb_position+1:]
            if after_lb_hops:
                analysis['latency_breakdown']['after_load_balancer'] = sum(
                    h['latency'] for h in after_lb_hops if h['latency']
                )
        
        # Calculate ISP path latency
        isp_hops = [h for h in hops if h.get('is_isp')]
        if isp_hops:
            analysis['latency_breakdown']['isp_path'] = sum(
                h['latency'] for h in isp_hops if h['latency']
            )
        
        # Identify problem location
        analysis['problem_location'] = self._identify_problem(hops, lb_position)
        
        return analysis
    
    def _identify_problem(self, hops: List[Dict], lb_position: Optional[int]) -> Dict:
        """Identify where the problem is occurring"""
        problem = {
            'location': 'unknown',
            'description': '',
            'severity': 'info',
            'hop': None
        }
        
        if not hops:
            problem['location'] = 'network_unreachable'
            problem['description'] = 'Cannot reach destination - complete network failure'
            problem['severity'] = 'critical'
            return problem
        
        # Check for high latency at specific hops
        for i, hop in enumerate(hops):
            if hop['latency'] and hop['latency'] > 100:
                if lb_position and i < lb_position:
                    problem['location'] = 'before_load_balancer'
                    problem['description'] = f"High latency ({hop['latency']:.1f}ms) in local network before load balancer"
                    problem['severity'] = 'warning'
                    problem['hop'] = hop
                elif lb_position and i == lb_position:
                    problem['location'] = 'at_load_balancer'
                    problem['description'] = f"High latency ({hop['latency']:.1f}ms) at load balancer - possible overload"
                    problem['severity'] = 'critical'
                    problem['hop'] = hop
                elif lb_position and i > lb_position:
                    problem['location'] = 'after_load_balancer'
                    if hop.get('is_isp'):
                        problem['description'] = f"High latency ({hop['latency']:.1f}ms) at ISP hop - ISP routing issue"
                        problem['severity'] = 'critical'
                    else:
                        problem['description'] = f"High latency ({hop['latency']:.1f}ms) in external network"
                        problem['severity'] = 'warning'
                    problem['hop'] = hop
                else:
                    problem['location'] = 'isp_path'
                    problem['description'] = f"High latency ({hop['latency']:.1f}ms) in ISP path"
                    problem['severity'] = 'warning'
                    problem['hop'] = hop
                break
        
        # Check for latency spikes between hops
        for i in range(1, len(hops)):
            if hops[i]['latency'] and hops[i-1]['latency']:
                latency_increase = hops[i]['latency'] - hops[i-1]['latency']
                if latency_increase > 50:
                    problem['location'] = 'between_hops'
                    problem['description'] = f"Large latency spike ({latency_increase:.1f}ms) between hop {i} and {i+1}"
                    problem['severity'] = 'warning'
                    break
        
        return problem


class LoadBalancerAnalyzer:
    """Analyze load balancer health and performance"""
    
    def __init__(self, lb_ip: str):
        self.lb_ip = lb_ip
        
    async def test_load_balancer_response(self) -> Dict:
        """Test load balancer responsiveness"""
        results = []
        
        # Test with multiple pings
        for _ in range(10):
            try:
                start = datetime.now()
                result = subprocess.run(
                    ['ping', '-c', '1', '-W', '2', self.lb_ip],
                    capture_output=True,
                    timeout=3
                )
                duration = (datetime.now() - start).total_seconds() * 1000
                
                if result.returncode == 0:
                    # Parse latency from output
                    output = result.stdout.decode() if isinstance(result.stdout, bytes) else str(result.stdout)
                    match = re.search(r'time[=:](\d+\.?\d*)', output)
                    if match:
                        latency = float(match.group(1))
                        results.append({
                            'success': True,
                            'latency': latency,
                            'timestamp': datetime.now().isoformat()
                        })
                    else:
                        results.append({
                            'success': True,
                            'latency': duration,
                            'timestamp': datetime.now().isoformat()
                        })
                else:
                    results.append({
                        'success': False,
                        'latency': None,
                        'timestamp': datetime.now().isoformat()
                    })
                
                await asyncio.sleep(0.1)
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        # Analyze results
        successful = [r for r in results if r['success']]
        latencies = [r['latency'] for r in successful if r['latency']]
        
        analysis = {
            'load_balancer_ip': self.lb_ip,
            'total_tests': len(results),
            'successful': len(successful),
            'failed': len(results) - len(successful),
            'packet_loss': ((len(results) - len(successful)) / len(results) * 100) if len(results) > 0 else 0,
            'health': 'unknown'
        }
        
        if latencies:
            analysis['avg_latency'] = statistics.mean(latencies)
            analysis['min_latency'] = min(latencies)
            analysis['max_latency'] = max(latencies)
            analysis['jitter'] = statistics.stdev(latencies) if len(latencies) > 1 else 0
        
        # Determine health
        if len(results) == 0:
            analysis['health'] = 'unknown'
            analysis['issue'] = 'Unable to test load balancer - check network connectivity'
        elif analysis['packet_loss'] > 5:
            analysis['health'] = 'critical'
            analysis['issue'] = 'High packet loss - Load balancer may be overloaded or misconfigured'
        elif analysis['packet_loss'] > 2:
            analysis['health'] = 'warning'
            analysis['issue'] = 'Some packet loss detected'
        elif latencies and analysis['avg_latency'] > 10:
            analysis['health'] = 'warning'
            analysis['issue'] = 'High latency to load balancer - possible network congestion'
        elif latencies and analysis.get('jitter', 0) > 5:
            analysis['health'] = 'warning'
            analysis['issue'] = 'High jitter to load balancer - unstable connection'
        else:
            analysis['health'] = 'healthy'
            analysis['issue'] = None
        
        return analysis


class AccessPointAnalyzer:
    """Analyze access points on each floor"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    def scan_access_points(self, floor: int, subnet: str) -> List[Dict]:
        """Scan for access points on a specific floor"""
        # Common access point IPs
        common_ap_ips = ['.1', '.2', '.10', '.100', '.254']
        network_prefix = '.'.join(subnet.split('.')[:-1])
        
        access_points = []
        
        for suffix in common_ap_ips:
            ap_ip = network_prefix + suffix
            
            # Test connectivity
            try:
                result = subprocess.run(
                    ['ping', '-c', '2', '-W', '1', ap_ip],
                    capture_output=True,
                    timeout=3
                )
                
                if result.returncode == 0:
                    # Parse latency
                    latencies = re.findall(r'time=(\d+\.?\d*)', result.stdout.decode())
                    
                    ap_data = {
                        'ip': ap_ip,
                        'floor': floor,
                        'reachable': True,
                        'latencies': [float(l) for l in latencies],
                        'avg_latency': statistics.mean([float(l) for l in latencies]) if latencies else None
                    }
                    
                    access_points.append(ap_data)
            except Exception:
                pass
        
        return access_points


class ComprehensiveDiagnostics:
    """Complete diagnostic system"""
    
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.path_analyzer = PathAnalyzer(self.config)
        
        # Handle both old and new config format
        lb_config = self.config.get('load_balancer', {})
        if 'primary' in lb_config:
            # New two-tier setup
            self.primary_lb_ip = lb_config['primary']['ip']
            self.secondary_lb_ip = lb_config['secondary']['ip']
            self.has_two_tier = True
        else:
            # Old single LB setup
            self.primary_lb_ip = lb_config.get('ip', '10.10.10.1')
            self.secondary_lb_ip = None
            self.has_two_tier = False
        
        self.primary_lb_analyzer = LoadBalancerAnalyzer(self.primary_lb_ip)
        self.secondary_lb_analyzer = LoadBalancerAnalyzer(self.secondary_lb_ip) if self.secondary_lb_ip else None
        self.ap_analyzer = AccessPointAnalyzer(self.config)
    
    async def run_complete_diagnostic(self) -> Dict:
        """Run all diagnostics and create comprehensive report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {},
            'load_balancer': {},
            'isp_paths': [],
            'access_points': [],
            'recommendations': [],
            'architecture': 'two-tier' if self.has_two_tier else 'single-tier'
        }
        
        # Test load balancers
        if self.has_two_tier:
            print("Testing two-tier load balancer setup...")
            print("  Testing Primary LB (10.10.10.1)...")
            primary_result = await self.primary_lb_analyzer.test_load_balancer_response()
            print("  Testing Secondary LB (192.168.0.1)...")
            secondary_result = await self.secondary_lb_analyzer.test_load_balancer_response()
            
            report['load_balancer'] = {
                'primary': primary_result,
                'secondary': secondary_result,
                'architecture': 'two-tier'
            }
        else:
            print("Testing load balancer...")
            report['load_balancer'] = await self.primary_lb_analyzer.test_load_balancer_response()
            report['load_balancer']['architecture'] = 'single-tier'
        
        # Test path to each ISP
        print("Analyzing ISP paths...")
        test_destination = '8.8.8.8'
        
        for router in self.config['routers']:
            if router['enabled']:
                print(f"  Testing path through {router['isp']}...")
                path_analysis = self.path_analyzer.analyze_path(test_destination)
                path_analysis['router'] = router
                report['isp_paths'].append(path_analysis)
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(report)
        
        # Create summary
        report['summary'] = self._create_summary(report)
        
        return report
    
    def _generate_recommendations(self, report: Dict) -> List[Dict]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Check load balancer(s)
        lb = report['load_balancer']
        
        if lb.get('architecture') == 'two-tier':
            # Check primary LB
            primary_lb = lb.get('primary', {})
            if primary_lb.get('health') == 'critical':
                recommendations.append({
                    'priority': 'high',
                    'location': 'primary_load_balancer',
                    'issue': primary_lb.get('issue'),
                    'action': 'Primary LB (10.10.10.1) is critical. Check CPU, memory, and configuration. This affects all internal traffic distribution.',
                    'impact': 'Affects all floors and internal network distribution'
                })
            elif primary_lb.get('health') == 'warning':
                recommendations.append({
                    'priority': 'medium',
                    'location': 'primary_load_balancer',
                    'issue': primary_lb.get('issue'),
                    'action': 'Primary LB showing issues. Monitor closely and optimize QoS settings.',
                    'impact': 'May affect internal traffic distribution'
                })
            
            # Check secondary LB
            secondary_lb = lb.get('secondary', {})
            if secondary_lb.get('health') == 'critical':
                recommendations.append({
                    'priority': 'high',
                    'location': 'secondary_load_balancer',
                    'issue': secondary_lb.get('issue'),
                    'action': 'Secondary LB (192.168.0.1) is critical. Check ISP line management and routing rules. This is your ISP aggregation point!',
                    'impact': 'Affects ALL internet-bound traffic and ISP failover'
                })
            elif secondary_lb.get('health') == 'warning':
                recommendations.append({
                    'priority': 'medium',
                    'location': 'secondary_load_balancer',
                    'issue': secondary_lb.get('issue'),
                    'action': 'Secondary LB showing issues. Review ISP line health and load distribution.',
                    'impact': 'May affect ISP line management'
                })
        else:
            # Single-tier LB
            if lb.get('health') == 'critical':
                recommendations.append({
                    'priority': 'high',
                    'location': 'load_balancer',
                    'issue': lb.get('issue'),
                    'action': 'Check load balancer configuration and reduce traffic load. Consider upgrading hardware.',
                    'impact': 'Affects all ISP lines and all floors'
                })
            elif lb.get('health') == 'warning':
                recommendations.append({
                    'priority': 'medium',
                    'location': 'load_balancer',
                    'issue': lb.get('issue'),
                    'action': 'Monitor load balancer closely. Review traffic distribution settings.',
                    'impact': 'May affect VoIP quality'
                })
        
        # Check ISP paths
        for path in report['isp_paths']:
            problem = path.get('problem_location', {})
            if problem and problem.get('severity') in ['critical', 'warning']:
                recommendations.append({
                    'priority': 'high' if problem['severity'] == 'critical' else 'medium',
                    'location': problem['location'],
                    'isp': path['router']['isp'],
                    'floor': path['router']['floor'],
                    'issue': problem['description'],
                    'action': self._get_action_for_problem(problem),
                    'impact': f"Affects {path['router']['isp']} line on Floor {path['router']['floor']}"
                })
        
        return recommendations
    
    def _get_action_for_problem(self, problem: Dict) -> str:
        """Get recommended action for a problem"""
        location = problem.get('location', '')
        
        actions = {
            'before_load_balancer': 'Check local network cables and switches. Issue is in your internal network before reaching the load balancer.',
            'at_load_balancer': 'Load balancer is the bottleneck. Check CPU usage, memory, and configuration. Consider upgrading or optimizing settings.',
            'after_load_balancer': 'Issue is with ISP routing. Contact your ISP with traceroute data. This is outside your control.',
            'isp_path': 'ISP routing issue. Contact ISP support and provide specific hop information showing high latency.',
            'network_unreachable': 'Complete network failure. Check physical connections, power, and basic connectivity.'
        }
        
        return actions.get(location, 'Investigate further with network team.')
    
    def _create_summary(self, report: Dict) -> Dict:
        """Create executive summary"""
        critical_issues = [r for r in report['recommendations'] if r['priority'] == 'high']
        
        lb = report['load_balancer']
        if lb.get('architecture') == 'two-tier':
            lb_health = 'critical' if (lb.get('primary', {}).get('health') == 'critical' or 
                                      lb.get('secondary', {}).get('health') == 'critical') else \
                       'warning' if (lb.get('primary', {}).get('health') == 'warning' or 
                                   lb.get('secondary', {}).get('health') == 'warning') else 'healthy'
        else:
            lb_health = lb.get('health', 'unknown')
        
        return {
            'overall_health': 'critical' if critical_issues else 'warning' if report['recommendations'] else 'healthy',
            'total_issues': len(report['recommendations']),
            'critical_issues': len(critical_issues),
            'load_balancer_health': lb_health,
            'architecture': report.get('architecture', 'single-tier'),
            'problematic_isps': [r['isp'] for r in report['recommendations'] if 'isp' in r]
        }


async def main():
    """Run comprehensive diagnostics"""
    print("🔍 Advanced Network Diagnostics")
    print("="*60)
    print("Analyzing: ISP → Load Balancer → Access Points\n")
    
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    diagnostics = ComprehensiveDiagnostics(config_file)
    
    report = await diagnostics.run_complete_diagnostic()
    
    print("\n" + "="*60)
    print("📊 DIAGNOSTIC REPORT")
    print("="*60)
    
    # Summary
    print(f"\n📋 Summary:")
    print(f"   Overall Health: {report['summary']['overall_health'].upper()}")
    print(f"   Total Issues: {report['summary']['total_issues']}")
    print(f"   Critical Issues: {report['summary']['critical_issues']}")
    
    # Load Balancer(s)
    lb = report['load_balancer']
    if lb.get('architecture') == 'two-tier':
        print(f"\n🔀 Two-Tier Load Balancer Setup:")
        print(f"\n   PRIMARY LB ({lb['primary']['load_balancer_ip']}):")
        print(f"      Health: {lb['primary']['health'].upper()}")
        print(f"      Packet Loss: {lb['primary']['packet_loss']:.1f}%")
        if 'avg_latency' in lb['primary']:
            print(f"      Avg Latency: {lb['primary']['avg_latency']:.1f}ms")
        if lb['primary'].get('issue'):
            print(f"      ⚠️  Issue: {lb['primary']['issue']}")
        
        print(f"\n   SECONDARY LB ({lb['secondary']['load_balancer_ip']}):")
        print(f"      Health: {lb['secondary']['health'].upper()}")
        print(f"      Packet Loss: {lb['secondary']['packet_loss']:.1f}%")
        if 'avg_latency' in lb['secondary']:
            print(f"      Avg Latency: {lb['secondary']['avg_latency']:.1f}ms")
        if lb['secondary'].get('issue'):
            print(f"      ⚠️  Issue: {lb['secondary']['issue']}")
    else:
        print(f"\n🔀 Load Balancer ({lb['load_balancer_ip']}):")
        print(f"   Health: {lb['health'].upper()}")
        print(f"   Packet Loss: {lb['packet_loss']:.1f}%")
        if 'avg_latency' in lb:
            print(f"   Avg Latency: {lb['avg_latency']:.1f}ms")
        if lb.get('issue'):
            print(f"   ⚠️  Issue: {lb['issue']}")
    
    # Recommendations
    if report['recommendations']:
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(report['recommendations'], 1):
            priority_icon = "🔴" if rec['priority'] == 'high' else "🟡"
            print(f"\n   {priority_icon} {i}. {rec['location'].upper()}")
            if 'isp' in rec:
                print(f"      ISP: {rec['isp']} (Floor {rec['floor']})")
            print(f"      Issue: {rec['issue']}")
            print(f"      Action: {rec['action']}")
            print(f"      Impact: {rec['impact']}")
    else:
        print(f"\n✅ No critical issues detected!")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    asyncio.run(main())

