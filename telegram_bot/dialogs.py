"""
Dialog states and handlers for Telegram bot.
"""
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.text import Const, Format, Multi
from aiogram_dialog.widgets.kbd import Button, Row, Column, Group, Select
from aiogram_dialog.widgets.input import MessageInput, TextInput
from datetime import datetime, timedelta
import logging

from .config import MESSAGES, STATUS_EMOJIS, PRIORITY_EMOJIS
from .api_client import api_client
from .keyboards import (
    get_main_menu_keyboard, get_tasks_keyboard, get_task_detail_keyboard,
    get_categories_keyboard, get_priority_keyboard, get_confirmation_keyboard
)

logger = logging.getLogger(__name__)

# Состояния для FSM
class TaskCreationStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_category = State()
    waiting_for_priority = State()
    waiting_for_due_date = State()
    confirming_task = State()

class CategoryCreationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_color = State()

# Диалог создания задачи
class TaskCreationDialog:
    def __init__(self):
        self.router = Router()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков для создания задачи."""
        
        @self.router.message(StateFilter(None), F.text == "➕ Добавить задачу")
        async def start_task_creation(message: Message, state: FSMContext):
            await state.set_state(TaskCreationStates.waiting_for_title)
            await message.answer(
                "📝 <b>Создание новой задачи</b>\n\n"
                "Введите название задачи:",
                parse_mode="HTML"
            )
        
        @self.router.message(TaskCreationStates.waiting_for_title)
        async def process_title(message: Message, state: FSMContext):
            title = message.text.strip()
            if len(title) < 3:
                await message.answer("❌ Название задачи должно содержать минимум 3 символа. Попробуйте еще раз:")
                return
            
            await state.update_data(title=title)
            await state.set_state(TaskCreationStates.waiting_for_description)
            await message.answer(
                "📄 Введите описание задачи (или отправьте /skip чтобы пропустить):",
                parse_mode="HTML"
            )
        
        @self.router.message(TaskCreationStates.waiting_for_description)
        async def process_description(message: Message, state: FSMContext):
            description = message.text.strip() if message.text != "/skip" else ""
            await state.update_data(description=description)
            
            # Получаем категории
            categories = api_client.get_categories()
            if not categories:
                await state.update_data(category_id=None)
                await state.set_state(TaskCreationStates.waiting_for_priority)
                await message.answer(
                    "🎯 Выберите приоритет задачи:",
                    reply_markup=get_priority_keyboard(),
                    parse_mode="HTML"
                )
            else:
                await state.set_state(TaskCreationStates.waiting_for_category)
                await message.answer(
                    "🏷️ Выберите категорию:",
                    reply_markup=get_categories_keyboard(categories),
                    parse_mode="HTML"
                )
        
        @self.router.callback_query(TaskCreationStates.waiting_for_category)
        async def process_category(callback: CallbackQuery, state: FSMContext):
            if callback.data == "create_category":
                await callback.message.answer("Создание категории пока не реализовано. Выберите существующую категорию.")
                return
            
            category_id = None
            if callback.data.startswith("select_category_"):
                category_id = callback.data.replace("select_category_", "")
                if category_id == "none":
                    category_id = None
            
            await state.update_data(category_id=category_id)
            await state.set_state(TaskCreationStates.waiting_for_priority)
            
            await callback.message.edit_text(
                "🎯 Выберите приоритет задачи:",
                reply_markup=get_priority_keyboard(),
                parse_mode="HTML"
            )
            await callback.answer()
        
        @self.router.callback_query(TaskCreationStates.waiting_for_priority)
        async def process_priority(callback: CallbackQuery, state: FSMContext):
            if callback.data.startswith("select_priority_"):
                priority = callback.data.replace("select_priority_", "")
                await state.update_data(priority=priority)
                
                await state.set_state(TaskCreationStates.waiting_for_due_date)
                await callback.message.edit_text(
                    "📅 Введите дату выполнения в формате ДД.ММ.ГГГГ ЧЧ:ММ\n"
                    "Например: 25.12.2024 18:00\n"
                    "Или отправьте /skip чтобы пропустить:",
                    parse_mode="HTML"
                )
                await callback.answer()
        
        @self.router.message(TaskCreationStates.waiting_for_due_date)
        async def process_due_date(message: Message, state: FSMContext):
            due_date = None
            if message.text != "/skip":
                try:
                    # Парсим дату в формате ДД.ММ.ГГГГ ЧЧ:ММ
                    due_date_str = message.text.strip()
                    due_date = datetime.strptime(due_date_str, "%d.%m.%Y %H:%M")
                except ValueError:
                    await message.answer(
                        "❌ Неверный формат даты. Используйте формат ДД.ММ.ГГГГ ЧЧ:ММ\n"
                        "Например: 25.12.2024 18:00\n"
                        "Или отправьте /skip чтобы пропустить:"
                    )
                    return
            
            await state.update_data(due_date=due_date)
            
            # Показываем подтверждение
            data = await state.get_data()
            await state.set_state(TaskCreationStates.confirming_task)
            
            # Формируем текст подтверждения
            confirm_text = "📋 <b>Подтверждение создания задачи:</b>\n\n"
            confirm_text += f"📝 <b>Название:</b> {data['title']}\n"
            
            if data.get('description'):
                confirm_text += f"📄 <b>Описание:</b> {data['description']}\n"
            
            if data.get('category_id'):
                categories = api_client.get_categories()
                category = next((c for c in categories if c['id'] == data['category_id']), None)
                if category:
                    confirm_text += f"🏷️ <b>Категория:</b> {category['name']}\n"
            
            priority_emoji = PRIORITY_EMOJIS.get(data.get('priority', 'medium'), '🟡')
            confirm_text += f"🎯 <b>Приоритет:</b> {priority_emoji} {data.get('priority', 'medium').title()}\n"
            
            if data.get('due_date'):
                confirm_text += f"📅 <b>Срок выполнения:</b> {data['due_date'].strftime('%d.%m.%Y %H:%M')}\n"
            
            confirm_text += "\nСоздать задачу?"
            
            await message.answer(
                confirm_text,
                reply_markup=get_confirmation_keyboard("create_task", "new"),
                parse_mode="HTML"
            )
        
        @self.router.callback_query(TaskCreationStates.confirming_task)
        async def confirm_task_creation(callback: CallbackQuery, state: FSMContext):
            if callback.data == "confirm_create_task_new":
                data = await state.get_data()
                
                # Подготавливаем данные для API
                task_data = {
                    'title': data['title'],
                    'description': data.get('description', ''),
                    'priority': data.get('priority', 'medium'),
                    'is_important': False,
                    'tags': ''
                }
                
                if data.get('category_id'):
                    task_data['category_id'] = data['category_id']
                
                if data.get('due_date'):
                    task_data['due_date'] = data['due_date'].isoformat()
                
                # Создаем задачу через API
                result = api_client.create_task(task_data)
                
                if result:
                    await callback.message.edit_text(
                        MESSAGES['task_added'],
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.edit_text(
                        MESSAGES['error'].format(error="Не удалось создать задачу"),
                        parse_mode="HTML"
                    )
                
                await state.clear()
                await callback.answer()
            
            elif callback.data == "cancel_create_task_new":
                await callback.message.edit_text("❌ Создание задачи отменено.")
                await state.clear()
                await callback.answer()

# Создаем экземпляр диалога
task_creation_dialog = TaskCreationDialog()
