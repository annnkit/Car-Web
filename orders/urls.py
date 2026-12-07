from django.urls import path
from .views import PurchaseCarView, AdminSoldCarsView

urlpatterns = [
    path('buy/', PurchaseCarView.as_view(), name='buy-car'),
    path('admin/sold', AdminSoldCarsView.as_view(), name='sold-car')
]