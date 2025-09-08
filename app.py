import os
import logging
import asyncio
import threading
from flask import Flask, request, jsonify
from telegram import Update
from bot import create_application
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)

# Get environment variables
BOT_TOKEN = os.getenv('BOT_TOKEN')
WEBHOOK_URL = os.getenv('WEBHOOK_URL')  # Your Render URL + webhook path

# Global variables
telegram_app = None
loop = None

def init_telegram_app():
    """Initialize the telegram application."""
    global telegram_app, loop
    try:
        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Create telegram application
        telegram_app = create_application()
        logger.info("Telegram application initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize telegram application: {e}")
        raise

def run_async(coro):
    """Run async function in the telegram thread."""
    if loop is None:
        raise RuntimeError("Event loop not initialized")
    
    future = asyncio.run_coroutine_threadsafe(coro, loop)
    return future.result(timeout=30)

# Initialize telegram app in a separate thread
def start_telegram_thread():
    """Start telegram application in a separate thread."""
    try:
        init_telegram_app()
        # Keep the loop running
        loop.run_forever()
    except Exception as e:
        logger.error(f"Error in telegram thread: {e}")

# Start telegram thread
telegram_thread = threading.Thread(target=start_telegram_thread, daemon=True)
telegram_thread.start()

# Wait a moment for initialization
import time
time.sleep(2)

@app.route('/')
def home():
    """Health check endpoint."""
    return "🤖 Telegram Image Generator Bot is running on Render!"

@app.route('/health')
def health():
    """Health check for Render."""
    return jsonify({"status": "healthy", "service": "telegram-bot"})

@app.route(f'/webhook/{BOT_TOKEN}', methods=['POST'])
def webhook():
    """Handle incoming telegram updates."""
    try:
        # Get the update from Telegram
        update_data = request.get_json()
        if not update_data:
            logger.warning("Received empty update")
            return "OK"
        
        # Create Update object
        update = Update.de_json(update_data, telegram_app.bot)
        
        # Process the update in the telegram thread
        run_async(telegram_app.process_update(update))
        
        return "OK"
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return "Error", 500

@app.route('/set_webhook', methods=['GET'])
def set_webhook():
    """Set the webhook for the bot. Call this once after deployment."""
    try:
        if not WEBHOOK_URL:
            return "WEBHOOK_URL environment variable not set", 400
        
        if not BOT_TOKEN:
            return "BOT_TOKEN environment variable not set", 400
        
        webhook_url = f"{WEBHOOK_URL}/webhook/{BOT_TOKEN}"
        
        # Set webhook in the telegram thread
        run_async(telegram_app.bot.set_webhook(url=webhook_url))
        
        logger.info(f"Webhook set to: {webhook_url}")
        return f"Webhook set successfully to: {webhook_url}"
    except Exception as e:
        logger.error(f"Error setting webhook: {e}")
        return f"Error setting webhook: {e}", 500

@app.route('/webhook_info', methods=['GET'])
def webhook_info():
    """Get current webhook info."""
    try:
        webhook_info = run_async(telegram_app.bot.get_webhook_info())
        return jsonify({
            "url": webhook_info.url,
            "has_custom_certificate": webhook_info.has_custom_certificate,
            "pending_update_count": webhook_info.pending_update_count,
            "last_error_date": webhook_info.last_error_date,
            "last_error_message": webhook_info.last_error_message,
            "max_connections": webhook_info.max_connections,
            "allowed_updates": webhook_info.allowed_updates
        })
    except Exception as e:
        logger.error(f"Error getting webhook info: {e}")
        return f"Error getting webhook info: {e}", 500

if __name__ == '__main__':
    # For local development
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)
