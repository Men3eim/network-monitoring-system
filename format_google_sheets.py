#!/usr/bin/env python3
"""
Format Google Sheets to make it professional and modern
Adds colors, conditional formatting, and visual styling
"""

import json
import requests
from colorama import Fore, Style, init

init(autoreset=True)

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

google_config = config['google_sheets']
spreadsheet_id = google_config['spreadsheet_id']

# Import Google Sheets client
from google_sheets_integration import GoogleSheetsClient

client = GoogleSheetsClient()

print(f"{Fore.CYAN}╔═══════════════════════════════════════════════════════════════════════╗{Style.RESET_ALL}")
print(f"{Fore.CYAN}║     Making Your Google Sheet Professional & Modern! 🎨               ║{Style.RESET_ALL}")
print(f"{Fore.CYAN}╚═══════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
print()

# Get access token
token = client.get_access_token()
headers = client.get_headers()

# Get the worksheet ID
url = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
response = requests.get(url, headers=headers)
spreadsheet = response.json()

sheet_id = None
for sheet in spreadsheet['sheets']:
    if sheet['properties']['title'] == 'Network Speed Tests':
        sheet_id = sheet['properties']['sheetId']
        break

if not sheet_id:
    print(f"{Fore.RED}✗ Worksheet 'Network Speed Tests' not found{Style.RESET_ALL}")
    exit(1)

print(f"{Fore.GREEN}✓ Found worksheet{Style.RESET_ALL}")
print()

# Create formatting requests
requests_list = [
    # 1. FREEZE HEADER ROW
    {
        "updateSheetProperties": {
            "properties": {
                "sheetId": sheet_id,
                "gridProperties": {
                    "frozenRowCount": 1
                }
            },
            "fields": "gridProperties.frozenRowCount"
        }
    },
    
    # 2. FORMAT HEADER ROW (Row 1)
    {
        "repeatCell": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 0,
                "endRowIndex": 1
            },
            "cell": {
                "userEnteredFormat": {
                    "backgroundColor": {"red": 0.26, "green": 0.52, "blue": 0.96},  # Blue
                    "textFormat": {
                        "foregroundColor": {"red": 1.0, "green": 1.0, "blue": 1.0},  # White
                        "fontSize": 11,
                        "bold": True
                    },
                    "horizontalAlignment": "CENTER",
                    "verticalAlignment": "MIDDLE"
                }
            },
            "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment,verticalAlignment)"
        }
    },
    
    # 3. AUTO-RESIZE COLUMNS
    {
        "autoResizeDimensions": {
            "dimensions": {
                "sheetId": sheet_id,
                "dimension": "COLUMNS",
                "startIndex": 0,
                "endIndex": 16
            }
        }
    },
    
    # 4. ADD BORDERS
    {
        "updateBorders": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 0,
                "endRowIndex": 1000
            },
            "top": {"style": "SOLID", "width": 1, "color": {"red": 0.8, "green": 0.8, "blue": 0.8}},
            "bottom": {"style": "SOLID", "width": 1, "color": {"red": 0.8, "green": 0.8, "blue": 0.8}},
            "left": {"style": "SOLID", "width": 1, "color": {"red": 0.8, "green": 0.8, "blue": 0.8}},
            "right": {"style": "SOLID", "width": 1, "color": {"red": 0.8, "green": 0.8, "blue": 0.8}},
            "innerHorizontal": {"style": "SOLID", "width": 1, "color": {"red": 0.9, "green": 0.9, "blue": 0.9}},
            "innerVertical": {"style": "SOLID", "width": 1, "color": {"red": 0.9, "green": 0.9, "blue": 0.9}}
        }
    },
    
    # 5. ALTERNATE ROW COLORS (Zebra striping)
    {
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": 1000
                }],
                "booleanRule": {
                    "condition": {
                        "type": "CUSTOM_FORMULA",
                        "values": [{"userEnteredValue": "=MOD(ROW(),2)=0"}]
                    },
                    "format": {
                        "backgroundColor": {"red": 0.95, "green": 0.95, "blue": 0.95}
                    }
                }
            },
            "index": 0
        }
    },
    
    # 6. CONDITIONAL FORMATTING - HEALTH STATUS (Column N)
    # HEALTHY = Green
    {
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": 1000,
                    "startColumnIndex": 13,  # Column N (Health Status)
                    "endColumnIndex": 14
                }],
                "booleanRule": {
                    "condition": {
                        "type": "TEXT_CONTAINS",
                        "values": [{"userEnteredValue": "HEALTHY"}]
                    },
                    "format": {
                        "backgroundColor": {"red": 0.72, "green": 0.88, "blue": 0.80},  # Light green
                        "textFormat": {
                            "foregroundColor": {"red": 0.13, "green": 0.54, "blue": 0.13},  # Dark green
                            "bold": True
                        }
                    }
                }
            },
            "index": 1
        }
    },
    
    # WARNING = Orange
    {
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": 1000,
                    "startColumnIndex": 13,
                    "endColumnIndex": 14
                }],
                "booleanRule": {
                    "condition": {
                        "type": "TEXT_CONTAINS",
                        "values": [{"userEnteredValue": "WARNING"}]
                    },
                    "format": {
                        "backgroundColor": {"red": 1.0, "green": 0.90, "blue": 0.70},  # Light orange
                        "textFormat": {
                            "foregroundColor": {"red": 0.85, "green": 0.55, "blue": 0.0},  # Dark orange
                            "bold": True
                        }
                    }
                }
            },
            "index": 2
        }
    },
    
    # CRITICAL = Red
    {
        "addConditionalFormatRule": {
            "rule": {
                "ranges": [{
                    "sheetId": sheet_id,
                    "startRowIndex": 1,
                    "endRowIndex": 1000,
                    "startColumnIndex": 13,
                    "endColumnIndex": 14
                }],
                "booleanRule": {
                    "condition": {
                        "type": "TEXT_CONTAINS",
                        "values": [{"userEnteredValue": "CRITICAL"}]
                    },
                    "format": {
                        "backgroundColor": {"red": 0.96, "green": 0.80, "blue": 0.80},  # Light red
                        "textFormat": {
                            "foregroundColor": {"red": 0.80, "green": 0.0, "blue": 0.0},  # Dark red
                            "bold": True
                        }
                    }
                }
            },
            "index": 3
        }
    },
    
    # 7. FORMAT NUMBER COLUMNS (Download, Upload, Ping, Latency, Jitter)
    # Download Speed (Column H)
    {
        "repeatCell": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 1,
                "endRowIndex": 1000,
                "startColumnIndex": 7,  # Column H (Download)
                "endColumnIndex": 8
            },
            "cell": {
                "userEnteredFormat": {
                    "numberFormat": {
                        "type": "NUMBER",
                        "pattern": "0.00"
                    },
                    "horizontalAlignment": "RIGHT"
                }
            },
            "fields": "userEnteredFormat(numberFormat,horizontalAlignment)"
        }
    },
    
    # Upload Speed (Column I)
    {
        "repeatCell": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 1,
                "endRowIndex": 1000,
                "startColumnIndex": 8,  # Column I (Upload)
                "endColumnIndex": 9
            },
            "cell": {
                "userEnteredFormat": {
                    "numberFormat": {
                        "type": "NUMBER",
                        "pattern": "0.00"
                    },
                    "horizontalAlignment": "RIGHT"
                }
            },
            "fields": "userEnteredFormat(numberFormat,horizontalAlignment)"
        }
    },
    
    # Ping, Latency, Jitter (Columns J, K, L)
    {
        "repeatCell": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 1,
                "endRowIndex": 1000,
                "startColumnIndex": 9,  # Columns J-L
                "endColumnIndex": 12
            },
            "cell": {
                "userEnteredFormat": {
                    "numberFormat": {
                        "type": "NUMBER",
                        "pattern": "0.00"
                    },
                    "horizontalAlignment": "RIGHT"
                }
            },
            "fields": "userEnteredFormat(numberFormat,horizontalAlignment)"
        }
    },
    
    # Packet Loss (Column M)
    {
        "repeatCell": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": 1,
                "endRowIndex": 1000,
                "startColumnIndex": 12,  # Column M (Packet Loss)
                "endColumnIndex": 13
            },
            "cell": {
                "userEnteredFormat": {
                    "numberFormat": {
                        "type": "NUMBER",
                        "pattern": "0.00\"%\""
                    },
                    "horizontalAlignment": "RIGHT"
                }
            },
            "fields": "userEnteredFormat(numberFormat,horizontalAlignment)"
        }
    }
]

