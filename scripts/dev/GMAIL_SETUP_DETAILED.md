# Gmail API Setup - Step by Step

## 🚨 Important: Service Account Limitations

**Service accounts cannot access personal Gmail accounts directly.** They can only access:
1. **Google Workspace accounts** (with domain-wide delegation)
2. **Gmail accounts** through OAuth2 user consent

## 📋 Step 1: Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Select your project: **finance-tracker-477804**
3. Go to **APIs & Services** → **Library**
4. Search for "Gmail API"
5. Click **Enable**

## 📋 Step 2A: For Google Workspace (Business Account)

If your Gmail is part of a Google Workspace domain:

1. Go to [Google Admin Console](https://admin.google.com)
2. Navigate to **Security** → **API Controls** → **Domain-wide delegation**
3. Click **Add new** and enter:
   - **Client ID**: `114511374388707179928`
   - **OAuth Scopes**: `https://www.googleapis.com/auth/gmail.readonly,https://www.googleapis.com/auth/spreadsheets`
4. Click **Authorize**

## 📋 Step 2B: For Personal Gmail (Recommended)

For personal Gmail accounts, use OAuth2 instead of service account:

### Create OAuth2 Credentials
1. In Google Cloud Console, go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Choose **Desktop application**
4. Download the credentials JSON file
5. Rename it to `oauth_creds.json`

### Update Code to Use OAuth2
I'll create an OAuth2 version that works with personal Gmail accounts.

## 🔧 Step 3: Test the Setup

After enabling Gmail API, test with:
```bash
python debug_gmail.py
```

If it still fails, you'll need OAuth2 (Solution 2).