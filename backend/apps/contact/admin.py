from django.contrib import admin, messages
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import ContactRequest

STATUS_COLORS = {
    "new": "#1d4ed8",
    "in_progress": "#b45309",
    "responded": "#047857",
    "closed": "#6b7280",
    "spam": "#b91c1c",
}


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "status_badge", "kind", "name", "phone", "email", "service", "has_attachment")
    list_display_links = ("created_at", "name")
    list_filter = ("status", "kind", "service", "language", "created_at")
    search_fields = ("name", "phone", "email", "company", "message")
    date_hierarchy = "created_at"
    list_per_page = 50
    list_select_related = ("service",)
    actions = ("mark_in_progress", "mark_responded", "mark_closed", "mark_spam")
    readonly_fields = (
        "kind",
        "name",
        "phone",
        "email",
        "company",
        "service",
        "message",
        "attachment_link",
        "language",
        "source_page",
        "ip_address",
        "user_agent",
        "created_at",
        "updated_at",
    )
    fieldsets = (
        (_("Request"), {"fields": ("kind", "service", "message", "attachment_link")}),
        (_("Contact"), {"fields": ("name", "phone", "email", "company")}),
        (_("Handling"), {"fields": ("status", "internal_notes")}),
        (
            _("Technical details"),
            {
                "classes": ("collapse",),
                "fields": ("language", "source_page", "ip_address", "user_agent", "created_at", "updated_at"),
            },
        ),
    )

    def has_add_permission(self, request):
        return False

    @admin.display(description=_("Status"), ordering="status")
    def status_badge(self, obj):
        return format_html(
            '<span style="color:#fff;background:{};padding:2px 8px;border-radius:10px;font-size:11px">{}</span>',
            STATUS_COLORS.get(obj.status, "#6b7280"),
            obj.get_status_display(),
        )

    @admin.display(description=_("File"), boolean=True)
    def has_attachment(self, obj):
        return bool(obj.attachment)

    @admin.display(description=_("Attachment"))
    def attachment_link(self, obj):
        if not obj.attachment:
            return "—"
        return format_html('<a href="{}">{}</a>', reverse("contact-attachment", args=[obj.pk]), _("Download (secure)"))

    def _set_status(self, request, queryset, status):
        n = queryset.update(status=status)
        self.message_user(request, _("%d request(s) updated.") % n, messages.SUCCESS)

    @admin.action(description=_("Mark as in progress"))
    def mark_in_progress(self, request, qs):
        self._set_status(request, qs, ContactRequest.Status.IN_PROGRESS)

    @admin.action(description=_("Mark as responded"))
    def mark_responded(self, request, qs):
        self._set_status(request, qs, ContactRequest.Status.RESPONDED)

    @admin.action(description=_("Mark as closed"))
    def mark_closed(self, request, qs):
        self._set_status(request, qs, ContactRequest.Status.CLOSED)

    @admin.action(description=_("Mark as spam"))
    def mark_spam(self, request, qs):
        self._set_status(request, qs, ContactRequest.Status.SPAM)
