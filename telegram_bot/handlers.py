"""
Main handlers for Telegram bot.
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import logging
from datetime import datetime

from .config import MESSAGES, STATUS_EMOJIS, PRIORITY_EMOJIS
from .api_client import api_client
from .keyboards import (
    get_main_menu_keyboard, get_tasks_keyboard, get_task_detail_keyboard,
    get_categories_keyboard, get_priority_keyboard, get_confirmation_keyboard
)

logger = logging.getLogger(__name__)
router = Router()

# Хранилище пользователей (в реальном проекте должно быть в БД)
user_storage = {}


def get_or_create_user(telegram_user):
    """Получает или создает пользователя в системе."""
    user_id = telegram_user.id
    
    if user_id not in user_storage:
        # Для демонстрации используем существующего пользователя demo_user
        # В реальном проекте здесь должна быть логика создания/поиска пользователя
        user_storage[user_id] = 2  # ID пользователя demo_user в БД
    
    return user_storage[user_id]


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start."""
    user_id = get_or_create_user(message.from_user)
    
    await message.answer(
        MESSAGES['start'],
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help."""
    await message.answer(
        MESSAGES['help'],
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "❓ Помощь")
async def show_help(message: Message):
    """Показать справку."""
    await cmd_help(message)


@router.message(F.text == "📋 Мои задачи")
async def show_tasks(message: Message):
    """Показать список задач пользователя."""
    user_id = get_or_create_user(message.from_user)
    tasks = api_client.get_user_tasks(user_id)
    
    if not tasks:
        await message.answer(
            MESSAGES['no_tasks'],
            reply_markup=get_main_menu_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Формируем сообщение со списком задач
    tasks_text = "📋 <b>Ваши задачи:</b>\n\n"
    
    for i, task in enumerate(tasks[:10], 1):  # Показываем первые 10 задач
        status_emoji = STATUS_EMOJIS.get(task.get('status', 'pending'), '⏳')
        priority_emoji = PRIORITY_EMOJIS.get(task.get('priority', 'medium'), '🟡')
        
        # Форматируем дату создания
        created_at = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
        created_str = created_at.strftime('%d.%m.%Y %H:%M')
        
        tasks_text += f"{i}. {status_emoji} {priority_emoji} <b>{task.get('title', 'Без названия')}</b>\n"
        tasks_text += f"   📅 Создана: {created_str}\n"
        
        if task.get('category'):
            tasks_text += f"   🏷️ {task['category']['name']}\n"
        
        if task.get('due_date'):
            due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
            due_str = due_date.strftime('%d.%m.%Y %H:%M')
            tasks_text += f"   ⏰ Срок: {due_str}\n"
        
        tasks_text += "\n"
    
    if len(tasks) > 10:
        tasks_text += f"... и еще {len(tasks) - 10} задач"
    
    await message.answer(
        tasks_text,
        reply_markup=get_tasks_keyboard(tasks),
        parse_mode="HTML"
    )


@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message):
    """Показать статистику пользователя."""
    user_id = get_or_create_user(message.from_user)
    stats = api_client.get_user_statistics(user_id)
    
    if not stats:
        await message.answer("❌ Не удалось получить статистику.")
        return
    
    stats_text = "📊 <b>Статистика ваших задач:</b>\n\n"
    stats_text += f"📋 Всего задач: {stats.get('total_tasks', 0)}\n"
    stats_text += f"⏳ В ожидании: {stats.get('pending', 0)}\n"
    stats_text += f"🔄 В работе: {stats.get('in_progress', 0)}\n"
    stats_text += f"✅ Завершено: {stats.get('completed', 0)}\n"
    stats_text += f"❌ Отменено: {stats.get('cancelled', 0)}\n"
    stats_text += f"⚠️ Просрочено: {stats.get('overdue', 0)}\n"
    stats_text += f"🔴 Высокий приоритет: {stats.get('high_priority', 0)}\n"
    stats_text += f"🚨 Срочные: {stats.get('urgent', 0)}\n"
    
    await message.answer(
        stats_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "🏷️ Категории")
async def show_categories(message: Message):
    """Показать категории."""
    categories = api_client.get_categories()
    
    if not categories:
        await message.answer(
            MESSAGES['no_categories'],
            reply_markup=get_main_menu_keyboard(),
            parse_mode="HTML"
        )
        return
    
    categories_text = "🏷️ <b>Доступные категории:</b>\n\n"
    
    for category in categories:
        categories_text += f"🎨 <b>{category.get('name', 'Без названия')}</b>\n"
        if category.get('description'):
            categories_text += f"   {category['description']}\n"
        categories_text += f"   📊 Задач: {category.get('task_count', 0)}\n\n"
    
    await message.answer(
        categories_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )


# Обработчики callback'ов
@router.callback_query(F.data.startswith("task_detail_"))
async def show_task_detail(callback: CallbackQuery):
    """Показать детали задачи."""
    task_id = callback.data.replace("task_detail_", "")
    task = api_client.get_task(task_id)
    
    if not task:
        await callback.answer("❌ Задача не найдена.")
        return
    
    # Формируем детальную информацию о задаче
    status_emoji = STATUS_EMOJIS.get(task.get('status', 'pending'), '⏳')
    priority_emoji = PRIORITY_EMOJIS.get(task.get('priority', 'medium'), '🟡')
    
    # Форматируем даты
    created_at = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
    created_str = created_at.strftime('%d.%m.%Y %H:%M')
    
    detail_text = f"📋 <b>{task.get('title', 'Без названия')}</b>\n\n"
    detail_text += f"{status_emoji} <b>Статус:</b> {task.get('status', 'pending').title()}\n"
    detail_text += f"{priority_emoji} <b>Приоритет:</b> {task.get('priority', 'medium').title()}\n"
    detail_text += f"📅 <b>Создана:</b> {created_str}\n"
    
    if task.get('description'):
        detail_text += f"📄 <b>Описание:</b> {task['description']}\n"
    
    if task.get('category'):
        detail_text += f"🏷️ <b>Категория:</b> {task['category']['name']}\n"
    
    if task.get('due_date'):
        due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
        due_str = due_date.strftime('%d.%m.%Y %H:%M')
        detail_text += f"⏰ <b>Срок выполнения:</b> {due_str}\n"
    
    if task.get('completed_at'):
        completed_at = datetime.fromisoformat(task['completed_at'].replace('Z', '+00:00'))
        completed_str = completed_at.strftime('%d.%m.%Y %H:%M')
        detail_text += f"✅ <b>Завершена:</b> {completed_str}\n"
    
    await callback.message.edit_text(
        detail_text,
        reply_markup=get_task_detail_keyboard(task_id, task.get('status', 'pending')),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("complete_task_"))
async def complete_task(callback: CallbackQuery):
    """Завершить задачу."""
    task_id = callback.data.replace("complete_task_", "")
    
    task_data = {'status': 'completed'}
    result = api_client.update_task(task_id, task_data)
    
    if result:
        await callback.message.edit_text("✅ Задача завершена!")
    else:
        await callback.answer("❌ Не удалось завершить задачу.")
    
    await callback.answer()


@router.callback_query(F.data.startswith("start_task_"))
async def start_task(callback: CallbackQuery):
    """Начать работу над задачей."""
    task_id = callback.data.replace("start_task_", "")
    
    task_data = {'status': 'in_progress'}
    result = api_client.update_task(task_id, task_data)
    
    if result:
        await callback.message.edit_text("🔄 Задача взята в работу!")
    else:
        await callback.answer("❌ Не удалось изменить статус задачи.")
    
    await callback.answer()


@router.callback_query(F.data.startswith("cancel_task_"))
async def cancel_task(callback: CallbackQuery):
    """Отменить задачу."""
    task_id = callback.data.replace("cancel_task_", "")
    
    task_data = {'status': 'cancelled'}
    result = api_client.update_task(task_id, task_data)
    
    if result:
        await callback.message.edit_text("❌ Задача отменена!")
    else:
        await callback.answer("❌ Не удалось отменить задачу.")
    
    await callback.answer()


@router.callback_query(F.data.startswith("delete_task_"))
async def delete_task(callback: CallbackQuery):
    """Удалить задачу."""
    task_id = callback.data.replace("delete_task_", "")
    
    await callback.message.edit_text(
        "🗑️ <b>Вы уверены, что хотите удалить эту задачу?</b>\n\n"
        "Это действие нельзя отменить!",
        reply_markup=get_confirmation_keyboard("delete_task", task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_task_"))
async def confirm_delete_task(callback: CallbackQuery):
    """Подтвердить удаление задачи."""
    task_id = callback.data.replace("confirm_delete_task_", "")
    
    success = api_client.delete_task(task_id)
    
    if success:
        await callback.message.edit_text("🗑️ Задача удалена!")
    else:
        await callback.answer("❌ Не удалось удалить задачу.")
    
    await callback.answer()


@router.callback_query(F.data.startswith("cancel_delete_task_"))
async def cancel_delete_task(callback: CallbackQuery):
    """Отменить удаление задачи."""
    await callback.answer("❌ Удаление отменено.")


@router.callback_query(F.data == "back_to_tasks")
async def back_to_tasks(callback: CallbackQuery):
    """Вернуться к списку задач."""
    user_id = get_or_create_user(callback.from_user)
    tasks = api_client.get_user_tasks(user_id)
    
    if not tasks:
        await callback.message.edit_text(
            MESSAGES['no_tasks'],
            parse_mode="HTML"
        )
        return
    
    tasks_text = "📋 <b>Ваши задачи:</b>\n\n"
    
    for i, task in enumerate(tasks[:10], 1):
        status_emoji = STATUS_EMOJIS.get(task.get('status', 'pending'), '⏳')
        priority_emoji = PRIORITY_EMOJIS.get(task.get('priority', 'medium'), '🟡')
        
        created_at = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
        created_str = created_at.strftime('%d.%m.%Y %H:%M')
        
        tasks_text += f"{i}. {status_emoji} {priority_emoji} <b>{task.get('title', 'Без названия')}</b>\n"
        tasks_text += f"   📅 Создана: {created_str}\n"
        
        if task.get('category'):
            tasks_text += f"   🏷️ {task['category']['name']}\n"
        
        if task.get('due_date'):
            due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
            due_str = due_date.strftime('%d.%m.%Y %H:%M')
            tasks_text += f"   ⏰ Срок: {due_str}\n"
        
        tasks_text += "\n"
    
    await callback.message.edit_text(
        tasks_text,
        reply_markup=get_tasks_keyboard(tasks),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("tasks_page_"))
async def tasks_pagination(callback: CallbackQuery):
    """Пагинация списка задач."""
    page = int(callback.data.replace("tasks_page_", ""))
    user_id = get_or_create_user(callback.from_user)
    tasks = api_client.get_user_tasks(user_id)
    
    await callback.message.edit_reply_markup(
        reply_markup=get_tasks_keyboard(tasks, page)
    )
    await callback.answer()


@router.callback_query(F.data == "tasks_refresh")
async def refresh_tasks(callback: CallbackQuery):
    """Обновить список задач."""
    user_id = get_or_create_user(callback.from_user)
    tasks = api_client.get_user_tasks(user_id)
    
    if not tasks:
        await callback.message.edit_text(
            MESSAGES['no_tasks'],
            parse_mode="HTML"
        )
        return
    
    tasks_text = "📋 <b>Ваши задачи:</b>\n\n"
    
    for i, task in enumerate(tasks[:10], 1):
        status_emoji = STATUS_EMOJIS.get(task.get('status', 'pending'), '⏳')
        priority_emoji = PRIORITY_EMOJIS.get(task.get('priority', 'medium'), '🟡')
        
        created_at = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
        created_str = created_at.strftime('%d.%m.%Y %H:%M')
        
        tasks_text += f"{i}. {status_emoji} {priority_emoji} <b>{task.get('title', 'Без названия')}</b>\n"
        tasks_text += f"   📅 Создана: {created_str}\n"
        
        if task.get('category'):
            tasks_text += f"   🏷️ {task['category']['name']}\n"
        
        if task.get('due_date'):
            due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
            due_str = due_date.strftime('%d.%m.%Y %H:%M')
            tasks_text += f"   ⏰ Срок: {due_str}\n"
        
        tasks_text += "\n"
    
    try:
        await callback.message.edit_text(
            tasks_text,
            reply_markup=get_tasks_keyboard(tasks),
            parse_mode="HTML"
        )
        await callback.answer("🔄 Список обновлен!")
    except Exception as e:
        # Если сообщение не изменилось, просто отвечаем
        await callback.answer("✅ Список актуален!")
