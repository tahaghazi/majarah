import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.core.validators import sniff_document_type, validate_attachment, validate_image_upload
from apps.services.models import Service

from .factories import PDF_BYTES, image_bytes, office_zip_bytes, uploaded_image


def _codes(exc_info):
    return {e.code for e in exc_info.value.error_list}


class TestImageUpload:
    @pytest.mark.parametrize(
        ("fmt", "name", "ctype"),
        [("PNG", "a.png", "image/png"), ("JPEG", "a.jpg", "image/jpeg"), ("WEBP", "a.webp", "image/webp")],
    )
    def test_real_images_accepted(self, fmt, name, ctype):
        validate_image_upload(uploaded_image(name, fmt, ctype))

    def test_text_renamed_to_jpg_rejected(self):
        fake = SimpleUploadedFile("photo.jpg", b"just some text, not a jpeg", content_type="image/jpeg")
        with pytest.raises(ValidationError) as exc:
            validate_image_upload(fake)
        assert _codes(exc) == {"invalid_image"}

    def test_html_renamed_to_png_rejected(self):
        fake = SimpleUploadedFile("x.png", b"<html><script>alert(1)</script></html>", content_type="image/png")
        with pytest.raises(ValidationError):
            validate_image_upload(fake)

    def test_disallowed_real_image_format_rejected(self):
        with pytest.raises(ValidationError) as exc:
            validate_image_upload(uploaded_image("a.gif", "GIF", "image/gif"))
        assert _codes(exc) == {"invalid_image"}

    def test_truncated_image_rejected(self):
        data = image_bytes("PNG", size=(50, 50))[:40]
        with pytest.raises(ValidationError):
            validate_image_upload(SimpleUploadedFile("t.png", data, content_type="image/png"))

    def test_oversized_rejected(self, settings):
        settings.IMAGE_UPLOAD_MAX_BYTES = 50
        with pytest.raises(ValidationError) as exc:
            validate_image_upload(uploaded_image(size=(200, 200)))
        assert _codes(exc) == {"file_too_large"}

    def test_file_position_restored(self):
        upload = uploaded_image()
        validate_image_upload(upload)
        assert upload.tell() == 0
        assert upload.read(8) == b"\x89PNG\r\n\x1a\n"

    @pytest.mark.django_db
    def test_model_full_clean_rejects_fake_image(self):
        service = Service(title_ar="خدمة", short_description_ar="وصف", slug="s")
        service.cover_image = SimpleUploadedFile("c.jpg", b"not an image", content_type="image/jpeg")
        with pytest.raises(ValidationError) as exc:
            service.full_clean()
        assert "cover_image" in exc.value.message_dict


class TestAttachment:
    @pytest.mark.parametrize(
        ("name", "data", "kind"),
        [
            ("quote.pdf", PDF_BYTES, "pdf"),
            ("brief.docx", office_zip_bytes("docx"), "docx"),
            ("boq.xlsx", office_zip_bytes("xlsx"), "xlsx"),
            ("site.jpg", image_bytes("JPEG"), "jpg"),
            ("site.png", image_bytes("PNG"), "png"),
        ],
    )
    def test_supported_documents_accepted(self, name, data, kind):
        upload = SimpleUploadedFile(name, data)
        assert sniff_document_type(upload) == kind
        validate_attachment(upload)

    def test_type_detected_from_content_not_name(self):
        # A real PDF with a misleading name is still recognised as a PDF.
        assert sniff_document_type(SimpleUploadedFile("photo.png", PDF_BYTES)) == "pdf"

    @pytest.mark.parametrize(
        "data",
        [
            b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff" + b"\x00" * 64,  # Windows executable
            b"\x7fELF\x02\x01\x01" + b"\x00" * 64,  # Linux executable
            b"<!DOCTYPE html><html><body><script>alert(1)</script></body></html>",
            b"#!/bin/sh\nrm -rf /\n",
            office_zip_bytes("plain"),  # arbitrary zip
            b"PK\x03\x04 corrupted zip",
            b"",
        ],
        ids=["exe", "elf", "html", "script", "zip", "badzip", "empty"],
    )
    def test_disguised_as_pdf_rejected(self, data):
        with pytest.raises(ValidationError) as exc:
            validate_attachment(SimpleUploadedFile("document.pdf", data, content_type="application/pdf"))
        assert _codes(exc) == {"invalid_attachment"}

    def test_oversized_attachment_rejected(self, settings):
        settings.CONTACT_ATTACHMENT_MAX_BYTES = 10
        with pytest.raises(ValidationError) as exc:
            validate_attachment(SimpleUploadedFile("q.pdf", PDF_BYTES))
        assert _codes(exc) == {"file_too_large"}

    def test_none_is_ignored(self):
        validate_attachment(None)
