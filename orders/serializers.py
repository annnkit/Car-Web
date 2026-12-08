from rest_framework import serializers
from cars.models import Car
from .models import Orders

class OrdersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Orders
        fields = '__all__'
        read_only_fields = ['buyer', 'purchase_date']

class SoldCarSerializer(serializers.ModelSerializer):
    current_order = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            'id',
            'name',
            'brand',
            'model',
            'year',
            'price',
            'mileage',
            'transmission',
            'fuel_type',
            'description',
            'service_record',
            'image_url',
            'status',
            'created_at',
            'current_order',
        ]

    def get_current_order(self, obj):
        prefetched = getattr(obj, 'latest_orders', None)

        if prefetched is not None:
            order = prefetched[0] if prefetched else None
        else:
            order = obj.orders.select_related('buyer').order_by('-purchase_date', '-id').first()

        if order is None:
            return None
        return OrdersSerializer(order).data