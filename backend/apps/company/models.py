"""
Company identity: who the company is, how to reach it, and the editorial
content of the About page (values, team, certifications, statistics).
"""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.choices import Icon
from apps.core.models import PublishableModel, SingletonModel, TimeStampedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_image_upload


class CompanyProfile(SingletonModel, TimeStampedModel):
    # Identity
    name = models.CharField(_("company name"), max_length=150)
    short_name = models.CharField(_("short name"), max_length=60, blank=True)
    tagline = models.CharField(_("tagline"), max_length=200, blank=True)
    logo = models.ImageField(
        _("logo"),
        upload_to=UploadTo("brand"),
        blank=True,
        validators=[validate_image_upload],
        help_text=_("Optional. The website ships with the official logo; upload only to replace it."),
    )
    founded_year = models.PositiveIntegerField(
        _("year founded"),
        null=True,
        blank=True,
        validators=[MinValueValidator(1900), MaxValueValidator(2100)],
        help_text=_("Leave empty until confirmed — it is shown publicly."),
    )
    commercial_registration = models.CharField(_("commercial registration no."), max_length=50, blank=True)
    vat_number = models.CharField(_("VAT number"), max_length=50, blank=True)

    # Editorial
    description = models.TextField(
        _("short description"),
        blank=True,
        help_text=_("One or two sentences. Used on the home page and in search results."),
    )
    about = models.TextField(
        _("company story"), blank=True, help_text=_("Long-form About text. Separate paragraphs with a blank line.")
    )
    mission = models.TextField(_("mission"), blank=True)
    vision = models.TextField(_("vision"), blank=True)
    quality_statement = models.TextField(_("quality commitment"), blank=True)
    safety_statement = models.TextField(_("health & safety commitment"), blank=True)

    # Contact
    phone = models.CharField(_("phone"), max_length=30, blank=True)
    phone_secondary = models.CharField(_("secondary phone"), max_length=30, blank=True)
    whatsapp = models.CharField(
        _("WhatsApp number"), max_length=30, blank=True, help_text=_("International format, e.g. +9665XXXXXXXX")
    )
    email = models.EmailField(_("email"), blank=True)
    email_secondary = models.EmailField(_("secondary email"), blank=True)
    address = models.CharField(_("street address"), max_length=255, blank=True)
    city = models.CharField(_("city"), max_length=100, blank=True)
    region = models.CharField(_("region / province"), max_length=100, blank=True)
    postal_code = models.CharField(_("postal code"), max_length=20, blank=True)
    country_code = models.CharField(_("country code"), max_length=2, blank=True, help_text=_("ISO code, e.g. SA"))
    latitude = models.DecimalField(_("latitude"), max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(_("longitude"), max_digits=9, decimal_places=6, null=True, blank=True)
    map_url = models.URLField(_("map link"), blank=True, help_text=_("Google Maps share link for 'Get directions'."))

    is_placeholder = models.BooleanField(
        _("contains placeholder content"),
        default=True,
        help_text=_("Untick once every field above contains confirmed company information."),
    )

    class Meta:
        verbose_name = _("company profile")
        verbose_name_plural = _("company profile")

    def __str__(self):
        return self.name or str(_("Company profile"))


class WorkingHours(models.Model):
    class Day(models.IntegerChoices):
        SATURDAY = 6, _("Saturday")
        SUNDAY = 0, _("Sunday")
        MONDAY = 1, _("Monday")
        TUESDAY = 2, _("Tuesday")
        WEDNESDAY = 3, _("Wednesday")
        THURSDAY = 4, _("Thursday")
        FRIDAY = 5, _("Friday")

    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name="working_hours")
    day = models.PositiveSmallIntegerField(_("day"), choices=Day.choices)
    is_closed = models.BooleanField(_("closed"), default=False)
    opens = models.TimeField(_("opens"), null=True, blank=True)
    closes = models.TimeField(_("closes"), null=True, blank=True)

    class Meta:
        verbose_name = _("working hours")
        verbose_name_plural = _("working hours")
        ordering = ["day"]
        constraints = [models.UniqueConstraint(fields=["company", "day"], name="unique_working_day")]

    def __str__(self):
        return self.get_day_display()

    def clean(self):
        from django.core.exceptions import ValidationError

        if not self.is_closed and (self.opens is None or self.closes is None):
            raise ValidationError(_("Set opening and closing times, or mark the day as closed."))


