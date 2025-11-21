#!/usr/bin/env python3
"""
OAuth2-based Gmail integration for personal Gmail accounts
This version uses user consent instead of service accounts
"""

import os
import json
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service_oauth2():
    """Get Gmail service using OAuth2 authentication"""
    creds = None
    
    # Check if we have stored credentials
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no valid credentials available, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 Refreshing expired credentials...")
            creds.refresh(Request())
        else:
            print("🔐 Starting OAuth2 authorization flow...")
            print("📋 You need to:")
            print("   1. Create OAuth2 credentials in Google Cloud Console")
            print("   2. Download the credentials.json file")
            print("   3. Place it in this directory")
            
            if not os.path.exists('credentials.json'):
                print("❌ credentials.json not found!")
                print("💡 Get it from: https://console.cloud.google.com/apis/credentials")
                return None
                
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save credentials for next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    service = build('gmail', 'v1', credentials=creds)
    return service

def test_oauth2_gmail():
    """Test Gmail access with OAuth2"""
    print("🚀 Testing Gmail OAuth2 Access")
    print("=" * 50)
    
    service = get_gmail_service_oauth2()
    if not service:
        return None
    
    try:
        # Test basic Gmail access
        profile = service.users().getProfile(userId='me').execute()
        print("✅ Gmail OAuth2 connection successful!")
        print(f"📧 Email: {profile.get('emailAddress')}")
        print(f"📊 Total messages: {profile.get('messagesTotal'):,}")
        
        # List labels
        labels = service.users().labels().list(userId='me').execute()
        print(f"\n📁 Found {len(labels['labels'])} labels:")
        for label in labels['labels'][:10]:  # Show first 10
            print(f"   - {label['name']}")
        
        return service
    except Exception as e:
        print(f"❌ Gmail OAuth2 test failed: {e}")
        return None

def search_sample_emails(service):
    """Search for sample emails to help configure bank detection"""
    search_queries = [
        "subject:transaction",
        "subject:compra", 
        "subject:tarjeta",
        "subject:banco",
        "subject:notificacion",
        "from:banco",
        "is:unread"
    ]
    
    for query in search_queries:
        try:
            print(f"\n🔍 Searching: '{query}'")
            results = service.users().messages().list(
                userId='me', 
                q=query,
                maxResults=3
            ).execute()
            
            messages = results.get('messages', [])
            print(f"📨 Found {len(messages)} messages")
            
            for i, message in enumerate(messages, 1):
                msg = service.users().messages().get(
                    userId='me', 
                    id=message['id'],
                    format='metadata'
                ).execute()
                
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'No sender')
                
                print(f"   📧 {i}: {sender}")
                print(f"       Subject: {subject}")
        
        except Exception as e:
            print(f"❌ Search failed for '{query}': {e}")

if __name__ == "__main__":
    # Test OAuth2 Gmail access
    service = test_oauth2_gmail()
    
    if service:
        print("\n🎉 OAuth2 Gmail access is working!")
        search_sample_emails(service)
        
        print("\n✅ Next steps:")
        print("   1. Use the OAuth2 version in your main application")
        print("   2. Look at the sample emails above to configure bank detection")
        print("   3. Update the search query in main.py based on your bank emails")
    else:
        print("\n❌ OAuth2 setup needed:")
        print("   1. Go to https://console.cloud.google.com/apis/credentials")
        print("   2. Create OAuth2 client ID (Desktop application)")
        print("   3. Download as credentials.json")
        print("   4. Run this script again")