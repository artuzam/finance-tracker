#!/usr/bin/env python3
"""
Quick setup script for Gmail OAuth2 integration
"""

import os
import webbrowser
from urllib.parse import urlencode

def main():
    print("🚀 Gmail OAuth2 Setup for Finance Tracker")
    print("=" * 50)
    print()
    
    print("📋 Step 1: Check for credentials")
    if os.path.exists('google_creds.json'):
        print("✅ google_creds.json found!")
    else:
        print("❌ google_creds.json not found")
        print()
        print("🔧 To get google_creds.json:")
        print("1. Go to Google Cloud Console")
        print("2. APIs & Services → Credentials")
        print("3. Create Credentials → OAuth client ID")
        print("4. Choose 'Desktop application'")
        print("5. Download the JSON file")
        print("6. Rename it to 'google_creds.json'")
        print()
        
        # Construct direct URL to credentials page
        project_id = "finance-tracker-477804"  # From your service account
        credentials_url = f"https://console.cloud.google.com/apis/credentials?project={project_id}"
        
        print(f"🔗 Direct link: {credentials_url}")
        
        choice = input("\n🌐 Open this link in browser? (y/N): ").strip().lower()
        if choice in ['y', 'yes']:
            webbrowser.open(credentials_url)
        
        print("\n⏸️  Come back and run this script after downloading credentials.json")
        return
    
    print("\n📋 Step 2: Test OAuth2 setup")
    try:
        exec(open('gmail_oauth2.py').read())
    except FileNotFoundError:
        print("❌ gmail_oauth2.py not found. Make sure all files are in place.")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Manual steps:")
        print("1. Run: python gmail_oauth2.py")
        print("2. Follow the browser authorization")
        print("3. Test with: python main_oauth2.py")

if __name__ == "__main__":
    main()