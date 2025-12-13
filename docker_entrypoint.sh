#!/bin/bash
set -e

# Ensure static dir exists and is writable by wagtail
mkdir -p /app/static
chown -R wagtail:wagtail /app/static
chmod 755 /app/static

# Collect static files as wagtail
echo "📦 Collecting static files..."
su -s /bin/bash -c "python manage.py collectstatic --noinput --clear" wagtail

# Start Gunicorn server as wagtail
echo "🌐 Starting Gunicorn..."
exec su -s /bin/bash -c "gunicorn zqw_ink.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 1 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile -" wagtail
