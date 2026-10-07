from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TabbedTranslationAdmin

from apps.core.admin import image_preview

from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(TabbedTranslationAdmin):
    list_display = ("thumb", "name", "company", "rating", "consent_confirmed", "is_placeholder", "is_active", "order")
    list_display_links = ("thumb", "name")
    list_editable = ("is_active", "order")
    list_filter = ("is_active", "consent_confirmed", "is_placeholder", "rating")
    search_fields = ("name_ar", "name_en", "company_ar", "company_en", "content_ar", "content_en")
    autocomplete_fields = ("project",)
    fieldsets = (
        (None, {"fields": ("name", "position", "company", "image")}),
        (_("Testimonial"), {"fields": ("content", "rating", "project")}),
        (_("Publishing"), {"fields": ("consent_confirmed", "is_active", "order", "is_placeholder")}),
    )

    @admin.display(description=_("Photo"))
    def thumb(self, obj):
        return image_preview(obj.image, 36)
