# Twilio WhatsApp Setup Guide

## Step 1: Create a Twilio Account

1. Go to https://www.twilio.com/
2. Sign up for a free account (you get $20 trial credit)
3. Verify your email and phone number

## Step 2: Get Your Twilio WhatsApp Number

1. Log in to your Twilio Console: https://console.twilio.com
2. Go to **Messaging** → **Try it out** → **Send an SMS**
3. Look for **Messaging Services** or go to **Phone Numbers**
4. You'll need to:
   - Get a WhatsApp-enabled Twilio phone number, OR
   - Use the sandbox number (for testing): `whatsapp:+14155238886`

## Step 3: Get Your Credentials

1. In Twilio Console, go to **Account** → **API Keys & tokens**
2. Copy these values:
   - **Account SID** (looks like: ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx)
   - **Auth Token** (looks like: your_auth_token_here)

## Step 4: Set Environment Variables in PowerShell

Run these commands in PowerShell (in your flask_app folder):

```powershell
$env:TWILIO_ACCOUNT_SID = "your_account_sid_here"
$env:TWILIO_AUTH_TOKEN = "your_auth_token_here"
$env:TWILIO_WHATSAPP_NUMBER = "whatsapp:+1234567890"
```

Replace with your actual values!

## Step 5: Run the App

```powershell
cd "C:\Users\USER\Desktop\David\flask_app"
C:/Users/USER/Desktop/David/flask_app/.venv/Scripts/python.exe app.py
```

## Testing with Sandbox (Free)

For testing, use the sandbox:
- **From Number**: `whatsapp:+14155238886` (Twilio's sandbox)
- You need to send "join [code]" first to activate

Visit: https://www.twilio.com/console/sms/whatsapp/sandbox

## Once Configured

Your app will:
- Accept WhatsApp messages to your number
- Auto-reply with bot responses
- Support user authentication
- Dashboard for logged-in users

Need help getting your credentials? Let me know!
