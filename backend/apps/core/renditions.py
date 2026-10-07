"""
Responsive image renditions.

When an image is uploaded, Django generates WebP copies at a fixed set of
widths next to the original (``<name>__w960.webp``). The API advertises them
as a ``srcset`` so browsers download only the size they need.

Doing this in the backend (rather than an on-the-fly resizer in the Node
server) keeps the frontend free of native image dependencies, and works
unchanged with any storage backend or CDN because renditions are ordinary
files in the configured storage.
"""

import io
import logging
import os

from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

RENDITION_WIDTHS = (480, 960, 1440, 2048, 2880)
WEBP_QUALITY = 80


def rendition_name(name: str, width: int) -> str:
    base, _ext = os.path.splitext(name)
    return f"{base}__w{width}.webp"


def rendition_widths(original_width: int | None) -> list[int]:
    """Widths worth generating for an image of the given intrinsic width."""
    if not original_width:
        return []
    return [w for w in RENDITION_WIDTHS if w < original_width]


def generate_renditions(field_file, *, force: bool = False) -> list[int]:
    """Create missing WebP renditions for ``field_file``. Returns widths written."""
    if not field_file or not field_file.name:
        return []
    storage = field_file.storage
    try:
        with storage.open(field_file.name, "rb") as fh, Image.open(fh) as img:
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
            written = []
            for width in rendition_widths(img.width):
                target = rendition_name(field_file.name, width)
                if storage.exists(target):
                    if not force:
                        continue
                    storage.delete(target)
                copy = img.copy()
                copy.thumbnail((width, width * 10), Image.LANCZOS)
                buf = io.BytesIO()
                copy.save(buf, "WEBP", quality=WEBP_QUALITY, method=4)
                storage.save(target, ContentFile(buf.getvalue()))
                written.append(width)
            return written
    except Exception:  # never break a content save because of a rendition
        logger.exception("Could not generate renditions for %s", field_file.name)
        return []


def rendition_fields(model) -> list[models.ImageField]:
    """Image fields that record their dimensions — those get renditions."""
    return [f for f in model._meta.get_fields() if isinstance(f, models.ImageField) and f.width_field]


def ensure_renditions(instance) -> None:
    for field in rendition_fields(type(instance)):
        file = getattr(instance, field.name)
        if not file:
            continue
        width = getattr(instance, field.width_field, None)
        if width is None:
            try:
                width = file.width  # reads the image header
            except Exception:
                continue
        widths = rendition_widths(width)
        if file and widths and not file.storage.exists(rendition_name(file.name, widths[0])):
            generate_renditions(file)


def _on_save(sender, instance, raw=False, **kwargs):
    if not raw:
        ensure_renditions(instance)


def connect_signals():
    from django.apps import apps
    from django.db.models.signals import post_save

    for model in apps.get_models():
        if model._meta.app_label.startswith("django") or not rendition_fields(model):
            continue
        post_save.connect(_on_save, sender=model, dispatch_uid=f"renditions-{model._meta.label_lower}")
