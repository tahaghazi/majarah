import re
import uuid

import pytest
from django.core.exceptions import ValidationError

from apps.company.models import CompanyProfile, WorkingHours
from apps.core.uploads import UploadTo
from apps.projects.models import Project, ProjectCategory
from apps.services.models import Service
from apps.testimonials import models as testimonial_models
from apps.website.models import SiteSettings

from .factories import (
    CompanyProfileFactory,
    ProjectFactory,
    ServiceFactory,
    TestimonialFactory,
)

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Slugs
# ---------------------------------------------------------------------------


class TestSlug:
    def test_generated_from_english_title(self):
        service = ServiceFactory(title_ar="المقاولات العامة", title_en="General Contracting")
        assert service.slug == "general-contracting"

    def test_unicode_fallback_from_arabic_title(self):
        service = ServiceFactory(title_ar="المقاولات العامة", title_en="")
        assert service.slug == "المقاولات-العامة"

    def test_uniqueness_suffix(self):
        a = ServiceFactory(title_en="Civil Works")
        b = ServiceFactory(title_en="Civil Works")
        c = ServiceFactory(title_en="Civil Works")
        assert [a.slug, b.slug, c.slug] == ["civil-works", "civil-works-2", "civil-works-3"]

    def test_uniqueness_is_per_model(self):
        service = ServiceFactory(title_en="Residential")
        category = ProjectCategory.objects.create(title_ar="سكني", title_en="Residential")
        assert service.slug == category.slug == "residential"

    def test_explicit_slug_kept_and_stable_on_resave(self):
        service = ServiceFactory(title_en="Something", slug="custom-slug")
        service.title_en = "Renamed"
        service.save()
        service.refresh_from_db()
        assert service.slug == "custom-slug"

    def test_resave_does_not_suffix_itself(self):
        service = ServiceFactory(title_en="Roads")
        service.save()
        assert service.slug == "roads"

    def test_empty_source_falls_back_to_item(self):
        service = ServiceFactory(title_ar="!!!", title_en="")
        assert service.slug == "item"

    def test_long_title_is_truncated_to_field_length(self):
        service = ServiceFactory(title_en="x" * 119 + " y")
        assert len(service.slug) <= Service._meta.get_field("slug").max_length


# ---------------------------------------------------------------------------
# Singletons
# ---------------------------------------------------------------------------


class TestSingleton:
    @pytest.mark.parametrize("model", [CompanyProfile, SiteSettings])
    def test_load_creates_single_row(self, model):
        first = model.load()
        second = model.load()
        assert first.pk == second.pk == 1
        assert model.objects.count() == 1

    def test_saving_new_instance_reuses_pk_1(self):
        CompanyProfile(name_ar="أ").save()
        created_at = CompanyProfile.objects.get().created_at
        CompanyProfile(name_ar="ب").save()
        assert CompanyProfile.objects.count() == 1
        row = CompanyProfile.objects.get()
        assert row.pk == 1 and row.name_ar == "ب"
        assert row.created_at == created_at

    def test_delete_is_a_noop(self):
        obj = SiteSettings.load()
        obj.delete()
        assert SiteSettings.objects.count() == 1

    def test_site_settings_preview_defaults_on(self):
        assert SiteSettings.load().preview_placeholders is True


# ---------------------------------------------------------------------------
# Ordering & querysets
# ---------------------------------------------------------------------------


class TestOrdering:
    def test_publishable_ordered_by_order_then_id(self):
        b = ServiceFactory(order=2)
        a1 = ServiceFactory(order=1)
        a2 = ServiceFactory(order=1)
        assert list(Service.objects.all()) == [a1, a2, b]

    def test_projects_ordered_by_order_then_newest_completion(self):
        old = ProjectFactory(order=0, completion_date="2020-01-01")
        new = ProjectFactory(order=0, completion_date="2024-01-01")
        later = ProjectFactory(order=5, completion_date="2030-01-01")
        result = list(Project.objects.all())
        assert result.index(new) < result.index(old)
        assert result[-1] == later

    def test_published_queryset(self):
        visible = ServiceFactory()
        ServiceFactory(is_active=False)
        assert list(Service.objects.published()) == [visible]

    def test_testimonial_published_needs_active_and_consent(self):
        ok = TestimonialFactory()
        TestimonialFactory(consent_confirmed=False)
        TestimonialFactory(is_active=False)
        assert list(testimonial_models.Testimonial.objects.published()) == [ok]


# ---------------------------------------------------------------------------
# WorkingHours.clean
# ---------------------------------------------------------------------------


class TestWorkingHours:
    def test_open_day_requires_times(self):
        company = CompanyProfileFactory()
        wh = WorkingHours(company=company, day=WorkingHours.Day.SUNDAY, opens="08:00")
        with pytest.raises(ValidationError):
            wh.clean()

    def test_closed_day_needs_no_times(self):
        company = CompanyProfileFactory()
        WorkingHours(company=company, day=WorkingHours.Day.FRIDAY, is_closed=True).clean()

    def test_open_day_with_times_is_valid(self):
        company = CompanyProfileFactory()
        WorkingHours(company=company, day=WorkingHours.Day.MONDAY, opens="08:00", closes="17:00").full_clean()

    def test_ordering_by_day_and_unique(self):
        company = CompanyProfileFactory()
        WorkingHours.objects.create(company=company, day=WorkingHours.Day.SATURDAY, is_closed=True)
        WorkingHours.objects.create(company=company, day=WorkingHours.Day.SUNDAY, opens="8:00", closes="17:00")
        assert [w.day for w in company.working_hours.all()] == [0, 6]
        with pytest.raises(ValidationError):
            WorkingHours(company=company, day=WorkingHours.Day.SUNDAY, is_closed=True).validate_constraints()


# ---------------------------------------------------------------------------
# UploadTo
# ---------------------------------------------------------------------------


UPLOAD_RE = re.compile(r"^services/\d{4}/\d{2}/([0-9a-f]{32})\.(\w+)$")


class TestUploadTo:
    @pytest.mark.parametrize(
        ("filename", "ext"),
        [
            ("Client Secret Plan.PNG", "png"),
            ("photo.JPEG", "jpg"),
            ("report.pdf", "pdf"),
            ("../../etc/passwd", "bin"),
            ("shell.php", "bin"),
            ("evil.jpg.exe", "bin"),
            ("noextension", "bin"),
        ],
    )
    def test_discards_user_filename(self, filename, ext):
        path = UploadTo("services")(None, filename)
        match = UPLOAD_RE.match(path)
        assert match, path
        uuid.UUID(match.group(1))
        assert match.group(2) == ext
        assert "Secret" not in path and ".." not in path

    def test_paths_are_unique(self):
        upload_to = UploadTo("/services/")
        assert upload_to(None, "a.png") != upload_to(None, "a.png")

    def test_deconstructible_equality(self):
        assert UploadTo("a") == UploadTo("a/")
        assert UploadTo("a") != UploadTo("b")

    def test_model_file_saved_under_uuid_name(self):
        project = ProjectFactory()
        assert project.cover_image.name.startswith("projects/covers/")
        assert "cover" not in project.cover_image.name.rsplit("/", 1)[-1]
        assert project.cover_width == 16 and project.cover_height == 9
