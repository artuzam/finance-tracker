#!/usr/bin/env python3
"""
Test script for Gmail integration
This script helps you test and configure the Gmail scraping functionality
"""

import os
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

def test_gmail_access():
    """Test basic Gmail API access"""
    try:
        # Set up Gmail API
        SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
        creds = Credentials.from_service_account_file("google_creds.json", scopes=SCOPES)
        service = build('gmail', 'v1', credentials=creds)
        
        # Test basic access
        profile = service.users().getProfile(userId='me').execute()
        print(f"✅ Gmail API connected successfully!")
        print(f"📧 Email: {profile.get('emailAddress')}")
        print(f"📊 Total messages: {profile.get('messagesTotal'):,}")
        
        return service
    except Exception as e:
        print(f"❌ Gmail API connection failed: {e}")
        return None

def list_labels(service):
    """List available Gmail labels to help find your notifications folder"""
    try:
        labels = service.users().labels().list(userId='me').execute()
        print("\n📁 Available Gmail labels/folders:")
        for label in labels['labels']:
            print(f"  - {label['name']} (id: {label['id']})")
    except Exception as e:
        print(f"❌ Error listing labels: {e}")

def test_email_search(service, query="in:notifications"):
    """Test searching for emails with different queries"""
    try:
        print(f"\n🔍 Searching for emails with query: '{query}'")
        results = service.users().messages().list(
            userId='me', 
            q=query,
            maxResults=5
        ).execute()
        
        messages = results.get('messages', [])
        print(f"📨 Found {len(messages)} messages")
        
        for i, message in enumerate(messages[:3], 1):
            msg = service.users().messages().get(
                userId='me', 
                id=message['id'],
                format='full'
            ).execute()
            
            headers = msg['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'No sender')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), 'No date')
            
            print(f"\n  📧 Email {i}:")
            print(f"    From: {sender}")
            print(f"    Subject: {subject}")
            print(f"    Date: {date}")
    
    except Exception as e:
        print(f"❌ Error searching emails: {e}")

if __name__ == "__main__":
    print("🚀 Testing Gmail integration for Finance Tracker")
    print("=" * 50)
    
    # Test Gmail access
    service = test_gmail_access()
    if not service:
        print("\n⚠️  Please ensure:")
        print("1. google_creds.json file exists and has Gmail API access")
        print("2. The service account has delegated domain-wide authority")
        print("3. Gmail API is enabled in Google Cloud Console")
        exit(1)
    
    # List available labels
    list_labels(service)
    
    # Test different search queries
    search_queries = [
        "in:notifications",
        "subject:transaction",
        "subject:compra",
        "subject:tarjeta",
        "from:banco OR from:bank",
        "in:notifications subject:(transaction OR compra OR tarjeta)"
    ]
    
    for query in search_queries:
        test_email_search(service, query)
    
    print("\n" + "=" * 50)
    print("✅ Gmail testing complete!")
    print("\n💡 Tips:")
    print("1. Update the query in main.py based on the results above")
    print("2. Customize the regex patterns in extract_transaction_from_email()")
    print("3. Test with /gmail-test endpoint once the server is running")