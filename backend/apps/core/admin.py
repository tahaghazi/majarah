"""Shared admin building blocks so every content screen behaves the same way."""

from django.conf import settings
from django.contrib import admin, messages
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TabbedTranslationAdmin, TranslationTabularInline


def image_preview(file, size: int = 64):
    if not file:
        return "—"
    return format_html(
        '<img src="{}" alt="" style="height:{}px;width:auto;max-width:{}px;object-fit:cover;'
        'border-radius:2px;border:1px solid #ddd" loading="lazy">',
        file.url,
        size,
        size * 2,
    )


class PlaceholderBadgeMixin:
    @admin.display(description=_("Content"), boolean=False, ordering="is_placeholder")
    def placeholder_badge(self, obj):
        if obj.is_placeholder:
            return format_html(
                '<span style="background:#fff3cd;color:#7a5a00;padding:2px 8px;border-radius:10px;'
                'font-size:11px;font-weight:600;white-space:nowrap">{}</span>',
                _("PLACEHOLDER — replace"),
            )
        return format_html('<span style="color:#2e7d32;font-size:11px">{}</span>', _("Real"))


class PublishableAdmin(PlaceholderBadgeMixin, TabbedTranslationAdmin):
    """
    Base admin for orderable, publishable, translatable content.
    Arabic and English fields are shown as tabs.
    """

    list_editable = ("order", "is_active")
    list_filter = ("is_active", "is_placeholder")
    actions = ("publish", "unpublish", "mark_as_real")
    save_on_top = True

    @admin.action(description=_("Publish selected items"))
    def publish(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, _("%d item(s) published.") % updated, messages.SUCCESS)

    @admin.action(description=_("Hide selected items from the website"))
    def unpublish(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, _("%d item(s) hidden.") % updated, messages.SUCCESS)

    @admin.action(description=_("Mark selected as real (no longer placeholder)"))
    def mark_as_real(self, request, queryset):
        updated = queryset.update(is_placeholder=False)
        self.message_user(request, _("%d item(s) marked as real content.") % updated, messages.SUCCESS)


class SingletonAdmin(TabbedTranslationAdmin):
    """Admin for single-row settings models: no list page, no add/delete."""

    save_on_top = True

    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        from django.shortcuts import redirect
        from django.urls import reverse

        obj = self.model.load()
        opts = self.model._meta
        return redirect(reverse(f"admin:{opts.app_label}_{opts.model_name}_change", args=[obj.pk]))


class TranslatedTabularInline(TranslationTabularInline):
    extra = 0


SEO_FIELDSET = (
    _("Search & social (optional)"),
    {
        "classes": ("collapse",),
        "fields": ("seo_title", "seo_description", "og_image"),
        "description": _("Overrides for Google results and link previews. Leave empty for sensible defaults."),
    },
)

PUBLISHING_FIELDSET = (
    _("Publishing"),
    {"fields": ("is_active", "order", "is_placeholder")},
)


def site_url(path: str) -> str:
    return f"{settings.SITE_URL}{path}"
