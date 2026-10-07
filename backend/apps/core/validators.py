"""
File validation based on actual file content, never on the client's filename
or declared Content-Type header (both are attacker-controlled).
"""

import zipfile

from django.conf import settings
from django.core.exceptions import ValidationError
from django.template.defaultfilters import filesizeformat
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_PIXELS = 60_000_000  # guards against decompression bombs


def _check_size(file, limit: int):
    if file.size > limit:
        raise ValidationError(
            _("File is too large (%(size)s). Maximum allowed size is %(limit)s."),
            code="file_too_large",
            params={"size": filesizeformat(file.size), "limit": filesizeformat(limit)},
        )


def _read_head(file, length: int = 16) -> bytes:
    pos = file.tell() if hasattr(file, "tell") else 0
    file.seek(0)
    head = file.read(length)
    file.seek(pos)
    return head


def sniff_image_format(file) -> str | None:
    """Return the Pillow format name if the content is a real, intact image."""
    try:
        file.seek(0)
        with Image.open(file) as img:
            fmt = img.format
            if img.width * img.height > MAX_IMAGE_PIXELS:
                return None
            img.verify()
        return fmt
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return None
    finally:
        file.seek(0)


def validate_image_upload(file):
    if file is None or not getattr(file, "size", None):
        return
    # Already-stored files (e.g. re-saving a model) don't need re-validation.
    if getattr(file, "_committed", True) and not hasattr(file, "content_type"):
        return
    _check_size(file, settings.IMAGE_UPLOAD_MAX_BYTES)
    fmt = sniff_image_format(file)
    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise ValidationError(_("Upload a valid JPEG, PNG or WebP image."), code="invalid_image")


def sniff_document_type(file) -> str | None:
    """Identify the small set of document types we accept as contact attachments."""
    head = _read_head(file, 16)
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"PK"):
        try:
            file.seek(0)
            with zipfile.ZipFile(file) as zf:
                names = set(zf.namelist())
            if "[Content_Types].xml" in names:
                if any(n.startswith("word/") for n in names):
                    return "docx"
                if any(n.startswith("xl/") for n in names):
                    return "xlsx"
        except zipfile.BadZipFile:
            return None
        finally:
            file.seek(0)
        return None
    fmt = sniff_image_format(file)
    if fmt in ALLOWED_IMAGE_FORMATS:
        return {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}[fmt]
    return None


ATTACHMENT_TYPES = {"pdf", "docx", "xlsx", "jpg", "png", "webp"}


def validate_attachment(file):
    if file is None:
        return
    _check_size(file, settings.CONTACT_ATTACHMENT_MAX_BYTES)
    if sniff_document_type(file) not in ATTACHMENT_TYPES:
        raise ValidationError(
            _("Unsupported file. Allowed types: PDF, Word (DOCX), Excel (XLSX), JPEG, PNG, WebP."),
            code="invalid_attachment",
        )


VIDEO_MAX_BYTES = 40 * 1024 * 1024


def sniff_video_type(file) -> str | None:
    """MP4 (ISO-BMFF 'ftyp' box) or WebM (EBML header)."""
    head = _read_head(file, 12)
    if len(head) >= 12 and head[4:8] == b"ftyp":
        return "mp4"
    if head.startswith(bytes.fromhex("1a45dfa3")):
        return "webm"
    return None


def validate_video_upload(file):
    if file is None or not getattr(file, "size", None):
        return
    if getattr(file, "_committed", True) and not hasattr(file, "content_type"):
        return
    _check_size(file, VIDEO_MAX_BYTES)
    if sniff_video_type(file) is None:
        raise ValidationError(_("Upload an MP4 or WebM video."), code="invalid_video")
