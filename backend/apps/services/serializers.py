from rest_framework import serializers

from apps.core.serializers import ImageSerializerField, SEOSerializerMixin, paragraphs, text_lines

from .models import Service


class ServiceListSerializer(serializers.ModelSerializer):
    cover_image = ImageSerializerField(width_field="cover_width", height_field="cover_height", alt_source="title")
    highlights = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = (
            "id",
            "slug",
            "title",
            "short_description",
            "icon",
            "cover_image",
            "highlights",
            "featured",
            "is_placeholder",
        )

    def get_highlights(self, obj) -> list[str]:
        """The first three scope items, for compact service cards."""
        return text_lines(obj.scope)[:3]


class ServiceNavSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ("slug", "title")


class ServiceDetailSerializer(SEOSerializerMixin, ServiceListSerializer):
    description = serializers.SerializerMethodField()
    scope = serializers.SerializerMethodField()
    updated_at = serializers.DateTimeField()

    class Meta(ServiceListSerializer.Meta):
        fields = ServiceListSerializer.Meta.fields + ("description", "scope", "seo", "updated_at")

    def get_description(self, obj) -> list[str]:
        return paragraphs(obj.description)

    def get_scope(self, obj) -> list[str]:
        return text_lines(obj.scope)
