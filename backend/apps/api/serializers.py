"""
Read-only response serializers for the aggregated, page-oriented endpoints.

They compose the per-model serializers so the OpenAPI schema documents the
exact payloads. Where practical the views also render through them, so the
schema and the JSON output cannot drift apart.
"""

from rest_framework import serializers

from apps.company.serializers import (
    CompanyProfileSerializer,
    HighlightSerializer,
    ProcessStepSerializer,
    StatisticSerializer,
)
from apps.core.serializers import paragraphs
from apps.projects.serializers import ProjectDetailSerializer, ProjectListSerializer
from apps.services.serializers import ServiceDetailSerializer, ServiceListSerializer, ServiceNavSerializer
from apps.testimonials.serializers import TestimonialSerializer
from apps.website.serializers import PageSEOSerializer, SiteSettingsSerializer

# --- /site/ -----------------------------------------------------------------


class NavigationSerializer(serializers.Serializer):
    services = ServiceNavSerializer(many=True)


class SitePayloadSerializer(serializers.Serializer):
    """Global data every page needs: identity, contact, settings, navigation, page SEO."""

    # Input: {"company", "settings", "navigation": {"services"}, "pages": {page: PageSEO}}

    company = CompanyProfileSerializer()
    settings = SiteSettingsSerializer()
    navigation = NavigationSerializer()
    pages = serializers.DictField(
        child=PageSEOSerializer(),
        help_text="Per-page SEO overrides keyed by page identifier (e.g. `home`, `about`).",
    )


# --- /pages/home/ -----------------------------------------------------------


class HomeIntroSerializer(serializers.Serializer):
    """Short company introduction for the home page."""

    # Input: the CompanyProfile instance.

    description = serializers.CharField()
    about = serializers.SerializerMethodField(help_text="First two paragraphs of the company's About text.")
    mission = serializers.CharField()
    is_placeholder = serializers.BooleanField()

    def get_about(self, obj) -> list[str]:
        return paragraphs(obj.about)[:2]


class HomePayloadSerializer(serializers.Serializer):
    intro = HomeIntroSerializer()
    services = ServiceListSerializer(many=True)
    projects = ProjectListSerializer(many=True)
    advantages = HighlightSerializer(many=True)
    process = ProcessStepSerializer(many=True)
    statistics = StatisticSerializer(many=True)
    testimonials = TestimonialSerializer(many=True)


# --- /sitemap/ & /health/ (schema only; payloads are built from plain values) --


class SitemapEntrySerializer(serializers.Serializer):
    slug = serializers.SlugField()
    lastmod = serializers.DateTimeField()


class SitemapPayloadSerializer(serializers.Serializer):
    services = SitemapEntrySerializer(many=True)
    projects = SitemapEntrySerializer(many=True)


class HealthSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["ok", "degraded"])
    database = serializers.BooleanField()


# --- detail endpoints that append related collections (schema only) ---------


class ServiceDetailPayloadSerializer(ServiceDetailSerializer):
    projects = ProjectListSerializer(many=True, read_only=True, help_text="Up to 6 projects using this service.")
    other_services = ServiceListSerializer(many=True, read_only=True, help_text="Up to 4 other services.")

    class Meta(ServiceDetailSerializer.Meta):
        fields = ServiceDetailSerializer.Meta.fields + ("projects", "other_services")


class ProjectDetailPayloadSerializer(ProjectDetailSerializer):
    related = ProjectListSerializer(
        many=True, read_only=True, help_text="Up to 3 related projects (same category first)."
    )

    class Meta(ProjectDetailSerializer.Meta):
        fields = ProjectDetailSerializer.Meta.fields + ("related",)
