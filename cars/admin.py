from django.contrib import admin

# Register your models here.
from .models import Car

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'brand',
        'model',
        'year',
        'price',
        'mileage',
        'transmission',
        'fuel_type',
        'status',
        'created_at',
        'description',
        'service_record',
        'image_url'
    )
    
    list_filter = (
        'status',
        'brand',
        'model',
        'year',
    )

    search_fields = (
        'name',
        'brand',
        'model',
        'year',
    )

    ordering = ('-created_at',)