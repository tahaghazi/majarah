from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.core.schema import NULLABLE_URL
from apps.core.serializers import ImageSerializerField, media_url

from .models import PageSEO, SiteSettings


class SiteSettingsSerializer(serializers.ModelSerializer):
    hero_image = ImageSerializerField(
        width_field="hero_image_width", height_field="hero_image_height", alt_source="hero_image_alt"
    )
    intro_image = ImageSerializerField(width_field="intro_image_width", height_field="intro_image_height")
    default_og_image = serializers.SerializerMethodField()
    hero_video = serializers.SerializerMethodField()

    class Meta:
        model = SiteSettings
        fields = (
            "hero_eyebrow",
            "hero_title",
            "hero_subtitle",
            "hero_image",
            "hero_mode",
            "hero_video",
            "intro_animation",
            "statement",
            "intro_image",
            "cta_title",
            "cta_text",
            "default_seo_description",
            "default_og_image",
            "google_site_verification",
            "preview_placeholders",
        )

    @extend_schema_field(NULLABLE_URL)
    def get_hero_video(self, obj) -> str | None:
        return media_url(obj.hero_video, self.context.get("request")) if obj.hero_video else None

    @extend_schema_field(NULLABLE_URL)
    def get_default_og_image(self, obj) -> str | None:
        return media_url(obj.default_og_image, self.context.get("request")) if obj.default_og_image else None


class PageSEOSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = PageSEO
        fields = ("page", "title", "description", "image")

    @extend_schema_field(NULLABLE_URL)
    def get_image(self, obj) -> str | None:
        return media_url(obj.og_image, self.context.get("request")) if obj.og_image else None
