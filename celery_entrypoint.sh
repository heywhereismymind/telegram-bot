#!/bin/bash

# Entrypoint script for Celery containers
set -e

echo "🔄 Starting Celery container..."

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
while ! python manage.py dbshell --command="SELECT 1;" >/dev/null 2>&1; do
    echo "Database is unavailable - sleeping"
    sleep 1
done

echo "✅ Database is ready!"

# Execute the main command
exec "$@"
