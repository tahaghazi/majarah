"""
Website-level settings: hero and call-to-action copy, imagery for static
pages, default/global SEO and per-page SEO for the fixed pages.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import SingletonModel, TimeStampedModel
from apps.core.uploads import UploadTo
from apps.core.validators import validate_image_upload, validate_video_upload


def _image(label, prefix, **kwargs):
    return models.ImageField(
        label, upload_to=UploadTo(prefix), blank=True, validators=[validate_image_upload], **kwargs
    )


class SiteSettings(SingletonModel, TimeStampedModel):
    class HeroMode(models.TextChoices):
        ILLUSTRATION = "illustration", _("Animated night-sky illustration")
        PHOTO = "photo", _("Photo behind the animated lines")
        VIDEO = "video", _("Video behind the animated lines")

    # Home hero
    hero_eyebrow = models.CharField(_("hero eyebrow"), max_length=80, blank=True)
    hero_title = models.CharField(_("hero headline"), max_length=140, blank=True)
    hero_subtitle = models.TextField(_("hero supporting text"), max_length=300, blank=True)
    hero_image = _image(_("hero image"), "site", width_field="hero_image_width", height_field="hero_image_height")
    hero_image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    hero_image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    hero_image_alt = models.CharField(_("hero image description (alt text)"), max_length=200, blank=True)
    hero_mode = models.CharField(
        _("hero background"),
        max_length=20,
        choices=HeroMode.choices,
        default=HeroMode.ILLUSTRATION,
        help_text=_("Photo and video modes fall back to the illustration until the file is uploaded."),
    )
    hero_video = models.FileField(
        _("hero video"),
        upload_to=UploadTo("site/video"),
        blank=True,
        validators=[validate_video_upload],
        help_text=_("MP4 or WebM, silent, 10–20 seconds, up to 40 MB. The hero image is used as its poster."),
    )
    intro_animation = models.BooleanField(
        _("logo entrance animation"),
        default=True,
        help_text=_("Plays once per visit when the home page opens."),
    )

    # Home statement (large sentence under the hero)
    statement = models.TextField(
        _("home statement"),
        max_length=320,
        blank=True,
        help_text=_("One or two sentences about the company's promise. Leave empty for the built-in text."),
    )

    # Imagery for editorial sections
    intro_image = _image(
        _("company introduction image"),
        "site",
        help_text=_("Home page 'About us' section."),
        width_field="intro_image_width",
        height_field="intro_image_height",
    )
    intro_image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    intro_image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    about_image = _image(
        _("about page image"), "site", width_field="about_image_width", height_field="about_image_height"
    )
    about_image_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    about_image_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    # Closing call-to-action
    cta_title = models.CharField(_("call-to-action headline"), max_length=120, blank=True)
    cta_text = models.TextField(_("call-to-action text"), max_length=300, blank=True)

    # Global SEO
    default_seo_description = models.CharField(_("default meta description"), max_length=170, blank=True)
    default_og_image = _image(_("default social sharing image"), "seo", help_text=_("1200×630 recommended."))
    google_site_verification = models.CharField(_("Google Search Console token"), max_length=100, blank=True)

    preview_placeholders = models.BooleanField(
        _("preview placeholder content"),
        default=True,
        help_text=_(
            "While ticked, items flagged as placeholder are visible on the website (with a "
            "'sample' marker) so the layout can be reviewed. Untick before going live."
        ),
    )

    class Meta:
        verbose_name = _("website settings")
        verbose_name_plural = _("website settings")

    def __str__(self):
        return str(_("Website settings"))


class PageSEO(TimeStampedModel):
    class Page(models.TextChoices):
        HOME = "home", _("Home")
        ABOUT = "about", _("About")
        SERVICES = "services", _("Services")
        PROJECTS = "projects", _("Projects")
        CONTACT = "contact", _("Contact")

    page = models.CharField(_("page"), max_length=20, choices=Page.choices, unique=True)
    title = models.CharField(_("SEO title"), max_length=70, blank=True)
    description = models.CharField(_("meta description"), max_length=170, blank=True)
    og_image = _image(_("social sharing image"), "seo")

    class Meta:
        verbose_name = _("page SEO")
        verbose_name_plural = _("page SEO")
        ordering = ["page"]

    def __str__(self):
        return self.get_page_display()
