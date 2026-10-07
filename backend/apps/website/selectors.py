"""Query helpers deciding what content is publicly visible."""

from django.core.cache import cache

from apps.core.caching import content_version

from .models import SiteSettings


def site_settings() -> SiteSettings:
    key = f"site-settings:{content_version()}"
    obj = cache.get(key)
    if obj is None:
        obj = SiteSettings.load()
        cache.set(key, obj, 300)
    return obj


def public(queryset):
    """Published items, hiding placeholders unless the site is in preview mode."""
    qs = queryset.filter(is_active=True)
    if not site_settings().preview_placeholders:
        qs = qs.filter(is_placeholder=False)
    return qs


def public_testimonials(queryset):
    """Approved testimonials; demo ones only while the site is in preview mode."""
    qs = queryset.published()
    if not site_settings().preview_placeholders:
        qs = qs.filter(is_placeholder=False)
    return qs
