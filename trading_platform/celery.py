"""
Celery application configuration for trading_platform.

This module configures Celery for asynchronous task processing.
Tasks are auto-discovered from all installed apps.
"""

import os

from celery import Celery

# Set the default Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "trading_platform.settings.development")

# Create the Celery app
app = Celery("trading_platform")

# Load config from Django settings, using the CELERY_ namespace
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self) -> None:
    """Debug task for testing Celery connectivity."""
    print(f"Request: {self.request!r}")
