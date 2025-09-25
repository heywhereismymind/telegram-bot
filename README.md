# ToDo List Project

Полнофункциональное приложение для управления задачами, состоящее из Django бекенда, Telegram бота и системы уведомлений через Celery.

## 🏗️ Архитектура решения

Проект состоит из следующих компонентов:

### 1. Django Backend (`todo_project/`)
- **Модели**: `Task` и `Category` с кастомными строковыми первичными ключами (SHA-256 хеш)
- **API**: REST API для CRUD операций с задачами и категориями
- **Админка**: Полнофункциональный административный интерфейс
- **Часовой пояс**: America/Adak (как указано в ТЗ)

### 2. Telegram Bot (`telegram_bot/`)
- **Фреймворк**: Aiogram 3.x с поддержкой диалогов
- **Функции**: Просмотр задач, создание новых задач, управление статусами
- **Интеграция**: Связь с Django через REST API

### 3. Celery (`todo_app/tasks.py`)
- **Уведомления**: Автоматические уведомления о просроченных задачах
- **Периодические задачи**: Проверка дедлайнов каждые 15-30 минут
- **Очистка**: Удаление старых завершенных задач

### 4. Docker Infrastructure
- **Сервисы**: Django, PostgreSQL, Redis, Celery Worker, Celery Beat, Telegram Bot
- **Оркестрация**: docker-compose для запуска всех сервисов

## 🚀 Быстрый старт

### Предварительные требования

- Docker и Docker Compose
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))

### 1. Клонирование и настройка

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd todo-project

# Скопируйте файл с переменными окружения
cp env.example .env

# Отредактируйте .env файл, добавив ваш Telegram Bot Token
nano .env
```

### 2. Настройка переменных окружения

Отредактируйте файл `.env`:

```env
# Django settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Database
DB_NAME=todo_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# Telegram Bot (ОБЯЗАТЕЛЬНО!)
TELEGRAM_BOT_TOKEN=your-telegram-bot-token-here
DJANGO_API_URL=http://django:8000

# Timezone
TIME_ZONE=America/Adak
```

### 3. Запуск проекта

**Быстрый запуск (рекомендуется):**
```bash
./start.sh
```

**Или вручную:**
```bash
# Запуск всех сервисов
docker compose up --build

# Или в фоновом режиме
docker compose up -d --build
```

### 4. Автоматическая инициализация

При первом запуске автоматически выполняется:
- ✅ Применение миграций базы данных
- ✅ Создание суперпользователя (admin/admin123)
- ✅ Создание примеров данных (категории и задачи)
- ✅ Проверка готовности всех сервисов

**Никаких дополнительных команд не требуется!**

## 📱 Использование Telegram бота

1. Найдите вашего бота в Telegram по имени
2. Отправьте команду `/start`
3. Используйте кнопки для навигации:
   - **📋 Мои задачи** - просмотр всех задач
   - **➕ Добавить задачу** - создание новой задачи
   - **📊 Статистика** - статистика по задачам
   - **🏷️ Категории** - просмотр категорий

## 🌐 API Endpoints

### Задачи
- `GET /api/tasks/` - список всех задач
- `POST /api/tasks/` - создание новой задачи
- `GET /api/tasks/{id}/` - детали задачи
- `PUT /api/tasks/{id}/` - обновление задачи
- `DELETE /api/tasks/{id}/` - удаление задачи

### Категории
- `GET /api/categories/` - список категорий
- `POST /api/categories/` - создание категории
- `GET /api/categories/{id}/` - детали категории
- `PUT /api/categories/{id}/` - обновление категории
- `DELETE /api/categories/{id}/` - удаление категории

### Пользователи
- `GET /api/users/{id}/tasks/` - задачи пользователя
- `GET /api/users/{id}/statistics/` - статистика пользователя
- `POST /api/users/create/` - создание пользователя

## 🔧 Административный интерфейс

Доступен по адресу: http://localhost:8000/admin/

**Логин**: `admin`  
**Пароль**: `admin123`

## 📊 Особенности реализации

### Кастомные первичные ключи
Согласно ТЗ, использованы нестандартные PK:
- Не UUID, не random, не стандартные функции Postgres
- Строковые ключи на основе SHA-256 хеша от времени создания
- Длина: 16 символов

### Система уведомлений
- **Просроченные задачи**: проверка каждые 30 минут
- **Скоро дедлайн**: проверка каждые 15 минут (в течение часа)
- **Очистка**: удаление старых задач каждый день в 2:00

### Часовой пояс
Django настроена на часовой пояс `America/Adak` как указано в ТЗ.

## 🐳 Docker сервисы

| Сервис | Порт | Описание |
|--------|------|----------|
| django | 8000 | Django приложение |
| db | 5432 | PostgreSQL база данных |
| redis | 6379 | Redis для Celery |
| celery | - | Celery worker |
| celery-beat | - | Celery scheduler |
| telegram-bot | - | Telegram бот |

## 📝 Логи

Логи сохраняются в директории `logs/`:
- `django.log` - логи Django приложения
- `telegram_bot.log` - логи Telegram бота

## 🔍 Мониторинг

### Проверка статуса сервисов
```bash
# Статус всех контейнеров
docker-compose ps

