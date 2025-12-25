"""Orders serializers."""

from rest_framework import serializers

from .models import Backtest, Order, PaperTrade


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model."""
    
    symbol = serializers.SlugRelatedField(slug_field="ticker", read_only=True)
    symbol_id = serializers.IntegerField(write_only=True)
    total_value = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    
    class Meta:
        model = Order
        fields = [
            "id",
            "symbol",
            "symbol_id",
            "order_type",
            "quantity",
            "price",
            "status",
            "total_value",
            "filled_at",
            "filled_price",
            "created_at",
        ]
        read_only_fields = ["id", "status", "filled_at", "filled_price", "created_at"]


class OrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating orders."""
    
    class Meta:
        model = Order
        fields = ["symbol", "order_type", "quantity", "price"]


class BacktestSerializer(serializers.ModelSerializer):
    """Serializer for Backtest model."""
    
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    
    class Meta:
        model = Backtest
        fields = [
            "id",
            "strategy",
            "strategy_name",
            "start_date",
            "end_date",
            "initial_capital",
            "final_capital",
            "status",
            "error_message",
            "results",
            "created_at",
            "completed_at",
        ]
        read_only_fields = [
            "id",
            "final_capital",
            "status",
            "error_message",
            "results",
            "created_at",
            "completed_at",
        ]


class BacktestRunSerializer(serializers.Serializer):
    """Serializer for running a backtest."""
    
    strategy_id = serializers.IntegerField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    initial_capital = serializers.DecimalField(max_digits=15, decimal_places=2, default=100000)
    
    def validate(self, attrs):
        if attrs["start_date"] >= attrs["end_date"]:
            raise serializers.ValidationError("Start date must be before end date")
        return attrs


class PaperTradeSerializer(serializers.ModelSerializer):
    """Serializer for PaperTrade model."""
    
    strategy_name = serializers.CharField(source="strategy.name", read_only=True)
    pnl = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    pnl_percentage = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = PaperTrade
        fields = [
            "id",
            "strategy",
            "strategy_name",
            "is_active",
            "started_at",
            "stopped_at",
            "initial_balance",
            "current_balance",
            "total_trades",
            "winning_trades",
            "losing_trades",
            "pnl",
            "pnl_percentage",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "is_active",
            "started_at",
            "stopped_at",
            "current_balance",
            "total_trades",
            "winning_trades",
            "losing_trades",
            "created_at",
        ]


class PaperTradeStartSerializer(serializers.Serializer):
    """Serializer for starting paper trading."""
    
    strategy_id = serializers.IntegerField()
    initial_balance = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=100000
    )
