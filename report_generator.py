#!/usr/bin/env python3
"""
Comprehensive Network Report Generator
Creates before/after comparison reports with PDF export
"""

import json
import os
from datetime import datetime
from typing import Dict, List
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas


class NetworkReportGenerator:
    """Generate comprehensive network reports"""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(f"{data_dir}/charts", exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom styles for the report"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#764ba2'),
            spaceAfter=10
        ))
    
    def save_snapshot(self, data: Dict, label: str = None):
        """Save a snapshot of current network state"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        label = label or timestamp
        
        snapshot = {
            'timestamp': datetime.now().isoformat(),
            'label': label,
            'data': data
        }
        
        filename = f"{self.data_dir}/snapshot_{label}_{timestamp}.json"
        with open(filename, 'w') as f:
            json.dump(snapshot, f, indent=2)
        
        return filename
    
    def load_snapshot(self, filename: str) -> Dict:
        """Load a saved snapshot"""
        with open(filename, 'r') as f:
            return json.load(f)
    
    def list_snapshots(self) -> List[Dict]:
        """List all available snapshots"""
        snapshots = []
        for file in os.listdir(self.data_dir):
            if file.startswith('snapshot_') and file.endswith('.json'):
                filepath = os.path.join(self.data_dir, file)
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    snapshots.append({
                        'filename': file,
                        'filepath': filepath,
                        'timestamp': data['timestamp'],
                        'label': data['label']
                    })
        
        return sorted(snapshots, key=lambda x: x['timestamp'], reverse=True)
    
    def create_comparison_charts(self, before_data: Dict, after_data: Dict) -> Dict:
        """Create comparison charts"""
        charts = {}
        
        # Jitter comparison
        chart_path = self._create_jitter_comparison_chart(before_data, after_data)
        if chart_path:
            charts['jitter'] = chart_path
        
        # Latency comparison
        chart_path = self._create_latency_comparison_chart(before_data, after_data)
        if chart_path:
            charts['latency'] = chart_path
        
        # Packet loss comparison
        chart_path = self._create_packet_loss_chart(before_data, after_data)
        if chart_path:
            charts['packet_loss'] = chart_path
        
        # Health status pie chart
        chart_path = self._create_health_status_chart(before_data, after_data)
        if chart_path:
            charts['health_status'] = chart_path
        
        return charts
    
    def _create_jitter_comparison_chart(self, before: Dict, after: Dict) -> str:
        """Create jitter comparison bar chart"""
        try:
            before_isps = before['data'].get('isp_results', [])
            after_isps = after['data'].get('isp_results', [])
            
            if not before_isps or not after_isps:
                return None
            
            labels = [isp['isp'] for isp in before_isps]
            before_values = [isp['avg_jitter'] for isp in before_isps]
            after_values = [isp['avg_jitter'] for isp in after_isps]
            
            x = range(len(labels))
            width = 0.35
            
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.bar([i - width/2 for i in x], before_values, width, label='Before', color='#ef4444')
            ax.bar([i + width/2 for i in x], after_values, width, label='After', color='#10b981')
            
            ax.set_xlabel('ISP')
            ax.set_ylabel('Jitter (ms)')
            ax.set_title('Jitter Comparison: Before vs After')
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha='right')
            ax.legend()
            ax.axhline(y=30, color='r', linestyle='--', label='Threshold (30ms)')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            path = f"{self.data_dir}/charts/jitter_comparison.png"
            plt.savefig(path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return path
        except Exception as e:
            print(f"Error creating jitter chart: {e}")
            return None
    
    def _create_latency_comparison_chart(self, before: Dict, after: Dict) -> str:
        """Create latency comparison chart"""
        try:
            before_isps = before['data'].get('isp_results', [])
            after_isps = after['data'].get('isp_results', [])
            
            if not before_isps or not after_isps:
                return None
            
            labels = [isp['isp'] for isp in before_isps]
            before_values = [isp['avg_latency'] for isp in before_isps]
            after_values = [isp['avg_latency'] for isp in after_isps]
            
            x = range(len(labels))
            width = 0.35
            
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.bar([i - width/2 for i in x], before_values, width, label='Before', color='#f59e0b')
            ax.bar([i + width/2 for i in x], after_values, width, label='After', color='#3b82f6')
            
            ax.set_xlabel('ISP')
            ax.set_ylabel('Latency (ms)')
            ax.set_title('Latency Comparison: Before vs After')
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha='right')
            ax.legend()
            ax.axhline(y=100, color='r', linestyle='--', label='Threshold (100ms)')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            path = f"{self.data_dir}/charts/latency_comparison.png"
            plt.savefig(path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return path
        except Exception as e:
            print(f"Error creating latency chart: {e}")
            return None
    
    def _create_packet_loss_chart(self, before: Dict, after: Dict) -> str:
        """Create packet loss comparison chart"""
        try:
            before_isps = before['data'].get('isp_results', [])
            after_isps = after['data'].get('isp_results', [])
            
            if not before_isps or not after_isps:
                return None
            
            labels = [isp['isp'] for isp in before_isps]
            before_values = [isp['avg_packet_loss'] for isp in before_isps]
            after_values = [isp['avg_packet_loss'] for isp in after_isps]
            
            x = range(len(labels))
            width = 0.35
            
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.bar([i - width/2 for i in x], before_values, width, label='Before', color='#dc2626')
            ax.bar([i + width/2 for i in x], after_values, width, label='After', color='#059669')
            
            ax.set_xlabel('ISP')
            ax.set_ylabel('Packet Loss (%)')
            ax.set_title('Packet Loss Comparison: Before vs After')
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha='right')
            ax.legend()
            ax.axhline(y=2, color='r', linestyle='--', label='Threshold (2%)')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            path = f"{self.data_dir}/charts/packet_loss_comparison.png"
            plt.savefig(path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return path
        except Exception as e:
            print(f"Error creating packet loss chart: {e}")
            return None
    
    def _create_health_status_chart(self, before: Dict, after: Dict) -> str:
        """Create health status pie charts"""
        try:
            before_isps = before['data'].get('isp_results', [])
            after_isps = after['data'].get('isp_results', [])
            
            if not before_isps or not after_isps:
                return None
            
            # Count health statuses
            before_health = {'HEALTHY': 0, 'WARNING': 0, 'CRITICAL': 0}
            after_health = {'HEALTHY': 0, 'WARNING': 0, 'CRITICAL': 0}
            
            for isp in before_isps:
                before_health[isp['health']] = before_health.get(isp['health'], 0) + 1
            
            for isp in after_isps:
                after_health[isp['health']] = after_health.get(isp['health'], 0) + 1
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
            
            colors_map = {'HEALTHY': '#10b981', 'WARNING': '#f59e0b', 'CRITICAL': '#ef4444'}
            
            # Before pie chart
            before_labels = [k for k, v in before_health.items() if v > 0]
            before_sizes = [v for v in before_health.values() if v > 0]
            before_colors = [colors_map[k] for k in before_labels]
            
            ax1.pie(before_sizes, labels=before_labels, colors=before_colors, autopct='%1.1f%%', startangle=90)
            ax1.set_title('Network Health: Before')
            
            # After pie chart
            after_labels = [k for k, v in after_health.items() if v > 0]
            after_sizes = [v for v in after_health.values() if v > 0]
            after_colors = [colors_map[k] for k in after_labels]
            
            ax2.pie(after_sizes, labels=after_labels, colors=after_colors, autopct='%1.1f%%', startangle=90)
            ax2.set_title('Network Health: After')
            
            plt.tight_layout()
            path = f"{self.data_dir}/charts/health_status.png"
            plt.savefig(path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return path
        except Exception as e:
            print(f"Error creating health status chart: {e}")
            return None
    
    def generate_pdf_report(self, before_snapshot: str, after_snapshot: str, 
                          output_filename: str = None) -> str:
        """Generate comprehensive PDF report"""
        
        # Load snapshots
        before = self.load_snapshot(before_snapshot)
        after = self.load_snapshot(after_snapshot)
        
        # Generate charts
        charts = self.create_comparison_charts(before, after)
        
        # Create PDF
        if not output_filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"{self.data_dir}/network_report_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(output_filename, pagesize=letter,
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title Page
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph("Network Performance Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph("Before & After Comparison", self.styles['Heading2']))
        story.append(Spacer(1, 0.5*inch))
        
        # Report details
        details = f"""
        <b>Report Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>Before Snapshot:</b> {before['label']} ({before['timestamp']})<br/>
        <b>After Snapshot:</b> {after['label']} ({after['timestamp']})<br/>
        <b>Company:</b> Alexandria, Egypt<br/>
        """
        story.append(Paragraph(details, self.styles['Normal']))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.2*inch))
        
        summary = self._generate_executive_summary(before, after)
        for item in summary:
            story.append(Paragraph(item, self.styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        story.append(PageBreak())
        
        # Network Health Comparison
        story.append(Paragraph("Network Health Overview", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.2*inch))
        
        if charts.get('health_status'):
            img = Image(charts['health_status'], width=6*inch, height=2.5*inch)
            story.append(img)
            story.append(Spacer(1, 0.2*inch))
        
        # Detailed Metrics
        story.append(PageBreak())
        story.append(Paragraph("Detailed Metrics Comparison", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.2*inch))
        
        # ISP Comparison Table
        story.append(Paragraph("ISP Line Comparison", self.styles['SubSection']))
        isp_table = self._create_isp_comparison_table(before, after)
        if isp_table:
            story.append(isp_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Jitter Comparison
        story.append(PageBreak())
        story.append(Paragraph("Jitter Analysis", self.styles['SubSection']))
        story.append(Spacer(1, 0.2*inch))
        if charts.get('jitter'):
            img = Image(charts['jitter'], width=6*inch, height=3.6*inch)
            story.append(img)
            story.append(Spacer(1, 0.2*inch))
        
        # Latency Comparison
        story.append(Paragraph("Latency Analysis", self.styles['SubSection']))
        story.append(Spacer(1, 0.2*inch))
        if charts.get('latency'):
            img = Image(charts['latency'], width=6*inch, height=3.6*inch)
            story.append(img)
            story.append(Spacer(1, 0.2*inch))
        
        # Packet Loss Comparison
        story.append(PageBreak())
        story.append(Paragraph("Packet Loss Analysis", self.styles['SubSection']))
        story.append(Spacer(1, 0.2*inch))
        if charts.get('packet_loss'):
            img = Image(charts['packet_loss'], width=6*inch, height=3.6*inch)
            story.append(img)
            story.append(Spacer(1, 0.2*inch))
        
        # Load Balancer Status
        story.append(PageBreak())
        story.append(Paragraph("Load Balancer Performance", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.2*inch))
        
        lb_table = self._create_load_balancer_table(before, after)
        if lb_table:
            story.append(lb_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Recommendations
        story.append(PageBreak())
        story.append(Paragraph("Recommendations & Next Steps", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.2*inch))
        
        recommendations = self._generate_recommendations(before, after)
        for rec in recommendations:
            story.append(Paragraph(f"• {rec}", self.styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story)
        
        return output_filename
    
    def _generate_executive_summary(self, before: Dict, after: Dict) -> List[str]:
        """Generate executive summary"""
        summary = []
        
        before_isps = before['data'].get('isp_results', [])
        after_isps = after['data'].get('isp_results', [])
        
        if not before_isps or not after_isps:
            return ["<b>No data available for comparison</b>"]
        
        # Calculate improvements
        before_avg_jitter = sum(isp['avg_jitter'] for isp in before_isps) / len(before_isps)
        after_avg_jitter = sum(isp['avg_jitter'] for isp in after_isps) / len(after_isps)
        jitter_improvement = ((before_avg_jitter - after_avg_jitter) / before_avg_jitter) * 100
        
        before_avg_latency = sum(isp['avg_latency'] for isp in before_isps) / len(before_isps)
        after_avg_latency = sum(isp['avg_latency'] for isp in after_isps) / len(after_isps)
        latency_improvement = ((before_avg_latency - after_avg_latency) / before_avg_latency) * 100
        
        before_avg_loss = sum(isp['avg_packet_loss'] for isp in before_isps) / len(before_isps)
        after_avg_loss = sum(isp['avg_packet_loss'] for isp in after_isps) / len(after_isps)
        loss_improvement = ((before_avg_loss - after_avg_loss) / before_avg_loss) * 100 if before_avg_loss > 0 else 0
        
        # Health status
        before_healthy = sum(1 for isp in before_isps if isp['health'] == 'HEALTHY')
        after_healthy = sum(1 for isp in after_isps if isp['health'] == 'HEALTHY')
        
        summary.append(f"<b>Overall Performance Change:</b>")
        summary.append(f"  • Average Jitter: {before_avg_jitter:.1f}ms → {after_avg_jitter:.1f}ms ({jitter_improvement:+.1f}%)")
        summary.append(f"  • Average Latency: {before_avg_latency:.1f}ms → {after_avg_latency:.1f}ms ({latency_improvement:+.1f}%)")
        summary.append(f"  • Average Packet Loss: {before_avg_loss:.2f}% → {after_avg_loss:.2f}% ({loss_improvement:+.1f}%)")
        summary.append(f"  • Healthy ISP Lines: {before_healthy}/{len(before_isps)} → {after_healthy}/{len(after_isps)}")
        
        return summary
    
    def _create_isp_comparison_table(self, before: Dict, after: Dict) -> Table:
        """Create ISP comparison table"""
        before_isps = before['data'].get('isp_results', [])
        after_isps = after['data'].get('isp_results', [])
        
        if not before_isps or not after_isps:
            return None
        
        data = [['ISP', 'Metric', 'Before', 'After', 'Change']]
        
        for i, (b_isp, a_isp) in enumerate(zip(before_isps, after_isps)):
            # Jitter row
            jitter_change = a_isp['avg_jitter'] - b_isp['avg_jitter']
            data.append([
                b_isp['isp'],
                'Jitter (ms)',
                f"{b_isp['avg_jitter']:.1f}",
                f"{a_isp['avg_jitter']:.1f}",
                f"{jitter_change:+.1f}"
            ])
            
            # Latency row
            latency_change = a_isp['avg_latency'] - b_isp['avg_latency']
            data.append([
                '',
                'Latency (ms)',
                f"{b_isp['avg_latency']:.1f}",
                f"{a_isp['avg_latency']:.1f}",
                f"{latency_change:+.1f}"
            ])
            
            # Packet loss row
            loss_change = a_isp['avg_packet_loss'] - b_isp['avg_packet_loss']
            data.append([
                '',
                'Packet Loss (%)',
                f"{b_isp['avg_packet_loss']:.2f}",
                f"{a_isp['avg_packet_loss']:.2f}",
                f"{loss_change:+.2f}"
            ])
        
        table = Table(data, colWidths=[1.5*inch, 1.3*inch, 1*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ]))
        
        return table
    
    def _create_load_balancer_table(self, before: Dict, after: Dict) -> Table:
        """Create load balancer comparison table"""
        before_lb = before['data'].get('load_balancer', {})
        after_lb = after['data'].get('load_balancer', {})
        
        if not before_lb or not after_lb:
            return None
        
        # Handle two-tier setup
        if before_lb.get('architecture') == 'two-tier':
            data = [['Load Balancer', 'Metric', 'Before', 'After', 'Change']]
            
            # Primary LB
            b_primary = before_lb.get('primary', {})
            a_primary = after_lb.get('primary', {})
            
            if b_primary and a_primary:
                loss_change = a_primary.get('packet_loss', 0) - b_primary.get('packet_loss', 0)
                latency_change = a_primary.get('avg_latency', 0) - b_primary.get('avg_latency', 0)
                
                data.append([
                    'Primary (10.10.10.1)',
                    'Packet Loss (%)',
                    f"{b_primary.get('packet_loss', 0):.1f}",
                    f"{a_primary.get('packet_loss', 0):.1f}",
                    f"{loss_change:+.1f}"
                ])
                data.append([
                    '',
                    'Latency (ms)',
                    f"{b_primary.get('avg_latency', 0):.1f}",
                    f"{a_primary.get('avg_latency', 0):.1f}",
                    f"{latency_change:+.1f}"
                ])
            
            # Secondary LB
            b_secondary = before_lb.get('secondary', {})
            a_secondary = after_lb.get('secondary', {})
            
            if b_secondary and a_secondary:
                loss_change = a_secondary.get('packet_loss', 0) - b_secondary.get('packet_loss', 0)
                latency_change = a_secondary.get('avg_latency', 0) - b_secondary.get('avg_latency', 0)
                
                data.append([
                    'Secondary (192.168.0.1)',
                    'Packet Loss (%)',
                    f"{b_secondary.get('packet_loss', 0):.1f}",
                    f"{a_secondary.get('packet_loss', 0):.1f}",
                    f"{loss_change:+.1f}"
                ])
                data.append([
                    '',
                    'Latency (ms)',
                    f"{b_secondary.get('avg_latency', 0):.1f}",
                    f"{a_secondary.get('avg_latency', 0):.1f}",
                    f"{latency_change:+.1f}"
                ])
        else:
            # Single LB
            data = [['Metric', 'Before', 'After', 'Change']]
            
            loss_change = after_lb.get('packet_loss', 0) - before_lb.get('packet_loss', 0)
            latency_change = after_lb.get('avg_latency', 0) - before_lb.get('avg_latency', 0)
            
            data.append([
                'Packet Loss (%)',
                f"{before_lb.get('packet_loss', 0):.1f}",
                f"{after_lb.get('packet_loss', 0):.1f}",
                f"{loss_change:+.1f}"
            ])
            data.append([
                'Latency (ms)',
                f"{before_lb.get('avg_latency', 0):.1f}",
                f"{after_lb.get('avg_latency', 0):.1f}",
                f"{latency_change:+.1f}"
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        return table
    
    def _generate_recommendations(self, before: Dict, after: Dict) -> List[str]:
        """Generate recommendations based on comparison"""
        recommendations = []
        
        after_isps = after['data'].get('isp_results', [])
        
        # Check for issues
        for isp in after_isps:
            if isp['health'] == 'CRITICAL':
                if isp['avg_jitter'] > 30:
                    recommendations.append(f"<b>{isp['isp']}:</b> High jitter ({isp['avg_jitter']:.1f}ms). Contact ISP or disable this line for VoIP traffic.")
                if isp['avg_packet_loss'] > 2:
                    recommendations.append(f"<b>{isp['isp']}:</b> High packet loss ({isp['avg_packet_loss']:.1f}%). Check for congestion or ISP issues.")
        
        # General recommendations
        recommendations.append("Monitor network during peak business hours to identify patterns.")
        recommendations.append("Configure load balancer to prioritize VoIP traffic (ports 5060-5061, 10000-20000).")
        recommendations.append("Enable automatic ISP failover based on jitter and packet loss thresholds.")
        recommendations.append("Schedule regular network health checks and generate monthly reports.")
        
        return recommendations


def main():
    """Example usage"""
    generator = NetworkReportGenerator()
    
    print("Network Report Generator")
    print("========================")
    print("\nAvailable snapshots:")
    
    snapshots = generator.list_snapshots()
    if not snapshots:
        print("No snapshots found. Create snapshots first using the web interface.")
        return
    
    for i, snap in enumerate(snapshots):
        print(f"{i+1}. {snap['label']} - {snap['timestamp']}")
    
    if len(snapshots) < 2:
        print("\nNeed at least 2 snapshots for comparison report.")
        return
    
    print("\nGenerating report for most recent two snapshots...")
    pdf_file = generator.generate_pdf_report(
        snapshots[1]['filepath'],  # Before (older)
        snapshots[0]['filepath']   # After (newer)
    )
    
    print(f"\n✅ Report generated: {pdf_file}")


if __name__ == "__main__":
    main()

