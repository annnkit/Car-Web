from django.db import models
# Model is a base class that we 
from config.media import StoredImageField, safe_media_path

def car_image_upload_to(instance, filename):
    return safe_media_path('cars', filename)

class Car(models.Model):

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('sold', 'Sold'),
    ]

    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    year = models.IntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    mileage = models.IntegerField()

    transmission = models.CharField(max_length=100)
    fuel_type = models.CharField(max_length=100)

    description = models.TextField()
    service_record = models.TextField(blank=True)
    image_url = StoredImageField(
        upload_to=car_image_upload_to,
        max_length=255,
        blank=True,
        null=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.brand}"