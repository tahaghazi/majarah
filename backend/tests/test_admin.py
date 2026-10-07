import pytest
from django.contrib import admin
from django.contrib.auth.models import Group
from django.core.files.base import ContentFile
from django.urls import reverse

from apps.company.models import CompanyProfile
from apps.core.models import SingletonModel
from apps.website.models import SiteSettings

from . import factories as f

pytestmark = pytest.mark.django_db


def _make_instance(model, superuser):
    """One saved instance of every registered model (with related data where useful)."""
    label = model._meta.label
    if issubclass(model, SingletonModel):
        obj = model.load()
        if model is CompanyProfile:
            f.WorkingHoursFactory(company=obj)
            f.SocialLinkFactory(company=obj)
        return obj
    builders = {
        "users.User": lambda: superuser,
        "auth.Group": lambda: Group.objects.create(name="Editors"),
        "company.Highlight": f.HighlightFactory,
        "company.ProcessStep": f.ProcessStepFactory,
        "company.Statistic": f.StatisticFactory,
        "company.TeamMember": f.TeamMemberFactory,
        "company.Certification": f.CertificationFactory,
        "services.Service": f.ServiceFactory,
        "projects.ProjectCategory": f.ProjectCategoryFactory,
        "projects.Project": lambda: f.ProjectImageFactory().project,
        "testimonials.Testimonial": f.TestimonialFactory,
        "website.PageSEO": f.PageSEOFactory,
        "contact.ContactRequest": _contact_with_attachment,
    }
    assert label in builders, f"add a builder for newly registered model {label}"
    return builders[label]()


def _contact_with_attachment():
    obj = f.ContactRequestFactory(service=f.ServiceFactory())
    obj.attachment.save("a.pdf", ContentFile(f.PDF_BYTES), save=True)
    return obj


REGISTERED = sorted(admin.site._registry, key=lambda m: m._meta.label)
NON_SINGLETONS = [m for m in REGISTERED if not issubclass(m, SingletonModel)]


def _url(model, view, *args):
    return reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_{view}", args=args)


@pytest.mark.parametrize("model", REGISTERED, ids=lambda m: m._meta.label)
def test_changelist_and_change_pages_load(admin_client_logged, superuser, model):
    obj = _make_instance(model, superuser)

    changelist = admin_client_logged.get(_url(model, "changelist"))
    if issubclass(model, SingletonModel):
        assert changelist.status_code == 302
        assert changelist["Location"] == _url(model, "change", 1)
    else:
        assert changelist.status_code == 200

    change = admin_client_logged.get(_url(model, "change", obj.pk))
    assert change.status_code == 200


@pytest.mark.parametrize("model", NON_SINGLETONS, ids=lambda m: m._meta.label)
def test_changelist_search_does_not_crash(admin_client_logged, superuser, model):
    _make_instance(model, superuser)
    response = admin_client_logged.get(_url(model, "changelist"), {"q": "x"})
    assert response.status_code == 200


@pytest.mark.parametrize(
    "model",
    [m for m in NON_SINGLETONS if m._meta.label != "contact.ContactRequest"],
    ids=lambda m: m._meta.label,
)
def test_add_pages_load(admin_client_logged, model):
    assert admin_client_logged.get(_url(model, "add")).status_code == 200


def test_every_registered_model_has_a_builder(superuser):
    for model in REGISTERED:
        _make_instance(model, superuser)


class TestSingletonAdmin:
    @pytest.mark.parametrize("model", [CompanyProfile, SiteSettings])
    def test_changelist_redirects_and_creates_row(self, admin_client_logged, model):
        assert not model.objects.exists()
        response = admin_client_logged.get(_url(model, "changelist"))
        assert response.status_code == 302
        assert response["Location"] == _url(model, "change", 1)
        assert model.objects.count() == 1
        assert admin_client_logged.get(response["Location"]).status_code == 200

    @pytest.mark.parametrize("model", [CompanyProfile, SiteSettings])
    def test_no_add_or_delete_once_row_exists(self, admin_client_logged, model):
        model.load()
        assert admin_client_logged.get(_url(model, "add")).status_code == 403
        assert admin_client_logged.get(_url(model, "delete", 1)).status_code == 403


class TestContactAdmin:
    def test_cannot_add_contact_requests(self, admin_client_logged):
        assert admin_client_logged.get(reverse("admin:contact_contactrequest_add")).status_code == 403

    def test_change_page_links_to_secure_download(self, admin_client_logged):
        obj = _contact_with_attachment()
        response = admin_client_logged.get(reverse("admin:contact_contactrequest_change", args=[obj.pk]))
        assert reverse("contact-attachment", args=[obj.pk]).encode() in response.content
        assert obj.attachment.name.encode() not in response.content

    def test_mark_spam_action(self, admin_client_logged):
        obj = f.ContactRequestFactory()
        response = admin_client_logged.post(
            reverse("admin:contact_contactrequest_changelist"),
            {"action": "mark_spam", "_selected_action": [obj.pk]},
        )
        assert response.status_code == 302
        obj.refresh_from_db()
        assert obj.status == "spam"


def test_publishable_actions(admin_client_logged):
    service = f.ServiceFactory(is_placeholder=True, is_active=False)
    url = reverse("admin:services_service_changelist")
    for action in ("publish", "mark_as_real"):
        admin_client_logged.post(url, {"action": action, "_selected_action": [service.pk]})
    service.refresh_from_db()
    assert service.is_active is True and service.is_placeholder is False


def test_anonymous_cannot_open_admin(client):
    response = client.get(reverse("admin:services_service_changelist"))
    assert response.status_code == 302
    assert reverse("admin:login") in response["Location"]
