"""Standalone system-test Django settings inheriting pretalx.settings without Redis.

Uses DatabaseCache so restoring seed.sqlite3 also resets cached state cleanly.
"""

from pretalx.settings import *  # noqa: F403

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "st_cache_table",
    }
}

SESSION_ENGINE = "django.contrib.sessions.backends.db"
CELERY_TASK_ALWAYS_EAGER = True

# Use console email backend so verification/notification links print to server log
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    }
}

ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
DEBUG = True
