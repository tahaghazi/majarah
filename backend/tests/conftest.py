import time

import pytest
from django.core import signing
from django.core.cache import cache
from rest_framework.test import APIClient

from apps.contact import spam
from apps.website.models import SiteSettings


@pytest.fixture(autouse=True)
def _isolate(settings):
    """
    Throttle counters, the content version and cached responses all live in the
    shared locmem cache — start every test with an empty one. Media URLs are
    made deterministic regardless of the developer's .env.
    """
    cache.clear()
    settings.PUBLIC_MEDIA_BASE_URL = ""
    yield
    cache.clear()


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def site_settings(db):
    return SiteSettings.load()


@pytest.fixture
def preview_off(site_settings):
    site_settings.preview_placeholders = False
    site_settings.save()
    return site_settings


@pytest.fixture
def make_token():
    """Signed contact-form token issued ``age`` seconds ago."""

    def _make(age: float = 10) -> str:
        return signing.dumps({"t": time.time() - age}, salt=spam.SALT)

    return _make


@pytest.fixture
def superuser(db, django_user_model):
    return django_user_model.objects.create_superuser("admin", "admin@example.test", "pass-word-123")


@pytest.fixture
def admin_client_logged(client, superuser):
    client.force_login(superuser)
    return client
