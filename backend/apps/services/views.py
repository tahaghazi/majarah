from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.response import Response

from apps.api.serializers import ServiceDetailPayloadSerializer
from apps.core.views import PublicReadOnlyViewSet
from apps.projects.models import Project
from apps.projects.serializers import ProjectListSerializer
from apps.website.selectors import public

from .models import Service
from .serializers import ServiceDetailSerializer, ServiceListSerializer


@extend_schema_view(
    list=extend_schema(summary="List services", description="All published services (not paginated)."),
    retrieve=extend_schema(
        summary="Service detail",
        description="Service by slug, with related projects and other services.",
        responses=ServiceDetailPayloadSerializer,
    ),
)
class ServiceViewSet(PublicReadOnlyViewSet):
    lookup_field = "slug"
    lookup_value_regex = r"[^/]+"
    serializer_class = ServiceDetailSerializer
    list_serializer_class = ServiceListSerializer
    pagination_class = None
    filterset_fields = ("featured",)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # schema generation: avoid DB access
            return Service.objects.none()
        return public(Service.objects.all())

    def retrieve(self, request, *args, **kwargs):
        service = self.get_object()
        data = self.get_serializer(service).data
        related = public(Project.objects.filter(services=service)).select_related("category")[:6]
        data["projects"] = ProjectListSerializer(related, many=True, context=self.get_serializer_context()).data
        others = public(Service.objects.exclude(pk=service.pk))[:4]
        data["other_services"] = ServiceListSerializer(others, many=True, context=self.get_serializer_context()).data
        return Response(data)
