"""Analytics serializers."""

from django.db.models import Sum
from rest_framework import serializers

from .models import PerformanceMetrics


class PerformanceMetricsSerializer(serializers.ModelSerializer):
    """Serializer for PerformanceMetrics model."""
    
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    
    class Meta:
        model = PerformanceMetrics
        fields = [
            "id",
            "strategy",
            "strategy_name",
            "period",
            "date",
            "total_trades",
            "winning_trades",
            "losing_trades",
            "total_pnl",
            "gross_profit",
            "gross_loss",
            "sharpe_ratio",
            "max_drawdown",
            "win_rate",
        ]


class PortfolioSummarySerializer(serializers.Serializer):
    """Serializer for portfolio summary."""
    
    total_strategies = serializers.IntegerField()
    active_strategies = serializers.IntegerField()
    total_pnl = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_trades = serializers.IntegerField()
    winning_trades = serializers.IntegerField()
    losing_trades = serializers.IntegerField()
    overall_win_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    trading_balance = serializers.DecimalField(max_digits=15, decimal_places=2)
