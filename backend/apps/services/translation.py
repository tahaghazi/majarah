from modeltranslation.translator import TranslationOptions, register

from .models import Service


@register(Service)
class ServiceTR(TranslationOptions):
    fields = ("title", "short_description", "description", "scope", "seo_title", "seo_description")
