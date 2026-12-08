from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AvailableCarListView, AdminCarViewSet

router = DefaultRouter()
router.register('admin/cars', AdminCarViewSet, basename='admin-cars')

urlpatterns = [
    # Register the public list before the router so GET /api/cars/ is not
    # swallowed by the DefaultRouter API root.
    path('', AvailableCarListView.as_view(), name='available-cars'),
    path('', include(router.urls)),
]