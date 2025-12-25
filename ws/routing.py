"""
WebSocket URL routing for the ws app.

Defines WebSocket URL patterns for real-time communication.
"""

from django.urls import path

# WebSocket consumers will be imported here in later steps
# For now, we'll use a placeholder that allows the app to load

websocket_urlpatterns: list = [
    # Placeholder URLs - will be populated when WebSocket consumers are created
    # path("ws/prices/<str:symbol>/", PriceConsumer.as_asgi()),
    # path("ws/orders/<int:user_id>/", OrderConsumer.as_asgi()),
    # path("ws/pnl/<int:strategy_id>/", PnLConsumer.as_asgi()),
]
