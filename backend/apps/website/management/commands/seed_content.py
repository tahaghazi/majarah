"""
Seed the initial content structure.

Creates ONLY:
  * facts known from the logo (company name in Arabic and English), and
  * clearly flagged PLACEHOLDER copy for qualitative sections, so the site can be
    reviewed before real content arrives.

It never invents projects, clients, testimonials, contact details, dates,
certifications or real statistics. Statistic values are 0 and flagged.

Safe to run repeatedly: existing records are left untouched.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.company.models import CompanyProfile, Highlight, ProcessStep, Statistic
from apps.projects.models import ProjectCategory
from apps.services.models import Service
from apps.website.models import PageSEO, SiteSettings

PH_AR = "نص مؤقت — يُستبدل بالمحتوى المعتمد."
PH_EN = "Placeholder text — replace with approved content."

SERVICES = [
    (
        "building",
        "المقاولات العامة",
        "General Contracting",
        "تنفيذ مشاريع البناء المتكاملة من التأسيس حتى التسليم.",
        "End-to-end delivery of building projects, from groundwork to handover.",
    ),
    (
        "layers",
        "الأعمال الإنشائية والمدنية",
        "Civil & Structural Works",
        "أعمال الخرسانة والهياكل الإنشائية والأساسات وفق المواصفات الهندسية.",
        "Concrete, structural frames and foundations built to engineering specification.",
    ),
    (
        "brush",
        "التشطيبات المعمارية",
        "Architectural Finishing",
        "تشطيبات داخلية وخارجية بجودة عالية وتفاصيل دقيقة.",
        "Interior and exterior finishing with precise detailing.",
    ),
    (
        "bolt",
        "الأعمال الكهروميكانيكية",
        "MEP Works",
        "تنفيذ أنظمة الكهرباء والسباكة والتكييف.",
        "Electrical, plumbing and HVAC systems installation.",
    ),
    (
        "road",
        "البنية التحتية",
        "Infrastructure Works",
        "أعمال الطرق والشبكات والمرافق العامة.",
        "Roads, networks and public utility works.",
    ),
    (
        "tools",
        "الترميم والصيانة",
        "Renovation & Maintenance",
        "إعادة تأهيل المباني القائمة وصيانتها.",
        "Rehabilitation and maintenance of existing buildings.",
    ),
]

ADVANTAGES = [
    (
        "check",
        "الجودة",
        "Quality",
        "معايير جودة واضحة في كل مرحلة من مراحل التنفيذ.",
        "Clear quality standards at every stage of execution.",
    ),
    (
        "compass",
        "الخبرة الهندسية",
        "Engineering Expertise",
        "حلول هندسية مدروسة لكل مشروع.",
        "Considered engineering solutions for every project.",
    ),
    (
        "helmet",
        "السلامة أولاً",
        "Safety First",
        "بيئة عمل آمنة والتزام بأنظمة السلامة المهنية.",
        "Safe worksites and adherence to occupational safety rules.",
    ),
    (
        "handshake",
        "الموثوقية",
        "Reliability",
        "التزامات واضحة وتواصل شفاف مع العملاء.",
        "Clear commitments and transparent communication.",
    ),
    ("users", "فريق محترف", "Professional Team", "مهندسون وفنيون مؤهلون.", "Qualified engineers and technicians."),
    (
        "chart",
        "إدارة المشاريع",
        "Project Management",
        "تخطيط ومتابعة دقيقة للتكلفة والجدول الزمني.",
        "Disciplined planning and control of cost and schedule.",
    ),
    (
        "clock",
        "التسليم في الموعد",
        "Timely Delivery",
        "احترام الجداول الزمنية المتفق عليها.",
        "Respecting agreed timelines.",
    ),
]

VALUES = [
    ("shield", "النزاهة", "Integrity"),
    ("target", "الدقة", "Precision"),
    ("helmet", "السلامة", "Safety"),
    ("handshake", "الالتزام", "Commitment"),
    ("star", "التميّز", "Excellence"),
]

PROCESS = [
    ("الاستشارة", "Consultation", "فهم احتياجات المشروع وأهدافه.", "Understanding the project's needs and goals."),
    ("التخطيط", "Planning", "إعداد الجدول الزمني والميزانية وخطة التنفيذ.", "Schedule, budget and execution plan."),
    (
        "التصميم والهندسة",
        "Design & Engineering",
        "تطوير الحلول الفنية والمخططات التنفيذية.",
        "Technical solutions and construction drawings.",
    ),
    (
        "التنفيذ",
        "Construction",
        "تنفيذ الأعمال في الموقع بإشراف هندسي.",
        "On-site execution under engineering supervision.",
    ),
    (
        "ضبط الجودة",
        "Quality Control",
        "فحص واختبار الأعمال وفق المواصفات.",
        "Inspection and testing against specifications.",
    ),
    ("التسليم", "Delivery", "تسليم المشروع مع الوثائق والدعم اللازم.", "Handover with documentation and support."),
]

STATS = [
    ("مشروع منجز", "Projects completed", "+"),
    ("سنوات من الخبرة", "Years of experience", "+"),
    ("مهندس وفني", "Engineers & technicians", "+"),
    ("نسبة الالتزام بالمواعيد", "On-time delivery", "%"),
]

CATEGORIES = [
    ("سكني", "Residential"),
    ("تجاري", "Commercial"),
    ("بنية تحتية", "Infrastructure"),
    ("صناعي", "Industrial"),
]


class Command(BaseCommand):
    help = "Seed company identity (from the logo) and clearly-flagged placeholder content."

    @transaction.atomic
    def handle(self, *args, **options):
        company = CompanyProfile.load()
        if not company.name_ar:
            company.name_ar = "خطوط المجرة للمقاولات"
            company.name_en = "Al-Majarah Lines Contracting"
            company.short_name_ar = "خطوط المجرة"
            company.short_name_en = "Al-Majarah Lines"
            company.description_ar = (
                "شركة مقاولات تقدّم أعمال البناء والتشييد بدقة هندسية والتزام بالجودة والسلامة. " + PH_AR
            )
            company.description_en = (
                "A contracting company delivering construction works with engineering precision and a "
                "commitment to quality and safety. " + PH_EN
            )
            company.about_ar = PH_AR + "\n\n" + "اكتب هنا قصة الشركة: كيف بدأت، وما الذي يميز طريقة عملها."
            company.about_en = (
                PH_EN + "\n\n" + "Write the company story here: how it began and what defines its way of working."
            )
            company.mission_ar = "رسالة الشركة — " + PH_AR
            company.mission_en = "Company mission — " + PH_EN
            company.vision_ar = "رؤية الشركة — " + PH_AR
            company.vision_en = "Company vision — " + PH_EN
            company.quality_statement_ar = "التزام الجودة — " + PH_AR
            company.quality_statement_en = "Quality commitment — " + PH_EN
            company.safety_statement_ar = "التزام الصحة والسلامة — " + PH_AR
            company.safety_statement_en = "Health & safety commitment — " + PH_EN
            company.is_placeholder = True
            company.save()
            self.stdout.write("  company profile")

        SiteSettings.load()
        for page in PageSEO.Page.values:
            PageSEO.objects.get_or_create(page=page)

        self._seed(
            Service,
            [
                dict(
                    icon=i,
                    title_ar=ta,
                    title_en=te,
                    short_description_ar=da,
                    short_description_en=de,
                    description_ar=da + "\n\n" + PH_AR,
                    description_en=de + "\n\n" + PH_EN,
                    order=n,
                )
                for n, (i, ta, te, da, de) in enumerate(SERVICES)
            ],
            "services",
        )
        self._seed(
            Highlight,
            [
                dict(kind="advantage", icon=i, title_ar=ta, title_en=te, description_ar=da, description_en=de, order=n)
                for n, (i, ta, te, da, de) in enumerate(ADVANTAGES)
            ],
            "advantages",
            kind="advantage",
        )
        self._seed(
            Highlight,
            [dict(kind="value", icon=i, title_ar=ta, title_en=te, order=n) for n, (i, ta, te) in enumerate(VALUES)],
            "values",
            kind="value",
        )
        self._seed(
            ProcessStep,
            [
                dict(title_ar=ta, title_en=te, description_ar=da, description_en=de, order=n)
                for n, (ta, te, da, de) in enumerate(PROCESS)
            ],
            "process steps",
        )
        self._seed(
            Statistic,
            [dict(value=0, label_ar=la, label_en=le, suffix=s, order=n) for n, (la, le, s) in enumerate(STATS)],
            "statistics (value 0 — replace with verified figures)",
        )
        self._seed(
            ProjectCategory,
            [dict(title_ar=ta, title_en=te, order=n) for n, (ta, te) in enumerate(CATEGORIES)],
            "project categories",
        )

        self.stdout.write(self.style.SUCCESS("Done. Everything seeded is flagged PLACEHOLDER in the admin."))

    def _seed(self, model, rows, label, **exists_filter):
        if model.objects.filter(**exists_filter).exists():
            return
        for row in rows:
            model.objects.create(is_placeholder=True, **row)
        self.stdout.write(f"  {len(rows)} {label}")
