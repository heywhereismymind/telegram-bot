"""
Celery tasks for todo_app.
"""
from celery import shared_task
from django.utils import timezone
from django.conf import settings
import requests
import logging
from .models import Task

logger = logging.getLogger(__name__)


@shared_task
def check_overdue_tasks():
    """Проверяет просроченные задачи и отправляет уведомления."""
    now = timezone.now()
    
    # Находим задачи, которые просрочены
    overdue_tasks = Task.objects.filter(
        due_date__lt=now,
        status__in=['pending', 'in_progress']
    ).select_related('user', 'category')
    
    logger.info(f"Found {overdue_tasks.count()} overdue tasks")
    
    for task in overdue_tasks:
        send_task_notification.delay(task.id, 'overdue')
    
    return f"Checked {overdue_tasks.count()} overdue tasks"


@shared_task
def send_task_notification(task_id, notification_type):
    """Отправляет уведомление о задаче через Telegram."""
    try:
        task = Task.objects.get(id=task_id)
    except Task.DoesNotExist:
        logger.error(f"Task with id {task_id} not found")
        return
    
    # Получаем токен бота
    bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN not configured")
        return
    
    # Формируем сообщение в зависимости от типа уведомления
    if notification_type == 'overdue':
        message = f"⚠️ <b>Задача просрочена!</b>\n\n"
        message += f"📋 <b>Задача:</b> {task.title}\n"
        if task.description:
            message += f"📝 <b>Описание:</b> {task.description}\n"
        if task.category:
            message += f"🏷️ <b>Категория:</b> {task.category.name}\n"
        message += f"⏰ <b>Срок выполнения:</b> {task.due_date.strftime('%d.%m.%Y %H:%M')}\n"
        message += f"👤 <b>Пользователь:</b> {task.user.username}\n"
        message += f"🔗 <b>ID задачи:</b> <code>{task.id}</code>"
    
    elif notification_type == 'due_soon':
        message = f"⏰ <b>Скоро дедлайн!</b>\n\n"
        message += f"📋 <b>Задача:</b> {task.title}\n"
        if task.description:
            message += f"📝 <b>Описание:</b> {task.description}\n"
        if task.category:
            message += f"🏷️ <b>Категория:</b> {task.category.name}\n"
        message += f"⏰ <b>Срок выполнения:</b> {task.due_date.strftime('%d.%m.%Y %H:%M')}\n"
        message += f"👤 <b>Пользователь:</b> {task.user.username}\n"
        message += f"🔗 <b>ID задачи:</b> <code>{task.id}</code>"
    
    else:
        logger.error(f"Unknown notification type: {notification_type}")
        return
    
    # Отправляем уведомление через API бота
    # В реальном проекте здесь должен быть chat_id пользователя
    # Для демонстрации используем фиксированный chat_id
    chat_id = "-1001234567890"  # Замените на реальный chat_id
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        logger.info(f"Notification sent successfully for task {task_id}")
    except requests.RequestException as e:
        logger.error(f"Failed to send notification for task {task_id}: {e}")


@shared_task
def check_due_soon_tasks():
    """Проверяет задачи, у которых скоро дедлайн (в течение часа)."""
    now = timezone.now()
    one_hour_later = now + timezone.timedelta(hours=1)
    
    # Находим задачи, у которых дедлайн в течение часа
    due_soon_tasks = Task.objects.filter(
        due_date__gte=now,
        due_date__lte=one_hour_later,
        status__in=['pending', 'in_progress']
    ).select_related('user', 'category')
    
    logger.info(f"Found {due_soon_tasks.count()} tasks due soon")
    
    for task in due_soon_tasks:
        send_task_notification.delay(task.id, 'due_soon')
    
    return f"Checked {due_soon_tasks.count()} tasks due soon"


@shared_task
def cleanup_old_tasks():
    """Очищает старые завершенные задачи (старше 30 дней)."""
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=30)
    
    old_completed_tasks = Task.objects.filter(
        status='completed',
        completed_at__lt=cutoff_date
    )
    
    count = old_completed_tasks.count()
    old_completed_tasks.delete()
    
    logger.info(f"Deleted {count} old completed tasks")
    return f"Deleted {count} old completed tasks"
