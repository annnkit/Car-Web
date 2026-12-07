from django.contrib import admin

# Register your models here.
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        'phone',
        'user',
        'role',
        'created_at',
        'profile_picture',
        'address',
    )

    list_filter = (
        'role',
    )

    search_fields = (
        'User__username',
        'User__email'
    )