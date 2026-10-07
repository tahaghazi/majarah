import json

import pytest

from .factories import (
    CertificationFactory,
    CompanyProfileFactory,
    ContactRequestFactory,
    HighlightFactory,
    PageSEOFactory,
    ProcessStepFactory,
    ProjectCategoryFactory,
    ProjectFactory,
    ProjectImageFactory,
    ServiceFactory,
    SocialLinkFactory,
    StatisticFactory,
    TeamMemberFactory,
    TestimonialFactory,
    WorkingHoursFactory,
)

pytestmark = pytest.mark.django_db

V1 = "/api/v1"


def _get(api, path, **params):
    response = api.get(f"{V1}{path}", params)
    assert response["Content-Type"].startswith("application/json")
    return response


def _assert_not_found_envelope(response):
    assert response.status_code == 404
    error = response.json()["error"]
    assert error["status"] == 404
    assert error["code"] == "not_found"
    assert error["message"]


# ---------------------------------------------------------------------------
# Endpoint status & shape
# ---------------------------------------------------------------------------


class TestEndpointsShape:
    def test_health(self, api):
        response = _get(api, "/health/")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database": True}

    def test_site(self, api):
        company = CompanyProfileFactory()
        WorkingHoursFactory(company=company)
        SocialLinkFactory(company=company)
        PageSEOFactory(page="home")
        ServiceFactory(title_ar="خدمة", title_en="Nav Service")

        response = _get(api, "/site/")
        assert response.status_code == 200
        data = response.json()
        assert set(data) == {"company", "settings", "navigation", "pages"}
        assert data["company"]["name"] == "خطوط المجرة للمقاولات"
        assert data["company"]["working_hours"] == [{"day": 0, "is_closed": False, "opens": "08:00", "closes": "17:00"}]
        assert data["company"]["social_links"][0]["platform"] == "linkedin"
        assert data["settings"]["preview_placeholders"] is True
        assert data["navigation"]["services"] == [{"slug": "nav-service", "title": "خدمة"}]
        assert data["pages"]["home"] == {"page": "home", "title": "الرئيسية", "description": "", "image": None}

    def test_site_works_on_empty_database(self, api):
        response = _get(api, "/site/")
        assert response.status_code == 200
        assert response.json()["navigation"]["services"] == []

    def test_home(self, api):
        CompanyProfileFactory()
        ServiceFactory(featured=True)
        ServiceFactory(featured=False)
        ProjectFactory(featured=True)
        HighlightFactory(kind="advantage")
        HighlightFactory(kind="value")
        ProcessStepFactory()
        StatisticFactory()
        TestimonialFactory()

        response = _get(api, "/pages/home/")
        assert response.status_code == 200
        data = response.json()
        assert set(data) == {"intro", "services", "projects", "advantages", "process", "statistics", "testimonials"}
        assert data["intro"]["about"] == ["الفقرة الأولى", "الفقرة الثانية"]
        assert len(data["services"]) == 1
        assert len(data["projects"]) == 1
        assert len(data["advantages"]) == 1  # values are not advantages
        assert len(data["process"]) == 1
        assert data["statistics"][0]["value"] == 25
        assert len(data["testimonials"]) == 1

    def test_home_falls_back_to_latest_projects_when_none_featured(self, api):
        ProjectFactory(featured=False)
        data = _get(api, "/pages/home/").json()
        assert len(data["projects"]) == 1

    def test_company_about(self, api):
        CompanyProfileFactory()
        HighlightFactory(kind="value")
        HighlightFactory(kind="advantage")
        TeamMemberFactory()
        CertificationFactory()
        StatisticFactory()

        response = _get(api, "/company/")
        assert response.status_code == 200
        data = response.json()
        assert data["about"] == ["الفقرة الأولى", "الفقرة الثانية"]
        assert data["mission"] == "الرسالة"
        assert len(data["values"]) == 1
        assert len(data["team"]) == 1
        assert data["team"][0]["photo"] is None
        assert len(data["certifications"]) == 1
        assert len(data["statistics"]) == 1
        assert data["image"] is None

    def test_services_list(self, api):
        ServiceFactory(title_en="Roads")
        response = _get(api, "/services/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)  # not paginated
        assert set(data[0]) == {
            "id",
            "slug",
            "title",
            "short_description",
            "icon",
            "cover_image",
            "highlights",
            "featured",
            "is_placeholder",
        }

    def test_service_highlights_are_first_three_scope_lines(self, api):
        ServiceFactory(scope_ar="أ\nب\nج\nد", scope_en="A\nB\nC\nD")
        data = _get(api, "/services/", lang="en").json()
        assert data[0]["highlights"] == ["A", "B", "C"]

    def test_service_detail_includes_related_projects(self, api):
        service = ServiceFactory(title_en="Civil Works")
        other = ServiceFactory()
        linked = ProjectFactory(services=[service])
        ProjectFactory(services=[other])
        ProjectFactory(services=[service], is_active=False)

        response = _get(api, "/services/civil-works/")
        assert response.status_code == 200
        data = response.json()
        assert data["slug"] == "civil-works"
        assert data["description"] == ["فقرة أولى", "فقرة ثانية"]
        assert data["scope"] == ["بند أول", "بند ثاني"]
        assert data["seo"] == {"title": None, "description": None, "image": None}
        assert [p["slug"] for p in data["projects"]] == [linked.slug]
        assert [s["slug"] for s in data["other_services"]] == [other.slug]

    def test_service_detail_unicode_slug(self, api):
        service = ServiceFactory(title_ar="البنية التحتية", title_en="")
        response = api.get(f"{V1}/services/{service.slug}/")
        assert response.status_code == 200
        assert response.json()["title"] == "البنية التحتية"

    def test_projects_list_pagination_keys(self, api):
        for _ in range(3):
            ProjectFactory()
        response = _get(api, "/projects/", page_size=2)
        assert response.status_code == 200
        data = response.json()
        assert set(data) == {"count", "page", "pages", "next", "previous", "results"}
        assert data["count"] == 3 and data["page"] == 1 and data["pages"] == 2
        assert data["previous"] is None and "page=2" in data["next"]
        assert len(data["results"]) == 2

        second = _get(api, "/projects/", page_size=2, page=2).json()
        assert second["next"] is None and second["previous"] is not None
        assert len(second["results"]) == 1

    def test_projects_invalid_page_is_404_envelope(self, api):
        ProjectFactory()
        _assert_not_found_envelope(_get(api, "/projects/", page=99))

    def test_project_list_item_shape(self, api):
        ProjectFactory(completion_date="2023-05-01")
        item = _get(api, "/projects/").json()["results"][0]
        assert set(item) == {
            "id",
            "slug",
            "title",
            "summary",
            "category",
            "location",
            "status",
            "year",
            "cover_image",
            "featured",
            "is_placeholder",
        }
        assert item["year"] == 2023
        assert set(item["cover_image"]) == {"url", "width", "height", "alt", "srcset"}
        assert item["cover_image"]["width"] == 16
        assert item["cover_image"]["url"].startswith("http://testserver/media/projects/covers/")

    def test_project_detail_includes_gallery_and_related(self, api):
        category = ProjectCategoryFactory()
        service = ServiceFactory()
        project = ProjectFactory(category=category, services=[service], title_en="Tower")
        ProjectImageFactory(project=project, order=2, caption_en="second")
        ProjectImageFactory(project=project, order=1, caption_en="first")
        same_category = ProjectFactory(category=category)
        other_category = ProjectFactory()
        ProjectFactory(category=category, is_active=False)

        response = _get(api, "/projects/tower/", lang="en")
        assert response.status_code == 200
        data = response.json()
        assert [g["caption"] for g in data["gallery"]] == ["first", "second"]
        assert set(data["gallery"][0]["image"]) == {"url", "width", "height", "alt", "srcset"}
        assert data["services"] == [{"slug": service.slug, "title": service.title_en}]
        related = [p["slug"] for p in data["related"]]
        assert related[0] == same_category.slug  # same category first
        assert other_category.slug in related
        assert project.slug not in related
        assert len(related) == 2  # hidden project excluded
        for key in ("description", "scope", "client", "start_date", "completion_date", "area", "seo", "updated_at"):
            assert key in data

    def test_project_categories_only_with_visible_projects(self, api):
        used = ProjectCategoryFactory()
        ProjectCategoryFactory()  # no projects
        hidden_only = ProjectCategoryFactory()
        ProjectFactory(category=used)
        ProjectFactory(category=used)
        ProjectFactory(category=hidden_only, is_active=False)

        response = _get(api, "/project-categories/")
        assert response.status_code == 200
        assert response.json() == [{"slug": used.slug, "title": used.title_ar}]

    def test_testimonials(self, api):
        TestimonialFactory(name_ar="محمد")
        response = _get(api, "/testimonials/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert set(data[0]) == {"id", "name", "position", "company", "content", "image", "rating", "is_placeholder"}
        assert data[0]["name"] == "محمد"

    def test_sitemap(self, api):
        service = ServiceFactory()
        project = ProjectFactory()
        ServiceFactory(is_active=False)
        response = _get(api, "/sitemap/")
        assert response.status_code == 200
        data = response.json()
        assert [s["slug"] for s in data["services"]] == [service.slug]
        assert [p["slug"] for p in data["projects"]] == [project.slug]
        assert data["services"][0]["lastmod"]


# ---------------------------------------------------------------------------
# Language
# ---------------------------------------------------------------------------


class TestLanguage:
    def test_default_is_arabic(self, api):
        ServiceFactory(title_ar="المقاولات", title_en="Contracting")
        assert _get(api, "/services/").json()[0]["title"] == "المقاولات"

    def test_lang_en_returns_english(self, api):
        ServiceFactory(title_ar="المقاولات", title_en="Contracting")
        assert _get(api, "/services/", lang="en").json()[0]["title"] == "Contracting"

    def test_english_falls_back_to_arabic_when_empty(self, api):
        ServiceFactory(title_ar="المقاولات", title_en="", short_description_en="")
        item = _get(api, "/services/", lang="en").json()[0]
        assert item["title"] == "المقاولات"
        assert item["short_description"] == "وصف قصير"

    def test_unsupported_lang_ignored(self, api):
        ServiceFactory(title_ar="المقاولات", title_en="Contracting")
        assert _get(api, "/services/", lang="fr").json()[0]["title"] == "المقاولات"

    def test_lang_applies_to_aggregated_views(self, api):
        CompanyProfileFactory()
        assert _get(api, "/site/", lang="en").json()["company"]["name"] == "Al-Majarah Lines Contracting"
        assert _get(api, "/company/", lang="en").json()["about"] == ["First paragraph", "Second paragraph"]

    def test_lang_does_not_leak_between_requests(self, api):
        ServiceFactory(title_ar="المقاولات", title_en="Contracting")
        _get(api, "/services/", lang="en")
        assert _get(api, "/services/").json()[0]["title"] == "المقاولات"

    def test_lang_en_error_messages(self, api, make_token):
        response = api.post(f"{V1}/contact/?lang=en", {"token": make_token()}, format="json")
        assert response.json()["error"]["message"] == "Please correct the highlighted fields."


# ---------------------------------------------------------------------------
# Visibility rules
# ---------------------------------------------------------------------------


class TestVisibility:
    def test_inactive_items_hidden_everywhere(self, api):
        service = ServiceFactory(is_active=False, featured=True)
        project = ProjectFactory(is_active=False, featured=True)
        HighlightFactory(is_active=False)
        StatisticFactory(is_active=False)

        assert _get(api, "/services/").json() == []
        assert _get(api, "/projects/").json()["count"] == 0
        _assert_not_found_envelope(_get(api, f"/services/{service.slug}/"))
        _assert_not_found_envelope(_get(api, f"/projects/{project.slug}/"))
        home = _get(api, "/pages/home/").json()
        assert home["services"] == home["projects"] == home["advantages"] == home["statistics"] == []
        assert _get(api, "/site/").json()["navigation"]["services"] == []
        assert _get(api, "/sitemap/").json() == {"services": [], "projects": []}

    def test_placeholders_visible_in_preview_mode(self, api, site_settings):
        ServiceFactory(is_placeholder=True)
        ProjectFactory(is_placeholder=True)
        items = _get(api, "/services/").json()
        assert len(items) == 1 and items[0]["is_placeholder"] is True
        assert _get(api, "/projects/").json()["count"] == 1

    def test_placeholders_hidden_when_preview_off(self, api, preview_off):
        real = ServiceFactory(title_en="Real")
        placeholder = ServiceFactory(is_placeholder=True)
        ProjectFactory(is_placeholder=True)
        HighlightFactory(is_placeholder=True)
        StatisticFactory(is_placeholder=True)
        TeamMemberFactory(is_placeholder=True)
        CertificationFactory(is_placeholder=True)

        assert [s["slug"] for s in _get(api, "/services/").json()] == [real.slug]
        _assert_not_found_envelope(_get(api, f"/services/{placeholder.slug}/"))
        assert _get(api, "/projects/").json()["count"] == 0
        about = _get(api, "/company/").json()
        assert about["team"] == about["certifications"] == about["statistics"] == []
        home = _get(api, "/pages/home/").json()
        assert home["advantages"] == home["statistics"] == []
        assert [s["slug"] for s in _get(api, "/sitemap/").json()["services"]] == [real.slug]

    def test_toggling_preview_takes_effect_immediately(self, api, site_settings):
        ServiceFactory(is_placeholder=True)
        assert len(_get(api, "/services/").json()) == 1
        site_settings.preview_placeholders = False
        site_settings.save()
        assert _get(api, "/services/").json() == []

    def test_testimonials_without_consent_hidden(self, api):
        TestimonialFactory(consent_confirmed=False)
        TestimonialFactory(is_active=False)
        assert _get(api, "/testimonials/").json() == []
        assert _get(api, "/pages/home/").json()["testimonials"] == []


# ---------------------------------------------------------------------------
# Project filters
# ---------------------------------------------------------------------------


class TestProjectFilters:
    @pytest.fixture
    def projects(self):
        residential = ProjectCategoryFactory(title_en="Residential")
        commercial = ProjectCategoryFactory(title_en="Commercial")
        service = ServiceFactory(title_en="Finishing")
        return {
            "villa": ProjectFactory(
                title_en="Villa", category=residential, status="completed", featured=True, services=[service]
            ),
            "mall": ProjectFactory(title_en="Mall", category=commercial, status="in_progress", location_en="Jeddah"),
            "tower": ProjectFactory(title_ar="برج المملكة", title_en="Tower", category=commercial, status="upcoming"),
        }

    def _slugs(self, api, **params):
        response = _get(api, "/projects/", **params)
        assert response.status_code == 200, response.content
        return sorted(p["slug"] for p in response.json()["results"])

    def test_category(self, api, projects):
        assert self._slugs(api, category="commercial") == ["mall", "tower"]

    def test_status(self, api, projects):
        assert self._slugs(api, status="in_progress") == ["mall"]

    def test_featured(self, api, projects):
        assert self._slugs(api, featured="true") == ["villa"]
        assert self._slugs(api, featured="false") == ["mall", "tower"]

    def test_service(self, api, projects):
        assert self._slugs(api, service="finishing") == ["villa"]

    def test_search_english_location_and_arabic(self, api, projects):
        assert self._slugs(api, q="vill") == ["villa"]
        assert self._slugs(api, q="jeddah") == ["mall"]
        assert self._slugs(api, q="المملكة") == ["tower"]
        assert self._slugs(api, q="   ") == ["mall", "tower", "villa"]

    def test_combined(self, api, projects):
        assert self._slugs(api, category="commercial", status="upcoming") == ["tower"]

    def test_invalid_status_is_validation_envelope(self, api, projects):
        response = _get(api, "/projects/", status="bogus")
        assert response.status_code == 400
        error = response.json()["error"]
        assert error["code"] == "validation_error"
        assert "status" in error["fields"]


# ---------------------------------------------------------------------------
# 404s
# ---------------------------------------------------------------------------


class TestNotFound:
    @pytest.mark.parametrize(
        "path",
        ["/services/missing/", "/projects/missing/", "/project-categories/missing/", "/testimonials/999/"],
    )
    def test_unknown_slug(self, api, path):
        _assert_not_found_envelope(api.get(f"{V1}{path}"))

    @pytest.mark.parametrize("path", ["/api/v1/does-not-exist/", "/api/v2/services/", "/api/"])
    def test_unknown_api_path(self, api, path):
        response = api.get(path)
        assert response.status_code == 404
        assert response["Content-Type"].startswith("application/json")
        assert json.loads(response.content)["error"]["code"] == "not_found"


# ---------------------------------------------------------------------------
# Private data
# ---------------------------------------------------------------------------


PUBLIC_PATHS = [
    "/site/",
    "/pages/home/",
    "/company/",
    "/services/",
    "/projects/",
    "/project-categories/",
    "/testimonials/",
    "/sitemap/",
]


class TestNoPrivateData:
    @pytest.fixture
    def everything(self):
        CompanyProfileFactory(vat_number="399999999900003")
        service = ServiceFactory(title_en="Civil")
        project = ProjectFactory(title_en="Tower", services=[service])
        TestimonialFactory(project=project)
        ContactRequestFactory(service=service)
        return service, project

    def test_no_private_fields_leak(self, api, everything):
        paths = [*PUBLIC_PATHS, "/services/civil/", "/projects/tower/"]
        forbidden_values = ["399999999900003", "secret internal note", "private.person@example.test", "+966511111111"]
        forbidden_keys = {
            "vat_number",
            "internal_notes",
            "consent_confirmed",
            "is_active",
            "order",
            "ip_address",
            "user_agent",
            "contact_requests",
            "seo_title",
            "created_at",
        }

        def keys(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    yield k
                    yield from keys(v)
            elif isinstance(obj, list):
                for v in obj:
                    yield from keys(v)

        for path in paths:
            for lang in ("ar", "en"):
                response = _get(api, path, lang=lang)
                assert response.status_code == 200, path
                body = response.content.decode()
                for value in forbidden_values:
                    assert value not in body, (path, value)
                leaked = forbidden_keys & set(keys(response.json()))
                assert not leaked, (path, leaked)
                assert not any(k.endswith(("_ar", "_en")) for k in keys(response.json())), path


class TestDemoTestimonials:
    def test_demo_testimonials_hidden_when_preview_is_off(self, api):
        from apps.testimonials.models import Testimonial
        from apps.website.models import SiteSettings

        Testimonial.objects.create(name_en="Real", content_en="Great", consent_confirmed=True)
        Testimonial.objects.create(name_en="Demo", content_en="Sample", consent_confirmed=True, is_placeholder=True)
        s = SiteSettings.load()
        s.preview_placeholders = True
        s.save()
        assert {t["name"] for t in api.get("/api/v1/testimonials/?lang=en").json()} == {"Real", "Demo"}
        s.preview_placeholders = False
        s.save()
        assert [t["name"] for t in api.get("/api/v1/testimonials/?lang=en").json()] == ["Real"]