# Apply all formatting
print(f"{Fore.CYAN}Applying professional formatting...{Style.RESET_ALL}")
print()

url = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}:batchUpdate"
payload = {"requests": requests_list}

response = requests.post(url, headers=headers, json=payload)

if response.status_code == 200:
    print(f"{Fore.GREEN}✓ Header row styled (blue background, white text){Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Header row frozen for scrolling{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Columns auto-resized{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Borders added{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Zebra striping applied (alternating row colors){Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Conditional formatting for Health Status:{Style.RESET_ALL}")
    print(f"  • HEALTHY = {Fore.GREEN}Green{Style.RESET_ALL}")
    print(f"  • WARNING = {Fore.YELLOW}Orange{Style.RESET_ALL}")
    print(f"  • CRITICAL = {Fore.RED}Red{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Number formatting applied{Style.RESET_ALL}")
    print()
    print(f"{Fore.CYAN}═══════════════════════════════════════════════════════════════════════{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✨ SUCCESS! Your spreadsheet is now professional & modern! ✨{Style.RESET_ALL}")
    print(f"{Fore.CYAN}═══════════════════════════════════════════════════════════════════════{Style.RESET_ALL}")
    print()
    print(f"View your beautiful spreadsheet:")
    print(f"{Fore.CYAN}https://docs.google.com/spreadsheets/d/{spreadsheet_id}{Style.RESET_ALL}")
    print()
else:
    print(f"{Fore.RED}✗ Formatting failed: {response.status_code}{Style.RESET_ALL}")
    print(response.text)

