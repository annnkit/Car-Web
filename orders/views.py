from django.db import transaction
from django.db.models import Prefetch

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, generics
from cars.permissions import IsAdminRole


from cars.models import Car
from .models import Orders
from .serializers import OrdersSerializer, SoldCarSerializer


class PurchaseCarView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = OrdersSerializer(data=request.data)

        if serializer.is_valid():

            with transaction.atomic():

                car_id = serializer.validated_data['car'].id

                car = Car.objects.select_for_update().get(id=car_id)

                if car.status != 'available':
                    return Response(
                        {'error': 'This car is already sold.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                car.status = 'sold'
                car.save()

                order = serializer.save(
                    buyer=request.user,
                    car=car
                )

            return Response(
                {
                    'message': 'Successfully bought!',
                    'order': OrdersSerializer(order).data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class AdminSoldCarsView(generics.ListAPIView):
    permission_classes = [IsADirectoryError, IsAdminRole]
    serilaizer_class = SoldCarSerializer

    def get_quertyset(self):
        return (
            Car.objects.filter(status = 'sold').prefetch_related(
                Prefetch(
                    'orders',
                    queryset = Orders.objects.selct_related('buyer').order_by('-purchase_date', '-id'),
                    to_attr = 'latest_orders'
                )
            )
            .order_by('-created_at')
        )