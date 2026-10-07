from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from apps.core.admin import PUBLISHING_FIELDSET, SEO_FIELDSET, PublishableAdmin, image_preview, site_url

from .models import Service


@admin.register(Service)
class ServiceAdmin(PublishableAdmin):
    list_display = ("cover_thumb", "title", "icon", "featured", "placeholder_badge", "order", "is_active")
    list_display_links = ("cover_thumb", "title")
    list_editable = ("featured", "order", "is_active")
    list_filter = ("featured", "is_active", "is_placeholder")
    search_fields = ("title_ar", "title_en", "short_description_ar", "short_description_en", "slug")
    readonly_fields = ("cover_preview", "created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "icon", "short_description")}),
        (_("Details"), {"fields": ("description", "scope")}),
        (_("Image"), {"fields": (("cover_image", "cover_preview"),)}),
        (_("Home page"), {"fields": ("featured",)}),
        PUBLISHING_FIELDSET,
        SEO_FIELDSET,
        (_("History"), {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    def get_prepopulated_fields(self, request, obj=None):
        return {"slug": ("title_en",)}

    @admin.display(description=_("Image"))
    def cover_thumb(self, obj):
        return image_preview(obj.cover_image, 36)

    @admin.display(description=_("Preview"))
    def cover_preview(self, obj):
        return image_preview(obj.cover_image, 120)

    def view_on_site(self, obj):
        return site_url(f"/services/{obj.slug}")
