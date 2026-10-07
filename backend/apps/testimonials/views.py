from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.core.views import PublicReadOnlyViewSet
from apps.website.selectors import public_testimonials

from .models import Testimonial
from .serializers import TestimonialSerializer


@extend_schema_view(list=extend_schema(summary="Published, client-approved testimonials"))
class TestimonialViewSet(PublicReadOnlyViewSet):
    serializer_class = TestimonialSerializer
    pagination_class = None

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # schema generation: avoid DB access
            return Testimonial.objects.none()
        return public_testimonials(Testimonial.objects.all())
