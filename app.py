from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import json, os, requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = 'secret'

users_file = 'users.json'
contacts_file = 'contacts.json'
messages_file = 'messages.json'

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', '')
YOUR_PHONE_NUMBER = os.getenv('YOUR_PHONE_NUMBER', '')

# WhatsApp Business API Configuration (deprecated, kept for compatibility)
WHATSAPP_API_TOKEN = os.getenv('WHATSAPP_API_TOKEN', '')
WHATSAPP_PHONE_NUMBER_ID = os.getenv('WHATSAPP_PHONE_NUMBER_ID', '')
WHATSAPP_BUSINESS_ACCOUNT_ID = os.getenv('WHATSAPP_BUSINESS_ACCOUNT_ID', '')
WEBHOOK_VERIFY_TOKEN = os.getenv('WEBHOOK_VERIFY_TOKEN', 'your_verify_token')

# Initialize Twilio client if credentials available
twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    try:
        from twilio.rest import Client
        twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    except ImportError:
        print("Twilio not installed. Run: pip install twilio")

# ============== USER & CONTACT MANAGEMENT ==============

def load_users():
    if os.path.exists(users_file):
        try:
            with open(users_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            # malformed or empty file -> reset to empty dict
            return {}
    return {}

def save_users(users):
    with open(users_file, 'w') as f:
        json.dump(users, f, indent=2)

def load_contacts():
    """Load WhatsApp contacts"""
    if os.path.exists(contacts_file):
        try:
            with open(contacts_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            return {}
    return {}

def save_contacts(contacts):
    """Save WhatsApp contacts"""
    with open(contacts_file, 'w') as f:
        json.dump(contacts, f, indent=2)

def load_messages():
    """Load message history"""
    if os.path.exists(messages_file):
        try:
            with open(messages_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            return {}
    return {}

def save_messages(messages):
    """Save message history"""
    with open(messages_file, 'w') as f:
        json.dump(messages, f, indent=2)

def add_message(phone, sender, text, timestamp=None):
    """Add a message to history"""
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    messages = load_messages()
    if phone not in messages:
        messages[phone] = []
    
    messages[phone].append({
        'sender': sender,  # 'user' or 'contact'
        'text': text,
        'timestamp': timestamp
    })
    save_messages(messages)

def add_contact(phone, name):
    """Save a new contact"""
    contacts = load_contacts()
    contacts[phone] = {
        'name': name,
        'added_at': datetime.now().isoformat(),
        'last_message': None
    }
    save_contacts(contacts)

# ...existing code...

def save_users(users):
    with open(users_file, 'w') as f:
        json.dump(users, f)

@app.route('/')
def home():
    return redirect('/login')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        try:
            form_data = request.form.to_dict()
            username = form_data.get('username', '').strip()
            password = form_data.get('password', '').strip()
            role = form_data.get('role', 'user').strip()
            
            if not username or not password:
                return "Username and password are required.", 400

            hashed_pw = generate_password_hash(password)

            users = load_users()
            if username in users:
                return "User already exists.", 400

            users[username] = {'password': hashed_pw, 'role': role}
            save_users(users)
            return redirect('/login')
        except Exception as e:
            return f"Error: {str(e)}", 400
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            form_data = request.form.to_dict()
            username = form_data.get('username', '').strip()
            password = form_data.get('password', '').strip()
            
            if not username or not password:
                return "Username and password are required.", 400

            users = load_users()
            user = users.get(username)

            if user and check_password_hash(user['password'], password):
                session['user'] = username
                session['role'] = user['role']
                return redirect('/dashboard')
            return "Invalid login.", 401
        except Exception as e:
            return f"Error: {str(e)}", 400
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    return render_template('dashboard.html', username=session['user'], role=session['role'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ============== TWILIO WHATSAPP ROUTES ==============

@app.route('/whatsapp/webhook', methods=['POST'])
def whatsapp_webhook():
    """Receive incoming WhatsApp messages from Twilio"""
    try:
        if not twilio_client:
            return {'status': 'error', 'message': 'Twilio not configured'}, 500
        
        data = request.form.to_dict()
        sender_phone = data.get('From', '').replace('whatsapp:', '')
        message_text = data.get('Body', '').strip()
        
        if not sender_phone or not message_text:
            return {'status': 'ok'}, 200
        
        # Load contacts and messages
        contacts = load_contacts()
        
        # Check if contact exists
        if sender_phone not in contacts:
            # New contact - ask for name
            response_msg = f"Hi! 👋 Thanks for reaching out. Can you please tell me your name?"
            twilio_client.messages.create(
                from_=TWILIO_WHATSAPP_NUMBER,
                body=response_msg,
                to=f'whatsapp:{sender_phone}'
            )
            # Create temporary contact
            add_contact(sender_phone, 'Unknown')
        else:
            # Known contact - just store the message
            contact_name = contacts[sender_phone].get('name', 'Unknown')
            add_message(sender_phone, 'contact', message_text)
            
            # Send notification to owner
            try:
                if YOUR_PHONE_NUMBER:
                    notification = f"📱 New message from {contact_name} ({sender_phone}):\n\n{message_text}"
                    twilio_client.messages.create(
                        from_=TWILIO_WHATSAPP_NUMBER,
                        body=notification,
                        to=YOUR_PHONE_NUMBER
                    )
            except Exception as e:
                print(f"Error sending notification: {e}")
        
        # Store incoming message
        add_message(sender_phone, 'contact', message_text)
        
        return {'status': 'ok'}, 200
    
    except Exception as e:
        print(f"Error in whatsapp_webhook: {e}")
        return {'status': 'error', 'message': str(e)}, 500

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """Get all WhatsApp contacts for dashboard"""
    if 'user' not in session:
        return {'error': 'Not authenticated'}, 401
    
    contacts = load_contacts()
    messages = load_messages()
    
    # Enrich contact data with last message
    for phone in contacts:
        if phone in messages and messages[phone]:
            contacts[phone]['last_message'] = messages[phone][-1]
    
    return jsonify(contacts)

@app.route('/api/messages/<phone>', methods=['GET'])
def get_messages(phone):
    """Get conversation history with a contact"""
    if 'user' not in session:
        return {'error': 'Not authenticated'}, 401
    
    messages = load_messages()
    return jsonify(messages.get(phone, []))

@app.route('/api/send_message', methods=['POST'])
def send_message():
    """Send WhatsApp message to contact"""
    if 'user' not in session:
        return {'error': 'Not authenticated'}, 401
    
    try:
        if not twilio_client:
            print("ERROR: Twilio client not initialized")
            return {'error': 'Twilio not configured - check .env file'}, 500
        
        data = request.get_json()
        to_phone = data.get('to', '').replace('whatsapp:', '')
        message_text = data.get('message', '').strip()
        
        if not to_phone or not message_text:
            return {'error': 'Missing phone or message'}, 400
        
        print(f"Attempting to send message to {to_phone}: {message_text}")
        
        # Send message
        result = twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=message_text,
            to=f'whatsapp:{to_phone}'
        )
        
        print(f"Message sent successfully. SID: {result.sid}")
        
        # Store in history
        add_message(to_phone, 'user', message_text)
        
        return {'status': 'ok', 'message': 'Sent successfully', 'message_sid': result.sid}, 200
    
    except Exception as e:
        error_msg = str(e)
        print(f"ERROR sending message: {error_msg}")
        return {'error': f'Failed to send: {error_msg}'}, 500

@app.route('/api/save_contact_name', methods=['POST'])
def save_contact_name():
    """Save contact name when first message received"""
    if 'user' not in session:
        return {'error': 'Not authenticated'}, 401
    
    try:
        data = request.get_json()
        phone = data.get('phone', '').replace('whatsapp:', '')
        name = data.get('name', '').strip()
        
        if not phone or not name:
            return {'error': 'Missing phone or name'}, 400
        
        contacts = load_contacts()
        if phone in contacts:
            contacts[phone]['name'] = name
            save_contacts(contacts)
            return {'status': 'ok'}, 200
        
        return {'error': 'Contact not found'}, 404
    
    except Exception as e:
        print(f"Error saving contact name: {e}")
        return {'error': str(e)}, 500

@app.route('/api/test_message', methods=['POST'])
def test_message():
    """Test endpoint - simulate incoming message for testing"""
    if 'user' not in session:
        return {'error': 'Not authenticated'}, 401
    
    try:
        data = request.get_json()
        phone = data.get('phone', '').strip()
        name = data.get('name', 'Test User').strip()
        message = data.get('message', 'Test message').strip()
        
        if not phone or not message:
            return {'error': 'Missing phone or message'}, 400
        
        # Check if contact exists
        contacts = load_contacts()
        if phone not in contacts:
            add_contact(phone, name)
        
        # Store message
        add_message(phone, 'contact', message)
        
        return {'status': 'ok', 'message': 'Test message added'}, 200
    
    except Exception as e:
        print(f"Error in test_message: {e}")
        return {'error': str(e)}, 500

# ============== WHATSAPP BOT ROUTES ==============

def get_bot_response(message_text):
    """Generate bot response based on user message"""
    message_lower = message_text.lower().strip()
    
    # Introduction responses
    if any(word in message_lower for word in ['hello', 'hi', 'hey', 'start', 'intro']):
        return """👋 Hello! Welcome! 

I'm a WhatsApp bot here to help you. Here are some things I can do:
• *hello* - Get a greeting
• *help* - See available commands
• *introduce* - Learn about me
• *quote* - Get an inspiring quote
• *joke* - Hear a funny joke
• *time* - Get current time

Type any of these words to get started!"""
    
    elif any(word in message_lower for word in ['help', 'assist', 'support']):
        return """📋 *Available Commands:*

1. *hello* - Greeting message
2. *introduce* - Who am I?
3. *help* - This menu
4. *quote* - Inspiring quote
5. *joke* - Tell me a joke
6. *time* - What time is it?
7. *thank* - Say thanks

Feel free to ask me anything! 😊"""
    
    elif any(word in message_lower for word in ['introduce', 'about', 'who']):
        return """👨‍💻 *About Me:*

I'm your friendly WhatsApp bot! 🤖

I'm designed to:
✅ Greet users warmly
✅ Provide helpful information
✅ Share inspiring quotes
✅ Tell jokes and have fun
✅ Help with basic queries

Feel free to reach out anytime! 😄"""
    
    elif any(word in message_lower for word in ['quote', 'inspiration', 'motivate']):
        quotes = [
            "The only way to do great work is to love what you do. - Steve Jobs",
            "Innovation distinguishes between a leader and a follower. - Steve Jobs",
            "Life is what happens when you're busy making other plans. - John Lennon",
            "The future belongs to those who believe in the beauty of their dreams. - Eleanor Roosevelt",
        ]
        return f"✨ *Inspiring Quote:*\n\n\"{quotes[hash(message_text) % len(quotes)]}\""
    
    elif any(word in message_lower for word in ['joke', 'funny', 'laugh']):
        jokes = [
            "I told my computer I needed a break.\nNow it won't stop sending me Kit-Kat ads! 💻",
            "Why did the scarecrow win an award?\nBecause he was outstanding in his field! 👨‍🌾",
            "What do you call a fake noodle?\nAn impasta! 🍝",
        ]
        return f"😂 *Joke for you:*\n\n{jokes[hash(message_text) % len(jokes)]}"
    
    elif any(word in message_lower for word in ['time', 'hour', 'clock']):
        from datetime import datetime
        current_time = datetime.now().strftime("%I:%M %p")
        return f"⏰ *Current Time:*\n\n{current_time}"
    
    elif any(word in message_lower for word in ['thanks', 'thank', 'thankyou', 'ty']):
        return "You're welcome! 😊\n\nFeel free to ask me anything else. I'm here to help! 💪"
    
    else:
        return """I didn't quite understand that. 🤔

Try one of these:
• *hello* - Say hi
• *introduce* - Learn about me
• *help* - See all commands
• *quote* - Get inspired
• *joke* - Hear a joke

Type *help* for more options!"""

@app.route('/get_bot_response', methods=['POST'])
def get_bot_response_api():
    """API endpoint for getting bot responses"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return {'reply': 'Please enter a message.'}, 400
        
        reply = get_bot_response(message)
        return {'reply': reply}, 200
    
    except Exception as e:
        print(f"Error in get_bot_response_api: {e}")
        return {'reply': 'Sorry, I encountered an error. Please try again.'}, 500

@app.route('/whatsapp/meta', methods=['GET', 'POST'])
def whatsapp_meta_webhook():
    """Handle incoming WhatsApp messages from Meta Business API"""
    if request.method == 'GET':
        # Webhook verification
        verify_token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if verify_token == WEBHOOK_VERIFY_TOKEN:
            return challenge
        return 'Invalid verification token', 403
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            # Extract message from Meta's webhook format
            messages = data.get('entry', [{}])[0].get('changes', [{}])[0].get('value', {}).get('messages', [])
            
            if messages:
                message = messages[0]
                incoming_msg = message.get('text', {}).get('body', '').strip()
                sender_phone = message.get('from', '')
                
                # Get bot response
                bot_reply = get_bot_response(incoming_msg)
                
                # Send reply via Meta API
                send_whatsapp_reply(sender_phone, bot_reply)
            
            return {'status': 'ok'}, 200
        
        except Exception as e:
            print(f"Error processing WhatsApp message: {e}")
            return {'status': 'error'}, 500

def send_whatsapp_reply(recipient_phone, message_text):
    """Send WhatsApp message via Meta Business API"""
    try:
        if not WHATSAPP_API_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
            print("WhatsApp API credentials not configured")
            return False
        
        url = f"https://graph.instagram.com/v18.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"
        
        headers = {
            "Authorization": f"Bearer {WHATSAPP_API_TOKEN}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_phone,
            "type": "text",
            "text": {
                "body": message_text
            }
        }
        
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            print(f"Message sent successfully to {recipient_phone}")
            return True
        else:
            print(f"Failed to send message: {response.text}")
            return False
    
    except Exception as e:
        print(f"Error sending WhatsApp message: {e}")
        return False

@app.route('/whatsapp/send', methods=['POST'])
def send_whatsapp_message():
    """Send WhatsApp message via Meta Business API"""
    try:
        if not WHATSAPP_API_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
            return {'error': 'WhatsApp API not configured'}, 500
        
        to_number = request.json.get('to')
        message_text = request.json.get('message')
        
        if not to_number or not message_text:
            return {'error': 'Missing to or message parameter'}, 400
        
        # Remove any +, spaces, or formatting from phone number
        clean_number = to_number.replace('+', '').replace(' ', '').replace('-', '')
        
        url = f"https://graph.instagram.com/v18.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"
        
        headers = {
            "Authorization": f"Bearer {WHATSAPP_API_TOKEN}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": clean_number,
            "type": "text",
            "text": {
                "body": message_text
            }
        }
        
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            return {'success': True, 'message_id': response.json().get('messages', [{}])[0].get('id')}, 200
        else:
            return {'error': response.json()}, 400
    
    except Exception as e:
        print(f"Error sending WhatsApp message: {e}")
        return {'error': str(e)}, 500

if __name__ == '__main__':
    app.run(debug=True)