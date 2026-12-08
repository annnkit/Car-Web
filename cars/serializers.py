from rest_framework import serializers

from config.media import UploadImageField, apply_image_change, discard_replaced_file

from .models import Car


class CarSerializer(serializers.ModelSerializer):
    image_url = UploadImageField(required=False, allow_null=True)
    remove_image = serializers.BooleanField(
        write_only=True,
        required=False,
        default=False,
    )

    class Meta:
        model = Car
        fields = '__all__'
        read_only_fields = ['status', 'created_at']

    def create(self, validated_data):
        validated_data.pop('remove_image', False)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        remove_image = validated_data.pop('remove_image', False)
        old_name = apply_image_change(instance, validated_data, 'image_url', remove_image)
        instance = super().update(instance, validated_data)
        discard_replaced_file(instance, 'image_url', old_name)
        return instance
