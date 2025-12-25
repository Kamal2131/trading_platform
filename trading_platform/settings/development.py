"""
Development settings for trading_platform project.

DEBUG mode enabled with relaxed security settings.
Uses SQLite by default for quick local development.
"""

from .base import *  # noqa: F401, F403

# =============================================================================
# DEVELOPMENT OVERRIDES
# =============================================================================

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0", "*"]


# =============================================================================
# DATABASE (SQLite for development, PostgreSQL optional)
# =============================================================================

# Use SQLite for quick development without PostgreSQL setup
USE_SQLITE = config("USE_SQLITE", default=True, cast=bool)

if USE_SQLITE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# =============================================================================
# CORS - Allow all in development
# =============================================================================

CORS_ALLOW_ALL_ORIGINS = True


# =============================================================================
# EMAIL - Console backend for development
# =============================================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


# =============================================================================
# CACHING - Use local memory cache in development if Redis unavailable
# =============================================================================

USE_REDIS_CACHE = config("USE_REDIS_CACHE", default=False, cast=bool)

if not USE_REDIS_CACHE:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "unique-snowflake",
        }
    }


# =============================================================================
# CHANNELS - In-memory layer for development if Redis unavailable
# =============================================================================

USE_REDIS_CHANNELS = config("USE_REDIS_CHANNELS", default=False, cast=bool)

if not USE_REDIS_CHANNELS:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer"
        }
    }


# =============================================================================
# CELERY - Use eager mode for development (synchronous execution)
# =============================================================================

USE_CELERY_EAGER = config("USE_CELERY_EAGER", default=True, cast=bool)

if USE_CELERY_EAGER:
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True


# =============================================================================
# DRF SPECTACULAR - Show schema in development
# =============================================================================

SPECTACULAR_SETTINGS["SERVE_INCLUDE_SCHEMA"] = True


# =============================================================================
# DJANGO DEBUG TOOLBAR (Optional)
# =============================================================================

try:
    import debug_toolbar  # noqa: F401
    INSTALLED_APPS += ["debug_toolbar"]  # noqa: F405
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")  # noqa: F405
    INTERNAL_IPS = ["127.0.0.1"]
except ImportError:
    pass


# =============================================================================
# LOGGING - More verbose in development
# =============================================================================

LOGGING["root"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["django"]["level"] = "DEBUG"  # noqa: F405
