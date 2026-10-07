from modeltranslation.translator import TranslationOptions, register

from .models import Certification, CompanyProfile, Highlight, ProcessStep, Statistic, TeamMember


@register(CompanyProfile)
class CompanyProfileTR(TranslationOptions):
    fields = (
        "name",
        "short_name",
        "tagline",
        "description",
        "about",
        "mission",
        "vision",
        "quality_statement",
        "safety_statement",
        "address",
        "city",
        "region",
    )


@register(Highlight)
class HighlightTR(TranslationOptions):
    fields = ("title", "description")


@register(ProcessStep)
class ProcessStepTR(TranslationOptions):
    fields = ("title", "description")


@register(Statistic)
class StatisticTR(TranslationOptions):
    fields = ("label",)


@register(TeamMember)
class TeamMemberTR(TranslationOptions):
    fields = ("name", "position", "bio")


@register(Certification)
class CertificationTR(TranslationOptions):
    fields = ("name", "issuer")
