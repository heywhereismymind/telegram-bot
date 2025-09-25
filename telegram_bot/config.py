"""
Configuration for Telegram bot.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
DJANGO_API_URL = os.getenv('DJANGO_API_URL', 'http://localhost:8000')

# API endpoints
API_ENDPOINTS = {
    'tasks': f'{DJANGO_API_URL}/api/tasks/',
    'categories': f'{DJANGO_API_URL}/api/categories/',
    'users': f'{DJANGO_API_URL}/api/users/',
    'user_tasks': f'{DJANGO_API_URL}/api/users/{{user_id}}/tasks/',
    'user_stats': f'{DJANGO_API_URL}/api/users/{{user_id}}/statistics/',
}

# Bot messages
MESSAGES = {
    'start': """
🤖 <b>Добро пожаловать в ToDo Bot!</b>

Я помогу вам управлять вашими задачами. Вот что я умею:

📋 <b>Просмотр задач</b> - показать все ваши задачи
➕ <b>Добавить задачу</b> - создать новую задачу
📊 <b>Статистика</b> - показать статистику по задачам
🏷️ <b>Категории</b> - управление категориями

Используйте кнопки ниже для навигации!
    """,
    
    'help': """
📖 <b>Справка по командам:</b>

/start - Запустить бота
/help - Показать эту справку
/tasks - Показать все задачи
/add_task - Добавить новую задачу
/stats - Показать статистику
/categories - Управление категориями

<b>Как добавить задачу:</b>
1. Нажмите "➕ Добавить задачу"
2. Введите название задачи
3. Выберите категорию (опционально)
4. Установите приоритет
5. Укажите дату выполнения (опционально)
6. Добавьте описание (опционально)
    """,
    
    'task_added': "✅ <b>Задача успешно добавлена!</b>",
    'task_updated': "✅ <b>Задача обновлена!</b>",
    'task_deleted': "🗑️ <b>Задача удалена!</b>",
    'error': "❌ <b>Произошла ошибка:</b> {error}",
    'no_tasks': "📝 <b>У вас пока нет задач.</b>\n\nНажмите '➕ Добавить задачу' чтобы создать первую!",
    'no_categories': "🏷️ <b>Категории не найдены.</b>",
}

# Task status emojis
STATUS_EMOJIS = {
    'pending': '⏳',
    'in_progress': '🔄',
    'completed': '✅',
    'cancelled': '❌',
}

# Priority emojis
PRIORITY_EMOJIS = {
    'low': '🟢',
    'medium': '🟡',
    'high': '🟠',
    'urgent': '🔴',
}
