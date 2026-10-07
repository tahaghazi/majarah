from django.conf import settings
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .renditions import rendition_name, rendition_widths
from .schema import SEOSchemaSerializer


def media_url(file, request=None) -> str | None:
    """
    Absolute public URL for a stored file.

    Remote storages (S3 etc.) already return absolute URLs. For local storage
    we prefer PUBLIC_MEDIA_BASE_URL so server-side calls made over an internal
    hostname still produce URLs the visitor's browser can reach.
    """
    if not file:
        return None
    url = file.url
    if url.startswith(("http://", "https://")):
        return url
    base = getattr(settings, "PUBLIC_MEDIA_BASE_URL", "")
    if base:
        return base.rstrip("/") + url
    if request is not None:
        return request.build_absolute_uri(url)
    return url


def image_payload(file, *, width=None, height=None, alt="", request=None) -> dict | None:
    """
    ``{url, width, height, alt, srcset}`` for an image.

    ``srcset`` lists the WebP renditions (see ``core.renditions``) plus the
    original when it is not much larger, so browsers never fetch a huge
    original on large screens. Width/height let the page reserve space (no CLS).
    """
    if not file:
        return None
    widths = rendition_widths(width)
    srcset = [{"url": media_url(_RenditionFile(file, w), request), "width": w} for w in widths]
    if width and (not widths or width <= widths[-1] * 1.5):
        srcset.append({"url": media_url(file, request), "width": width})
    return {
        "url": media_url(file, request),
        "width": width,
        "height": height,
        "alt": alt or "",
        "srcset": srcset,
    }


class _RenditionFile:
    """Minimal stand-in exposing ``.url`` for a rendition of a stored file."""

    def __init__(self, file, width: int):
        self.url = file.storage.url(rendition_name(file.name, width))

    def __bool__(self):
        return True


class ImageSerializerField(serializers.Field):
    """Serialises an image field with ``image_payload`` (url, size, alt, srcset)."""

    def __init__(self, width_field=None, height_field=None, alt_source=None, **kwargs):
        kwargs["read_only"] = True
        kwargs.setdefault("source", "*")
        self.image_field = None
        self.width_field = width_field
        self.height_field = height_field
        self.alt_source = alt_source
        super().__init__(**kwargs)

    def bind(self, field_name, parent):
        self.image_field = self.image_field or field_name
        super().bind(field_name, parent)

    def to_representation(self, instance):
        return image_payload(
            getattr(instance, self.image_field, None),
            width=getattr(instance, self.width_field, None) if self.width_field else None,
            height=getattr(instance, self.height_field, None) if self.height_field else None,
            alt=getattr(instance, self.alt_source, "") if self.alt_source else "",
            request=self.context.get("request"),
        )


def text_lines(value: str | None) -> list[str]:
    """Split an editor-entered multi-line text field into a clean list."""
    if not value:
        return []
    return [line.strip(" •-\t") for line in value.splitlines() if line.strip(" •-\t")]


def paragraphs(value: str | None) -> list[str]:
    """Split long-form text into paragraphs on blank lines."""
    if not value:
        return []
    blocks = [b.strip() for b in value.replace("\r\n", "\n").split("\n\n")]
    return [b for b in blocks if b]


class SEOSerializerMixin(serializers.Serializer):
    seo = serializers.SerializerMethodField()

    @extend_schema_field(SEOSchemaSerializer)
    def get_seo(self, obj) -> dict:
        request = self.context.get("request")
        return {
            "title": obj.seo_title or None,
            "description": obj.seo_description or None,
            "image": media_url(obj.og_image, request) if obj.og_image else None,
        }
