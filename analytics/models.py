"""Analytics models for the trading platform."""

from django.db import models


class PerformanceMetrics(models.Model):
    """
    Performance metrics model.
    
    Stores calculated performance metrics for strategies.
    """
    
    PERIOD_CHOICES = [
        ("daily", "Daily"),
        ("weekly", "Weekly"),
        ("monthly", "Monthly"),
    ]
    
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.CASCADE,
        related_name="performance_metrics"
    )
    
    period = models.CharField(max_length=20, choices=PERIOD_CHOICES)
    date = models.DateField()
    
    # Trade statistics
    total_trades = models.PositiveIntegerField(default=0)
    winning_trades = models.PositiveIntegerField(default=0)
    losing_trades = models.PositiveIntegerField(default=0)
    
    # Financial metrics
    total_pnl = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    gross_profit = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    gross_loss = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Risk metrics
    sharpe_ratio = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    max_drawdown = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    win_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "analytics_performancemetrics"
        verbose_name = "Performance Metrics"
        verbose_name_plural = "Performance Metrics"
        ordering = ["-date"]
        unique_together = ["strategy", "period", "date"]
    
    def __str__(self) -> str:
        return f"{self.strategy.name} - {self.period} ({self.date})"
