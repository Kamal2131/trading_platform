"""Orders views."""

from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from strategies.models import Strategy

from .models import Backtest, Order, PaperTrade
from .serializers import (
    BacktestRunSerializer,
    BacktestSerializer,
    OrderCreateSerializer,
    OrderSerializer,
    PaperTradeSerializer,
    PaperTradeStartSerializer,
)


@extend_schema(tags=["Orders"])
class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing orders.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @extend_schema(summary="Cancel an order")
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel a pending order."""
        order = self.get_object()
        if order.status != "PENDING":
            return Response(
                {"error": "Only pending orders can be cancelled"},
                status=status.HTTP_400_BAD_REQUEST
            )
        order.status = "CANCELLED"
        order.save()
        return Response(OrderSerializer(order).data)


@extend_schema(tags=["Backtests"])
class BacktestViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing backtests.
    """
    
    serializer_class = BacktestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Backtest.objects.filter(strategy__user=self.request.user)


@extend_schema(tags=["Backtests"])
class BacktestRunView(APIView):
    """
    Run a new backtest for a strategy.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Run a backtest",
        request=BacktestRunSerializer,
        responses={201: BacktestSerializer},
    )
    def post(self, request):
        serializer = BacktestRunSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Verify strategy ownership
        try:
            strategy = Strategy.objects.get(
                id=data["strategy_id"],
                user=request.user
            )
        except Strategy.DoesNotExist:
            return Response(
                {"error": "Strategy not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create backtest
        backtest = Backtest.objects.create(
            strategy=strategy,
            start_date=data["start_date"],
            end_date=data["end_date"],
            initial_capital=data["initial_capital"],
            status="PENDING",
        )
        
        # TODO: Trigger Celery task for actual backtest execution
        # For now, mark as completed with sample results
        backtest.status = "COMPLETED"
        backtest.final_capital = backtest.initial_capital * 1.05  # 5% gain example
        backtest.results = {
            "total_trades": 10,
            "winning_trades": 6,
            "losing_trades": 4,
            "total_return": 5.0,
            "sharpe_ratio": 1.2,
        }
        backtest.completed_at = timezone.now()
        backtest.save()
        
        return Response(
            BacktestSerializer(backtest).data,
            status=status.HTTP_201_CREATED
        )


@extend_schema(tags=["Paper Trading"])
class PaperTradeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing paper trades.
    """
    
    serializer_class = PaperTradeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PaperTrade.objects.filter(strategy__user=self.request.user)


@extend_schema(tags=["Paper Trading"])
class PaperTradeControlView(APIView):
    """
    Start or stop paper trading.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Start paper trading",
        request=PaperTradeStartSerializer,
        responses={201: PaperTradeSerializer},
    )
    def post(self, request):
        serializer = PaperTradeStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Verify strategy ownership
        try:
            strategy = Strategy.objects.get(
                id=data["strategy_id"],
                user=request.user
            )
        except Strategy.DoesNotExist:
            return Response(
                {"error": "Strategy not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check for existing active paper trade
        existing = PaperTrade.objects.filter(
            strategy=strategy,
            is_active=True
        ).first()
        
        if existing:
            return Response(
                {"error": "Paper trading already active for this strategy"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create paper trade session
        paper_trade = PaperTrade.objects.create(
            strategy=strategy,
            is_active=True,
            started_at=timezone.now(),
            initial_balance=data["initial_balance"],
            current_balance=data["initial_balance"],
        )
        
        return Response(
            PaperTradeSerializer(paper_trade).data,
            status=status.HTTP_201_CREATED
        )
    
    @extend_schema(
        summary="Stop paper trading",
        parameters=[],
        responses={200: PaperTradeSerializer},
    )
    def delete(self, request):
        strategy_id = request.query_params.get("strategy_id")
        
        if not strategy_id:
            return Response(
                {"error": "strategy_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            paper_trade = PaperTrade.objects.get(
                strategy_id=strategy_id,
                strategy__user=request.user,
                is_active=True
            )
        except PaperTrade.DoesNotExist:
            return Response(
                {"error": "No active paper trade found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        paper_trade.is_active = False
        paper_trade.stopped_at = timezone.now()
        paper_trade.save()
        
        return Response(PaperTradeSerializer(paper_trade).data)
