"""
Trading Platform package initialization.

This module ensures Celery app is loaded when Django starts,
enabling task auto-discovery and shared task registration.
"""

from .celery import app as celery_app

__all__ = ("celery_app",)
