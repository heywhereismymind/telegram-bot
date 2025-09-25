"""
Celery configuration for todo_project.
"""
import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_project.settings')

app = Celery('todo_project')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Load beat schedule
app.conf.beat_schedule = {
    'check-overdue-tasks': {
        'task': 'todo_app.tasks.check_overdue_tasks',
        'schedule': 30 * 60,  # Каждые 30 минут
    },
    'check-due-soon-tasks': {
        'task': 'todo_app.tasks.check_due_soon_tasks',
        'schedule': 15 * 60,  # Каждые 15 минут
    },
    'cleanup-old-tasks': {
        'task': 'todo_app.tasks.cleanup_old_tasks',
        'schedule': 24 * 60 * 60,  # Каждый день
    },
}
