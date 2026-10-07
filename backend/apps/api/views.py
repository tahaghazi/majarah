"""
Aggregated, page-oriented endpoints.

They bundle what a page needs into one cached response so the Nuxt server
renders each page with a single round-trip (plus the shared /site/ payload).
"""

from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.company.models import Certification, CompanyProfile, Highlight, ProcessStep, Statistic, TeamMember
from apps.company.serializers import AboutSerializer
from apps.core.caching import CachedResponseMixin
from apps.projects.models import Project
from apps.services.models import Service
from apps.testimonials.models import Testimonial
from apps.website.models import PageSEO
from apps.website.selectors import public, public_testimonials, site_settings

from .serializers import HealthSerializer, HomePayloadSerializer, SitemapPayloadSerializer, SitePayloadSerializer


def _company():
    return CompanyProfile.objects.prefetch_related("working_hours", "social_links").get_or_create(pk=1)[0]


class PublicAPIView(CachedResponseMixin, APIView):
    permission_classes = [AllowAny]


class SiteView(PublicAPIView):
    """Global data every page needs: identity, contact, settings, navigation, page SEO."""

    @extend_schema(summary="Site-wide bootstrap payload", responses=SitePayloadSerializer)
    def get(self, request, *args, **kwargs):
        payload = {
            "company": _company(),
            "settings": site_settings(),
            "navigation": {"services": public(Service.objects.all())},
            "pages": {p.page: p for p in PageSEO.objects.all()},
        }
        return Response(SitePayloadSerializer(payload, context={"request": request}).data)


class HomeView(PublicAPIView):
    @extend_schema(summary="Home page content", responses=HomePayloadSerializer)
    def get(self, request, *args, **kwargs):
        projects = public(Project.objects.filter(featured=True)).select_related("category")[:5]
        if not projects:
            projects = public(Project.objects.all()).select_related("category")[:5]
        payload = {
            "intro": _company(),
            "services": public(Service.objects.filter(featured=True))[:8],
            "projects": projects,
            "advantages": public(Highlight.objects.filter(kind=Highlight.Kind.ADVANTAGE)),
            "process": public(ProcessStep.objects.all()),
            "statistics": public(Statistic.objects.all()),
            "testimonials": public_testimonials(Testimonial.objects.all())[:6],
        }
        return Response(HomePayloadSerializer(payload, context={"request": request}).data)


class AboutView(PublicAPIView):
    @extend_schema(summary="About page content", responses=AboutSerializer)
    def get(self, request, *args, **kwargs):
        payload = {
            "profile": _company(),
            "settings": site_settings(),
            "values": public(Highlight.objects.filter(kind=Highlight.Kind.VALUE)),
            "team": public(TeamMember.objects.all()),
            "certifications": public(Certification.objects.all()),
            "statistics": public(Statistic.objects.all()),
        }
        return Response(AboutSerializer(payload, context={"request": request}).data)


class SitemapView(PublicAPIView):
    """Dynamic URLs for the Nuxt sitemap module."""

    @extend_schema(summary="Sitemap entries for dynamic pages", responses=SitemapPayloadSerializer)
    def get(self, request, *args, **kwargs):
        # Placeholder content is never submitted to search engines, even in preview mode.
        services = Service.objects.published().filter(is_placeholder=False).values("slug", "updated_at")
        projects = Project.objects.published().filter(is_placeholder=False).values("slug", "updated_at")
        return Response(
            {
                "services": [{"slug": s["slug"], "lastmod": s["updated_at"].isoformat()} for s in services],
                "projects": [{"slug": p["slug"], "lastmod": p["updated_at"].isoformat()} for p in projects],
            }
        )


class HealthView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = []

    @extend_schema(summary="Liveness/readiness probe", responses={200: HealthSerializer, 503: HealthSerializer})
    def get(self, request, *args, **kwargs):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            db_ok = True
        except Exception:  # pragma: no cover
            db_ok = False
        return Response({"status": "ok" if db_ok else "degraded", "database": db_ok}, status=200 if db_ok else 503)
