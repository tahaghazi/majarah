"""
Reusable abstract building blocks shared by every content app.

Concrete models compose these instead of re-declaring the same fields, which
keeps the admin, serializers and API behaviour consistent across domains.
"""

from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from .uploads import UploadTo
from .validators import validate_image_upload


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        abstract = True


class PublishableQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_active=True)


class PublishableModel(TimeStampedModel):
    """Content that editors can hide, reorder and flag as placeholder."""

    is_active = models.BooleanField(
        _("published"), default=True, help_text=_("Untick to hide this item from the website.")
    )
    order = models.PositiveIntegerField(
        _("display order"), default=0, db_index=True, help_text=_("Lower numbers appear first.")
    )
    is_placeholder = models.BooleanField(
        _("placeholder content"),
        default=False,
        help_text=_(
            "Marks sample/placeholder text that must be replaced with real company "
            "information before launch. Placeholder items are hidden from the public "
            "site unless 'Preview placeholder content' is enabled in Website settings."
        ),
    )

    objects = PublishableQuerySet.as_manager()

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class SEOModel(models.Model):
    """Optional per-object overrides for search and social metadata."""

    seo_title = models.CharField(
        _("SEO title"), max_length=70, blank=True, help_text=_("Leave empty to use the item title.")
    )
    seo_description = models.CharField(
        _("meta description"),
        max_length=170,
        blank=True,
        help_text=_("Shown in search results. Leave empty to use the short description."),
    )
    og_image = models.ImageField(
        _("social sharing image"),
        upload_to=UploadTo("seo"),
        blank=True,
        validators=[validate_image_upload],
        help_text=_("1200×630 recommended. Falls back to the cover image."),
    )

    class Meta:
        abstract = True


class SluggedModel(models.Model):
    """
    URL slug generated from the English title when present (clean ASCII URLs),
    otherwise from the Arabic title (Unicode slug). Editors may override it.
    """

    slug = models.SlugField(
        _("URL slug"),
        max_length=140,
        unique=True,
        allow_unicode=True,
        blank=True,
        help_text=_("Used in the page address. Generated automatically if left empty."),
    )
    slug_source_fields = ("title_en", "title_ar", "title")

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._unique_slug(slugify(self._slug_source(), allow_unicode=True) or "item")
        super().save(*args, **kwargs)

    def _slug_source(self) -> str:
        for field in self.slug_source_fields:
            value = getattr(self, field, None)
            if value:
                return value
        return ""

    def _unique_slug(self, base: str) -> str:
        base = base[:120]
        candidate, n = base, 2
        qs = type(self)._default_manager.exclude(pk=self.pk)
        while qs.filter(slug=candidate).exists():
            candidate = f"{base}-{n}"
            n += 1
        return candidate


class SingletonModel(models.Model):
    """A model with exactly one row (pk=1), e.g. company profile or site settings."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        if self._state.adding:
            # A fresh instance overwrites the existing row via UPDATE, where
            # auto_now_add fields are not filled in — keep the stored values.
            created = [f.attname for f in self._meta.concrete_fields if getattr(f, "auto_now_add", False)]
            row = type(self)._default_manager.filter(pk=1).values(*created).first() if created else None
            for attname in row or ():
                if getattr(self, attname) is None:
                    setattr(self, attname, row[attname])
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):  # pragma: no cover - guarded in admin too
        return (0, {})

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj
