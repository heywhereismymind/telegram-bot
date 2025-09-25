#!/bin/bash

echo "🚀 Starting Todo Project with automatic initialization"
echo "=================================================="

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your Telegram Bot Token!"
    echo "   nano .env"
    echo "   Replace TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE with your actual token"
    echo ""
    read -p "Press Enter when you've configured the bot token..."
fi

# Check if bot token is configured
if grep -q "YOUR_BOT_TOKEN_HERE" .env 2>/dev/null; then
    echo "⚠️  WARNING: Bot token not configured in .env file"
    echo "📖 Please follow SETUP_BOT.md instructions"
    echo ""
    read -p "Continue without bot? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Exiting. Please configure bot token first."
        exit 1
    fi
fi

echo "🐳 Building and starting Docker containers..."
docker compose down
docker compose up --build -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 10

echo ""
echo "🎉 Project started successfully!"
echo ""
echo "📊 Services status:"
docker compose ps

echo ""
echo "🌐 Available services:"
echo "   Django API: http://localhost:8000/"
echo "   Admin panel: http://localhost:8000/admin/ (admin/admin123)"
echo "   API categories: http://localhost:8000/api/categories/"
echo "   API tasks: http://localhost:8000/api/tasks/"
echo ""

# Check if bot is running
if docker compose ps telegram-bot | grep -q "Up"; then
    echo "🤖 Telegram bot is running!"
    echo "   Find your bot in Telegram and send /start"
else
    echo "⚠️  Telegram bot is not running (probably due to missing token)"
    echo "   Check logs: docker compose logs telegram-bot"
fi

echo ""
echo "📖 For more information, see README.md"
echo "🔧 To stop services: docker compose down"
