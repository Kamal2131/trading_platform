"""
Settings package for trading_platform.

Import development settings by default for backwards compatibility.
Set DJANGO_SETTINGS_MODULE environment variable to use different settings.
"""

from .development import *  # noqa: F401, F403
