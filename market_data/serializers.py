"""Market data serializers."""

from rest_framework import serializers

from .models import PriceData, Symbol


class SymbolSerializer(serializers.ModelSerializer):
    """Serializer for Symbol model."""
    
    class Meta:
        model = Symbol
        fields = ["id", "ticker", "name", "exchange", "sector", "is_active"]


class PriceDataSerializer(serializers.ModelSerializer):
    """Serializer for PriceData model."""
    
    symbol = serializers.SlugRelatedField(slug_field="ticker", read_only=True)
    
    class Meta:
        model = PriceData
        fields = [
            "id",
            "symbol",
            "timestamp",
            "interval",
            "open_price",
            "high_price",
            "low_price",
            "close_price",
            "volume",
        ]


class PriceDataQuerySerializer(serializers.Serializer):
    """Serializer for price data query parameters."""
    
    ticker = serializers.CharField(required=True)
    start_date = serializers.DateTimeField(required=False)
    end_date = serializers.DateTimeField(required=False)
    interval = serializers.ChoiceField(
        choices=["1m", "5m", "15m", "1h", "1d"],
        default="1d"
    )
