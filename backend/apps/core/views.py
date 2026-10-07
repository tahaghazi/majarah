from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny

from .caching import CachedResponseMixin


class PublicReadOnlyViewSet(
    CachedResponseMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Anonymous, cached, read-only content endpoint."""

    permission_classes = [AllowAny]
    list_serializer_class = None

    def get_serializer_class(self):
        if self.action == "list" and self.list_serializer_class is not None:
            return self.list_serializer_class
        return super().get_serializer_class()
