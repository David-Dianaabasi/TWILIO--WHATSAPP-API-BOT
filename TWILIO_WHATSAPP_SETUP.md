# Twilio WhatsApp Integration Setup Guide

## Step 1: Create Twilio Account

1. Go to [Twilio.com](https://www.twilio.com)
2. Click **Sign Up** and create account (free trial gives $15 credit)
3. Verify your email and phone number
4. Go to **Console Dashboard** (you'll see it after login)

## Step 2: Enable WhatsApp Sandbox

1. In Twilio Console, go to **Messaging → Try it Out → Send an SMS**
2. On left sidebar, click **Messaging → WhatsApp → Sandbox Settings**
3. You'll see a **Sandbox Phone Number** (e.g., +1 415-523-8886)
4. Copy this number - you'll need it

## Step 3: Link Your WhatsApp

1. Open WhatsApp on your phone
2. Send message to the Sandbox Number: **`join <join-code>`**
   - The join code is shown on Sandbox Settings page (e.g., "join fluffy-penguin")
3. You'll get confirmation: "Your sandbox is activated"

## Step 4: Get API Credentials

Go to Twilio Console and find:

1. **Account SID** - Settings → Account Info (top right)
2. **Auth Token** - Settings → Account Info (under Account SID)
3. **Sandbox Number** - From WhatsApp Sandbox Settings

Save these somewhere safe!

## Step 5: Create `.env` File

In your project folder (`c:\Users\USER\Desktop\David\flask_app\`), create a file named `.env`:

```
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+1415523XXXX
YOUR_PHONE_NUMBER=whatsapp:+1234567890
```

Replace:
- `your_account_sid_here` with your Account SID
- `your_auth_token_here` with your Auth Token
- `+1415523XXXX` with the Sandbox Number from Step 3
- `+1234567890` with YOUR phone number (include country code)

## Step 6: Install Python Package

Run in terminal:
```
.venv\Scripts\Activate.ps1
pip install twilio python-dotenv
```

## Step 7: Configure Webhook (For Production Only)

When you deploy online, you'll need to:
1. Set webhook URL in Twilio Console: `https://yourdomainname.com/whatsapp/webhook`
2. Enable message receiving

**For now (local testing):** Skip this - sandbox mode works without webhook.

## That's It!

The app will:
- ✅ Show QR code on dashboard (optional - sandbox uses message linking)
- ✅ Receive incoming WhatsApp messages
- ✅ Auto-ask for name and save contacts
- ✅ Send you notifications when new messages arrive
- ✅ Let you reply through the web dashboard

---

**Need Help?**
- Twilio Docs: https://www.twilio.com/docs/whatsapp
- Sandbox Testing: https://www.twilio.com/docs/whatsapp/sandbox
