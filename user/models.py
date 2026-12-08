from django.db import models
from django.contrib.auth.models import User

from config.media import StoredImageField, safe_media_path


def profile_image_upload_to(instance, filename):
    return safe_media_path('profiles', filename)

class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    profile_picture = StoredImageField(
        upload_to=profile_image_upload_to,
        max_length=255,
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"