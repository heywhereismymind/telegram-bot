#!/bin/bash

# Entrypoint script for Telegram bot container
set -e

echo "🤖 Starting Telegram bot container initialization..."

# Wait for Django API to be ready
echo "⏳ Waiting for Django API to be ready..."
while ! python -c "import requests; requests.get('http://django:8000/api/categories/', timeout=5)" >/dev/null 2>&1; do
    echo "Django API is unavailable - sleeping"
    sleep 2
done

echo "✅ Django API is ready!"

# Check if bot token is configured
if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ "$TELEGRAM_BOT_TOKEN" = "YOUR_BOT_TOKEN_HERE" ]; then
    echo "⚠️  WARNING: TELEGRAM_BOT_TOKEN is not configured!"
    echo "📖 Please follow the instructions in SETUP_BOT.md to configure your bot token"
    echo "🔄 Bot will not start until token is configured"
    exit 1
fi

echo "✅ Bot token is configured"
echo "🚀 Starting Telegram bot..."

# Execute the main command
exec "$@"
