import os
import time
from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings as django_settings
from django.core import mail
from django.core.files.storage import storages
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.contact import spam
from apps.contact.models import ContactRequest

from .factories import PDF_BYTES, ServiceFactory, office_zip_bytes

pytestmark = pytest.mark.django_db

URL = "/api/v1/contact/"
TOKEN_URL = "/api/v1/contact/token/"


@pytest.fixture
def payload(make_token):
    def _payload(**overrides):
        data = {
            "kind": "quote",
            "name": "Ahmed Ali",
            "phone": "+966 50 123 4567",
            "email": "ahmed@example.test",
            "company": "ACME",
            "message": "We need a quote for a two-storey villa.",
            "source_page": "/ar/contact",
            "token": make_token(),
            "website": "",
        }
        data.update(overrides)
        return {k: v for k, v in data.items() if v is not None}

    return _payload


def _fields(response):
    assert response.status_code == 400, response.content
    error = response.json()["error"]
    assert error["status"] == 400
    assert error["code"] == "validation_error"
    return error["fields"]


class TestToken:
    def test_token_endpoint(self, api):
        response = api.get(TOKEN_URL)
        assert response.status_code == 200
        assert response["Cache-Control"] == "no-store"
        spam_data = response.json()
        assert set(spam_data) == {"token"} and spam_data["token"]

    def test_missing_token_rejected(self, api, payload):
        response = api.post(URL, payload(token=None), format="json")
        assert "token" in _fields(response)
        assert ContactRequest.objects.count() == 0

    def test_blank_token_rejected(self, api, payload):
        assert "token" in _fields(api.post(URL, payload(token=""), format="json"))

    def test_forged_token_rejected(self, api, payload):
        assert "token" in _fields(api.post(URL, payload(token="abc:def"), format="json"))

    def test_too_fast_token_rejected(self, api, payload):
        """A token fetched and submitted within MIN_SECONDS is refused; waiting makes it valid."""
        now = time.time()
        with mock.patch.object(spam.time, "time", return_value=now):
            token = api.get(TOKEN_URL).json()["token"]
        with mock.patch("apps.contact.spam.time") as fake_time:
            fake_time.time.return_value = now + spam.MIN_SECONDS - 1
            response = api.post(f"{URL}?lang=en", payload(token=token), format="json")
        fields = _fields(response)
        assert "quickly" in fields["token"][0]
        assert ContactRequest.objects.count() == 0

        with mock.patch("apps.contact.spam.time") as fake_time:
            fake_time.time.return_value = now + spam.MIN_SECONDS + 1
            response = api.post(URL, payload(token=token), format="json")
        assert response.status_code == 201

    def test_expired_token_rejected(self, api, payload):
        issued_at = time.time() - spam.MAX_AGE - 60
        with (
            mock.patch("django.core.signing.time") as signing_time,
            mock.patch.object(spam.time, "time", return_value=issued_at),
        ):
            signing_time.time.return_value = issued_at
            token = spam.issue_token()
        fields = _fields(api.post(f"{URL}?lang=en", payload(token=token), format="json"))
        assert "expired" in fields["token"][0]


