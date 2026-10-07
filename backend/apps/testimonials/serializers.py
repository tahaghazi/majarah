from rest_framework import serializers

from apps.core.serializers import ImageSerializerField

from .models import Testimonial


class TestimonialSerializer(serializers.ModelSerializer):
    image = ImageSerializerField(alt_source="name")

    class Meta:
        model = Testimonial
        fields = ("id", "name", "position", "company", "content", "image", "rating", "is_placeholder")
