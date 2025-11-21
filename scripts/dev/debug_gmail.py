#!/usr/bin/env python3
"""
Debug script to diagnose Gmail API issues
"""

import json
import os
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

def check_service_account_file():
    """Check if the service account file exists and is valid"""
    print("🔍 Checking service account file...")
    
    if not os.path.exists("google_creds.json"):
        print("❌ google_creds.json file not found!")
        return False
    
    try:
        with open("google_creds.json", 'r') as f:
            creds_data = json.load(f)
        
        print("✅ google_creds.json file found and valid")
        print(f"   Project ID: {creds_data.get('project_id', 'Not found')}")
        print(f"   Client Email: {creds_data.get('client_email', 'Not found')}")
        print(f"   Client ID: {creds_data.get('client_id', 'Not found')}")
        return True
    except Exception as e:
        print(f"❌ Error reading google_creds.json: {e}")
        return False

def test_sheets_access():
    """Test if Google Sheets access works (baseline test)"""
    print("\n🔍 Testing Google Sheets access...")
    try:
        SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_file("google_creds.json", scopes=SCOPES)
        service = build('sheets', 'v4', credentials=creds)
        
        # Try to access a basic operation
        print("✅ Google Sheets API connection successful!")
        return True
    except Exception as e:
        print(f"❌ Google Sheets API failed: {e}")
        return False

def test_gmail_with_different_scopes():
    """Test Gmail access with different scope configurations"""
    scopes_to_test = [
        ["https://www.googleapis.com/auth/gmail.readonly"],
        ["https://www.googleapis.com/auth/gmail.modify"],
        ["https://www.googleapis.com/auth/gmail.readonly", "https://www.googleapis.com/auth/gmail.modify"],
        ["https://mail.google.com/"]
    ]
    
    for i, scopes in enumerate(scopes_to_test, 1):
        print(f"\n🔍 Test {i}: Trying scopes: {scopes}")
        try:
            creds = Credentials.from_service_account_file("google_creds.json", scopes=scopes)
            service = build('gmail', 'v1', credentials=creds)
            
            # Try the simplest Gmail API call
            profile = service.users().getProfile(userId='me').execute()
            print(f"✅ SUCCESS with scopes: {scopes}")
            print(f"   Email: {profile.get('emailAddress')}")
            return service, scopes
        except Exception as e:
            print(f"❌ FAILED with scopes {scopes}: {e}")
    
    return None, None

def check_api_enabled():
    """Instructions to check if APIs are enabled"""
    print("\n📋 Please verify these settings in Google Cloud Console:")
    print("   1. Go to https://console.cloud.google.com")
    print("   2. Select your project")
    print("   3. Go to 'APIs & Services' > 'Library'")
    print("   4. Search for 'Gmail API' and ensure it's ENABLED")
    print("   5. Also check that 'Google Sheets API' is ENABLED")
    print("")
    print("📋 If using Google Workspace account:")
    print("   1. Go to Google Admin Console")
    print("   2. Security > API Controls > Domain-wide delegation")
    print("   3. Add your service account client ID with scopes:")
    print("      - https://www.googleapis.com/auth/gmail.readonly")
    print("      - https://www.googleapis.com/auth/spreadsheets")

if __name__ == "__main__":
    print("🚀 Gmail API Debug Tool")
    print("=" * 50)
    
    # Step 1: Check service account file
    if not check_service_account_file():
        exit(1)
    
    # Step 2: Test baseline Google Sheets access
    if not test_sheets_access():
        print("\n❌ Even Google Sheets access failed. Check your service account setup.")
        check_api_enabled()
        exit(1)
    
    # Step 3: Test Gmail with different scopes
    service, working_scopes = test_gmail_with_different_scopes()
    
    if service:
        print(f"\n🎉 Gmail API is working with scopes: {working_scopes}")
        print("\n✅ Next steps:")
        print("   1. Update your main.py to use the working scopes")
        print("   2. Test the /gmail-test endpoint")
    else:
        print("\n❌ Gmail API access failed with all scope combinations")
        check_api_enabled()
        
        print("\n🔧 Possible solutions:")
        print("   1. Enable Gmail API in Google Cloud Console")
        print("   2. If using Google Workspace: set up domain-wide delegation")
        print("   3. Try using OAuth2 instead of service account")
        print("   4. Check if the email account has Gmail enabled")