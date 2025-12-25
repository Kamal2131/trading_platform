"""Users app views."""

from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import UserProfileSerializer, UserRegistrationSerializer

User = get_user_model()


@extend_schema(tags=["Users"])
class RegisterView(generics.CreateAPIView):
    """
    Register a new user account.
    
    Creates a new user with the provided credentials and returns
    the user profile data.
    """
    
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        profile_serializer = UserProfileSerializer(user)
        return Response(
            {
                "message": "User registered successfully",
                "user": profile_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    get=extend_schema(
        summary="Get current user profile",
        description="Returns the profile of the authenticated user.",
    ),
    put=extend_schema(
        summary="Update user profile",
        description="Updates the profile of the authenticated user.",
    ),
    patch=extend_schema(
        summary="Partial update user profile",
        description="Partially updates the profile of the authenticated user.",
    ),
)
@extend_schema(tags=["Users"])
class ProfileView(generics.RetrieveUpdateAPIView):
    """
    Get or update the current user's profile.
    """
    
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


@extend_schema(tags=["Users"])
class TradingBalanceView(APIView):
    """
    Get the current user's trading balance.
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Get trading balance",
        responses={200: {"type": "object", "properties": {"balance": {"type": "number"}}}},
    )
    def get(self, request):
        return Response(
            {
                "balance": str(request.user.trading_balance),
                "is_trading_enabled": request.user.is_trading_enabled,
            }
        )
