from rest_framework import serializers
from .models import Orders

class OrdersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Orders
        fields = '__all__'
        read_only_fields = ['buyer', 'purchaes_date']

class SoldCarSerializer(serializers.ModelSerializer):
    current_order = serializers.SerializerMethodField

    class Meta:
        (
            'buyer',
            'full_name',
            'address',
            'email',
            'phone',
            'notes',
            'purchase_date',
            'status',
        )

    def get_current_orders(self, obj):
        prefetched = getattr(self, 'latest_orders', None)

        if prefetched is not None:
            order = prefetched[0] if prefetched else None
        else:
            order = obj.orders.select_related('buyer').order_by('purchase_date').first()

        if order is None:
            return None
        return OrdersSerializer(order).data