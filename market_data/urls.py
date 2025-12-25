"""Market data app URL configuration."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "market_data"

router = DefaultRouter()
router.register(r"symbols", views.SymbolViewSet, basename="symbol")

urlpatterns = [
    path("", include(router.urls)),
    path("prices/", views.PriceDataView.as_view(), name="prices"),
]
