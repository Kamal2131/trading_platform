"""Strategies app URL configuration."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "strategies"

router = DefaultRouter()
router.register(r"", views.StrategyViewSet, basename="strategy")

urlpatterns = [
    path("", include(router.urls)),
]
