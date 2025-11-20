## 📊 Google Sheets Integration - Quick & Easy Setup

**Easier than Zoho!** Set up in 10 minutes.

---

## 🎯 Step-by-Step Guide

### Step 1: Create Google Spreadsheet (1 minute)

1. Go to: https://docs.google.com/spreadsheets/
2. Click **"+ Blank"** to create new spreadsheet
3. Name it: **"Network Speed Tests"**
4. Copy the **Spreadsheet ID** from URL:
   ```
   https://docs.google.com/spreadsheets/d/1ABC123xyz789DEF/edit
                                           ^^^^^^^^^^^^^^^^
                                           This is your ID!
   ```
5. Save this ID ✏️

---

### Step 2: Enable Google Sheets API (3 minutes)

1. Go to: https://console.cloud.google.com/
2. **Create new project** or select existing one
   - Click "Select a project" → "New Project"
   - Name: "Network Speed Monitor"
   - Click "Create"

3. **Enable Google Sheets API**:
   - Go to: https://console.cloud.google.com/apis/library
   - Search: "Google Sheets API"
   - Click it → Click "Enable"

4. **Enable Google Drive API** (also needed):
   - Search: "Google Drive API"
   - Click it → Click "Enable"

---

### Step 3: Create OAuth Credentials (3 minutes)

1. Go to: https://console.cloud.google.com/apis/credentials

2. **Configure OAuth Consent Screen** (if not done):
   - Click "OAuth consent screen" tab
   - Choose "External" → Click "Create"
   - Fill in:
     - App name: Network Speed Monitor
     - User support email: your email
     - Developer email: your email
   - Click "Save and Continue"
   - Skip scopes → Click "Save and Continue"
   - Add test users: your Gmail address
   - Click "Save and Continue"

3. **Create OAuth Client ID**:
   - Click "Credentials" tab
   - Click "+ Create Credentials" → "OAuth client ID"
   - Application type: **Desktop app**
   - Name: Network Speed Monitor Desktop
   - Click "Create"
   
4. **Download credentials**:
   - Click the download icon (⬇️) next to your new OAuth client
   - Or copy Client ID and Client Secret from the screen
   - Save these! ✏️

---

### Step 4: Get Refresh Token (2 minutes)

**Use this helper script** (I created it for you):

```bash
cd "/Users/am5520012001gmail.com/internet test"
python3 get_google_token.py
```

The script will:
1. Show you a URL to open in browser
2. You log in with Google and authorize
3. You copy the code from browser
4. Script gives you the refresh token!

**Follow the prompts** and save the refresh token ✏️

---

### Step 5: Update config.json (1 minute)

Edit `config.json` and find the `google_sheets` section:

```json
"google_sheets": {
  "enabled": true,
  "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
  "client_secret": "YOUR_CLIENT_SECRET",
  "refresh_token": "YOUR_REFRESH_TOKEN",
  "spreadsheet_id": "YOUR_SPREADSHEET_ID",
  "worksheet_name": "Network Speed Tests"
}
```

Replace with your actual values from steps above.

---

### Step 6: Test It! (30 seconds)

```bash
python3 google_sheets_integration.py
```

Expected output:
```
✓ Refreshing Google access token...
✓ Access token obtained
✓ Checking worksheet 'Network Speed Tests'...
✓ Connection successful
✓ Google Sheets integration is working!
```

---

## 🚀 Start Using It

```bash
# Run speed test (exports to Google Sheets automatically)
python3 speed_test.py
```

View your results at:
```
https://docs.google.com/spreadsheets/d/YOUR_SPREADSHEET_ID
```

---

## 📊 What Gets Exported

Each test creates a row with:
- Timestamp, Date, Time
- Router Name, ISP, Floor, IP
- Download Speed, Upload Speed
- Ping, Latency, Jitter
- Packet Loss %
- Health Status
- Test Server, Duration

---

## 💡 Google Sheets vs Zoho

**Why Google Sheets is Easier:**

| Feature | Google | Zoho |
|---------|--------|------|
| Setup time | 10 min | 15 min |
| Documentation | Excellent | Good |
| Familiar interface | ✅ Most people use it | ❌ Less familiar |
| Rate limiting | Generous | Strict (you hit it!) |
| Free tier | 60 requests/min | Lower limits |
| Integration | Many tools | Fewer tools |

---

## 🔧 Troubleshooting

### "Invalid client" error
→ Make sure you copied Client ID and Secret correctly

### "Access denied" error
→ Add your email as a test user in OAuth consent screen

### "Insufficient permissions" error
→ Make sure you enabled both Google Sheets API and Google Drive API

### Can't find credentials
→ Go to https://console.cloud.google.com/apis/credentials
→ Click the download icon next to your OAuth client

---

## 🔒 Security

- Keep config.json secure (has your credentials)
- Don't share or commit credentials publicly
- You can revoke access anytime at:
  https://myaccount.google.com/permissions

---

## ✅ Quick Checklist

- [ ] Created Google Spreadsheet (got ID)
- [ ] Created Google Cloud project
- [ ] Enabled Google Sheets API
- [ ] Enabled Google Drive API
- [ ] Created OAuth credentials (got Client ID & Secret)
- [ ] Got refresh token (used helper script)
- [ ] Updated config.json
- [ ] Tested connection
- [ ] Ran speed test

---

## 🎉 You're Done!

Every speed test will now automatically export to your Google Spreadsheet!

**View your data**:
```
https://docs.google.com/spreadsheets/d/YOUR_SPREADSHEET_ID
```

**Share with team**: Click "Share" in Google Sheets

**Create charts**: Insert → Chart in Google Sheets

---

**Much easier than Zoho, right? Enjoy! 📊✨**

