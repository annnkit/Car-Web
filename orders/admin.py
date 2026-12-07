from django.contrib import admin

# Register your models here.
from .models import Orders

@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = (
        'buyer',
        'car',
        'email',
        'phone',
        'address',
        'purchase_date',
        'status'
    )

    list_filter = (
        'status',
        'purchase_date',
    )

    search_fields = (
        'user__username',
        'car__name'
    )

    ordering = ('-purchase_date',)