from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from config.media import UploadImageField, apply_image_change, discard_replaced_file

from .models import UserProfile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.get_or_create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    role = serializers.CharField(read_only=True)
    profile_picture = UploadImageField(required=False, allow_null=True)
    remove_profile_picture = serializers.BooleanField(
        write_only=True,
        required=False,
        default=False,
    )

    class Meta:
        model = UserProfile
        fields = [
            'username',
            'email',
            'role',
            'phone',
            'address',
            'profile_picture',
            'created_at',
            'remove_profile_picture',
        ]
        read_only_fields = ['created_at']

    def update(self, instance, validated_data):
        remove_picture = validated_data.pop('remove_profile_picture', False)
        old_name = apply_image_change(
            instance,
            validated_data,
            'profile_picture',
            remove_picture,
        )
        instance = super().update(instance, validated_data)
        discard_replaced_file(instance, 'profile_picture', old_name)
        return instance


class CustomTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if not hasattr(self.user, 'profile'):
            raise AuthenticationFailed('User profile does not exist.')

        data['username'] = self.user.username
        data['role'] = self.user.profile.role
        return data
