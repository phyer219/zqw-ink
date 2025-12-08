from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-%0&=ubgg96%k$a&v5x@_smqk4gvltp1x#p6^vfh#je2(^-ea$p"

# SECURITY WARNING: define the correct hosts in production!
ALLOWED_HOSTS = ["*"]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "/data/db.sqlite3",
    }
}

# Media files - use GCS mounted via gcsfuse at /mnt/gcs
MEDIA_ROOT = "/data/media"
MEDIA_URL = "/media/"


try:
    from .local import *
except ImportError:
    pass
