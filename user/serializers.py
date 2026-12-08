from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer



# 1. User Registration Serializer
class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)

        UserProfile.objects.create(user=user)

        return user


# 2. User Profile Serializer
class UserProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    role = serializers.CharField(read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            'username',
            'email',
            'role',
            'phone',
            'address',
            'profile_picture',
            'created_at'
        ]

        read_only_fields = ['created_at']

class CustomTokenSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)

        if not hasattr(self.user, 'profile'):
            raise AuthenticationFailed('User profile does not exist.')

        data['username'] = self.user.username
        data['role'] = self.user.profile.role

        return data