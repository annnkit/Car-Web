from django.db import models
from django.contrib.auth.models import User
from cars.models import Car


class Orders(models.Model):

    buyer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    notes = models.TextField(blank=True)

    purchase_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=100,
        default='Completed'
    )

    def __str__(self):
        return f"Buyer: {self.buyer.username} - Car: {self.car.name}"