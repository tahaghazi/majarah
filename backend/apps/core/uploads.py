"""Upload path generation. User-supplied filenames are never trusted or kept."""

import os
import uuid

from django.utils import timezone
from django.utils.deconstruct import deconstructible

SAFE_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "avif", "svg", "pdf", "docx", "xlsx", "mp4", "webm"}


@deconstructible
class UploadTo:
    """
    Store files as ``<prefix>/<yyyy>/<mm>/<uuid4>.<ext>``.

    The original filename is discarded; only a whitelisted, lower-cased
    extension survives (content type is verified separately by validators).
    """

    def __init__(self, prefix: str):
        self.prefix = prefix.strip("/")

    def __call__(self, instance, filename: str) -> str:
        ext = os.path.splitext(filename)[1].lower().lstrip(".")
        if ext not in SAFE_EXTENSIONS:
            ext = "bin"
        if ext == "jpeg":
            ext = "jpg"
        now = timezone.now()
        return f"{self.prefix}/{now:%Y}/{now:%m}/{uuid.uuid4().hex}.{ext}"

    def __eq__(self, other):
        return isinstance(other, UploadTo) and other.prefix == self.prefix
