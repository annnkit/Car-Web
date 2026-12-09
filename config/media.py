import os
import uuid
from pathlib import Path

from django.conf import settings
from django.db.models.fields.files import ImageFieldFile
from django.db import models
from PIL import Image, UnidentifiedImageError
from rest_framework import serializers

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {
    'JPEG': '.jpeg',
    'PNG': '.png',
    'WEBP': '.webp',
}
ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}


class StoredImageFieldFile(ImageFieldFile):
    """Serve uploaded files from media storage, and leave existing http(s) URLs untouched."""

    def _is_remote(self):
        name = self.name or ''
        return name.startswith('http://') or name.startswith('https://')

    @property
    def url(self):
        if self._is_remote():
            return self.name
        return super().url
    

class StoredImageField(models.ImageField):
    attr_class = StoredImageFieldFile


def safe_media_path(subdir: str, filename: str) -> str:
    ext = os.path.splitext(filename or '')[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        ext = '.jpeg'
    return f'{subdir}/{uuid.uuid4().hex}{ext}'


def validate_uploaded_image(uploaded_file):
    if uploaded_file in (None, ''):
        return None

    if not hasattr(uploaded_file, 'read'):
        raise serializers.ValidationError('Upload an image file.')

    size = getattr(uploaded_file, 'size', None)
    if not size:
        raise serializers.ValidationError('Choose an image file to upload.')
    if size > MAX_IMAGE_SIZE_BYTES:
        raise serializers.ValidationError('Image file size must be 5 MB or less.')

    extension = os.path.splitext(getattr(uploaded_file, 'name', '') or '')[1].lower()
    if extension and extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise serializers.ValidationError('Use a JPG, JPEG, PNG, or WEBP image.')

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img_format = (img.format or '').upper()
            img.verify()

        if img_format not in ALLOWED_IMAGE_FORMATS:
            raise serializers.ValidationError('Use a JPG, JPEG, PNG, or WEBP image.')

        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img.load()
    except serializers.ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise serializers.ValidationError(
            'Upload a valid JPG, JPEG, PNG, or WEBP image.'
        )
    finally:
        try:
            uploaded_file.seek(0)
        except Exception:
            pass

    uploaded_file.name = f'image{ALLOWED_IMAGE_FORMATS[img_format]}'
    return uploaded_file


class UploadImageField(serializers.ImageField):
    def to_internal_value(self, data):
        if data in (None, ''):
            if self.allow_null:
                return None
            self.fail('required')
        size = getattr(data, 'size', None)
        if not hasattr(data, 'read') or not size:
            raise serializers.ValidationError('Choose an image file to upload.')
        if size > MAX_IMAGE_SIZE_BYTES:
            raise serializers.ValidationError('Image file size must be 5 MB or less.')
        extension = os.path.splitext(getattr(data, 'name', '') or '')[1].lower()
        if extension and extension not in ALLOWED_IMAGE_EXTENSIONS:
            raise serializers.ValidationError('Use a JPG, JPEG, PNG, or WEBP image.')
        try:
            file_object = super().to_internal_value(data)
        except serializers.ValidationError as exc:
            raise serializers.ValidationError(
                'Upload a valid JPG, JPEG, PNG, or WEBP image.'
            ) from exc
        return validate_uploaded_image(file_object)


def apply_image_change(instance, validated_data, field_name, remove):
    current = getattr(instance, field_name)
    old_name = current.name if current else ''
    new_upload = validated_data.get(field_name, serializers.empty)
    has_new = new_upload is not serializers.empty and new_upload not in (None, '')
    if remove and not has_new:
        validated_data[field_name] = None
    return old_name


def discard_replaced_file(instance, field_name, old_name):
    current = getattr(instance, field_name)
    new_name = current.name if current else ''
    if old_name and old_name != new_name:
        release_stored_file(old_name, instance.__class__, field_name)


def release_stored_file(name, model, field_name):
    """Delete a media file only when no row still stores that path."""
    if not name or '://' in str(name):
        return

    normalized = str(name).replace('\\', '/').lstrip('/')
    if not normalized or normalized.startswith('..') or '/../' in f'/{normalized}/':
        return

    if model.objects.filter(**{field_name: name}).exists():
        return

    root = Path(settings.MEDIA_ROOT).resolve()
    target = (root / normalized).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        return
    target.unlink()
