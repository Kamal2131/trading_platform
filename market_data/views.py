"""Market data views."""

from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import PriceData, Symbol
from .serializers import PriceDataQuerySerializer, PriceDataSerializer, SymbolSerializer


@extend_schema(tags=["Market Data"])
class SymbolViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for listing and retrieving symbols.
    
    Provides read-only access to available trading symbols.
    """
    
    queryset = Symbol.objects.filter(is_active=True)
    serializer_class = SymbolSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Search symbols",
        parameters=[
            OpenApiParameter(name="q", description="Search query", required=True, type=str),
        ],
    )
    @action(detail=False, methods=["get"])
    def search(self, request):
        """Search symbols by ticker or name."""
        query = request.query_params.get("q", "")
        if len(query) < 1:
            return Response({"error": "Query must be at least 1 character"}, status=400)
        
        symbols = self.queryset.filter(
            models.Q(ticker__icontains=query) | models.Q(name__icontains=query)
        )[:20]
        
        return Response(SymbolSerializer(symbols, many=True).data)


@extend_schema(tags=["Market Data"])
class PriceDataView(APIView):
    """
    Get historical price data for a symbol.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get price history",
        parameters=[
            OpenApiParameter(name="ticker", description="Symbol ticker", required=True, type=str),
            OpenApiParameter(name="start_date", description="Start date (ISO format)", required=False, type=str),
            OpenApiParameter(name="end_date", description="End date (ISO format)", required=False, type=str),
            OpenApiParameter(name="interval", description="Price interval", required=False, type=str),
        ],
        responses={200: PriceDataSerializer(many=True)},
    )
    def get(self, request):
        """Get historical price data."""
        serializer = PriceDataQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        ticker = data["ticker"]
        interval = data.get("interval", "1d")
        
        try:
            symbol = Symbol.objects.get(ticker=ticker.upper())
        except Symbol.DoesNotExist:
            return Response(
                {"error": f"Symbol '{ticker}' not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        prices = PriceData.objects.filter(symbol=symbol, interval=interval)
        
        if "start_date" in data:
            prices = prices.filter(timestamp__gte=data["start_date"])
        if "end_date" in data:
            prices = prices.filter(timestamp__lte=data["end_date"])
        
        prices = prices.order_by("-timestamp")[:500]
        
        return Response(PriceDataSerializer(prices, many=True).data)
