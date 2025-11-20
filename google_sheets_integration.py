#!/usr/bin/env python3
"""
Google Sheets Integration Module
Exports network speed test results to Google Sheets
"""

import json
import requests
import time
from datetime import datetime
from typing import Dict, List, Optional
import os
import sys

try:
    from colorama import Fore, Style, init
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "colorama"])
    from colorama import Fore, Style, init

init(autoreset=True)


class GoogleSheetsClient:
    """Client for Google Sheets API"""
    
    def __init__(self, config_path: str = 'config.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.google_config = self.config.get('google_sheets', {})
        
        if not self.google_config.get('enabled'):
            raise ValueError("Google Sheets integration is not enabled in config")
        
        self.client_id = self.google_config.get('client_id')
        self.client_secret = self.google_config.get('client_secret')
        self.refresh_token = self.google_config.get('refresh_token')
        self.spreadsheet_id = self.google_config.get('spreadsheet_id')
        self.worksheet_name = self.google_config.get('worksheet_name', 'Network Speed Tests')
        
        self.access_token = None
        self.token_expiry = 0
        
        # Validate configuration
        self._validate_config()
    
    def _validate_config(self):
        """Validate Google Sheets configuration"""
        required_fields = ['client_id', 'client_secret', 'refresh_token', 'spreadsheet_id']
        missing = [f for f in required_fields if not self.google_config.get(f) or 
                  self.google_config.get(f).startswith('YOUR_')]
        
        if missing:
            print(f"{Fore.YELLOW}⚠️  Warning: Google Sheets not fully configured{Style.RESET_ALL}")
            print(f"Missing or placeholder values for: {', '.join(missing)}")
            print(f"Please update config.json with your Google credentials")
            print(f"See GOOGLE_SHEETS_SETUP.md for instructions")
            raise ValueError("Google Sheets configuration incomplete")
    
    def get_access_token(self) -> str:
        """Get or refresh access token"""
        # Return cached token if still valid
        if self.access_token and time.time() < self.token_expiry:
            return self.access_token
        
        print(f"{Fore.CYAN}Refreshing Google access token...{Style.RESET_ALL}")
        
        url = "https://oauth2.googleapis.com/token"
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': self.refresh_token,
            'grant_type': 'refresh_token'
        }
        
        try:
            response = requests.post(url, data=data)
            response.raise_for_status()
            
            result = response.json()
            self.access_token = result['access_token']
            # Token typically expires in 1 hour, we'll refresh 5 minutes early
            self.token_expiry = time.time() + result.get('expires_in', 3600) - 300
            
            print(f"{Fore.GREEN}✓ Access token obtained{Style.RESET_ALL}")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            print(f"{Fore.RED}✗ Failed to get access token: {e}{Style.RESET_ALL}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            raise
    
    def get_headers(self) -> Dict[str, str]:
        """Get API request headers with auth"""
        token = self.get_access_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
    
    def get_or_create_worksheet(self) -> int:
        """Get or create the worksheet for storing test results"""
        print(f"{Fore.CYAN}Checking worksheet '{self.worksheet_name}'...{Style.RESET_ALL}")
        
        # Get spreadsheet info
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}"
        
        try:
            response = requests.get(url, headers=self.get_headers())
            response.raise_for_status()
            
            spreadsheet = response.json()
            
            # Check if worksheet exists
            for sheet in spreadsheet.get('sheets', []):
                if sheet['properties']['title'] == self.worksheet_name:
                    sheet_id = sheet['properties']['sheetId']
                    print(f"{Fore.GREEN}✓ Worksheet found{Style.RESET_ALL}")
                    return sheet_id
            
            # Create new worksheet
            print(f"{Fore.YELLOW}Creating new worksheet...{Style.RESET_ALL}")
            return self.create_worksheet()
            
        except requests.exceptions.RequestException as e:
            print(f"{Fore.RED}✗ Failed to check worksheet: {e}{Style.RESET_ALL}")
            raise
    
    def create_worksheet(self) -> int:
        """Create a new worksheet"""
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}:batchUpdate"
        
        payload = {
            'requests': [{
                'addSheet': {
                    'properties': {
                        'title': self.worksheet_name
                    }
                }
            }]
        }
        
        try:
            response = requests.post(url, headers=self.get_headers(), json=payload)
            response.raise_for_status()
            
            result = response.json()
            sheet_id = result['replies'][0]['addSheet']['properties']['sheetId']
            
            print(f"{Fore.GREEN}✓ Worksheet created{Style.RESET_ALL}")
            
            # Initialize with headers
            self.initialize_headers()
            
            return sheet_id
            
        except requests.exceptions.RequestException as e:
            print(f"{Fore.RED}✗ Failed to create worksheet: {e}{Style.RESET_ALL}")
            raise
    
    def initialize_headers(self):
        """Initialize worksheet with column headers"""
        headers = [[
            'Timestamp',
            'Date',
            'Time',
            'Router Name',
            'ISP',
            'Floor',
            'IP Address',
            'Download (Mbps)',
            'Upload (Mbps)',
            'Ping (ms)',
            'Avg Latency (ms)',
            'Jitter (ms)',
            'Packet Loss (%)',
            'Health Status',
            'Test Server',
            'Test Duration (s)'
        ]]
        
        self.append_rows(headers)
    
    def append_rows(self, rows: List[List]) -> bool:
        """Append rows to worksheet"""
        range_name = f"{self.worksheet_name}!A:P"
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}/values/{range_name}:append"
        
        payload = {
            'values': rows,
            'majorDimension': 'ROWS'
        }
        
        params = {
            'valueInputOption': 'RAW',
            'insertDataOption': 'INSERT_ROWS'
        }
        
        try:
            response = requests.post(url, headers=self.get_headers(), json=payload, params=params)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"{Fore.RED}✗ Failed to append rows: {e}{Style.RESET_ALL}")
            if hasattr(e, 'response') and e.response:
                print(f"Response: {e.response.text}")
            return False
    
    def insert_rows_at_top(self, rows: List[List], sheet_id: int) -> bool:
        """Insert rows at the top (after header) with highlighting"""
        try:
            # Step 1: Insert empty rows at position 1 (right after header at row 0)
            insert_request = {
                'requests': [{
                    'insertDimension': {
                        'range': {
                            'sheetId': sheet_id,
                            'dimension': 'ROWS',
                            'startIndex': 1,
                            'endIndex': 1 + len(rows)
                        },
                        'inheritFromBefore': False
                    }
                }]
            }
            
            url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}:batchUpdate"
            response = requests.post(url, headers=self.get_headers(), json=insert_request)
            response.raise_for_status()
            
            # Step 2: Write data to the inserted rows
            range_name = f"{self.worksheet_name}!A2:P{1 + len(rows)}"
            update_url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}/values/{range_name}"
            
            payload = {
                'values': rows,
                'majorDimension': 'ROWS'
            }
            
            params = {'valueInputOption': 'RAW'}
            response = requests.put(update_url, headers=self.get_headers(), json=payload, params=params)
            response.raise_for_status()
            
            # Step 3: Apply highlighting to new rows
            self.highlight_new_rows(sheet_id, 1, 1 + len(rows))
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"{Fore.RED}✗ Failed to insert rows at top: {e}{Style.RESET_ALL}")
            if hasattr(e, 'response') and e.response:
                print(f"Response: {e.response.text}")
            return False
    
    def highlight_new_rows(self, sheet_id: int, start_row: int, end_row: int):
        """Apply highlighting to new rows"""
        # Light yellow/gold color for NEW entries
        highlight_color = {
            'red': 1.0,
            'green': 0.95,
            'blue': 0.6,
            'alpha': 1.0
        }
        
        format_request = {
            'requests': [{
                'repeatCell': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': start_row,
                        'endRowIndex': end_row,
                        'startColumnIndex': 0,
                        'endColumnIndex': 16
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'backgroundColor': highlight_color,
                            'textFormat': {
                                'bold': True
                            }
                        }
                    },
                    'fields': 'userEnteredFormat(backgroundColor,textFormat.bold)'
                }
            }]
        }
        
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}:batchUpdate"
        try:
            response = requests.post(url, headers=self.get_headers(), json=format_request)
            response.raise_for_status()
            print(f"{Fore.GREEN}✓ New rows highlighted in gold/yellow{Style.RESET_ALL}")
        except requests.exceptions.RequestException as e:
            print(f"{Fore.YELLOW}⚠️  Failed to highlight rows (data still saved): {e}{Style.RESET_ALL}")
    
    def format_test_result(self, result: Dict) -> List:
        """Format a test result as a spreadsheet row"""
        timestamp = datetime.fromisoformat(result['test_timestamp'])
        
        if result['success']:
            speed = result['speed_test']
            stability = result['stability']
            
            return [
                result['test_timestamp'],
                timestamp.strftime('%Y-%m-%d'),
                timestamp.strftime('%H:%M:%S'),
                result['router_name'],
                result['isp'],
                str(result['floor']),
                result['ip'],
                speed['download_mbps'],
                speed['upload_mbps'],
                speed['ping_ms'],
                stability['avg_latency_ms'],
                stability['jitter_ms'],
                stability['packet_loss_pct'],
                result['health_status'],
                speed.get('server_name', 'N/A'),
                result['test_duration_seconds']
            ]
        else:
            return [
                result['test_timestamp'],
                timestamp.strftime('%Y-%m-%d'),
                timestamp.strftime('%H:%M:%S'),
                result['router_name'],
                result['isp'],
                str(result['floor']),
                result.get('ip', 'N/A'),
                'ERROR',
                'ERROR',
                'ERROR',
                'ERROR',
                'ERROR',
                'ERROR',
                'FAILED',
                'N/A',
                0
            ]
    
    def export_results(self, results: List[Dict]) -> bool:
        """Export test results to Google Sheets"""
        try:
            print(f"\n{Fore.CYAN}Exporting results to Google Sheets...{Style.RESET_ALL}")
            
            # Get or create worksheet
            sheet_id = self.get_or_create_worksheet()
            
            # Format results as rows
            rows = [self.format_test_result(result) for result in results]
            
            # Insert at top with highlighting
            print(f"Inserting {len(rows)} NEW row(s) at the TOP of worksheet...")
            success = self.insert_rows_at_top(rows, sheet_id)
            
            if success:
                print(f"{Fore.GREEN}✓ Results exported successfully to Google Sheets{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}⭐ NEW entries are highlighted in GOLD/YELLOW at the top!{Style.RESET_ALL}")
                print(f"Worksheet: {self.worksheet_name}")
                print(f"Spreadsheet ID: {self.spreadsheet_id}")
                print(f"View at: https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}")
                return True
            else:
                print(f"{Fore.RED}✗ Failed to export results{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}✗ Export error: {e}{Style.RESET_ALL}")
            return False
    
    def test_connection(self) -> bool:
        """Test Google Sheets API connection"""
        try:
            print(f"{Fore.CYAN}Testing Google Sheets API connection...{Style.RESET_ALL}")
            
            # Try to get access token
            token = self.get_access_token()
            
            # Try to access the spreadsheet
            url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}"
            response = requests.get(url, headers=self.get_headers())
            response.raise_for_status()
            
            spreadsheet = response.json()
            print(f"{Fore.GREEN}✓ Connection successful{Style.RESET_ALL}")
            print(f"Spreadsheet: {spreadsheet.get('properties', {}).get('title', 'Unknown')}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}✗ Connection failed: {e}{Style.RESET_ALL}")
            return False


def export_to_google(results: List[Dict], config_path: str = 'config.json') -> bool:
    """Helper function to export results to Google Sheets"""
    try:
        client = GoogleSheetsClient(config_path)
        return client.export_results(results)
    except ValueError as e:
        # Configuration not complete, skip export
        print(f"{Fore.YELLOW}Skipping Google export: {e}{Style.RESET_ALL}")
        return False
    except Exception as e:
        print(f"{Fore.RED}Failed to export to Google: {e}{Style.RESET_ALL}")
        return False


def main():
    """Test Google Sheets integration"""
    config_file = '/Users/am5520012001gmail.com/internet test/config.json'
    
    if not os.path.exists(config_file):
        print(f"{Fore.RED}❌ Configuration file not found: {config_file}{Style.RESET_ALL}")
        return
    
    try:
        client = GoogleSheetsClient(config_file)
        
        # Test connection
        if client.test_connection():
            print(f"\n{Fore.GREEN}✓ Google Sheets integration is working!{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}✗ Google Sheets integration test failed{Style.RESET_ALL}")
    
    except Exception as e:
        print(f"\n{Fore.RED}✗ Error: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    main()

