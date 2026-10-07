from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.choices import Icon
from apps.core.models import PublishableModel, SEOModel, SluggedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_image_upload


class Service(SluggedModel, SEOModel, PublishableModel):
    title = models.CharField(_("title"), max_length=120)
    short_description = models.CharField(
        _("short description"), max_length=240, help_text=_("One or two sentences for cards and listings.")
    )
    description = models.TextField(
        _("full description"), blank=True, help_text=_("Separate paragraphs with a blank line.")
    )
    scope = models.TextField(
        _("what's included"),
        blank=True,
        help_text=_("One item per line, e.g. 'Structural works'. Shown as a list on the service page."),
    )
    icon = models.CharField(_("icon"), max_length=30, choices=Icon.choices, default=Icon.BUILDING)
    cover_image = models.ImageField(
        _("cover image"),
        upload_to=UploadTo("services"),
        blank=True,
        validators=[validate_image_upload],
        width_field="cover_width",
        height_field="cover_height",
    )
    cover_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    cover_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    featured = models.BooleanField(_("show on home page"), default=True)

    class Meta(PublishableModel.Meta):
        verbose_name = _("service")
        verbose_name_plural = _("services")

    def __str__(self):
        return self.title
