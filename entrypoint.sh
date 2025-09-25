#!/bin/bash

# Entrypoint script for Django container
set -e

echo "🚀 Starting Django container initialization..."

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
while ! python manage.py dbshell --command="SELECT 1;" >/dev/null 2>&1; do
    echo "Database is unavailable - sleeping"
    sleep 1
done

echo "✅ Database is ready!"

# Apply migrations
echo "🔄 Applying migrations..."
python manage.py migrate --noinput

# Create superuser if it doesn't exist
echo "👤 Creating superuser..."
python manage.py shell << EOF
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('✅ Superuser created: admin/admin123')
else:
    print('👤 Superuser already exists')
EOF

# Create sample data
echo "📊 Creating sample data..."
python manage.py shell << EOF
from django.contrib.auth.models import User
from todo_app.models import Category, Task
from django.utils import timezone
from datetime import timedelta

# Create demo user
user, created = User.objects.get_or_create(
    username='demo_user',
    defaults={
        'email': 'demo@example.com',
        'first_name': 'Demo',
        'last_name': 'User'
    }
)
if created:
    print(f'✅ Created user: {user.username}')

# Create categories
categories_data = [
    {'name': 'Работа', 'description': 'Рабочие задачи', 'color': '#007bff'},
    {'name': 'Личное', 'description': 'Личные дела', 'color': '#28a745'},
    {'name': 'Учеба', 'description': 'Образовательные задачи', 'color': '#ffc107'},
    {'name': 'Здоровье', 'description': 'Задачи связанные со здоровьем', 'color': '#dc3545'},
    {'name': 'Покупки', 'description': 'Список покупок', 'color': '#6f42c1'},
]

categories = []
for cat_data in categories_data:
    category, created = Category.objects.get_or_create(
        name=cat_data['name'],
        defaults=cat_data
    )
    categories.append(category)
    if created:
        print(f'✅ Created category: {category.name}')

# Create sample tasks
tasks_data = [
    {
        'title': 'Завершить проект',
        'description': 'Доделать финальную версию проекта и подготовить презентацию',
        'category': categories[0],  # Работа
        'priority': 'high',
        'due_date': timezone.now() + timedelta(days=3),
        'is_important': True,
        'tags': 'проект, презентация, дедлайн'
    },
    {
        'title': 'Купить продукты',
        'description': 'Молоко, хлеб, яйца, овощи',
        'category': categories[4],  # Покупки
        'priority': 'medium',
        'due_date': timezone.now() + timedelta(hours=2),
        'is_important': False,
        'tags': 'продукты, магазин'
    },
    {
        'title': 'Изучить Django',
        'description': 'Пройти курс по Django и создать тестовый проект',
        'category': categories[2],  # Учеба
        'priority': 'medium',
        'due_date': timezone.now() + timedelta(days=7),
        'is_important': True,
        'tags': 'django, программирование, обучение'
    },
    {
        'title': 'Записаться к врачу',
        'description': 'Записаться на прием к терапевту',
        'category': categories[3],  # Здоровье
        'priority': 'high',
        'due_date': timezone.now() + timedelta(days=1),
        'is_important': True,
        'tags': 'здоровье, врач, прием'
    },
    {
        'title': 'Позвонить маме',
        'description': 'Позвонить маме и узнать как дела',
        'category': categories[1],  # Личное
        'priority': 'low',
        'due_date': timezone.now() + timedelta(hours=6),
        'is_important': False,
        'tags': 'семья, звонок'
    }
]

created_tasks = 0
for task_data in tasks_data:
    task, created = Task.objects.get_or_create(
        title=task_data['title'],
        user=user,
        defaults=task_data
    )
    if created:
        created_tasks += 1
        print(f'✅ Created task: {task.title}')

print(f'🎉 Sample data created!')
print(f'👤 Users: {User.objects.count()}')
print(f'🏷️ Categories: {Category.objects.count()}')
print(f'📋 Tasks: {Task.objects.count()}')
print(f'📝 New tasks created: {created_tasks}')
EOF

echo "🎉 Initialization completed!"
echo "🚀 Starting Django server..."

# Execute the main command
exec "$@"
