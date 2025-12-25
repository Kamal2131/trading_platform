"""Market data models for the trading platform."""

from django.db import models


class Symbol(models.Model):
    """
    Trading symbol/instrument model.
    
    Represents a tradeable asset like a stock, ETF, or index.
    """
    
    ticker = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    exchange = models.CharField(
        max_length=20,
        choices=[
            ("NSE", "National Stock Exchange"),
            ("BSE", "Bombay Stock Exchange"),
            ("NYSE", "New York Stock Exchange"),
            ("NASDAQ", "NASDAQ"),
        ],
        default="NSE"
    )
    sector = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = "market_data_symbol"
        verbose_name = "Symbol"
        verbose_name_plural = "Symbols"
        ordering = ["ticker"]
    
    def __str__(self) -> str:
        return f"{self.ticker} ({self.exchange})"


class PriceData(models.Model):
    """
    OHLCV price data for symbols.
    
    Stores historical price data at various intervals.
    """
    
    symbol = models.ForeignKey(
        Symbol,
        on_delete=models.CASCADE,
        related_name="prices"
    )
    timestamp = models.DateTimeField()
    interval = models.CharField(
        max_length=10,
        choices=[
            ("1m", "1 Minute"),
            ("5m", "5 Minutes"),
            ("15m", "15 Minutes"),
            ("1h", "1 Hour"),
            ("1d", "1 Day"),
        ],
        default="1d"
    )
    open_price = models.DecimalField(max_digits=12, decimal_places=2)
    high_price = models.DecimalField(max_digits=12, decimal_places=2)
    low_price = models.DecimalField(max_digits=12, decimal_places=2)
    close_price = models.DecimalField(max_digits=12, decimal_places=2)
    volume = models.BigIntegerField()
    
    class Meta:
        db_table = "market_data_pricedata"
        verbose_name = "Price Data"
        verbose_name_plural = "Price Data"
        ordering = ["-timestamp"]
        unique_together = ["symbol", "timestamp", "interval"]
        indexes = [
            models.Index(fields=["symbol", "timestamp"]),
            models.Index(fields=["symbol", "interval", "timestamp"]),
        ]
    
    def __str__(self) -> str:
        return f"{self.symbol.ticker} @ {self.timestamp}"