# Логи конкретного сервиса
docker-compose logs django
docker-compose logs telegram-bot
docker-compose logs celery
```

### Проверка Celery
```bash
# Подключение к контейнеру Celery
docker-compose exec celery celery -A todo_project inspect active

# Проверка расписания
docker-compose exec celery-beat celery -A todo_project inspect scheduled
```

## 🛠️ Разработка

### Локальная разработка без Docker

```bash
# Установка зависимостей
pip install -r requirements.txt

# Настройка переменных окружения
export SECRET_KEY="your-secret-key"
export TELEGRAM_BOT_TOKEN="your-bot-token"
# ... другие переменные

# Запуск PostgreSQL и Redis локально
# Затем:
python manage.py migrate
python manage.py runserver

# В отдельных терминалах:
celery -A todo_project worker --loglevel=info
celery -A todo_project beat --loglevel=info
python telegram_bot/main.py
```

### Структура проекта

```
todo-project/
├── todo_project/          # Django проект
│   ├── settings.py        # Настройки
│   ├── urls.py           # URL маршруты
│   ├── celery.py         # Конфигурация Celery
│   └── celery_beat_schedule.py
├── todo_app/             # Django приложение
│   ├── models.py         # Модели Task и Category
│   ├── views.py          # API views
│   ├── serializers.py    # DRF сериализаторы
│   ├── admin.py          # Админка
│   ├── tasks.py          # Celery задачи
│   └── urls.py           # API маршруты
├── telegram_bot/         # Telegram бот
│   ├── main.py           # Точка входа
│   ├── config.py         # Конфигурация
│   ├── api_client.py     # Клиент для Django API
│   ├── handlers.py       # Обработчики команд
│   ├── keyboards.py      # Клавиатуры
│   └── dialogs.py        # Диалоги
├── docker-compose.yml    # Docker конфигурация
├── Dockerfile           # Docker образ
├── requirements.txt     # Python зависимости
└── README.md           # Документация
```

## 🚨 Решение проблем

### Проблема: Бот не отвечает
1. Проверьте токен бота в `.env`
2. Убедитесь, что контейнер `telegram-bot` запущен
3. Проверьте логи: `docker-compose logs telegram-bot`

### Проблема: Ошибки базы данных
1. Убедитесь, что PostgreSQL запущен
2. Выполните миграции: `docker-compose exec django python manage.py migrate`

### Проблема: Celery не работает
1. Проверьте подключение к Redis
2. Убедитесь, что контейнеры `celery` и `celery-beat` запущены
3. Проверьте логи: `docker-compose logs celery`

## 📈 Возможные улучшения

1. **Аутентификация**: Добавить JWT токены для API
2. **WebSocket**: Реальное время обновления задач
3. **Файлы**: Прикрепление файлов к задачам
4. **Команды**: Групповые операции с задачами
5. **Экспорт**: Экспорт задач в различные форматы
6. **Аналитика**: Детальная аналитика продуктивности

## 📄 Лицензия

MIT License

## 👥 Автор

Создано в рамках тестового задания для бекенд-разработчика.

---

**Примечание**: Этот проект создан для демонстрации навыков работы с Django, Aiogram, Celery и Docker. В продакшене рекомендуется добавить дополнительную безопасность, мониторинг и оптимизацию.
