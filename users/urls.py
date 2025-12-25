"""Users app URL configuration."""

from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from . import views

app_name = "users"

urlpatterns = [
    # Authentication
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    
    # Profile
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("balance/", views.TradingBalanceView.as_view(), name="balance"),
]
