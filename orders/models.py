"""Orders models for the trading platform."""

from django.conf import settings
from django.db import models


class Order(models.Model):
    """
    Trading order model.
    
    Represents a buy/sell order for paper trading.
    """
    
    ORDER_TYPES = [
        ("BUY", "Buy"),
        ("SELL", "Sell"),
    ]
    
    ORDER_STATUS = [
        ("PENDING", "Pending"),
        ("FILLED", "Filled"),
        ("CANCELLED", "Cancelled"),
        ("REJECTED", "Rejected"),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )
    symbol = models.ForeignKey(
        "market_data.Symbol",
        on_delete=models.PROTECT,
        related_name="orders"
    )
    
    order_type = models.CharField(max_length=10, choices=ORDER_TYPES)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default="PENDING")
    
    # Execution details
    filled_at = models.DateTimeField(null=True, blank=True)
    filled_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "orders_order"
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-created_at"]
    
    def __str__(self) -> str:
        return f"{self.order_type} {self.quantity} {self.symbol.ticker} @ {self.price}"
    
    @property
    def total_value(self):
        return self.quantity * self.price


class Backtest(models.Model):
    """
    Backtest run model.
    
    Stores backtesting results for strategies.
    """
    
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("RUNNING", "Running"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    ]
    
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.CASCADE,
        related_name="backtests"
    )
    
    # Date range
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Capital
    initial_capital = models.DecimalField(max_digits=15, decimal_places=2)
    final_capital = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    error_message = models.TextField(blank=True)
    
    # Results stored as JSON
    results = models.JSONField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = "orders_backtest"
        verbose_name = "Backtest"
        verbose_name_plural = "Backtests"
        ordering = ["-created_at"]
    
    def __str__(self) -> str:
        return f"Backtest: {self.strategy.name} ({self.start_date} to {self.end_date})"


class PaperTrade(models.Model):
    """
    Paper trading session model.
    
    Tracks active paper trading sessions for strategies.
    """
    
    strategy = models.ForeignKey(
        "strategies.Strategy",
        on_delete=models.CASCADE,
        related_name="paper_trades"
    )
    
    is_active = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    stopped_at = models.DateTimeField(null=True, blank=True)
    
    initial_balance = models.DecimalField(max_digits=15, decimal_places=2)
    current_balance = models.DecimalField(max_digits=15, decimal_places=2)
    
    # Statistics
    total_trades = models.PositiveIntegerField(default=0)
    winning_trades = models.PositiveIntegerField(default=0)
    losing_trades = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "orders_papertrade"
        verbose_name = "Paper Trade"
        verbose_name_plural = "Paper Trades"
        ordering = ["-created_at"]
    
    def __str__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        return f"PaperTrade: {self.strategy.name} ({status})"
    
    @property
    def pnl(self):
        return self.current_balance - self.initial_balance
    
    @property
    def pnl_percentage(self):
        if self.initial_balance > 0:
            return (self.pnl / self.initial_balance) * 100
        return 0
