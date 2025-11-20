#!/usr/bin/env python3
"""
Speed Test Scheduler
Automatically runs speed tests every 15 minutes and exports to Google Sheets
"""

import json
import time
import schedule
import sys
import os
from datetime import datetime
from typing import Optional

try:
    from colorama import Fore, Style, init
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", 
                          "colorama", "schedule"])
    from colorama import Fore, Style, init

init(autoreset=True)

# Import our modules
from speed_test import SpeedTestRunner


class SpeedMonitorScheduler:
    """Scheduler for periodic speed tests"""
    
    def __init__(self, config_path: str = 'config.json'):
        self.config_path = config_path
        
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.speed_config = self.config.get('speed_test', {})
        self.interval_minutes = self.speed_config.get('interval_minutes', 15)
        
        self.test_runner = None
        self.test_count = 0
        self.start_time = datetime.now()
        self.last_test_time = None
        
        print(f"{Fore.CYAN}{'='*70}")
        print(f"    SPEED MONITOR SCHEDULER")
        print(f"    {self.config['company']['name']}")
        print(f"{'='*70}{Style.RESET_ALL}")
        print(f"\n⏰ Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📊 Test Interval: Every {self.interval_minutes} minutes")
        print(f"📤 Google Sheets Export: {'Enabled' if self.config.get('google_sheets', {}).get('enabled') else 'Disabled'}")
        print(f"\n")
    
    def run_speed_test(self):
        """Run a complete speed test cycle"""
        try:
            print(f"\n{Fore.GREEN}{'='*70}")
            print(f"    STARTING SCHEDULED SPEED TEST #{self.test_count + 1}")
            print(f"    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*70}{Style.RESET_ALL}\n")
            
            # Initialize test runner
            if not self.test_runner:
                self.test_runner = SpeedTestRunner(self.config_path)
            
            # Run tests on all routers
            results = self.test_runner.test_all_routers()
            
            # Save results locally
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"data/speed_test_{timestamp}.json"
            self.test_runner.save_results(results, filename)
            
            # Export to Google Sheets
            exported = False
            
            if self.config.get('google_sheets', {}).get('enabled'):
                try:
                    from google_sheets_integration import export_to_google
                    export_success = export_to_google(results, self.config_path)
                    if export_success:
                        print(f"{Fore.GREEN}✓ Data exported to Google Sheets{Style.RESET_ALL}")
                        exported = True
                    else:
                        print(f"{Fore.YELLOW}⚠️  Google export failed, data saved locally{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.YELLOW}⚠️  Google export error: {e}{Style.RESET_ALL}")
                    print(f"Data saved locally to {filename}")
            
            if not exported:
                print(f"{Fore.CYAN}ℹ️  Google Sheets export disabled{Style.RESET_ALL}")
            
            # Update counters
            self.test_count += 1
            self.last_test_time = datetime.now()
            
            # Display summary
            print(f"\n{Fore.GREEN}{'='*70}")
            print(f"    TEST CYCLE COMPLETE")
            print(f"{'='*70}{Style.RESET_ALL}")
            print(f"✓ Total tests completed: {self.test_count}")
            print(f"✓ Next test in {self.interval_minutes} minutes")
            print(f"⏰ Next test at: {self.get_next_run_time()}")
            print(f"\n{'='*70}\n")
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"{Fore.RED}✗ Test cycle error: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
    
    def get_next_run_time(self) -> str:
        """Calculate and format next run time"""
        if self.last_test_time:
            from datetime import timedelta
            next_run = self.last_test_time + timedelta(minutes=self.interval_minutes)
            return next_run.strftime('%Y-%m-%d %H:%M:%S')
        return "Calculating..."
    
    def start(self):
        """Start the scheduler"""
        if not self.speed_config.get('enabled', True):
            print(f"{Fore.YELLOW}⚠️  Speed tests are disabled in config.json{Style.RESET_ALL}")
            return
        
        # Schedule the job
        schedule.every(self.interval_minutes).minutes.do(self.run_speed_test)
        
        print(f"{Fore.GREEN}✓ Scheduler initialized{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Running initial speed test...{Style.RESET_ALL}\n")
        
        # Run initial test immediately
        self.run_speed_test()
        
        print(f"\n{Fore.CYAN}Scheduler is now running...{Style.RESET_ALL}")
        print(f"Press Ctrl+C to stop\n")
        
        # Keep running scheduled jobs
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}{'='*70}")
            print(f"    SCHEDULER STOPPED")
            print(f"{'='*70}{Style.RESET_ALL}")
            print(f"⏱️  Total runtime: {self.get_runtime()}")
            print(f"📊 Total tests completed: {self.test_count}")
            print(f"👋 Goodbye!\n")
    
    def get_runtime(self) -> str:
        """Get total runtime"""
        runtime = datetime.now() - self.start_time
        hours = runtime.seconds // 3600
        minutes = (runtime.seconds % 3600) // 60
        return f"{runtime.days}d {hours}h {minutes}m"


def main():
    """Main entry point"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    
    if not os.path.exists(config_file):
        print(f"{Fore.RED}❌ Configuration file not found: {config_file}{Style.RESET_ALL}")
        return
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    scheduler = SpeedMonitorScheduler(config_file)
    scheduler.start()


if __name__ == "__main__":
    main()