class TestSubmission:
    def test_valid_submission(self, api, payload):
        service = ServiceFactory(title_en="Roads")
        response = api.post(f"{URL}?lang=en", payload(service="roads"), format="json", HTTP_USER_AGENT="pytest-agent")
        assert response.status_code == 201
        assert response.json() == {"status": "received"}  # no ids or echoed data

        obj = ContactRequest.objects.get()
        assert obj.status == ContactRequest.Status.NEW
        assert obj.kind == "quote"
        assert obj.service == service
        assert obj.name == "Ahmed Ali"
        assert obj.language == "en"
        assert obj.ip_address == "127.0.0.1"
        assert obj.user_agent == "pytest-agent"
        assert obj.source_page == "/ar/contact"

        assert len(mail.outbox) == 1
        email = mail.outbox[0]
        assert email.to == ["office@example.test"]
        assert "Ahmed Ali" in email.subject
        assert "+966 50 123 4567" in email.body
        assert f"/contact/contactrequest/{obj.pk}/change/" in email.body

    def test_minimal_submission_defaults_to_general(self, api, payload):
        response = api.post(URL, payload(kind=None, email=None, company=None, source_page=None), format="json")
        assert response.status_code == 201
        assert ContactRequest.objects.get().kind == "general"

    def test_no_email_when_no_recipients(self, api, payload, settings):
        settings.CONTACT_NOTIFY_EMAILS = []
        assert api.post(URL, payload(), format="json").status_code == 201
        assert mail.outbox == []

    def test_honeypot_stored_as_spam_without_email(self, api, payload):
        response = api.post(URL, payload(website="http://spam.example"), format="json")
        assert response.status_code == 201
        assert response.json() == {"status": "received"}
        assert ContactRequest.objects.get().status == ContactRequest.Status.SPAM
        assert mail.outbox == []

    def test_link_heavy_message_flagged_as_spam(self, api, payload):
        message = " ".join(f"https://spam{i}.example" for i in range(spam.MAX_LINKS + 1))
        assert api.post(URL, payload(message=message), format="json").status_code == 201
        assert ContactRequest.objects.get().status == ContactRequest.Status.SPAM
        assert mail.outbox == []

    @pytest.mark.parametrize("phone", ["abc", "12", "+966-abc-1234", "1" * 25])
    def test_invalid_phone(self, api, payload, phone):
        assert set(_fields(api.post(URL, payload(phone=phone), format="json"))) == {"phone"}

    def test_short_message_and_name(self, api, payload):
        fields = _fields(api.post(URL, payload(kind="general", message="  hi       ", name=" A "), format="json"))
        assert set(fields) == {"message", "name"}
        assert all(isinstance(m, str) for m in fields["message"])

    def test_required_fields(self, api, make_token):
        fields = _fields(api.post(URL, {"token": make_token()}, format="json"))
        assert {"name", "phone", "message"} <= set(fields)

    def test_quote_request_without_message_is_accepted(self, api, payload):
        """The homepage quick-quote form sends only name, phone and service."""
        ServiceFactory(title_en="Roads", slug="roads")
        data = payload(service="roads")
        data.pop("message")
        response = api.post(URL, data, format="json")
        assert response.status_code == 201
        obj = ContactRequest.objects.get()
        assert obj.kind == "quote" and obj.message == "" and obj.service.slug == "roads"

    def test_general_enquiry_still_requires_message(self, api, payload):
        data = payload(kind="general")
        data.pop("message")
        assert "message" in _fields(api.post(URL, data, format="json"))

    def test_invalid_email_kind_and_service(self, api, payload):
        ServiceFactory(title_en="Hidden", is_active=False)
        fields = _fields(api.post(URL, payload(email="nope", kind="bogus", service="hidden"), format="json"))
        assert {"email", "kind", "service"} <= set(fields)

    def test_status_cannot_be_set_by_client(self, api, payload):
        response = api.post(URL, payload(status="closed", internal_notes="x", ip_address="1.2.3.4"), format="json")
        assert response.status_code == 201
        obj = ContactRequest.objects.get()
        assert obj.status == "new" and obj.internal_notes == "" and obj.ip_address == "127.0.0.1"

    def test_get_not_allowed(self, api):
        response = api.get(URL)
        assert response.status_code == 405
        assert response.json()["error"]["code"] == "method_not_allowed"


class TestAttachment:
    def test_valid_pdf_stored_privately(self, api, payload):
        upload = SimpleUploadedFile("My Secret Plan.pdf", PDF_BYTES, content_type="application/pdf")
        response = api.post(URL, payload(attachment=upload), format="multipart")
        assert response.status_code == 201, response.content

        obj = ContactRequest.objects.get()
        assert obj.attachment
        assert obj.attachment.storage is storages["private"]
        assert "Secret" not in obj.attachment.name
        assert obj.attachment.name.startswith("contact/") and obj.attachment.name.endswith(".pdf")

        stored = Path(obj.attachment.path).resolve()
        media_root = Path(django_settings.MEDIA_ROOT).resolve()
        assert stored.is_file()
        assert media_root not in stored.parents
        assert stored.read_bytes() == PDF_BYTES
        assert not any(files for _root, _dirs, files in os.walk(media_root / "contact"))
        assert "Attachment: yes" in mail.outbox[0].body

    def test_valid_docx_accepted(self, api, payload):
        upload = SimpleUploadedFile("brief.docx", office_zip_bytes("docx"))
        assert api.post(URL, payload(attachment=upload), format="multipart").status_code == 201

    @pytest.mark.parametrize(
        "data",
        [b"text pretending to be a pdf", b"MZ\x90\x00" + b"\x00" * 60, b"<html><script>x</script></html>"],
        ids=["text", "exe", "html"],
    )
    def test_fake_attachment_rejected(self, api, payload, data):
        upload = SimpleUploadedFile("quote.pdf", data, content_type="application/pdf")
        fields = _fields(api.post(URL, payload(attachment=upload), format="multipart"))
        assert set(fields) == {"attachment"}
        assert ContactRequest.objects.count() == 0
        assert mail.outbox == []

    def test_oversized_attachment_rejected(self, api, payload, settings):
        settings.CONTACT_ATTACHMENT_MAX_BYTES = 20
        upload = SimpleUploadedFile("quote.pdf", PDF_BYTES)
        assert set(_fields(api.post(URL, payload(attachment=upload), format="multipart"))) == {"attachment"}


class TestThrottle:
    def test_rate_limited_after_five_per_hour(self, api, payload):
        for _ in range(5):
            assert api.post(URL, payload(), format="json").status_code == 201
        response = api.post(URL, payload(), format="json")
        assert response.status_code == 429
        error = response.json()["error"]
        assert error["code"] == "throttled"
        assert error["status"] == 429
        assert error["retry_after"] > 0
        assert ContactRequest.objects.count() == 5

    def test_invalid_submissions_also_count(self, api, payload):
        for _ in range(5):
            api.post(URL, payload(token=None), format="json")
        assert api.post(URL, payload(), format="json").status_code == 429

    def test_throttle_is_per_ip(self, api, payload):
        for _ in range(5):
            api.post(URL, payload(), format="json")
        assert api.post(URL, payload(), format="json").status_code == 429
        assert api.post(URL, payload(), format="json", REMOTE_ADDR="10.0.0.9").status_code == 201
