# 🚀 Telegram Bot Deployment Guide for Render.com

This guide will help you deploy your Telegram Image Generator Bot to Render.com.

## ✅ Prerequisites

1. **GitHub Repository**: Your code must be in a GitHub repository
2. **Render Account**: Sign up at [render.com](https://render.com)
3. **Environment Variables**: You'll need:
   - `BOT_TOKEN`: Your Telegram bot token
   - `AIML_API_KEY`: Your AI/ML API key
   - `WEBHOOK_URL`: Your Render app URL (you'll get this after deployment)

## 📁 Files Added for Deployment

The following files have been created/modified for Render deployment:

- `app.py` - Flask application with webhook handling
- `Procfile` - Tells Render how to start your app
- `requirements.txt` - Updated with Flask and gunicorn
- `bot.py` - Modified to support webhook mode

## 🚀 Deployment Steps

### 1. Push to GitHub

Make sure all your files are committed and pushed to your GitHub repository:

```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

### 2. Create Web Service on Render

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New"** → **"Web Service"**
3. Connect your GitHub repository
4. Configure the service:
   - **Name**: `telegram-image-bot` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Choose your preferred plan (Free tier available)

### 3. Set Environment Variables

In the Render dashboard, go to the **Environment** section and add:

```
BOT_TOKEN=your_telegram_bot_token_here
AIML_API_KEY=your_aiml_api_key_here
WEBHOOK_URL=https://your-app-name.onrender.com
```

⚠️ **Important**: Replace `your-app-name` in `WEBHOOK_URL` with your actual Render app name.

### 4. Deploy

Click **"Create Web Service"** and wait for deployment to complete.

### 5. Set Telegram Webhook

After deployment, you need to set the webhook URL for your Telegram bot.

**Option A: Using your app's endpoint (Recommended)**
1. Go to: `https://your-app-name.onrender.com/set_webhook`
2. You should see: "Webhook set successfully to: https://your-app-name.onrender.com/webhook/YOUR_BOT_TOKEN"

**Option B: Using Telegram API directly**
```
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://your-app-name.onrender.com/webhook/<YOUR_BOT_TOKEN>
```

### 6. Test Your Bot

1. Send `/start` to your bot in Telegram
2. Check if it responds correctly
3. Test both photo upload and text input features

## 🔍 Monitoring and Debugging

### Health Check Endpoints

- **Home**: `https://your-app-name.onrender.com/` - Basic health check
- **Health**: `https://your-app-name.onrender.com/health` - Detailed health status
- **Webhook Info**: `https://your-app-name.onrender.com/webhook_info` - Current webhook status

### View Logs

In your Render dashboard:
1. Go to your service
2. Click on **"Logs"** tab
3. Monitor for any errors or issues

### Common Issues and Solutions

**1. Bot not responding**
- Check if webhook is set correctly
- Verify environment variables are set
- Check logs for errors

**2. "BOT_TOKEN environment variable not set" error**
- Ensure `BOT_TOKEN` is properly set in Render environment variables
- Redeploy after setting environment variables

**3. "WEBHOOK_URL environment variable not set" error**
- Make sure `WEBHOOK_URL` matches your Render app URL exactly
- Format: `https://your-app-name.onrender.com`

**4. Images not generating**
- Verify `AIML_API_KEY` is set correctly
- Check if image folders exist and contain images
- Monitor logs for API errors

## 📂 File Structure After Deployment

```
/
├── app.py              # Flask application (main entry point)
├── bot.py              # Telegram bot logic
├── run.py              # Local development runner
├── Procfile            # Render deployment configuration
├── requirements.txt    # Python dependencies
├── images/             # Image assets
│   ├── image/         # Random images for photo blending
│   └── text/          # Text-based images
└── README.md          # Original README
```

## 🔄 Updates and Redeployment

To update your bot:

1. Make changes to your code
2. Commit and push to GitHub
3. Render will automatically redeploy

## 💡 Tips

1. **Free Tier Limitations**: Render's free tier may spin down after inactivity
2. **Webhook vs Polling**: The deployed version uses webhooks (required for Render)
3. **Local Development**: Use `python run.py` for local testing with polling
4. **Environment Variables**: Keep your tokens secure and never commit them to code

## 🆘 Support

If you encounter issues:

1. Check the Render logs first
2. Verify all environment variables are set
3. Test webhook endpoints manually
4. Check Telegram webhook info endpoint

Your bot should now be successfully deployed on Render! 🎉
