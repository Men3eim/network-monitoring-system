#!/usr/bin/env python3
"""
Automated script to get Google refresh token
Reads credentials from config.json
"""

import json
import requests
import webbrowser
from urllib.parse import urlencode

print("╔═══════════════════════════════════════════════════════════════════════╗")
print("║     Get Google Refresh Token - Automated                             ║")
print("╚═══════════════════════════════════════════════════════════════════════╝")
print()

# Read credentials from config.json
with open('config.json', 'r') as f:
    config = json.load(f)

google_config = config['google_sheets']
client_id = google_config['client_id']
client_secret = google_config['client_secret']
spreadsheet_id = google_config['spreadsheet_id']

print("✓ Loaded credentials from config.json")
print(f"  Client ID: {client_id}")
print(f"  Spreadsheet ID: {spreadsheet_id}")
print()

# Build authorization URL
auth_params = {
    'client_id': client_id,
    'redirect_uri': 'http://localhost',
    'response_type': 'code',
    'scope': 'https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive.file',
    'access_type': 'offline',
    'prompt': 'consent'
}

auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(auth_params)}"

print("═══════════════════════════════════════════════════════════════════════")
print("STEP 1: Authorize the Application")
print("═══════════════════════════════════════════════════════════════════════")
print()
print("Opening this URL in your browser:")
print(auth_url)
print()
print("If browser doesn't open, copy the URL above and open it manually.")
print()

try:
    webbrowser.open(auth_url)
    print("✓ Browser opened")
except:
    print("⚠️  Couldn't open browser automatically")
    print("Please copy the URL above and open it manually")

print()
print("═══════════════════════════════════════════════════════════════════════")
print("STEP 2: Get Authorization Code")
print("═══════════════════════════════════════════════════════════════════════")
print()
print("After authorizing in the browser:")
print("  1. Google will redirect to: http://localhost/?code=XXXXX")
print("  2. The page won't load (that's normal!)")
print("  3. Look at the URL in your browser")
print("  4. Copy ONLY the code value")
print()
print("Example URL after redirect:")
print("  http://localhost/?code=4/0AY0e-g5XXXXXX&scope=...")
print("                        ^^^^^^^^^^^^^^^^")
print("                        Copy this part!")
print()

auth_code = input("Paste the authorization code here: ").strip()

if not auth_code:
    print("❌ No code provided")
    exit(1)

print()
print("═══════════════════════════════════════════════════════════════════════")
print("STEP 3: Exchange Code for Refresh Token")
print("═══════════════════════════════════════════════════════════════════════")
print()
print("🔄 Getting refresh token...")

# Exchange code for tokens
token_url = "https://oauth2.googleapis.com/token"
data = {
    'client_id': client_id,
    'client_secret': client_secret,
    'code': auth_code,
    'redirect_uri': 'http://localhost',
    'grant_type': 'authorization_code'
}

try:
    response = requests.post(token_url, data=data)
    
    if response.status_code == 200:
        result = response.json()
        refresh_token = result['refresh_token']
        
        print()
        print("✅ SUCCESS! Got your refresh token!")
        print()
        print("═══════════════════════════════════════════════════════════════════════")
        print(f"REFRESH TOKEN: {refresh_token}")
        print("═══════════════════════════════════════════════════════════════════════")
        print()
        print("Now updating config.json automatically...")
        
        # Update config.json
        config['google_sheets']['refresh_token'] = refresh_token
        
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        print()
        print("✅ config.json updated successfully!")
        print()
        print("═══════════════════════════════════════════════════════════════════════")
        print("                     SETUP COMPLETE!")
        print("═══════════════════════════════════════════════════════════════════════")
        print()
        print("Next steps:")
        print("  1. Test connection: python3 google_sheets_integration.py")
        print("  2. Run speed test:  python3 speed_test.py")
        print()
        print("Results will automatically export to your Google Spreadsheet!")
        print(f"View at: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        print()
        
    else:
        print(f"❌ ERROR: {response.status_code}")
        print()
        print("Response:")
        try:
            error = response.json()
            print(json.dumps(error, indent=2))
        except:
            print(response.text)
        print()
        print("Common issues:")
        print("  • Authorization code expired (get a new one)")
        print("  • Code already used (can only use once)")
        print("  • Wrong credentials")
        
except Exception as e:
    print(f"❌ Error: {e}")
    print()
    print("Make sure you have internet connection.")

