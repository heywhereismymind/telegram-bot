"""
Celery Beat schedule configuration.
"""
from celery.schedules import crontab

# Настройка расписания для периодических задач
CELERY_BEAT_SCHEDULE = {
    # Проверка просроченных задач каждые 30 минут
    'check-overdue-tasks': {
        'task': 'todo_app.tasks.check_overdue_tasks',
        'schedule': crontab(minute='*/30'),  # Каждые 30 минут
    },
    
    # Проверка задач с приближающимся дедлайном каждые 15 минут
    'check-due-soon-tasks': {
        'task': 'todo_app.tasks.check_due_soon_tasks',
        'schedule': crontab(minute='*/15'),  # Каждые 15 минут
    },
    
    # Очистка старых задач каждый день в 2:00
    'cleanup-old-tasks': {
        'task': 'todo_app.tasks.cleanup_old_tasks',
        'schedule': crontab(hour=2, minute=0),  # Каждый день в 2:00
    },
}
