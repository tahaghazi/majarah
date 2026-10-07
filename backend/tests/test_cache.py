import pytest

from apps.core import caching
from apps.services.models import Service

from .factories import ContactRequestFactory, ServiceFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def cache_on(settings):
    settings.API_CACHE_SECONDS = 60


def _titles(api, **params):
    response = api.get("/api/v1/services/", params)
    assert response.status_code == 200
    return [s["title"] for s in response.json()]


def test_content_version_bumps_on_content_save_and_delete():
    v1 = caching.content_version()
    service = ServiceFactory()
    v2 = caching.content_version()
    assert v2 > v1
    service.delete()
    assert caching.content_version() > v2


def test_non_content_models_do_not_bump_version():
    v1 = caching.content_version()
    ContactRequestFactory()
    assert caching.content_version() == v1


def test_cached_response_refreshed_after_save(api, cache_on):
    service = ServiceFactory(title_ar="قديم")
    first = api.get("/api/v1/services/")
    assert first["Cache-Control"] == "public, max-age=60"
    assert _titles(api) == ["قديم"]

    # A bulk update bypasses signals: the cached response is still served.
    Service.objects.filter(pk=service.pk).update(title_ar="مخفي")
    assert _titles(api) == ["قديم"]

    # A normal save bumps the content version and the next request is fresh.
    service.title_ar = "جديد"
    service.save()
    assert _titles(api) == ["جديد"]


def test_cache_is_per_language(api, cache_on):
    ServiceFactory(title_ar="عربي", title_en="English")
    assert _titles(api) == ["عربي"]
    assert _titles(api, lang="en") == ["English"]
    assert _titles(api) == ["عربي"]


def test_cache_disabled_when_seconds_zero(api):
    service = ServiceFactory(title_ar="أ")
    assert _titles(api) == ["أ"]
    Service.objects.filter(pk=service.pk).update(title_ar="ب")
    assert _titles(api) == ["ب"]


def test_errors_are_not_cached(api, cache_on):
    assert api.get("/api/v1/services/later/").status_code == 404
    Service.objects.bulk_create([Service(title_ar="لاحق", slug="later", short_description_ar="و")])
    assert api.get("/api/v1/services/later/").status_code == 200


def test_aggregated_view_cache_refreshed(api, cache_on):
    assert api.get("/api/v1/pages/home/").json()["services"] == []
    ServiceFactory(featured=True)
    assert len(api.get("/api/v1/pages/home/").json()["services"]) == 1
