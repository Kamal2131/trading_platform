"""Strategy models for the trading platform."""

from django.conf import settings
from django.db import models


class Strategy(models.Model):
    """
    Trading strategy model.
    
    Stores user-defined trading strategies with their code/logic
    and activation status.
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="strategies"
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Strategy logic - can be JSON config or Python code reference
    strategy_type = models.CharField(
        max_length=50,
        choices=[
            ("SMA_CROSSOVER", "SMA Crossover"),
            ("RSI", "RSI Strategy"),
            ("MACD", "MACD Strategy"),
            ("CUSTOM", "Custom Strategy"),
        ],
        default="SMA_CROSSOVER"
    )
    parameters = models.JSONField(
        default=dict,
        help_text="Strategy parameters as JSON"
    )
    
    # Status
    is_active = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "strategies_strategy"
        verbose_name = "Strategy"
        verbose_name_plural = "Strategies"
        ordering = ["-created_at"]
        unique_together = ["user", "name"]
    
    def __str__(self) -> str:
        return f"{self.name} ({self.user.username})"
