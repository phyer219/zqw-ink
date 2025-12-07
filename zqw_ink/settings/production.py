from .base import *
import os

DEBUG = False

# Security - SECRET_KEY from environment variable
SECRET_KEY = os.environ.get('SECRET_KEY', 'CHANGE-THIS-IN-PRODUCTION')

# Allowed hosts - will be set based on Cloud Run URL
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',')

# CSRF trusted origins - for Cloud Run deployed app
CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if os.environ.get('CSRF_TRUSTED_ORIGINS') else []

# Database - use GCS mounted via gcsfuse at /mnt/gcs
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "/mnt/gcs/db.sqlite3",
    }
}

# Media files - use GCS mounted via gcsfuse at /mnt/gcs
MEDIA_ROOT = "/mnt/gcs/media"
MEDIA_URL = "/media/"

try:
    from .local import *
except ImportError:
    pass
