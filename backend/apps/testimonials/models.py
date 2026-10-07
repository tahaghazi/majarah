from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_image_upload


class TestimonialQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_active=True, consent_confirmed=True)


class Testimonial(TimeStampedModel):
    """
    A client testimonial. Real testimonials need the client's approval
    (consent_confirmed). Demo testimonials created for layout review are flagged
    is_placeholder and disappear from the public site at launch together with all
    other placeholder content.
    """

    name = models.CharField(_("client name"), max_length=120)
    position = models.CharField(_("position"), max_length=120, blank=True)
    company = models.CharField(_("company"), max_length=150, blank=True)
    content = models.TextField(_("testimonial"), max_length=1200)
    image = models.ImageField(
        _("photo or company logo"), upload_to=UploadTo("testimonials"), blank=True, validators=[validate_image_upload]
    )
    rating = models.PositiveSmallIntegerField(
        _("rating"),
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_("Optional, 1–5."),
    )
    project = models.ForeignKey(
        "projects.Project",
        verbose_name=_("related project"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonials",
    )
    consent_confirmed = models.BooleanField(
        _("client approved publication"),
        default=False,
        help_text=_("Testimonials are only shown publicly once the client's approval is confirmed."),
    )
    is_active = models.BooleanField(_("published"), default=True)
    is_placeholder = models.BooleanField(
        _("placeholder content"),
        default=False,
        help_text=_("Demo testimonial for layout review. Hidden from the public site at launch."),
    )
    order = models.PositiveIntegerField(_("display order"), default=0)

    objects = TestimonialQuerySet.as_manager()

    class Meta:
        verbose_name = _("testimonial")
        verbose_name_plural = _("testimonials")
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.name} — {self.company}" if self.company else self.name
