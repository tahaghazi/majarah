from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.core.schema import NULLABLE_URL, ImageSchemaSerializer
from apps.core.serializers import ImageSerializerField, image_payload, media_url, paragraphs

from .models import (
    Certification,
    CompanyProfile,
    Highlight,
    ProcessStep,
    SocialLink,
    Statistic,
    TeamMember,
    WorkingHours,
)


class WorkingHoursSerializer(serializers.ModelSerializer):
    opens = serializers.TimeField(format="%H:%M", allow_null=True)
    closes = serializers.TimeField(format="%H:%M", allow_null=True)

    class Meta:
        model = WorkingHours
        fields = ("day", "is_closed", "opens", "closes")


class SocialLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialLink
        fields = ("platform", "url")


class CompanyProfileSerializer(serializers.ModelSerializer):
    """Public company identity & contact details (used site-wide: header, footer, schema.org)."""

    logo = serializers.SerializerMethodField()
    working_hours = WorkingHoursSerializer(many=True, read_only=True)
    social_links = SocialLinkSerializer(many=True, read_only=True)
    latitude = serializers.FloatField(allow_null=True)
    longitude = serializers.FloatField(allow_null=True)

    class Meta:
        model = CompanyProfile
        fields = (
            "name",
            "short_name",
            "tagline",
            "description",
            "logo",
            "founded_year",
            "commercial_registration",
            "phone",
            "phone_secondary",
            "whatsapp",
            "email",
            "email_secondary",
            "address",
            "city",
            "region",
            "postal_code",
            "country_code",
            "latitude",
            "longitude",
            "map_url",
            "working_hours",
            "social_links",
            "is_placeholder",
        )

    @extend_schema_field(NULLABLE_URL)
    def get_logo(self, obj) -> str | None:
        return media_url(obj.logo, self.context.get("request")) if obj.logo else None


class HighlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Highlight
        fields = ("id", "icon", "title", "description", "is_placeholder")


class ProcessStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessStep
        fields = ("id", "title", "description", "is_placeholder")


class StatisticSerializer(serializers.ModelSerializer):
    class Meta:
        model = Statistic
        fields = ("id", "value", "prefix", "suffix", "label", "is_placeholder")


class TeamMemberSerializer(serializers.ModelSerializer):
    photo = ImageSerializerField(width_field="photo_width", height_field="photo_height", alt_source="name")

    class Meta:
        model = TeamMember
        fields = ("id", "name", "position", "photo", "bio", "linkedin", "is_placeholder")


class CertificationSerializer(serializers.ModelSerializer):
    image = ImageSerializerField(alt_source="name")

    class Meta:
        model = Certification
        fields = ("id", "name", "issuer", "reference", "valid_until", "image", "is_placeholder")


class AboutSerializer(serializers.Serializer):
    """Editorial content for the About page."""

    about = serializers.SerializerMethodField()
    mission = serializers.CharField(source="profile.mission")
    vision = serializers.CharField(source="profile.vision")
    quality_statement = serializers.CharField(source="profile.quality_statement")
    safety_statement = serializers.CharField(source="profile.safety_statement")
    founded_year = serializers.IntegerField(source="profile.founded_year", allow_null=True)
    is_placeholder = serializers.BooleanField(source="profile.is_placeholder")
    image = serializers.SerializerMethodField()
    values = HighlightSerializer(many=True)
    team = TeamMemberSerializer(many=True)
    certifications = CertificationSerializer(many=True)
    statistics = StatisticSerializer(many=True)

    def get_about(self, obj) -> list[str]:
        return paragraphs(obj["profile"].about)

    @extend_schema_field(ImageSchemaSerializer(allow_null=True))
    def get_image(self, obj) -> dict | None:
        s = obj["settings"]
        return image_payload(
            s.about_image,
            width=s.about_image_width,
            height=s.about_image_height,
            request=self.context.get("request"),
        )
