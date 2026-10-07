import django_filters
from django.db.models import Prefetch, Q
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.response import Response

from apps.api.serializers import ProjectDetailPayloadSerializer
from apps.core.views import PublicReadOnlyViewSet
from apps.website.selectors import public

from .models import Project, ProjectCategory, ProjectImage
from .serializers import ProjectCategorySerializer, ProjectDetailSerializer, ProjectListSerializer


class ProjectFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name="category__slug")
    service = django_filters.CharFilter(field_name="services__slug")
    status = django_filters.ChoiceFilter(choices=Project.Status.choices)
    featured = django_filters.BooleanFilter()
    q = django_filters.CharFilter(method="search", label="Search")

    class Meta:
        model = Project
        fields = ("category", "service", "status", "featured")

    def search(self, queryset, name, value):
        value = value.strip()[:100]
        if not value:
            return queryset
        return queryset.filter(
            Q(title_ar__icontains=value)
            | Q(title_en__icontains=value)
            | Q(location_ar__icontains=value)
            | Q(location_en__icontains=value)
        )


@extend_schema_view(
    list=extend_schema(
        summary="List projects", description="Paginated; filter by category, service, status, featured, q."
    ),
    retrieve=extend_schema(
        summary="Project detail",
        description="Project by slug, including gallery and related projects.",
        responses=ProjectDetailPayloadSerializer,
    ),
)
class ProjectViewSet(PublicReadOnlyViewSet):
    lookup_field = "slug"
    lookup_value_regex = r"[^/]+"
    serializer_class = ProjectDetailSerializer
    list_serializer_class = ProjectListSerializer
    filterset_class = ProjectFilter

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # schema generation: avoid DB access
            return Project.objects.none()
        qs = public(Project.objects.all()).select_related("category")
        if self.action == "retrieve":
            qs = qs.prefetch_related(
                Prefetch("images", queryset=ProjectImage.objects.order_by("order", "id")),
                "services",
            )
        return qs.distinct() if self.request.query_params.get("service") else qs

    def retrieve(self, request, *args, **kwargs):
        project = self.get_object()
        data = self.get_serializer(project).data
        related = public(Project.objects.exclude(pk=project.pk)).select_related("category")
        if project.category_id:
            same = list(related.filter(category_id=project.category_id)[:3])
            if len(same) < 3:
                same += list(related.exclude(pk__in=[p.pk for p in same])[: 3 - len(same)])
        else:
            same = list(related[:3])
        data["related"] = ProjectListSerializer(same, many=True, context=self.get_serializer_context()).data
        return Response(data)


@extend_schema_view(list=extend_schema(summary="Project categories with at least one visible project"))
class ProjectCategoryViewSet(PublicReadOnlyViewSet):
    serializer_class = ProjectCategorySerializer
    pagination_class = None
    lookup_field = "slug"
    lookup_value_regex = r"[^/]+"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # schema generation: avoid DB access
            return ProjectCategory.objects.none()
        visible_projects = public(Project.objects.all())
        return public(ProjectCategory.objects.all()).filter(projects__in=visible_projects).distinct()
