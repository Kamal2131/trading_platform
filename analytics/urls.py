"""Analytics app URL configuration."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "analytics"

router = DefaultRouter()
router.register(r"metrics", views.PerformanceMetricsViewSet, basename="metrics")

urlpatterns = [
    path("", include(router.urls)),
    path("strategy/", views.StrategyAnalyticsView.as_view(), name="strategy-analytics"),
    path("portfolio/", views.PortfolioSummaryView.as_view(), name="portfolio-summary"),
]
