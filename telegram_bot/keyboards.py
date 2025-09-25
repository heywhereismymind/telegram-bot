"""
Keyboards for Telegram bot.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from .config import STATUS_EMOJIS, PRIORITY_EMOJIS


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота."""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Мои задачи"), KeyboardButton(text="➕ Добавить задачу")],
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="🏷️ Категории")],
            [KeyboardButton(text="❓ Помощь")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )
    return keyboard


def get_tasks_keyboard(tasks: list, page: int = 0, per_page: int = 5) -> InlineKeyboardMarkup:
    """Клавиатура для отображения задач."""
    builder = InlineKeyboardBuilder()
    
    start_idx = page * per_page
    end_idx = start_idx + per_page
    page_tasks = tasks[start_idx:end_idx]
    
    for task in page_tasks:
        status_emoji = STATUS_EMOJIS.get(task.get('status', 'pending'), '⏳')
        priority_emoji = PRIORITY_EMOJIS.get(task.get('priority', 'medium'), '🟡')
        
        button_text = f"{status_emoji} {priority_emoji} {task.get('title', 'Без названия')[:30]}"
        builder.button(
            text=button_text,
            callback_data=f"task_detail_{task.get('id')}"
        )
    
    # Кнопки навигации
    if page > 0:
        builder.button(text="⬅️ Назад", callback_data=f"tasks_page_{page-1}")
    
    if end_idx < len(tasks):
        builder.button(text="Вперед ➡️", callback_data=f"tasks_page_{page+1}")
    
    # Кнопка обновления
    builder.button(text="🔄 Обновить", callback_data="tasks_refresh")
    
    builder.adjust(1)  # По одной кнопке в ряд
    return builder.as_markup()


def get_task_detail_keyboard(task_id: str, status: str) -> InlineKeyboardMarkup:
    """Клавиатура для детального просмотра задачи."""
    builder = InlineKeyboardBuilder()
    
    # Кнопки изменения статуса
    if status != 'completed':
        builder.button(text="✅ Завершить", callback_data=f"complete_task_{task_id}")
    
    if status != 'in_progress':
        builder.button(text="🔄 В работу", callback_data=f"start_task_{task_id}")
    
    if status not in ['completed', 'cancelled']:
        builder.button(text="❌ Отменить", callback_data=f"cancel_task_{task_id}")
    
    # Кнопка редактирования
    builder.button(text="✏️ Редактировать", callback_data=f"edit_task_{task_id}")
    
    # Кнопка удаления
    builder.button(text="🗑️ Удалить", callback_data=f"delete_task_{task_id}")
    
    # Кнопка назад
    builder.button(text="⬅️ Назад к списку", callback_data="back_to_tasks")
    
    builder.adjust(2)  # По две кнопки в ряд
    return builder.as_markup()


def get_categories_keyboard(categories: list) -> InlineKeyboardMarkup:
    """Клавиатура для выбора категории."""
    builder = InlineKeyboardBuilder()
    
    for category in categories:
        color_emoji = "🎨"  # Можно добавить логику для разных цветов
        builder.button(
            text=f"{color_emoji} {category.get('name', 'Без названия')}",
            callback_data=f"select_category_{category.get('id')}"
        )
    
    # Кнопка "Без категории"
    builder.button(text="❌ Без категории", callback_data="select_category_none")
    
    # Кнопка создания новой категории
    builder.button(text="➕ Создать категорию", callback_data="create_category")
    
    builder.adjust(1)
    return builder.as_markup()


def get_priority_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора приоритета."""
    builder = InlineKeyboardBuilder()
    
    priorities = [
        ('low', '🟢 Низкий'),
        ('medium', '🟡 Средний'),
        ('high', '🟠 Высокий'),
        ('urgent', '🔴 Срочный'),
    ]
    
    for priority, label in priorities:
        builder.button(text=label, callback_data=f"select_priority_{priority}")
    
    builder.adjust(2)
    return builder.as_markup()


def get_confirmation_keyboard(action: str, item_id: str) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения действия."""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="✅ Да", callback_data=f"confirm_{action}_{item_id}")
    builder.button(text="❌ Нет", callback_data=f"cancel_{action}_{item_id}")
    
    builder.adjust(2)
    return builder.as_markup()


def get_back_keyboard() -> InlineKeyboardMarkup:
    """Простая кнопка "Назад"."""
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Назад", callback_data="back_to_main")
    return builder.as_markup()
