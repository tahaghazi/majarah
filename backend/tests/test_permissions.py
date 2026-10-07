import pytest
from django.core.files.base import ContentFile
from django.urls import reverse

from apps.contact.models import ContactRequest
from apps.services.models import Service

from .factories import PDF_BYTES, ContactRequestFactory, ProjectFactory, ServiceFactory, TestimonialFactory

pytestmark = pytest.mark.django_db

V1 = "/api/v1"


class TestReadOnlyContent:
    @pytest.fixture
    def content(self):
        service = ServiceFactory(title_en="Roads")
        project = ProjectFactory(title_en="Tower")
        testimonial = TestimonialFactory()
        return service, project, testimonial

    @pytest.mark.parametrize(
        "path",
        [
            "/services/",
            "/projects/",
            "/project-categories/",
            "/testimonials/",
            "/site/",
            "/pages/home/",
            "/company/",
            "/sitemap/",
            "/health/",
            "/contact/token/",
        ],
    )
    @pytest.mark.parametrize("method", ["post", "put", "patch", "delete"])
    def test_write_methods_rejected_on_collections(self, api, content, path, method):
        response = getattr(api, method)(f"{V1}{path}", {"title": "hacked"}, format="json")
        assert response.status_code == 405
        assert response.json()["error"]["code"] == "method_not_allowed"

    @pytest.mark.parametrize("method", ["put", "patch", "delete"])
    def test_write_methods_rejected_on_details(self, api, content, method):
        service, project, testimonial = content
        for path in (f"/services/{service.slug}/", f"/projects/{project.slug}/", f"/testimonials/{testimonial.pk}/"):
            response = getattr(api, method)(f"{V1}{path}", {"title": "hacked"}, format="json")
            assert response.status_code == 405, path
        service.refresh_from_db()
        assert service.title_en == "Roads"
        assert Service.objects.count() == 1

    def test_staff_session_cannot_write_either(self, api, content, superuser):
        api.force_login(superuser)
        service = content[0]
        assert api.delete(f"{V1}/services/{service.slug}/").status_code == 405
        assert Service.objects.filter(pk=service.pk).exists()


class TestAttachmentDownload:
    @pytest.fixture
    def enquiry(self):
        obj = ContactRequestFactory()
        obj.attachment.save("x.pdf", ContentFile(PDF_BYTES), save=True)
        return obj

    def _url(self, obj):
        return reverse("contact-attachment", args=[obj.pk])

    def test_anonymous_redirected_to_login(self, client, enquiry):
        response = client.get(self._url(enquiry))
        assert response.status_code == 302
        assert reverse("admin:login") in response["Location"]

    def test_non_staff_user_redirected(self, client, enquiry, django_user_model):
        user = django_user_model.objects.create_user("visitor", password="pass-word-123")
        client.force_login(user)
        response = client.get(self._url(enquiry))
        assert response.status_code == 302
        assert reverse("admin:login") in response["Location"]

    def test_staff_gets_file(self, admin_client_logged, enquiry):
        response = admin_client_logged.get(self._url(enquiry))
        assert response.status_code == 200
        assert b"".join(response.streaming_content) == PDF_BYTES
        disposition = response["Content-Disposition"]
        assert disposition.startswith("attachment;")
        assert f"contact-{enquiry.pk}-attachment.pdf" in disposition

    def test_missing_attachment_404(self, admin_client_logged):
        obj = ContactRequestFactory()
        assert admin_client_logged.get(self._url(obj)).status_code == 404

    def test_attachment_not_served_from_media_url(self, client, enquiry, settings):
        assert not enquiry.attachment.url.startswith(settings.MEDIA_URL)
        assert client.get(f"{settings.MEDIA_URL}{enquiry.attachment.name}").status_code == 404

    def test_unknown_request_404(self, admin_client_logged):
        assert ContactRequest.objects.count() == 0
        assert admin_client_logged.get(reverse("contact-attachment", args=[999])).status_code == 404
