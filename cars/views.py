from rest_framework import generics, viewsets, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django.db import transaction
from .models import Car
from .serializers import CarSerializer
from .permissions import IsAdminRole
from rest_framework.response import Response


class AvailableCarListView(generics.ListAPIView):

    serializer_class = CarSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Car.objects.filter(status='available').order_by('-created_at')


class AdminCarViewSet(viewsets.ModelViewSet):

    serializer_class = CarSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    queryset = Car.objects.all().order_by('-created_at')

    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']

    @action(detail=True, methods = ['post'], url_path = 'restore')
    def restore_car(self, request, pk=None):
        with transaction.atomic():
            try:
                car = self.get_object()
            except Car.DoesNotExist:
                return Response({'detail': 'Car not found.'}, status=status.HTTP_404_NOT_FOUND)

            if car.status != 'sold':
                return Response({'detail': 'Car is not sold, cannot restore'}, status=status.HTTP_400_BAD_REQUEST)
            else:
                car.status = 'available'
                car.save(update_fields=['status'])
            return Response(
                {
                    'message': 'Car restored to available.',
                    'car': self.get_serializer(car).data,
                },
                status=status.HTTP_200_OK,
            )