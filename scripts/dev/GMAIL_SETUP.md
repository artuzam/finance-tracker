# Gmail API Setup Guide

## 🔧 Setup Steps

### 1. Update Google Cloud Console
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Select your existing project (the one you used for Google Sheets)
3. Go to **APIs & Services** > **Library**
4. Search for "Gmail API" and click **Enable**

### 2. Update Service Account Permissions
Your existing `google_creds.json` should work, but you may need to grant additional permissions:

1. Go to **IAM & Admin** > **Service Accounts**
2. Find your service account and click **Edit**
3. Ensure it has access to Gmail API

### 3. Domain-Wide Delegation (if needed)
If you're using a Google Workspace account, you may need domain-wide delegation:

1. In Google Admin Console, go to **Security** > **API Controls**
2. Add your service account client ID with scope: `https://www.googleapis.com/auth/gmail.readonly`

### 4. Test the Setup
Run the test script:
```bash
python test_gmail.py
```

## 🔍 Customizing Bank Email Detection

### Finding Your Bank Emails
1. Run `test_gmail.py` to see available labels and sample emails
2. Look for emails from your bank in the output
3. Note the sender email and subject patterns

### Common Search Queries by Bank
Update the query in `main.py` based on your bank:

```python
# Examples for different banks:
query = 'from:notificaciones@santander.com subject:compra'
query = 'from:bbva.mx subject:transaccion'  
query = 'from:banamex.com subject:cargo'
query = 'in:notifications from:hsbc.com.mx'
```

### Customizing Transaction Extraction
Update the regex patterns in `extract_transaction_from_email()` based on your bank's email format:

```python
# Example patterns for Spanish banks:
amount_patterns = [
    r'monto[:\s]*\$?([\d,]+\.?\d*)',
    r'importe[:\s]*\$?([\d,]+\.?\d*)',
    r'cantidad[:\s]*\$?([\d,]+\.?\d*)',
]

description_patterns = [
    r'establecimiento[:\s]*([^\n\r]+)',
    r'comercio[:\s]*([^\n\r]+)',
    r'negocio[:\s]*([^\n\r]+)',
]
```

## 🚀 Usage

### 1. Start the Server
```bash
uvicorn main:app --reload
```

### 2. Test Gmail Connection
```bash
curl http://localhost:8000/gmail-test
```

### 3. Fetch Transactions
```bash
# Just get transactions (no Telegram integration)
curl -X POST http://localhost:8000/fetch-gmail

# Send to Telegram for categorization
curl -X POST "http://localhost:8000/fetch-gmail?chat_id=YOUR_CHAT_ID"
```

## 🔧 Troubleshooting

### Permission Errors
- Ensure Gmail API is enabled
- Check service account has proper scopes
- For Google Workspace: set up domain-wide delegation

### No Emails Found
- Check if your bank emails are in a specific label/folder
- Try different search queries
- Look at the email samples from `test_gmail.py`

### Extraction Issues
- Check the email format by looking at raw email content
- Adjust regex patterns based on your bank's format
- Test with a few sample emails first