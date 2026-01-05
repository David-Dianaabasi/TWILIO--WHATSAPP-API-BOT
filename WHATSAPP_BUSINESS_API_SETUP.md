# WhatsApp Business API Setup Guide

## Step 1: Create a Meta Business Account

1. Go to https://business.facebook.com
2. Sign up or log in with your Facebook account
3. Create a Business Account or use existing one

## Step 2: Enable WhatsApp Business API

1. In Business Manager, go to **Settings** → **Apps and Websites**
2. Click **Add Apps**
3. Search for "WhatsApp" and click **Set Up**
4. Add the WhatsApp Business app to your business

## Step 3: Get Your Phone Number

1. Go to **WhatsApp Manager** in your Business Account
2. Click **Start using WhatsApp Business API**
3. Add a phone number (you can use an existing one or get a new one)
4. Verify the phone number via SMS or call
5. **Copy your Phone Number ID** - you'll need this!

## Step 4: Generate Access Token

1. Go to **Settings** → **User Roles**
2. Create a System User or use existing one
3. Give it Admin access
4. Go to **Apps and Assets** → **Apps**
5. Add the WhatsApp app
6. Generate an access token (valid for 60 days)
7. **Copy the Access Token** - keep it safe!

## Step 5: Set Environment Variables

Run these commands in PowerShell:

```powershell
$env:WHATSAPP_API_TOKEN = "your_access_token_here"
$env:WHATSAPP_PHONE_NUMBER_ID = "your_phone_number_id_here"
$env:WHATSAPP_BUSINESS_ACCOUNT_ID = "your_business_account_id_here"
$env:WEBHOOK_VERIFY_TOKEN = "choose_any_random_string"
```

**Example values:**
```powershell
$env:WHATSAPP_API_TOKEN = "EAABs2ZA5H3cBABa..."
$env:WHATSAPP_PHONE_NUMBER_ID = "102401265987654"
$env:WHATSAPP_BUSINESS_ACCOUNT_ID = "102401298765432"
$env:WEBHOOK_VERIFY_TOKEN = "my_webhook_secret_123"
```

## Step 6: Make App Accessible (ngrok)

Since your app is on localhost, use ngrok to expose it:

**Install ngrok:**
```powershell
choco install ngrok
# or download from https://ngrok.com/download
```

**Run ngrok:**
```powershell
ngrok http 5000
```

You'll get a URL like: `https://abc123def456.ngrok.io`

## Step 7: Configure Webhook in Meta

1. Go to **WhatsApp Business App Settings**
2. Find **Webhooks** section
3. Click **Edit** next to "Webhook URL"
4. Set:
   - **Webhook URL**: `https://your-ngrok-url/whatsapp`
   - **Verify Token**: Same as your `WEBHOOK_VERIFY_TOKEN`
5. Click **Verify and Save**

## Step 8: Subscribe to Messages

1. In Webhook settings, find **Webhook fields**
2. Click **Manage** 
3. Enable:
   - ✅ messages
   - ✅ message_status
   - ✅ message_template_status_update
4. Save

## Step 9: Run Your App

```powershell
cd "C:\Users\USER\Desktop\David\flask_app"
& "C:/Users/USER/Desktop/David/flask_app/.venv/Scripts/python.exe" app.py
```

## Step 10: Test It!

Send a WhatsApp message to your number from any contact, and your bot will reply automatically!

## Troubleshooting

**Webhook not connecting?**
- Make sure ngrok is running
- Check that the URL is correct in Meta settings
- Verify token must match exactly

**Messages not being received?**
- Ensure webhook fields are subscribed (step 8)
- Check app logs for errors
- Verify phone number is correct

**Messages not sending?**
- Double-check Phone Number ID
- Verify Access Token is valid
- Ensure recipient number is in international format (with country code)

## Finding Your IDs

**Phone Number ID:**
- WhatsApp Manager → Phone Numbers → Click your number → Copy ID

**Business Account ID:**
- Settings → Business Information → Business Account ID

**Access Token:**
- Settings → User Roles → System Users → Generate Token

---

Your app functions remain unchanged - all authentication, dashboard, and bot logic work the same way!
