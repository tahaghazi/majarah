"""
Versioned API response cache.

Every save/delete of a content model bumps a global "content version". Cached
API responses are keyed by that version, so editors see their changes
immediately while unchanged content is served from cache.
"""

import hashlib

from django.conf import settings
from django.core.cache import cache
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.utils import translation

VERSION_KEY = "api:content-version"
CONTENT_APPS = {"company", "services", "projects", "testimonials", "website"}


def content_version() -> int:
    version = cache.get(VERSION_KEY)
    if version is None:
        version = 1
        cache.set(VERSION_KEY, version, None)
    return version


def bump_content_version(*_args, **kwargs):
    sender = kwargs.get("sender")
    if sender is not None and sender._meta.app_label not in CONTENT_APPS:
        return
    try:
        cache.incr(VERSION_KEY)
    except ValueError:
        cache.set(VERSION_KEY, 2, None)


def connect_signals():
    post_save.connect(bump_content_version, dispatch_uid="core-bump-save")
    post_delete.connect(bump_content_version, dispatch_uid="core-bump-delete")
    m2m_changed.connect(bump_content_version, dispatch_uid="core-bump-m2m")


class CachedResponseMixin:
    """Cache successful GET responses for API_CACHE_SECONDS, keyed per language + URL."""

    def _cache_key(self, request) -> str:
        raw = f"{translation.get_language()}|{request.get_full_path()}"
        digest = hashlib.sha256(raw.encode()).hexdigest()[:32]
        return f"api:resp:{content_version()}:{digest}"

    def dispatch(self, request, *args, **kwargs):
        ttl = settings.API_CACHE_SECONDS
        if request.method != "GET" or ttl <= 0:
            return super().dispatch(request, *args, **kwargs)
        key = self._cache_key(request)
        cached = cache.get(key)
        if cached is not None:
            return cached
        response = super().dispatch(request, *args, **kwargs)
        if response.status_code == 200:
            response.render()
            response["Cache-Control"] = f"public, max-age={ttl}"
            cache.set(key, response, ttl)
        return response
