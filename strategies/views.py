"""Strategy views."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Strategy
from .serializers import (
    StrategyActivateSerializer,
    StrategyListSerializer,
    StrategySerializer,
)


@extend_schema_view(
    list=extend_schema(summary="List all strategies"),
    create=extend_schema(summary="Create a new strategy"),
    retrieve=extend_schema(summary="Get strategy details"),
    update=extend_schema(summary="Update a strategy"),
    partial_update=extend_schema(summary="Partial update a strategy"),
    destroy=extend_schema(summary="Delete a strategy"),
)
@extend_schema(tags=["Strategies"])
class StrategyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing trading strategies.
    
    Provides CRUD operations and activation/deactivation actions.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return strategies owned by the current user."""
        return Strategy.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == "list":
            return StrategyListSerializer
        if self.action in ["activate", "deactivate"]:
            return StrategyActivateSerializer
        return StrategySerializer
    
    def perform_create(self, serializer):
        """Set the user when creating a strategy."""
        serializer.save(user=self.request.user)
    
    @extend_schema(
        summary="Activate a strategy",
        request=None,
        responses={200: StrategySerializer},
    )
    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        """Activate a strategy for paper trading."""
        strategy = self.get_object()
        
        # Deactivate other strategies for this user (only one active at a time)
        Strategy.objects.filter(user=request.user, is_active=True).update(is_active=False)
        
        strategy.is_active = True
        strategy.save()
        
        return Response(
            {"message": f"Strategy '{strategy.name}' activated", "strategy": StrategySerializer(strategy).data}
        )
    
    @extend_schema(
        summary="Deactivate a strategy",
        request=None,
        responses={200: StrategySerializer},
    )
    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        """Deactivate a strategy."""
        strategy = self.get_object()
        strategy.is_active = False
        strategy.save()
        
        return Response(
            {"message": f"Strategy '{strategy.name}' deactivated", "strategy": StrategySerializer(strategy).data}
        )
