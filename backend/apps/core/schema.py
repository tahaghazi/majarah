"""
OpenAPI (drf-spectacular) helpers for the custom serializer fields in
``apps.core.serializers``. Imported from ``CoreConfig.ready`` so the extension
is registered before any schema is generated.
"""

from drf_spectacular.extensions import OpenApiSerializerFieldExtension
from drf_spectacular.plumbing import append_meta
from rest_framework import serializers

# A media URL produced by ``media_url()``, or null when no file is set.
NULLABLE_URL = {"type": "string", "format": "uri", "nullable": True}


class ImageSourceSchemaSerializer(serializers.Serializer):
    url = serializers.URLField()
    width = serializers.IntegerField()

    class Meta:
        ref_name = "ImageSource"


class ImageSchemaSerializer(serializers.Serializer):
    """Image URL with intrinsic dimensions (to reserve layout space), alt text and responsive sources."""

    # Schema-only: documents the dict returned by ``image_payload``.

    url = serializers.URLField(help_text="Original upload.")
    width = serializers.IntegerField(allow_null=True, help_text="Intrinsic width in px, when known.")
    height = serializers.IntegerField(allow_null=True, help_text="Intrinsic height in px, when known.")
    alt = serializers.CharField(allow_blank=True)
    srcset = ImageSourceSchemaSerializer(
        many=True, help_text="WebP renditions (ascending width) for <img srcset>. Empty when size is unknown."
    )

    class Meta:
        ref_name = "Image"


class SEOSchemaSerializer(serializers.Serializer):
    """Per-object SEO overrides; null values mean "use the page/site default"."""

    # Schema-only: documents ``SEOSerializerMixin.get_seo``.

    title = serializers.CharField(allow_null=True)
    description = serializers.CharField(allow_null=True)
    image = serializers.URLField(allow_null=True)

    class Meta:
        ref_name = "SEO"


class ImageSerializerFieldExtension(OpenApiSerializerFieldExtension):
    target_class = "apps.core.serializers.ImageSerializerField"

    def map_serializer_field(self, auto_schema, direction):
        component = auto_schema.resolve_serializer(ImageSchemaSerializer, direction)
        return append_meta(component.ref, {"nullable": True})
