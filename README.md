# Custom Image Generator Telegram Bot

A Telegram bot that helps users generate custom images using AI. The bot offers two main features:
1. **Photo blending**: Upload a photo and blend it with a random image from the collection
2. **Text editing**: Enter text and customize existing images with your text

## Features

- 🎨 **Two Generation Modes**: Photo blending and text editing
- 🔒 **Secure**: Prevents duplicate requests and handles multiple button clicks gracefully
- ⚡ **Real-time Updates**: Shows processing status in real-time
- 🎯 **User-friendly**: Simple inline keyboard interface
- 🔗 **Social Integration**: Includes promotional links to @image_editor_bot

## Prerequisites

- Python 3.8 or higher
- Telegram Bot Token (from @BotFather)
- AI/ML API Key (from https://aimlapi.com)

## Setup

### 1. Clone and Navigate
```bash
cd /path/to/your/project/telegram-bots/image-gen
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Environment Variables

Create a `.env` file or export these variables:
```bash
export BOT_TOKEN="your_telegram_bot_token_here"
export AIML_API_KEY="your_aiml_api_key_here"
```

### 4. Prepare Image Collections

Make sure you have images in the following folders:
- `images/image/` - Images for photo blending mode
- `images/text/` - Images for text editing mode

Supported formats: `.png`, `.jpg`, `.jpeg`

### 5. Run the Bot
```bash
python bot.py
```

## How It Works

### Photo Blending Mode
1. User clicks "📷 Upload Photo & Edit"
2. Bot selects a random image from `images/image/` folder
3. User uploads their photo
4. AI blends the user's photo with the random image
5. Bot sends the result with a link to @image_editor_bot

### Text Editing Mode
1. User clicks "✏️ Enter Name & Edit"
2. Bot selects a random image from `images/text/` folder
3. User enters text/name
4. AI modifies the text in the selected image
5. Bot sends the result with a link to @image_editor_bot

## Security Features

- **State Management**: Tracks user conversation state to prevent confusion
- **Duplicate Prevention**: Ignores multiple button clicks and commands during processing
- **Processing Lock**: Only one operation per user at a time
- **Error Handling**: Graceful error recovery with user-friendly messages

## API Integration

The bot uses the [AI/ML API](https://aimlapi.com) with the `google/gemini-2.5-flash-image-edit` model for image generation. Make sure you have sufficient API credits for image generation.

## File Structure

```
telegram-bots/image-gen/
├── bot.py              # Main bot application
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── images/
    ├── image/         # Images for photo blending
    │   ├── image_1.jpeg
    │   ├── image_2.jpeg
    │   └── image_3.jpeg
    └── text/          # Images for text editing
        ├── text_1.jpeg
        ├── text_2.jpeg
        ├── text_3.jpeg
        └── text_4.jpeg
```

## Commands

- `/start` - Start the bot and show main menu

## Error Handling

The bot includes comprehensive error handling for:
- Missing environment variables
- API failures
- File system errors
- Network timeouts
- Invalid user inputs

## Logging

The bot logs important events and errors. Check the console output for debugging information.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For support or questions:
- Check the logs for error messages
- Ensure all environment variables are set correctly
- Verify your API key has sufficient credits
- Make sure image folders contain valid image files
