from rest_framework import serializers

from apps.core.serializers import ImageSerializerField, SEOSerializerMixin, paragraphs, text_lines
from apps.services.serializers import ServiceNavSerializer

from .models import Project, ProjectCategory, ProjectImage


class ProjectCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectCategory
        fields = ("slug", "title")


class ProjectImageSerializer(serializers.ModelSerializer):
    image = ImageSerializerField(width_field="width", height_field="height", alt_source="alt")

    class Meta:
        model = ProjectImage
        fields = ("id", "image", "caption")


class ProjectListSerializer(serializers.ModelSerializer):
    category = ProjectCategorySerializer(read_only=True)
    cover_image = ImageSerializerField(width_field="cover_width", height_field="cover_height", alt_source="cover_alt")
    year = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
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
        )

    def get_year(self, obj) -> int | None:
        return obj.completion_date.year if obj.completion_date else None


class ProjectDetailSerializer(SEOSerializerMixin, ProjectListSerializer):
    description = serializers.SerializerMethodField()
    scope = serializers.SerializerMethodField()
    gallery = ProjectImageSerializer(source="images", many=True, read_only=True)
    services = ServiceNavSerializer(many=True, read_only=True)
    updated_at = serializers.DateTimeField()

    class Meta(ProjectListSerializer.Meta):
        fields = ProjectListSerializer.Meta.fields + (
            "description",
            "scope",
            "client",
            "start_date",
            "completion_date",
            "area",
            "gallery",
            "services",
            "seo",
            "updated_at",
        )

    def get_description(self, obj) -> list[str]:
        return paragraphs(obj.description)

    def get_scope(self, obj) -> list[str]:
        return text_lines(obj.scope)
