import os
import random
import base64
import requests
import json
import asyncio
import logging
from typing import Dict, Set
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')  # Set your bot token as environment variable
AIML_API_KEY = os.getenv('AIML_API_KEY')  # Set your AI/ML API key as environment variable

# User states
USER_STATES = {}
PROCESSING_USERS: Set[int] = set()

# File paths
IMAGE_FOLDER = "images/image"
TEXT_FOLDER = "images/text"

class UserState:
    IDLE = "idle"
    WAITING_FOR_PHOTO = "waiting_for_photo"
    WAITING_FOR_TEXT = "waiting_for_text"

def get_random_image(folder_path: str) -> str:
    """Get a random image from the specified folder."""
    try:
        images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not images:
            raise FileNotFoundError(f"No images found in {folder_path}")
        return os.path.join(folder_path, random.choice(images))
    except Exception as e:
        logger.error(f"Error getting random image from {folder_path}: {e}")
        raise

def image_to_base64(image_path: str) -> str:
    """Convert image to base64 string."""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        logger.error(f"Error converting image to base64: {e}")
        raise

async def generate_image_with_api(image_urls: list, prompt: str) -> dict:
    """Generate image using AI/ML API."""
    try:
        response = requests.post(
            "https://api.aimlapi.com/v1/images/generations",
            headers={
                "Authorization": f"Bearer {AIML_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "google/gemini-2.5-flash-image-edit",
                "image_urls": image_urls,
                "prompt": prompt,
                "num_images": 1
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"Error calling AI/ML API: {e}")
        raise

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    user_id = update.effective_user.id
    
    # Reset user state
    USER_STATES[user_id] = UserState.IDLE
    
    keyboard = [
        [InlineKeyboardButton("📷 Upload Photo & Edit", callback_data='option_photo')],
        [InlineKeyboardButton("✏️ Enter Name & Edit", callback_data='option_text')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_message = (
        "🎨 Welcome to the Custom Image Generator Bot!\n\n"
        "Choose an option to create your custom image:\n\n"
        "📷 **Upload Photo & Edit**: Upload your photo and I'll blend it with a random image\n"
        "✏️ **Enter Name & Edit**: Enter a name and I'll create a custom text-based image\n\n"
        "Select an option below to get started! 👇"
    )
    
    await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle button callbacks."""
    query = update.callback_query
    user_id = query.from_user.id
    
    # Prevent processing if user is already being processed
    if user_id in PROCESSING_USERS:
        await query.answer("⏳ Please wait, I'm still processing your previous request!", show_alert=True)
        return
    
    await query.answer()
    
    if query.data == 'option_photo':
        USER_STATES[user_id] = UserState.WAITING_FOR_PHOTO
        await query.edit_message_text(
            "📷 **Photo Upload Mode**\n\n"
            "Please upload a photo and I'll blend it with a random image from my collection!\n\n"
            "Send me your photo now 📸",
            parse_mode='Markdown'
        )
    
    elif query.data == 'option_text':
        USER_STATES[user_id] = UserState.WAITING_FOR_TEXT
        await query.edit_message_text(
            "✏️ **Text Input Mode**\n\n"
            "Please enter a name or text that you'd like me to incorporate into a custom image!\n\n"
            "Type your text now ✍️",
            parse_mode='Markdown'
        )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle photo uploads."""
    user_id = update.effective_user.id
    
    # Check if user is in correct state
    if USER_STATES.get(user_id) != UserState.WAITING_FOR_PHOTO:
        await update.message.reply_text("❌ Please start by using /start and selecting the photo option.")
        return
    
    # Prevent duplicate processing
    if user_id in PROCESSING_USERS:
        await update.message.reply_text("⏳ I'm already processing your previous image. Please wait!")
        return
    
    PROCESSING_USERS.add(user_id)
    USER_STATES[user_id] = UserState.IDLE
    
    try:
        # Send initial processing message
        status_message = await update.message.reply_text("🔄 **Processing your image...**\n\n⏳ Step 1/4: Downloading your photo...")
        
        # Get the photo
        photo_file = await update.message.photo[-1].get_file()
        photo_bytes = await photo_file.download_as_bytearray()
        user_photo_b64 = base64.b64encode(photo_bytes).decode('utf-8')
        user_photo_url = f"data:image/jpeg;base64,{user_photo_b64}"
        
        # Update status
        await status_message.edit_text("🔄 **Processing your image...**\n\n✅ Step 1/4: Photo downloaded\n⏳ Step 2/4: Selecting random image...")
        
        # Get random image from images/image folder
        random_image_path = get_random_image(IMAGE_FOLDER)
        random_image_b64 = image_to_base64(random_image_path)
        random_image_url = f"data:image/jpeg;base64,{random_image_b64}"
        
        # Update status
        await status_message.edit_text("🔄 **Processing your image...**\n\n✅ Step 1/4: Photo downloaded\n✅ Step 2/4: Random image selected\n⏳ Step 3/4: Generating custom image...")
        
        # Generate image using AI
        system_prompt_image = "replace the main person/subject in the first image with the person from the second image. keep the background and overall composition the same as the original."
        
        image_urls = [random_image_url, user_photo_url]
        
        # Update status
        await status_message.edit_text("🔄 **Processing your image...**\n\n✅ Step 1/4: Photo downloaded\n✅ Step 2/4: Random image selected\n✅ Step 3/4: Custom image generated\n⏳ Step 4/4: Preparing final result...")
        
        # Call API
        result = await generate_image_with_api(image_urls, system_prompt_image)
        print("----------------result----------------")
        print(result)
        print("----------------result----------------")
        
        # Extract image from response
        if 'images' in result and result['images'] and len(result['images']) > 0:
            image_url = result['images'][0]['url']
            
            # Download the image from URL
            image_response = requests.get(image_url)
            image_response.raise_for_status()
            image_bytes = image_response.content
            
            # Create inline keyboard for the result
            keyboard = [[InlineKeyboardButton("🎨 Try @kaba_rasm_tabrik_bot yourself!", url="https://t.me/kaba_rasm_tabrik_bot")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Delete status message
            await status_message.delete()
            
            # Send the generated image
            await update.message.reply_photo(
                photo=image_bytes,
                caption="🎨 **Your custom image is ready!**\n\n✨ Try @kaba_rasm_tabrik_bot yourself now for more amazing edits!",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            await status_message.edit_text("❌ Sorry, there was an issue generating your image. Please try again with /start")
    
    except Exception as e:
        logger.error(f"Error processing photo for user {user_id}: {e}")
        await update.message.reply_text("❌ Sorry, there was an error processing your image. Please try again with /start")
    
    finally:
        PROCESSING_USERS.discard(user_id)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text input."""
    user_id = update.effective_user.id
    
    # Check if user is in correct state
    if USER_STATES.get(user_id) != UserState.WAITING_FOR_TEXT:
        # Ignore if not in correct state to prevent spam
        return
    
    # Prevent duplicate processing
    if user_id in PROCESSING_USERS:
        await update.message.reply_text("⏳ I'm already processing your previous request. Please wait!")
        return
    
    PROCESSING_USERS.add(user_id)
    USER_STATES[user_id] = UserState.IDLE
    
    try:
        user_input_text = update.message.text.strip()
        
        if not user_input_text:
            await update.message.reply_text("❌ Please enter some text. Use /start to begin again.")
            return
        
        # Send initial processing message
        status_message = await update.message.reply_text("🔄 **Processing your text...**\n\n⏳ Step 1/3: Analyzing your text...")
        
        # Update status
        await status_message.edit_text("🔄 **Processing your text...**\n\n✅ Step 1/3: Text analyzed\n⏳ Step 2/3: Selecting random image...")
        
        # Get random image from images/text folder
        random_image_path = get_random_image(TEXT_FOLDER)
        random_image_b64 = image_to_base64(random_image_path)
        random_image_url = f"data:image/jpeg;base64,{random_image_b64}"
        
        # Update status
        await status_message.edit_text("🔄 **Processing your text...**\n\n✅ Step 1/3: Text analyzed\n✅ Step 2/3: Random image selected\n⏳ Step 3/3: Generating custom image...")
        
        # Generate image using AI
        system_prompt_text = f"change the text in the image to '{user_input_text}'. strictly keep everything else the same as the original image including colors, style, and layout."
        
        image_urls = [random_image_url]
        
        # Call API
        result = await generate_image_with_api(image_urls, system_prompt_text)
        
        # Extract image from response
        if 'images' in result and result['images'] and len(result['images']) > 0:
            image_url = result['images'][0]['url']
            
            # Download the image from URL
            image_response = requests.get(image_url)
            image_response.raise_for_status()
            image_bytes = image_response.content
            
            # Create inline keyboard for the result
            keyboard = [[InlineKeyboardButton("🎨 Try @@kaba_rasm_tabrik_bot yourself!", url="https://t.me/@kaba_rasm_tabrik_bot")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Delete status message
            await status_message.delete()
            
            # Send the generated image
            await update.message.reply_photo(
                photo=image_bytes,
                caption="🎨 **Your custom image is ready!**\n\n✨ Try @@kaba_rasm_tabrik_bot yourself now for more amazing edits!",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            await status_message.edit_text("❌ Sorry, there was an issue generating your image. Please try again with /start")
    
    except Exception as e:
        logger.error(f"Error processing text for user {user_id}: {e}")
        await update.message.reply_text("❌ Sorry, there was an error processing your text. Please try again with /start")
    
    finally:
        PROCESSING_USERS.discard(user_id)

async def handle_other_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle other messages when user is not in correct state."""
    user_id = update.effective_user.id
    
    if user_id in PROCESSING_USERS:
        return  # Ignore messages while processing
    
    await update.message.reply_text(
        "🤖 Hi! Use /start to begin creating your custom image.\n\n"
        "I can help you:\n"
        "📷 Blend your photo with random images\n"
        "✏️ Create custom text-based images"
    )

def create_application():
    """Create and configure the telegram application."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN environment variable is not set!")
        raise ValueError("BOT_TOKEN environment variable is not set!")
    
    if not AIML_API_KEY:
        logger.error("AIML_API_KEY environment variable is not set!")
        raise ValueError("AIML_API_KEY environment variable is not set!")
    
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    application.add_handler(MessageHandler(filters.ALL, handle_other_messages))
    
    return application

def main() -> None:
    """Start the bot in polling mode (for local development)."""
    try:
        application = create_application()
        
        # Run the bot
        logger.info("Starting bot in polling mode...")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == '__main__':
    main()
