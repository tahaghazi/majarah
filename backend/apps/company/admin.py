from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from apps.core.admin import PublishableAdmin, SingletonAdmin, image_preview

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


class WorkingHoursInline(admin.TabularInline):
    model = WorkingHours
    extra = 0
    max_num = 7


class SocialLinkInline(admin.TabularInline):
    model = SocialLink
    extra = 0


@admin.register(CompanyProfile)
class CompanyProfileAdmin(SingletonAdmin):
    inlines = (WorkingHoursInline, SocialLinkInline)
    readonly_fields = ("logo_preview", "updated_at")
    fieldsets = (
        (
            _("Status"),
            {
                "fields": ("is_placeholder",),
                "description": _(
                    "Fields pre-filled with placeholder text must be replaced with confirmed "
                    "information. Untick when done."
                ),
            },
        ),
        (_("Identity"), {"fields": ("name", "short_name", "tagline", ("logo", "logo_preview"), "founded_year")}),
        (_("Legal"), {"classes": ("collapse",), "fields": ("commercial_registration", "vat_number")}),
        (_("About the company"), {"fields": ("description", "about", "mission", "vision")}),
        (_("Commitments"), {"fields": ("quality_statement", "safety_statement")}),
        (_("Contact details"), {"fields": (("phone", "phone_secondary"), "whatsapp", ("email", "email_secondary"))}),
        (
            _("Location"),
            {
                "fields": (
                    "address",
                    ("city", "region"),
                    ("postal_code", "country_code"),
                    ("latitude", "longitude"),
                    "map_url",
                )
            },
        ),
        (None, {"fields": ("updated_at",)}),
    )

    @admin.display(description=_("Current logo"))
    def logo_preview(self, obj):
        return image_preview(obj.logo, 48)


@admin.register(Highlight)
class HighlightAdmin(PublishableAdmin):
    list_display = ("title", "kind", "icon", "placeholder_badge", "order", "is_active")
    list_filter = ("kind", "is_active", "is_placeholder")
    search_fields = ("title_ar", "title_en")
    fields = ("kind", "icon", "title", "description", "is_active", "order", "is_placeholder")


@admin.register(ProcessStep)
class ProcessStepAdmin(PublishableAdmin):
    list_display = ("title", "placeholder_badge", "order", "is_active")
    fields = ("title", "description", "is_active", "order", "is_placeholder")


@admin.register(Statistic)
class StatisticAdmin(PublishableAdmin):
    list_display = ("label", "display_value", "placeholder_badge", "order", "is_active")
    fields = (("prefix", "value", "suffix"), "label", "is_active", "order", "is_placeholder")

    @admin.display(description=_("Value"))
    def display_value(self, obj):
        return f"{obj.prefix}{obj.value}{obj.suffix}"


@admin.register(TeamMember)
class TeamMemberAdmin(PublishableAdmin):
    list_display = ("photo_thumb", "name", "position", "placeholder_badge", "order", "is_active")
    list_display_links = ("photo_thumb", "name")
    search_fields = ("name_ar", "name_en", "position_ar", "position_en")
    fields = ("name", "position", "photo", "bio", "linkedin", "is_active", "order", "is_placeholder")

    @admin.display(description=_("Photo"))
    def photo_thumb(self, obj):
        return image_preview(obj.photo, 40)


@admin.register(Certification)
class CertificationAdmin(PublishableAdmin):
    list_display = ("name", "issuer", "valid_until", "placeholder_badge", "order", "is_active")
    search_fields = ("name_ar", "name_en", "issuer_ar", "issuer_en", "reference")
    fields = ("name", "issuer", "reference", "valid_until", "image", "is_active", "order", "is_placeholder")
