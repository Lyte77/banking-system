from .base import *



ALLOWED_HOSTS = []

# Dev database (simple, fast)
DATABASES["default"] = {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "db.sqlite3",
}

# Email (console)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Debug toolbar (optional)


INTERNAL_IPS = ["127.0.0.1"]