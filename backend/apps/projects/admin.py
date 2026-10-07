from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TranslationTabularInline

from apps.core.admin import PUBLISHING_FIELDSET, SEO_FIELDSET, PublishableAdmin, image_preview, site_url

from .models import Project, ProjectCategory, ProjectImage


class ProjectImageInline(TranslationTabularInline):
    model = ProjectImage
    extra = 1
    fields = ("preview", "image", "caption", "alt", "order")
    readonly_fields = ("preview",)

    @admin.display(description=_("Preview"))
    def preview(self, obj):
        return image_preview(obj.image, 56)


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(PublishableAdmin):
    list_display = ("title", "slug", "project_count", "placeholder_badge", "order", "is_active")
    search_fields = ("title_ar", "title_en", "slug")
    fields = ("title", "slug", "is_active", "order", "is_placeholder")

    def get_prepopulated_fields(self, request, obj=None):
        return {"slug": ("title_en",)}

    @admin.display(description=_("Projects"))
    def project_count(self, obj):
        return obj.projects.count()


@admin.register(Project)
class ProjectAdmin(PublishableAdmin):
    inlines = (ProjectImageInline,)
    list_display = (
        "cover_thumb",
        "title",
        "category",
        "status",
        "location",
        "completion_date",
        "featured",
        "placeholder_badge",
        "order",
        "is_active",
    )
    list_display_links = ("cover_thumb", "title")
    list_editable = ("featured", "order", "is_active")
    list_filter = ("status", "category", "featured", "is_active", "is_placeholder")
    list_select_related = ("category",)
    search_fields = ("title_ar", "title_en", "location_ar", "location_en", "client_ar", "client_en", "slug")
    date_hierarchy = "completion_date"
    filter_horizontal = ("services",)
    autocomplete_fields = ("category",)
    readonly_fields = ("cover_preview", "created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "status", "summary")}),
        (_("Cover"), {"fields": (("cover_image", "cover_preview"), "cover_alt")}),
        (_("Details"), {"fields": ("description", "scope", "services")}),
        (_("Facts"), {"fields": ("location", "client", ("start_date", "completion_date"), "area")}),
        (_("Home page"), {"fields": ("featured",)}),
        PUBLISHING_FIELDSET,
        SEO_FIELDSET,
        (_("History"), {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    def get_prepopulated_fields(self, request, obj=None):
        return {"slug": ("title_en",)}

    @admin.display(description=_("Cover"))
    def cover_thumb(self, obj):
        return image_preview(obj.cover_image, 36)

    @admin.display(description=_("Preview"))
    def cover_preview(self, obj):
        return image_preview(obj.cover_image, 120)

    def view_on_site(self, obj):
        return site_url(f"/projects/{obj.slug}")
