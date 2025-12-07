#!/bin/bash
set -e

echo "🚀 Starting Wagtail application..."

# Check if running on Cloud Run (GCS volume is auto-mounted at /mnt/gcs)
if [ -d "/mnt/gcs" ] && [ "$(ls -A /mnt/gcs 2>/dev/null)" ]; then
    echo "📦 Cloud Run mode: Using GCS-mounted volume"
    echo "    - Database: /mnt/gcs/db.sqlite3"
    echo "    - Media: /mnt/gcs/media/"
else
    echo "🏠 Local development mode: Using local filesystem"
    echo "    - Database: /app/db.sqlite3"
    echo "    - Media: /app/media/"
fi

# Run migrations if MIGRATE env var is set
if [ "$MIGRATE" = "true" ]; then
    echo "🔄 Running database migrations..."
    python manage.py migrate --noinput
fi

# Collect static files
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Start Gunicorn server
echo "🌐 Starting Gunicorn..."
gunicorn zqw_ink.wsgi:application \
    --bind 0.0.0.0:${PORT:-8000} \
    --workers 1 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile -
