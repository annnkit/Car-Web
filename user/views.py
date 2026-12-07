from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from .serializers import (
    UserProfileSerializer,
    RegisterSerializer,
    CustomTokenSerializer,
)


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class UserProfileView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user.profile

from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenSerializer


class LoginView(TokenObtainPairView):

    serializer_class = CustomTokenSerializer