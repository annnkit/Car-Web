import os
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from cars.tests import image_file

MEDIA = tempfile.mkdtemp(prefix='marlow-profile-media-')


@override_settings(MEDIA_ROOT=MEDIA)
class ProfilePictureApiTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def auth(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_registration_cannot_grant_admin_and_profile_starts_without_a_picture(self):
        response = self.client.post(
            '/api/users/register/',
            {
                'username': 'newbuyer',
                'email': 'new@example.com',
                'password': 'pass12345',
                'role': 'admin',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        user = User.objects.get(username='newbuyer')
        self.assertEqual(user.profile.role, 'user')
        self.assertFalse(user.profile.profile_picture)

        login = self.client.post(
            '/api/users/login/',
            {'username': 'newbuyer', 'password': 'pass12345'},
            format='json',
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK, login.data)
        self.assertEqual(login.data['role'], 'user')

    def test_user_can_upload_replace_and_remove_only_their_own_picture(self):
        owner = User.objects.create_user('owner', 'owner@example.com', 'pass12345')
        other = User.objects.create_user('other', 'other@example.com', 'pass12345')
        self.auth(owner)

        uploaded = self.client.patch(
            '/api/users/profile/',
            {
                'phone': '5550100',
                'address': '12 Lot Street',
                'profile_picture': image_file('me.jpg', 'JPEG', 'image/jpeg'),
                'role': 'admin',
                'username': other.username,
            },
            format='multipart',
        )
        self.assertEqual(uploaded.status_code, status.HTTP_200_OK, uploaded.data)
        self.assertIn('/media/profiles/', uploaded.data['profile_picture'])
        self.assertEqual(uploaded.data['role'], 'user')
        self.assertEqual(uploaded.data['username'], 'owner')
        owner.profile.refresh_from_db()
        owner.refresh_from_db()
        first_path = owner.profile.profile_picture.path
        self.assertTrue(os.path.isfile(first_path))
        self.assertEqual(owner.profile.role, 'user')
        self.assertEqual(owner.profile.phone, '5550100')

        self.auth(owner)
        again = self.client.post(
            '/api/users/login/',
            {'username': 'owner', 'password': 'pass12345'},
            format='json',
        )
        self.assertEqual(again.status_code, status.HTTP_200_OK)
        token = again.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        reloaded = self.client.get('/api/users/profile/')
        self.assertEqual(reloaded.status_code, status.HTTP_200_OK)
        self.assertIn('/media/profiles/', reloaded.data['profile_picture'])

        replaced = self.client.patch(
            '/api/users/profile/',
            {'profile_picture': image_file('me2.png', 'PNG', 'image/png')},
            format='multipart',
        )
        self.assertEqual(replaced.status_code, status.HTTP_200_OK, replaced.data)
        owner.profile.refresh_from_db()
        self.assertFalse(os.path.exists(first_path))
        self.assertTrue(owner.profile.profile_picture.name.endswith('.png'))
        self.assertEqual(owner.profile.phone, '5550100')

        removed = self.client.patch(
            '/api/users/profile/',
            {'remove_profile_picture': 'true'},
            format='multipart',
        )
        self.assertEqual(removed.status_code, status.HTTP_200_OK, removed.data)
        self.assertIsNone(removed.data['profile_picture'])
        owner.profile.refresh_from_db()
        self.assertFalse(owner.profile.profile_picture)
        other.profile.refresh_from_db()
        self.assertFalse(other.profile.profile_picture)
        self.assertEqual(other.profile.role, 'user')

        missing = self.client.patch('/api/users/profile/999/', {'phone': '000'}, format='json')
        self.assertEqual(missing.status_code, status.HTTP_404_NOT_FOUND)

        rejected = self.client.patch(
            '/api/users/profile/',
            {'profile_picture': SimpleUploadedFile('big.webp', b'b' * (5 * 1024 * 1024 + 1), content_type='image/webp')},
            format='multipart',
        )
        self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('5 MB', str(rejected.data))
