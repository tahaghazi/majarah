import io

import pytest
from django.core.management import CommandError, call_command

from apps.company.models import CompanyProfile, Highlight, ProcessStep, Statistic
from apps.projects.models import Project, ProjectCategory, ProjectImage
from apps.services.models import Service
from apps.testimonials import models as testimonial_models
from apps.website.models import PageSEO, SiteSettings

pytestmark = pytest.mark.django_db

SEEDED = (Service, Highlight, ProcessStep, Statistic, ProjectCategory)


def _counts():
    return {m.__name__: m.objects.count() for m in (*SEEDED, CompanyProfile, SiteSettings, PageSEO)}


def _seed():
    call_command("seed_content", stdout=io.StringIO())


class TestSeedContent:
    def test_creates_flagged_placeholder_content(self):
        _seed()
        for model in SEEDED:
            assert model.objects.exists(), model
            assert not model.objects.filter(is_placeholder=False).exists(), model
        company = CompanyProfile.load()
        assert company.is_placeholder is True
        assert company.name_ar == "خطوط المجرة للمقاولات"
        assert company.name_en == "Al-Majarah Lines Contracting"
        assert PageSEO.objects.count() == len(PageSEO.Page.values)
        assert Highlight.objects.filter(kind="value").exists()
        assert Highlight.objects.filter(kind="advantage").exists()

    def test_invents_no_facts(self):
        _seed()
        assert Project.objects.count() == 0
        assert testimonial_models.Testimonial.objects.count() == 0
        assert set(Statistic.objects.values_list("value", flat=True)) == {0}
        company = CompanyProfile.load()
        assert (company.phone, company.email, company.vat_number, company.founded_year) == ("", "", "", None)

    def test_slugs_are_english(self):
        _seed()
        assert Service.objects.filter(slug="general-contracting").exists()
        assert ProjectCategory.objects.filter(slug="residential").exists()

    def test_idempotent(self):
        _seed()
        before = _counts()
        _seed()
        assert _counts() == before

    def test_does_not_overwrite_edited_content(self):
        _seed()
        company = CompanyProfile.load()
        company.name_ar = "اسم معدل"
        company.save()
        service = Service.objects.first()
        service.title_ar = "خدمة معدلة"
        service.save()
        _seed()
        assert CompanyProfile.load().name_ar == "اسم معدل"
        service.refresh_from_db()
        assert service.title_ar == "خدمة معدلة"

    def test_seeded_content_hidden_when_preview_off(self, api):
        _seed()
        assert len(api.get("/api/v1/services/").json()) == Service.objects.count()
        settings_obj = SiteSettings.load()
        settings_obj.preview_placeholders = False
        settings_obj.save()
        assert api.get("/api/v1/services/").json() == []


class TestSeedDemoProjects:
    def test_refuses_when_debug_off(self, settings):
        settings.DEBUG = False
        with pytest.raises(CommandError):
            call_command("seed_demo_projects", stdout=io.StringIO())
        assert Project.objects.count() == 0

    def test_creates_and_clears_sample_projects_in_debug(self, settings):
        settings.DEBUG = True
        _seed()
        call_command("seed_demo_projects", "--count", "1", stdout=io.StringIO())
        project = Project.objects.get()
        assert project.is_placeholder is True
        assert project.title_en.startswith("[SAMPLE]")
        assert project.cover_width == 1600
        assert ProjectImage.objects.filter(project=project).count() == 4

        call_command("seed_demo_projects", "--count", "1", stdout=io.StringIO())
        assert Project.objects.count() == 1  # idempotent

        call_command("seed_demo_projects", "--clear", stdout=io.StringIO())
        assert Project.objects.count() == 0
