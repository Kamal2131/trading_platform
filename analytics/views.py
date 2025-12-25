"""Analytics views."""

from django.db.models import Sum
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import PaperTrade
from strategies.models import Strategy

from .models import PerformanceMetrics
from .serializers import PerformanceMetricsSerializer, PortfolioSummarySerializer


@extend_schema(tags=["Analytics"])
class PerformanceMetricsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing performance metrics.
    """
    
    serializer_class = PerformanceMetricsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = PerformanceMetrics.objects.filter(
            strategy__user=self.request.user
        )
        
        # Filter by strategy if provided
        strategy_id = self.request.query_params.get("strategy_id")
        if strategy_id:
            queryset = queryset.filter(strategy_id=strategy_id)
        
        # Filter by period if provided
        period = self.request.query_params.get("period")
        if period:
            queryset = queryset.filter(period=period)
        
        return queryset


@extend_schema(tags=["Analytics"])
class StrategyAnalyticsView(APIView):
    """
    Get analytics for a specific strategy.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get strategy analytics",
        parameters=[
            OpenApiParameter(name="strategy_id", description="Strategy ID", required=True, type=int),
        ],
        responses={200: PerformanceMetricsSerializer(many=True)},
    )
    def get(self, request):
        strategy_id = request.query_params.get("strategy_id")
        
        if not strategy_id:
            return Response({"error": "strategy_id is required"}, status=400)
        
        # Verify ownership
        try:
            strategy = Strategy.objects.get(id=strategy_id, user=request.user)
        except Strategy.DoesNotExist:
            return Response({"error": "Strategy not found"}, status=404)
        
        metrics = PerformanceMetrics.objects.filter(strategy=strategy)
        
        # Get paper trade stats
        paper_trades = PaperTrade.objects.filter(strategy=strategy)
        paper_trade_stats = paper_trades.aggregate(
            total_trades=Sum("total_trades"),
            winning_trades=Sum("winning_trades"),
            losing_trades=Sum("losing_trades"),
        )
        
        return Response({
            "strategy": {
                "id": strategy.id,
                "name": strategy.name,
                "is_active": strategy.is_active,
            },
            "metrics": PerformanceMetricsSerializer(metrics, many=True).data,
            "paper_trade_stats": paper_trade_stats,
        })


@extend_schema(tags=["Analytics"])
class PortfolioSummaryView(APIView):
    """
    Get overall portfolio summary.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get portfolio summary",
        responses={200: PortfolioSummarySerializer},
    )
    def get(self, request):
        user = request.user
        
        strategies = Strategy.objects.filter(user=user)
        active_strategies = strategies.filter(is_active=True).count()
        
        # Aggregate paper trade stats
        paper_trades = PaperTrade.objects.filter(strategy__user=user)
        stats = paper_trades.aggregate(
            total_trades=Sum("total_trades"),
            winning_trades=Sum("winning_trades"),
            losing_trades=Sum("losing_trades"),
        )
        
        total_trades = stats["total_trades"] or 0
        winning_trades = stats["winning_trades"] or 0
        losing_trades = stats["losing_trades"] or 0
        
        # Calculate total PnL from paper trades
        total_pnl = sum(
            pt.current_balance - pt.initial_balance for pt in paper_trades
        )
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        return Response({
            "total_strategies": strategies.count(),
            "active_strategies": active_strategies,
            "total_pnl": str(total_pnl),
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "overall_win_rate": round(win_rate, 2),
            "trading_balance": str(user.trading_balance),
        })
