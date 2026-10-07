import re

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.services.models import Service

from . import spam
from .models import ContactRequest

PHONE_RE = re.compile(r"^\+?[0-9\s\-()]{7,20}$")


class ContactRequestSerializer(serializers.ModelSerializer):
    service = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Service.objects.published(),
        required=False,
        allow_null=True,
    )
    # Anti-spam fields — never stored.
    token = serializers.CharField(write_only=True, required=True, allow_blank=True)
    website = serializers.CharField(write_only=True, required=False, allow_blank=True, default="")

    class Meta:
        model = ContactRequest
        fields = (
            "kind",
            "name",
            "phone",
            "email",
            "company",
            "service",
            "message",
            "attachment",
            "source_page",
            "token",
            "website",
        )
        extra_kwargs = {
            "message": {"required": False, "allow_blank": True},
            "attachment": {"required": False, "allow_null": True},
            "source_page": {"required": False},
        }

    def validate_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError(_("Please enter your full name."))
        return value

    def validate_phone(self, value):
        value = value.strip()
        if not PHONE_RE.match(value) or sum(c.isdigit() for c in value) < 7:
            raise serializers.ValidationError(_("Enter a valid phone number."))
        return value

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # A general enquiry needs a description. A quote request may come from the short
        # homepage form (name, phone, service) and be detailed later by phone.
        data = kwargs.get("data") or {}
        if data.get("kind") != ContactRequest.Kind.QUOTE:
            self.fields["message"].required = True
            self.fields["message"].allow_blank = False

    def validate_message(self, value):
        value = (value or "").strip()
        if self.initial_data.get("kind") != ContactRequest.Kind.QUOTE and len(value) < 10:
            raise serializers.ValidationError(_("Please tell us a little more (at least 10 characters)."))
        return value

    def validate_token(self, value):
        try:
            spam.check_token(value)
        except spam.TokenError as exc:
            reason = str(exc)
            if reason == "expired":
                msg = _("This form has expired. Please refresh the page and try again.")
            elif reason == "too_fast":
                msg = _("Submitted too quickly. Please wait a moment and try again.")
            else:
                msg = _("Could not verify this form. Please refresh the page and try again.")
            raise serializers.ValidationError(msg) from exc
        return value

    def validate(self, attrs):
        attrs["_is_spam"] = spam.looks_like_spam(honeypot=attrs.get("website", ""), message=attrs.get("message", ""))
        attrs.pop("token", None)
        attrs.pop("website", None)
        return attrs

    def create(self, validated_data):
        is_spam = validated_data.pop("_is_spam", False)
        if is_spam:
            validated_data["status"] = ContactRequest.Status.SPAM
        return super().create(validated_data)
