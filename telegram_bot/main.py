"""
Main entry point for Telegram bot.
"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_dialog import setup_dialogs

from telegram_bot.config import BOT_TOKEN
from telegram_bot.handlers import router
from telegram_bot.dialogs import task_creation_dialog

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/telegram_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Основная функция запуска бота."""
    logger.info(f"Bot token: {BOT_TOKEN[:10]}..." if BOT_TOKEN else "No token")
    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not configured!")
        return
    
    # Создаем бота и диспетчер
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Регистрируем роутеры
    dp.include_router(router)
    dp.include_router(task_creation_dialog.router)
    
    # Настраиваем диалоги
    setup_dialogs(dp)
    
    try:
        logger.info("Starting Telegram bot...")
        
        # Получаем информацию о боте
        bot_info = await bot.get_me()
        logger.info(f"Bot @{bot_info.username} started successfully!")
        
        # Запускаем бота
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
