from modeltranslation.translator import TranslationOptions, register

from .models import PageSEO, SiteSettings


@register(SiteSettings)
class SiteSettingsTR(TranslationOptions):
    fields = (
        "hero_eyebrow",
        "hero_title",
        "hero_subtitle",
        "hero_image_alt",
        "statement",
        "cta_title",
        "cta_text",
        "default_seo_description",
    )


@register(PageSEO)
class PageSEOTR(TranslationOptions):
    fields = ("title", "description")
