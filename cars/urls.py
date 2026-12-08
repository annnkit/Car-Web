from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AvailableCarListView, AdminCarViewSet

router = DefaultRouter()
router.register('admin/cars', AdminCarViewSet, basename='admin-cars')

urlpatterns = [
    path('', include(router.urls)),
    path('', AvailableCarListView.as_view(), name='available-cars'),
]