"""The demo content command: fills the site, keeps everything flagged, and clears cleanly."""

import pytest
from django.core.management import call_command

from apps.company.models import CompanyProfile, Statistic, TeamMember
from apps.projects.models import Project
from apps.services.models import Service
from apps.testimonials.models import Testimonial
from apps.website.models import SiteSettings

pytestmark = pytest.mark.django_db


@pytest.fixture
def demo():
    call_command("seed_demo_content", verbosity=0)


def test_everything_demo_is_flagged(demo):
    assert Project.objects.filter(slug__startswith="demo-").count() == 8
    assert not Project.objects.filter(is_placeholder=False).exists()
    assert not Testimonial.objects.filter(is_placeholder=False).exists()
    assert not TeamMember.objects.filter(is_placeholder=False).exists()
    assert Statistic.objects.filter(value__gt=0, is_placeholder=False).count() == 0
    assert CompanyProfile.load().is_placeholder


def test_demo_contacts_use_reserved_values(demo):
    c = CompanyProfile.load()
    assert c.email.endswith("@example.com")
    assert c.phone.replace(" ", "").endswith("0000000")


def test_fills_services_and_keeps_editor_text():
    call_command("seed_content", verbosity=0)
    svc = Service.objects.get(slug="general-contracting")
    svc.description_en = "Our own approved wording."
    svc.save()
    call_command("seed_demo_content", verbosity=0)
    svc.refresh_from_db()
    assert svc.description_en == "Our own approved wording."
    assert "نص مؤقت" not in svc.description_ar
    assert svc.scope_ar.count("\n") >= 3


def test_all_demo_content_disappears_at_launch(demo, api):
    s = SiteSettings.load()
    s.preview_placeholders = False
    s.save()
    home = api.get("/api/v1/pages/home/").json()
    assert home["projects"] == [] and home["testimonials"] == [] and home["statistics"] == []
    assert api.get("/api/v1/projects/").json()["count"] == 0


def test_idempotent_and_clear(demo):
    call_command("seed_demo_content", verbosity=0)
    assert Project.objects.filter(slug__startswith="demo-").count() == 8
    call_command("seed_demo_content", clear=True, verbosity=0)
    assert not Project.objects.filter(slug__startswith="demo-").exists()
    assert not Testimonial.objects.exists()
    assert not TeamMember.objects.exists()
    c = CompanyProfile.load()
    assert c.email == "" and c.phone == ""
