from django.contrib.admin.views.decorators import staff_member_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.core.utils import client_ip

from . import spam
from .models import ContactRequest
from .notifications import notify_staff
from .serializers import ContactRequestSerializer


class ContactTokenView(APIView):
    """Issue a short-lived signed form token (anti-bot). Never cached."""

    permission_classes = [AllowAny]

    @extend_schema(responses=inline_serializer("ContactToken", {"token": serializers.CharField()}))
    def get(self, request, *args, **kwargs):
        response = Response({"token": spam.issue_token()})
        response["Cache-Control"] = "no-store"
        return response


class ContactRequestCreateView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact"

    @extend_schema(
        request=ContactRequestSerializer,
        responses={201: inline_serializer("ContactCreated", {"status": serializers.CharField()})},
    )
    def post(self, request, *args, **kwargs):
        serializer = ContactRequestSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        obj = serializer.save(
            language=getattr(request, "LANGUAGE_CODE", "")[:5],
            ip_address=client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
        )
        notify_staff(obj, admin_base_url=request.build_absolute_uri("/").rstrip("/"))
        # Spam is stored for review but answered like a normal submission so bots learn nothing.
        return Response({"status": "received"}, status=status.HTTP_201_CREATED)


@staff_member_required
def download_attachment(request, pk: int):
    """Attachments live in private storage; only staff can download them."""
    obj = get_object_or_404(ContactRequest, pk=pk)
    if not obj.attachment:
        raise Http404
    filename = f"contact-{obj.pk}-attachment.{obj.attachment.name.rsplit('.', 1)[-1]}"
    return FileResponse(obj.attachment.open("rb"), as_attachment=True, filename=filename)
