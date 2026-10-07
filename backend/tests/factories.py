"""factory_boy factories for every content model. Translated fields are set explicitly per language."""

import io
import zipfile

import factory
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.company.models import (
    Certification,
    CompanyProfile,
    Highlight,
    ProcessStep,
    SocialLink,
    Statistic,
    TeamMember,
    WorkingHours,
)
from apps.contact.models import ContactRequest
from apps.projects.models import Project, ProjectCategory, ProjectImage
from apps.services.models import Service
from apps.testimonials.models import Testimonial
from apps.website.models import PageSEO

# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------


def image_bytes(fmt: str = "PNG", size=(12, 8), color=(20, 60, 120)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt)
    return buf.getvalue()


def uploaded_image(name="photo.png", fmt="PNG", content_type="image/png", **kwargs) -> SimpleUploadedFile:
    return SimpleUploadedFile(name, image_bytes(fmt, **kwargs), content_type=content_type)


PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"


def office_zip_bytes(kind: str = "docx") -> bytes:
    """A minimal OOXML container (enough for content sniffing)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types/>')
        if kind == "docx":
            zf.writestr("word/document.xml", "<w:document/>")
        elif kind == "xlsx":
            zf.writestr("xl/workbook.xml", "<workbook/>")
        else:
            zf.writestr("readme.txt", "plain zip")
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Factories
# ---------------------------------------------------------------------------


class CompanyProfileFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CompanyProfile
        django_get_or_create = ("id",)

    id = 1
    name_ar = "خطوط المجرة للمقاولات"
    name_en = "Al-Majarah Lines Contracting"
    description_ar = "وصف الشركة"
    description_en = "Company description"
    about_ar = "الفقرة الأولى\n\nالفقرة الثانية"
    about_en = "First paragraph\n\nSecond paragraph"
    mission_ar = "الرسالة"
    mission_en = "Mission"
    phone = "+966500000000"
    email = "info@example.test"
    commercial_registration = "1010000000"
    vat_number = "300000000000003"
    is_placeholder = False


class WorkingHoursFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = WorkingHours

    company = factory.SubFactory(CompanyProfileFactory)
    day = WorkingHours.Day.SUNDAY
    opens = "08:00"
    closes = "17:00"


class SocialLinkFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SocialLink

    company = factory.SubFactory(CompanyProfileFactory)
    platform = SocialLink.Platform.LINKEDIN
    url = "https://www.linkedin.com/company/example"


class HighlightFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Highlight

    kind = Highlight.Kind.ADVANTAGE
    title_ar = factory.Sequence(lambda n: f"ميزة {n}")
    title_en = factory.Sequence(lambda n: f"Advantage {n}")
    description_ar = "وصف"
    description_en = "Description"


class ProcessStepFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ProcessStep

    title_ar = factory.Sequence(lambda n: f"خطوة {n}")
    title_en = factory.Sequence(lambda n: f"Step {n}")


class StatisticFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Statistic

    value = 25
    suffix = "+"
    label_ar = "مشروع"
    label_en = "Projects"


class TeamMemberFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = TeamMember

    name_ar = factory.Sequence(lambda n: f"عضو {n}")
    name_en = factory.Sequence(lambda n: f"Member {n}")
    position_ar = "مهندس"
    position_en = "Engineer"


class CertificationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Certification

    name_ar = "شهادة"
    name_en = "Certificate"
    issuer_ar = "جهة"
    issuer_en = "Issuer"


class ServiceFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Service

    title_ar = factory.Sequence(lambda n: f"خدمة {n}")
    title_en = factory.Sequence(lambda n: f"Service {n}")
    short_description_ar = "وصف قصير"
    short_description_en = "Short description"
    description_ar = "فقرة أولى\n\nفقرة ثانية"
    description_en = "First paragraph\n\nSecond paragraph"
    scope_ar = "بند أول\nبند ثاني"
    scope_en = "- First item\n• Second item"


class ProjectCategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ProjectCategory

    title_ar = factory.Sequence(lambda n: f"تصنيف {n}")
    title_en = factory.Sequence(lambda n: f"Category {n}")


class ProjectFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Project
        skip_postgeneration_save = True

    title_ar = factory.Sequence(lambda n: f"مشروع {n}")
    title_en = factory.Sequence(lambda n: f"Project {n}")
    summary_ar = "ملخص"
    summary_en = "Summary"
    location_ar = "الرياض"
    location_en = "Riyadh"
    client_ar = "عميل"
    client_en = "Client"
    category = factory.SubFactory(ProjectCategoryFactory)
    cover_image = factory.django.ImageField(width=16, height=9, format="JPEG", filename="cover.jpg")

    @factory.post_generation
    def services(self, create, extracted, **kwargs):
        if create and extracted:
            self.services.set(extracted)


class ProjectImageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ProjectImage

    project = factory.SubFactory(ProjectFactory)
    image = factory.django.ImageField(width=8, height=6, format="PNG", filename="gallery.png")
    caption_ar = "صورة"
    caption_en = "Picture"


class TestimonialFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Testimonial

    name_ar = factory.Sequence(lambda n: f"عميل {n}")
    name_en = factory.Sequence(lambda n: f"Client {n}")
    content_ar = "خدمة ممتازة"
    content_en = "Excellent service"
    rating = 5
    consent_confirmed = True


class PageSEOFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PageSEO
        django_get_or_create = ("page",)

    page = PageSEO.Page.HOME
    title_ar = "الرئيسية"
    title_en = "Home"


class ContactRequestFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ContactRequest

    name = "Private Person"
    phone = "+966511111111"
    email = "private.person@example.test"
    message = "I would like a quote for a villa."
    internal_notes = "secret internal note"


# Names starting with "Test" would otherwise be picked up by pytest collection.
TestimonialFactory.__test__ = False
