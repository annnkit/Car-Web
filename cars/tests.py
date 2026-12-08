import io
import os
import shutil
import tempfile

from django.contrib.auth.models import User
from django.test import override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from cars.models import Car

MEDIA = tempfile.mkdtemp(prefix='marlow-car-media-')


def image_file(name, fmt, content_type, color=(20, 80, 160)):
    from django.core.files.uploadedfile import SimpleUploadedFile

    buffer = io.BytesIO()
    Image.new('RGB', (20, 12), color).save(buffer, format=fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type=content_type)


def car_fields(**overrides):
    payload = {
        'name': 'Test Coupe',
        'brand': 'Marlow',
        'model': 'S',
        'year': 2020,
        'price': '19999.00',
        'mileage': 12000,
        'transmission': 'Automatic',
        'fuel_type': 'Petrol',
        'description': 'A test listing.',
        'service_record': 'Serviced last year.',
    }
    payload.update(overrides)
    return payload


@override_settings(MEDIA_ROOT=MEDIA)
class CarImageApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.buyer = User.objects.create_user('buyer', 'buyer@example.com', 'pass12345')
        cls.admin = User.objects.create_user('boss', 'boss@example.com', 'pass12345')
        cls.admin.profile.role = 'admin'
        cls.admin.profile.save(update_fields=['role'])

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def auth(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_legacy_url_and_missing_image_still_render(self):
        Car.objects.create(**car_fields(name='Remote', image_url='https://example.com/car.jpg'))
        Car.objects.create(**car_fields(name='Plain', image_url=None))
        self.auth(self.buyer)
        response = self.client.get('/api/cars/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        by_name = {car['name']: car for car in response.data}
        self.assertEqual(by_name['Remote']['image_url'], 'https://example.com/car.jpg')
        self.assertIsNone(by_name['Plain']['image_url'])

    def test_admin_can_upload_replace_and_remove_car_image(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        self.auth(self.admin)
        created = self.client.post(
            '/api/cars/admin/cars/',
            {**car_fields(), 'image_url': image_file('photo.jpg', 'JPEG', 'image/jpeg')},
            format='multipart',
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED, created.data)
        self.assertIn('/media/cars/', created.data['image_url'])
        car = Car.objects.get(pk=created.data['id'])
        first_path = car.image_url.path
        self.assertTrue(os.path.isfile(first_path))

        replaced = self.client.patch(
            f'/api/cars/admin/cars/{car.id}/',
            {'image_url': image_file('next.png', 'PNG', 'image/png', (10, 140, 40))},
            format='multipart',
        )
        self.assertEqual(replaced.status_code, status.HTTP_200_OK, replaced.data)
        car.refresh_from_db()
        self.assertNotEqual(car.image_url.path, first_path)
        self.assertFalse(os.path.exists(first_path))
        self.assertTrue(car.image_url.name.endswith('.png'))

        renamed = self.client.patch(
            f'/api/cars/admin/cars/{car.id}/',
            {'name': 'Renamed Coupe'},
            format='json',
        )
        self.assertEqual(renamed.status_code, status.HTTP_200_OK, renamed.data)
        self.assertEqual(renamed.data['name'], 'Renamed Coupe')
        self.assertIn('/media/cars/', renamed.data['image_url'])

        webp = self.client.patch(
            f'/api/cars/admin/cars/{car.id}/',
            {'image_url': image_file('wide.webp', 'WEBP', 'image/webp')},
            format='multipart',
        )
        self.assertEqual(webp.status_code, status.HTTP_200_OK, webp.data)
        car.refresh_from_db()
        kept_path = car.image_url.path

        removed = self.client.patch(
            f'/api/cars/admin/cars/{car.id}/',
            {'remove_image': 'true'},
            format='multipart',
        )
        self.assertEqual(removed.status_code, status.HTTP_200_OK, removed.data)
        self.assertIsNone(removed.data['image_url'])
        car.refresh_from_db()
        self.assertFalse(car.image_url)
        self.assertFalse(os.path.exists(kept_path))
        self.assertTrue(Car.objects.filter(pk=car.id).exists())

        empty = SimpleUploadedFile('empty.jpg', b'', content_type='image/jpeg')
        too_big = SimpleUploadedFile('big.jpg', b'a' * (5 * 1024 * 1024 + 1), content_type='image/jpeg')
        gif_buffer = io.BytesIO()
        Image.new('RGB', (8, 8), 'blue').save(gif_buffer, format='GIF')
        gif = SimpleUploadedFile('anim.gif', gif_buffer.getvalue(), content_type='image/gif')
        fake = SimpleUploadedFile('notes.jpg', b'this is not a picture', content_type='image/jpeg')

        for upload, needle in (
            (empty, 'Choose an image'),
            (too_big, '5 MB'),
            (gif, 'JPG, JPEG, PNG, or WEBP'),
            (fake, 'valid JPG'),
        ):
            rejected = self.client.post(
                '/api/cars/admin/cars/',
                {**car_fields(name=f'Bad {needle}'), 'image_url': upload},
                format='multipart',
            )
            self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn(needle, str(rejected.data))

    def test_shared_file_is_kept_until_nothing_references_it(self):
        self.auth(self.admin)
        created = self.client.post(
            '/api/cars/admin/cars/',
            {**car_fields(name='Original'), 'image_url': image_file('shared.jpg', 'JPEG', 'image/jpeg')},
            format='multipart',
        )
        original = Car.objects.get(pk=created.data['id'])
        shared = Car.objects.create(**car_fields(name='Alias'))
        shared.image_url = original.image_url.name
        shared.save(update_fields=['image_url'])
        path = original.image_url.path

        removed = self.client.patch(
            f'/api/cars/admin/cars/{original.id}/',
            {'remove_image': True},
            format='json',
        )
        self.assertEqual(removed.status_code, status.HTTP_200_OK)
        self.assertTrue(os.path.isfile(path))

        removed_alias = self.client.patch(
            f'/api/cars/admin/cars/{shared.id}/',
            {'remove_image': True},
            format='json',
        )
        self.assertEqual(removed_alias.status_code, status.HTTP_200_OK)
        self.assertFalse(os.path.exists(path))

    def test_buyer_cannot_change_cars_or_restore_them(self):
        car = Car.objects.create(**car_fields())
        self.auth(self.buyer)
        create = self.client.post('/api/cars/admin/cars/', car_fields(name='Stolen'), format='json')
        update = self.client.patch(f'/api/cars/admin/cars/{car.id}/', {'name': 'Stolen'}, format='json')
        restore = self.client.post(f'/api/cars/admin/cars/{car.id}/restore/')
        self.assertEqual(create.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(update.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(restore.status_code, status.HTTP_403_FORBIDDEN)
        car.refresh_from_db()
        self.assertEqual(car.name, 'Test Coupe')
        self.assertFalse(Car.objects.filter(name='Stolen').exists())

        anonymous = self.client_class()
        self.assertEqual(anonymous.get('/api/cars/').status_code, status.HTTP_401_UNAUTHORIZED)

    def test_sold_listing_keeps_its_image_and_purchase_still_works(self):
        self.auth(self.admin)
        created = self.client.post(
            '/api/cars/admin/cars/',
            {**car_fields(name='Sold Photo'), 'image_url': image_file('sold.jpg', 'JPEG', 'image/jpeg')},
            format='multipart',
        )
        car = Car.objects.get(pk=created.data['id'])
        self.auth(self.buyer)
        purchase = self.client.post(
            '/api/orders/buy/',
            {
                'car': car.id,
                'full_name': 'Buyer One',
                'email': 'buyer@example.com',
                'phone': '5551234',
                'address': '1 Workshop Lane',
                'notes': '',
            },
            format='json',
        )
        self.assertEqual(purchase.status_code, status.HTTP_201_CREATED, purchase.data)
        car.refresh_from_db()
        self.assertEqual(car.status, 'sold')
        self.assertTrue(car.image_url)

        self.auth(self.admin)
        sold = self.client.get('/api/orders/admin/sold')
        self.assertEqual(sold.status_code, status.HTTP_200_OK)
        match = next(item for item in sold.data if item['id'] == car.id)
        self.assertIn('/media/cars/', match['image_url'])
        self.assertEqual(match['current_order']['full_name'], 'Buyer One')

        self.auth(self.buyer)
        hidden = self.client.get('/api/cars/')
        self.assertNotIn(car.id, [item['id'] for item in hidden.data])
        forbidden = self.client.get('/api/orders/admin/sold')
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)
