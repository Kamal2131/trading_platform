"""
Custom User model for the trading platform.

Extends Django's AbstractUser to allow future customization.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model for the trading platform.
    
    Extends AbstractUser to provide a foundation for future
    user-related customizations without requiring migrations.
    """
    
    # Trading-related fields
    is_trading_enabled = models.BooleanField(
        default=True,
        help_text="Whether the user can perform trading operations"
    )
    trading_balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=100000.00,
        help_text="Virtual trading balance for paper trading"
    )
    
    class Meta:
        db_table = "users_user"
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]
    
    def __str__(self) -> str:
        return self.username
