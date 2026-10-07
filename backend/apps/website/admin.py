from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TabbedTranslationAdmin

from apps.core.admin import SingletonAdmin, image_preview

from .models import PageSEO, SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingletonAdmin):
    readonly_fields = ("hero_preview",)
    fieldsets = (
        (
            _("Launch checklist"),
            {
                "fields": ("preview_placeholders",),
                "description": _("Review every item marked PLACEHOLDER in the admin, then untick this."),
            },
        ),
        (
            _("Home page hero"),
            {
                "fields": (
                    "hero_eyebrow",
                    "hero_title",
                    "hero_subtitle",
                    "hero_mode",
                    ("hero_image", "hero_preview"),
                    "hero_image_alt",
                    "hero_video",
                    "intro_animation",
                ),
                "description": _("Leave text empty to use the built-in default copy."),
            },
        ),
        (_("Home statement"), {"fields": ("statement",)}),
        (_("Section imagery"), {"fields": ("intro_image", "about_image")}),
        (_("Closing call-to-action"), {"fields": ("cta_title", "cta_text")}),
        (
            _("Search engines & sharing"),
            {"fields": ("default_seo_description", "default_og_image", "google_site_verification")},
        ),
    )

    @admin.display(description=_("Preview"))
    def hero_preview(self, obj):
        return image_preview(obj.hero_image, 80)


@admin.register(PageSEO)
class PageSEOAdmin(TabbedTranslationAdmin):
    list_display = ("page", "title", "description")
    fields = ("page", "title", "description", "og_image")
