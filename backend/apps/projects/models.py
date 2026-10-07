from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import PublishableModel, SEOModel, SluggedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_image_upload


class ProjectCategory(SluggedModel, PublishableModel):
    title = models.CharField(_("name"), max_length=80)

    class Meta(PublishableModel.Meta):
        verbose_name = _("project category")
        verbose_name_plural = _("project categories")

    def __str__(self):
        return self.title


class Project(SluggedModel, SEOModel, PublishableModel):
    class Status(models.TextChoices):
        COMPLETED = "completed", _("Completed")
        IN_PROGRESS = "in_progress", _("In progress")
        UPCOMING = "upcoming", _("Upcoming")

    title = models.CharField(_("title"), max_length=150)
    category = models.ForeignKey(
        ProjectCategory,
        verbose_name=_("category"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
    )
    services = models.ManyToManyField(
        "services.Service",
        verbose_name=_("services delivered"),
        blank=True,
        related_name="projects",
    )
    summary = models.CharField(_("summary"), max_length=260, help_text=_("One or two sentences for cards."))
    description = models.TextField(_("description"), blank=True, help_text=_("Separate paragraphs with a blank line."))
    scope = models.TextField(_("scope of work"), blank=True, help_text=_("One item per line."))
    location = models.CharField(_("location"), max_length=120, blank=True)
    client = models.CharField(
        _("client"), max_length=150, blank=True, help_text=_("Only publish with the client's permission.")
    )
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.COMPLETED)
    start_date = models.DateField(_("start date"), null=True, blank=True)
    completion_date = models.DateField(_("completion date"), null=True, blank=True)
    area = models.CharField(_("built-up area"), max_length=40, blank=True, help_text=_("e.g. 12,000 m²"))
    cover_image = models.ImageField(
        _("cover image"),
        upload_to=UploadTo("projects/covers"),
        validators=[validate_image_upload],
        width_field="cover_width",
        height_field="cover_height",
    )
    cover_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    cover_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    cover_alt = models.CharField(_("cover description (alt text)"), max_length=200, blank=True)
    featured = models.BooleanField(_("feature on home page"), default=False, db_index=True)

    class Meta(PublishableModel.Meta):
        verbose_name = _("project")
        verbose_name_plural = _("projects")
        ordering = ["order", "-completion_date", "-id"]

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(
        _("image"),
        upload_to=UploadTo("projects/gallery"),
        validators=[validate_image_upload],
        width_field="width",
        height_field="height",
    )
    width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    caption = models.CharField(_("caption"), max_length=200, blank=True)
    alt = models.CharField(_("description (alt text)"), max_length=200, blank=True)
    order = models.PositiveIntegerField(_("order"), default=0)

    class Meta:
        verbose_name = _("gallery image")
        verbose_name_plural = _("gallery images")
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"{self.project} #{self.pk}"
