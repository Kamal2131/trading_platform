"""Orders app URL configuration."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "orders"

router = DefaultRouter()
router.register(r"orders", views.OrderViewSet, basename="order")
router.register(r"backtests", views.BacktestViewSet, basename="backtest")
router.register(r"paper-trades", views.PaperTradeViewSet, basename="papertrade")

urlpatterns = [
    path("", include(router.urls)),
    path("backtests/run/", views.BacktestRunView.as_view(), name="backtest-run"),
    path("paper-trades/control/", views.PaperTradeControlView.as_view(), name="papertrade-control"),
]
