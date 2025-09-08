#!/usr/bin/env python3
"""
Simple script to run the Telegram bot with environment variable validation.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

def check_env_vars():
    """Check if required environment variables are set."""
    required_vars = ['BOT_TOKEN', 'AIML_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Error: Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these environment variables and try again.")
        print("Example:")
        print("export BOT_TOKEN='your_bot_token_here'")
        print("export AIML_API_KEY='your_api_key_here'")
        return False
    
    return True

def check_image_folders():
    """Check if image folders exist and contain images."""
    folders = ['images/image', 'images/text']
    for folder in folders:
        if not os.path.exists(folder):
            print(f"⚠️  Warning: Folder '{folder}' does not exist!")
            return False
        
        images = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not images:
            print(f"⚠️  Warning: No images found in '{folder}'!")
            return False
    
    return True

def main():
    """Main function to run the bot with validation."""
    print("🤖 Starting Telegram Image Generator Bot...")
    
    # Check environment variables
    if not check_env_vars():
        sys.exit(1)
    
    # Check image folders
    if not check_image_folders():
        print("⚠️  Image folders are not properly set up. Bot may not work correctly.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            sys.exit(1)
    
    print("✅ All checks passed. Starting bot...")
    
    # Import and run the bot
    try:
        from bot import main as bot_main
        bot_main()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user.")
    except Exception as e:
        print(f"❌ Error running bot: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
