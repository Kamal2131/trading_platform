"""Strategy serializers."""

from rest_framework import serializers

from .models import Strategy


class StrategySerializer(serializers.ModelSerializer):
    """Full serializer for Strategy CRUD operations."""
    
    user = serializers.ReadOnlyField(source="user.username")
    
    class Meta:
        model = Strategy
        fields = [
            "id",
            "user",
            "name",
            "description",
            "strategy_type",
            "parameters",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user", "is_active", "created_at", "updated_at"]


class StrategyListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for strategy lists."""
    
    class Meta:
        model = Strategy
        fields = ["id", "name", "strategy_type", "is_active", "created_at"]


class StrategyActivateSerializer(serializers.Serializer):
    """Serializer for strategy activation/deactivation."""
    
    is_active = serializers.BooleanField()
