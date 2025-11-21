import os
import gspread
import re
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Dispatcher, CallbackQueryHandler
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from datetime import datetime
import base64
from bs4 import BeautifulSoup

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
SHEET_ID = os.getenv("GOOGLE_SHEET_ID")

CATEGORIES = [
    "Super", "Comida afuera", "Gasolina", "Antojos",
    "Servicios", "Entretenimiento", "Salud", "Otros"
]

# Google Services Auth
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.readonly"
]
creds = Credentials.from_service_account_file("google_creds.json", scopes=SCOPES)
gc = gspread.authorize(creds)
sheet = gc.open_by_key(SHEET_ID).sheet1
gmail_service = build('gmail', 'v1', credentials=creds)

app = FastAPI()
bot = Bot(token=TELEGRAM_TOKEN)
dispatcher = Dispatcher(bot, None, workers=0)

# Store pending transactions in-memory for MVP
pending = {}   # chat_id -> {"amount": X, "desc": Y}

@app.get("/")
def home():
    return {"status": "running"}

@app.post("/webhook")
async def webhook(req: Request):
    data = await req.json()
    update = Update.de_json(data, bot)
    dispatcher.process_update(update)
    return "ok"

def ask_category(chat_id):
    keyboard = [[InlineKeyboardButton(c, callback_data=c)] for c in CATEGORIES]
    bot.send_message(
        chat_id,
        "Select a category:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def save_to_sheet(chat_id, category):
    tx = pending.pop(chat_id, None)
    if not tx:
        return

    sheet.append_row([
        datetime.now().isoformat(),
        tx["amount"],
        tx["desc"],
        category,
        str(chat_id)
    ])

    bot.send_message(chat_id, f"✅ Saved under *{category}*!", parse_mode="Markdown")

def decode_email_body(data):
    """Decode base64url encoded email body"""
    decoded_bytes = base64.urlsafe_b64decode(data)
    return decoded_bytes.decode('utf-8', errors='ignore')

def extract_transaction_from_email(email_content):
    """Extract transaction details from bank email content"""
    # You'll need to customize these patterns based on your bank's email format
    amount_patterns = [
        r'\$?([\d,]+\.?\d*)',  # General currency pattern
        r'importe[:\s]*\$?([\d,]+\.?\d*)',  # Spanish "importe"
        r'amount[:\s]*\$?([\d,]+\.?\d*)',   # English "amount"
        r'monto[:\s]*\$?([\d,]+\.?\d*)',    # Spanish "monto"
    ]
    
    description_patterns = [
        r'establecimiento[:\s]*([^\n\r]+)',  # Spanish "establecimiento"
        r'merchant[:\s]*([^\n\r]+)',         # English "merchant"
        r'comercio[:\s]*([^\n\r]+)',         # Spanish "comercio"
        r'en[:\s]*([^\n\r]+)',               # Spanish "en" (at/in)
    ]
    
    # Clean the content - remove HTML if present
    soup = BeautifulSoup(email_content, 'html.parser')
    clean_content = soup.get_text()
    
    amount = None
    description = None
    
    # Try to find amount
    for pattern in amount_patterns:
        match = re.search(pattern, clean_content, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                amount = float(amount_str)
                break
            except ValueError:
                continue
    
    # Try to find description
    for pattern in description_patterns:
        match = re.search(pattern, clean_content, re.IGNORECASE)
        if match:
            description = match.group(1).strip()
            # Clean up description
            description = re.sub(r'\s+', ' ', description)  # Multiple spaces to single
            description = description.split('\n')[0]  # Take only first line
            break
    
    return amount, description

def get_bank_notifications():
    """Fetch bank notifications from Gmail"""
    try:
        # Search for emails in specific folder/label
        # You may need to adjust the query based on your bank and setup
        # Common queries:
        # - 'in:notifications from:your-bank-email.com'
        # - 'subject:transaction OR subject:compra'
        # - 'from:notificaciones@banco.com'
        
        query = 'in:notifications subject:(transaction OR compra OR tarjeta)'
        
        results = gmail_service.users().messages().list(
            userId='me', 
            q=query,
            maxResults=50  # Adjust as needed
        ).execute()
        
        messages = results.get('messages', [])
        transactions = []
        
        for message in messages:
            msg = gmail_service.users().messages().get(
                userId='me', 
                id=message['id'],
                format='full'
            ).execute()
            
            # Get email body
            email_body = ""
            payload = msg['payload']
            
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                        email_body = decode_email_body(part['body']['data'])
                    elif part['mimeType'] == 'text/html' and 'data' in part['body']:
                        email_body = decode_email_body(part['body']['data'])
            elif payload['body'].get('data'):
                email_body = decode_email_body(payload['body']['data'])
            
            # Extract transaction details
            amount, description = extract_transaction_from_email(email_body)
            
            if amount and description:
                # Get email date
                headers = msg['payload']['headers']
                date_header = next((h['value'] for h in headers if h['name'] == 'Date'), None)
                
                transactions.append({
                    'amount': amount,
                    'description': description,
                    'date': date_header,
                    'email_id': message['id']
                })
        
        return transactions
    
    except Exception as e:
        print(f"Error fetching bank notifications: {e}")
        return []

def handle_callback(update, context):
    try:
        query = update.callback_query
        query.answer()
        category = query.data
        chat_id = query.message.chat.id
        save_to_sheet(chat_id, category)
    except Exception as e:
        print("Callback error:", e)

dispatcher.add_handler(CallbackQueryHandler(handle_callback))

@app.post("/add")
async def add_transaction(chat_id: str, amount: float, desc: str):
    pending[chat_id] = {"amount": amount, "desc": desc}
    ask_category(chat_id)
    return {"status": "prompt_sent"}

@app.post("/fetch-gmail")
async def fetch_gmail_transactions(chat_id: str = None):
    """Fetch transactions from Gmail and process them"""
    try:
        transactions = get_bank_notifications()
        
        if not transactions:
            return {"status": "no_transactions", "message": "No bank transactions found in Gmail"}
        
        processed_transactions = []
        
        for tx in transactions:
            if chat_id:
                # If chat_id provided, send to Telegram for categorization
                pending[chat_id] = {"amount": tx['amount'], "desc": tx['description']}
                ask_category(chat_id)
                processed_transactions.append({
                    "amount": tx['amount'],
                    "description": tx['description'],
                    "status": "sent_to_telegram"
                })
            else:
                # Just return the transactions for review
                processed_transactions.append({
                    "amount": tx['amount'],
                    "description": tx['description'],
                    "date": tx['date']
                })
        
        return {
            "status": "success",
            "transactions_found": len(transactions),
            "transactions": processed_transactions
        }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/gmail-test")
async def test_gmail_connection():
    """Test Gmail API connection"""
    try:
        # Test basic Gmail API access
        profile = gmail_service.users().getProfile(userId='me').execute()
        return {
            "status": "success", 
            "email": profile.get('emailAddress'),
            "total_messages": profile.get('messagesTotal')
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
