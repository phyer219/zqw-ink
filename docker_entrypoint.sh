#!/bin/bash
set -e


# Collect static files
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput --clear

# Start Gunicorn server
echo "🌐 Starting Gunicorn..."
gunicorn zqw_ink.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 1 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile -
