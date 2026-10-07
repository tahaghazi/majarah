from django.core.files.storage import storages
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_attachment


def private_storage():
    return storages["private"]


class ContactRequest(TimeStampedModel):
    """
    An enquiry or quote request submitted through the website.
    Designed to grow into a lightweight CRM / quote pipeline later.
    """

    class Status(models.TextChoices):
        NEW = "new", _("New")
        IN_PROGRESS = "in_progress", _("In progress")
        RESPONDED = "responded", _("Responded")
        CLOSED = "closed", _("Closed")
        SPAM = "spam", _("Spam")

    class Kind(models.TextChoices):
        GENERAL = "general", _("General enquiry")
        QUOTE = "quote", _("Quote request")

    kind = models.CharField(_("type"), max_length=20, choices=Kind.choices, default=Kind.GENERAL)
    name = models.CharField(_("name"), max_length=120)
    phone = models.CharField(_("phone"), max_length=30)
    email = models.EmailField(_("email"), blank=True)
    company = models.CharField(_("company"), max_length=150, blank=True)
    service = models.ForeignKey(
        "services.Service",
        verbose_name=_("service of interest"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contact_requests",
    )
    message = models.TextField(_("message"), max_length=5000, blank=True)
    attachment = models.FileField(
        _("attachment"),
        upload_to=UploadTo("contact"),
        storage=private_storage,
        blank=True,
        validators=[validate_attachment],
    )
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.NEW, db_index=True)
    internal_notes = models.TextField(_("internal notes"), blank=True)
    language = models.CharField(_("language"), max_length=5, blank=True)
    source_page = models.CharField(_("submitted from"), max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(_("IP address"), null=True, blank=True)
    user_agent = models.CharField(_("browser"), max_length=255, blank=True)

    class Meta:
        verbose_name = _("contact request")
        verbose_name_plural = _("contact requests")
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

    def __str__(self):
        return f"{self.name} ({self.created_at:%Y-%m-%d})" if self.created_at else self.name