class SocialLink(models.Model):
    class Platform(models.TextChoices):
        LINKEDIN = "linkedin", "LinkedIn"
        X = "x", "X (Twitter)"
        INSTAGRAM = "instagram", "Instagram"
        FACEBOOK = "facebook", "Facebook"
        YOUTUBE = "youtube", "YouTube"
        SNAPCHAT = "snapchat", "Snapchat"
        TIKTOK = "tiktok", "TikTok"

    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name="social_links")
    platform = models.CharField(_("platform"), max_length=20, choices=Platform.choices)
    url = models.URLField(_("profile URL"))
    order = models.PositiveIntegerField(_("order"), default=0)

    class Meta:
        verbose_name = _("social link")
        verbose_name_plural = _("social links")
        ordering = ["order", "id"]

    def __str__(self):
        return self.get_platform_display()


class Highlight(PublishableModel):
    """
    Short titled statements with an icon. ``kind`` decides where they appear:
    core values on the About page, or competitive advantages in "Why us".
    """

    class Kind(models.TextChoices):
        VALUE = "value", _("Core value (About page)")
        ADVANTAGE = "advantage", _("Advantage (Why choose us)")

    kind = models.CharField(_("type"), max_length=20, choices=Kind.choices, db_index=True)
    icon = models.CharField(_("icon"), max_length=30, choices=Icon.choices, default=Icon.CHECK)
    title = models.CharField(_("title"), max_length=120)
    description = models.TextField(_("description"), max_length=400, blank=True)

    class Meta(PublishableModel.Meta):
        verbose_name = _("value / advantage")
        verbose_name_plural = _("values & advantages")

    def __str__(self):
        return self.title


class ProcessStep(PublishableModel):
    title = models.CharField(_("title"), max_length=120)
    description = models.TextField(_("description"), max_length=400, blank=True)

    class Meta(PublishableModel.Meta):
        verbose_name = _("process step")
        verbose_name_plural = _("process steps")

    def __str__(self):
        return self.title


class Statistic(PublishableModel):
    """A headline figure. Must be a verified, real number before it is unflagged."""

    value = models.PositiveIntegerField(_("number"))
    prefix = models.CharField(_("prefix"), max_length=5, blank=True)
    suffix = models.CharField(_("suffix"), max_length=10, blank=True, help_text=_("e.g. + or %"))
    label = models.CharField(_("label"), max_length=80)

    class Meta(PublishableModel.Meta):
        verbose_name = _("statistic")
        verbose_name_plural = _("statistics")

    def __str__(self):
        return f"{self.prefix}{self.value}{self.suffix} {self.label}"


class TeamMember(PublishableModel):
    name = models.CharField(_("name"), max_length=120)
    position = models.CharField(_("position"), max_length=120)
    photo = models.ImageField(
        _("photo"),
        upload_to=UploadTo("team"),
        blank=True,
        validators=[validate_image_upload],
        width_field="photo_width",
        height_field="photo_height",
    )
    photo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    photo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    bio = models.TextField(_("short bio"), max_length=500, blank=True)
    linkedin = models.URLField(_("LinkedIn"), blank=True)

    class Meta(PublishableModel.Meta):
        verbose_name = _("team member")
        verbose_name_plural = _("team members")

    def __str__(self):
        return self.name


class Certification(PublishableModel):
    name = models.CharField(_("name"), max_length=150)
    issuer = models.CharField(_("issuing body"), max_length=150, blank=True)
    reference = models.CharField(_("certificate / licence no."), max_length=80, blank=True)
    valid_until = models.DateField(_("valid until"), null=True, blank=True)
    image = models.ImageField(
        _("certificate image / badge"),
        upload_to=UploadTo("certifications"),
        blank=True,
        validators=[validate_image_upload],
    )

    class Meta(PublishableModel.Meta):
        verbose_name = _("certification / licence")
        verbose_name_plural = _("certifications & licences")

    def __str__(self):
        return self.name
