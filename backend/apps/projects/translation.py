from modeltranslation.translator import TranslationOptions, register

from .models import Project, ProjectCategory, ProjectImage


@register(ProjectCategory)
class ProjectCategoryTR(TranslationOptions):
    fields = ("title",)


@register(Project)
class ProjectTR(TranslationOptions):
    fields = (
        "title",
        "summary",
        "description",
        "scope",
        "location",
        "client",
        "cover_alt",
        "seo_title",
        "seo_description",
    )


@register(ProjectImage)
class ProjectImageTR(TranslationOptions):
    fields = ("caption", "alt")
