"""
Fill the whole website with realistic DEMO content, in Arabic and English, so
the design can be reviewed as a finished site.

Safety rules:
  * Every demo record is flagged `is_placeholder`. When "Preview placeholder
    content" is switched off in Website settings, all of it disappears from the
    public site at once. Nothing demo can go live by accident.
  * Demo contact details use reserved example values (example.com, an all-zero
    phone number), never a real person's number or address.
  * Demo project images are generated architectural line drawings
    (apps/website/demo_art.py), not photos of real buildings.
  * Only fields that are empty or still contain the original seed placeholder
    text are filled, so anything an editor has already written is kept.

    python manage.py seed_demo_content            # add / refresh demo content
    python manage.py seed_demo_content --clear    # remove demo records again
"""

import datetime as dt

from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.company.models import (
    Certification,
    CompanyProfile,
    Highlight,
    Statistic,
    TeamMember,
    WorkingHours,
)
from apps.projects.models import Project, ProjectCategory, ProjectImage
from apps.services.models import Service
from apps.testimonials.models import Testimonial
from apps.website import demo_art

DEMO_SLUG_PREFIX = "demo-"
SEED_MARKERS = ("نص مؤقت", "Placeholder text")


def needs_fill(value: str | None) -> bool:
    return not value or any(m in value for m in SEED_MARKERS)


# ---------------------------------------------------------------------------
# Company
# ---------------------------------------------------------------------------
COMPANY = {
    "tagline": ("دقة في التخطيط، وثقة في التنفيذ.", "Precise planning. Confident delivery."),
    "description": (
        "خطوط المجرة للمقاولات شركة مقاولات عامة تنفّذ أعمال البناء والتشييد والبنية التحتية، وتدير المشروع من "
        "المخطط الأول حتى التسليم بمعايير هندسية واضحة والتزام صارم بالجودة والسلامة.",
        "Al-Majarah Lines Contracting is a general contractor delivering building, construction and infrastructure "
        "works, managing each project from the first drawing to handover with clear engineering standards and a "
        "firm commitment to quality and safety.",
    ),
    "about": (
        "نؤمن أن المبنى الجيد يبدأ قبل أن تبدأ أعمال الحفر: يبدأ بفهم دقيق لاحتياجات العميل، ومخططات مدروسة، "
        "وخطة تنفيذ واقعية في التكلفة والوقت.\n\n"
        "لذلك نعمل شريكاً واحداً للمالك والاستشاري: نخطط ونجدول وننسّق بين التخصصات، ونتابع العمل يومياً في "
        "الموقع حتى يُسلَّم المشروع كما صُمّم.\n\n"
        "ونحرص على الوضوح في كل مرحلة، في العروض والجداول والتقارير، لأن الثقة في قطاع المقاولات تُبنى "
        "بالالتزام لا بالوعود.",
        "We believe a good building starts before the excavation does: with a clear understanding of the client's "
        "needs, considered drawings, and an execution plan that is realistic on cost and time.\n\n"
        "That is why we work as a single delivery partner for owner and consultant. We plan, schedule and "
        "coordinate the trades, and we follow the work on site every day until the project is handed over exactly "
        "as designed.\n\n"
        "We keep every stage transparent, in our proposals, schedules and reports, because trust in contracting is "
        "built on commitments kept, not promises made.",
    ),
    "mission": (
        "تنفيذ مشاريع بناء آمنة وعالية الجودة في الوقت والميزانية المتفق عليهما، عبر إدارة هندسية منضبطة وتواصل "
        "شفاف مع عملائنا.",
        "To deliver safe, high-quality construction projects on the agreed schedule and budget, through disciplined "
        "engineering management and transparent communication with our clients.",
    ),
    "vision": (
        "أن نكون الخيار الموثوق للمالكين والمطورين الباحثين عن مقاول يجمع الدقة الهندسية بجودة التنفيذ.",
        "To be the trusted choice for owners and developers looking for a contractor who combines engineering "
        "precision with quality execution.",
    ),
    "quality_statement": (
        "نطبّق خطة لضبط الجودة في كل مشروع، تشمل اعتماد المواد قبل توريدها، والفحص والاختبار في كل مرحلة من "
        "مراحل التنفيذ، وتوثيق الأعمال قبل التسليم.",
        "Every project runs on a quality-control plan: materials are approved before delivery, work is inspected "
        "and tested at each stage, and everything is documented before handover.",
    ),
    "safety_statement": (
        "السلامة شرط لبدء العمل لا بند إضافي: نلتزم بأنظمة السلامة المهنية، ونوفّر معدات الوقاية لكل العاملين، "
        "وننظّم الموقع بما يحمي فريق العمل والمجاورين.",
        "Safety is a condition for starting work, not an extra: we follow occupational safety regulations, equip "
        "every worker with protective gear, and organise each site to protect the team and the neighbours.",
    ),
    "address": ("طريق الملك فهد (عنوان تجريبي)", "King Fahd Road (demo address)"),
    "city": ("الرياض", "Riyadh"),
    "region": ("منطقة الرياض", "Riyadh Region"),
}
DEMO_CONTACT = {
    "phone": "+966 11 000 0000",
    "whatsapp": "+966 50 000 0000",
    "email": "info@example.com",
    "country_code": "SA",
    "latitude": "24.713600",
    "longitude": "46.675300",
}

# ---------------------------------------------------------------------------
# Services: slug → (description ar/en, scope ar/en)
# ---------------------------------------------------------------------------
SERVICES = {
    "general-contracting": (
        "نتولى تنفيذ المشروع كاملاً بصفتنا المقاول الرئيسي: من تجهيز الموقع وأعمال الحفر والأساسات، مروراً بالهيكل "
        "الإنشائي والتشطيبات، وحتى الأعمال الكهروميكانيكية والتسليم النهائي.\n\nندير مقاولي الباطن والموردين تحت "
        "مسؤولية واحدة، ونقدّم للمالك جدولاً زمنياً واضحاً وتقارير تقدّم دورية.",
        "We deliver the complete project as main contractor: from site preparation, excavation and foundations, "
        "through the structure and finishes, to MEP works and final handover.\n\nSubcontractors and suppliers are "
        "managed under one responsibility, and the owner receives a clear schedule and regular progress reports.",
        "تجهيز الموقع وأعمال الحفر والردم\nالأساسات والهيكل الإنشائي\nأعمال المباني والتشطيبات\n"
        "التنسيق مع الاستشاري والجهات المختصة\nإدارة مقاولي الباطن والموردين\nالتسليم والتوثيق النهائي",
        "Site preparation, excavation and backfill\nFoundations and structure\nMasonry and finishes\n"
        "Coordination with the consultant and authorities\nSubcontractor and supplier management\n"
        "Handover and final documentation",
    ),
    "civil-structural-works": (
        "ننفّذ الهياكل الخرسانية والإنشائية وفق المخططات والمواصفات المعتمدة، مع ضبط دقيق للمناسيب والأبعاد وجودة "
        "الخرسانة وحديد التسليح.\n\nتخضع كل مرحلة للفحص قبل الانتقال إلى ما بعدها، ليكون الهيكل أساساً متيناً "
        "لكل ما يُبنى فوقه.",
        "We build concrete and structural frames to the approved drawings and specifications, with tight control "
        "of levels, dimensions, concrete quality and reinforcement.\n\nEach stage is inspected before the next "
        "begins, so the structure is a sound base for everything built on it.",
        "الأساسات بأنواعها\nالأعمدة والجسور والبلاطات\nالجدران الاستنادية والخزانات\nأعمال العزل المائي والحراري\n"
        "فحص الخرسانة وحديد التسليح",
        "Shallow and deep foundations\nColumns, beams and slabs\nRetaining walls and tanks\n"
        "Waterproofing and insulation\nConcrete and reinforcement testing",
    ),
    "architectural-finishing": (
        "نحوّل الهيكل إلى مساحة جاهزة للاستخدام: اللياسة والدهانات والأرضيات والأسقف والواجهات، بتنفيذ يراعي "
        "التفاصيل ويطابق العينات المعتمدة.\n\nننسّق التشطيبات مع الأعمال الكهروميكانيكية حتى تُنجز دون إعادة "
        "عمل أو تأخير.",
        "We turn the structure into a space ready to use: plaster, paint, flooring, ceilings and façades, executed "
        "with attention to detail and matched to the approved samples.\n\nFinishes are coordinated with MEP works "
        "so they are completed without rework or delay.",
        "اللياسة والدهانات\nالأرضيات والتكسيات\nالأسقف المستعارة\nالواجهات والكسوات الخارجية\nالأبواب والنوافذ",
        "Plaster and paintwork\nFlooring and cladding\nSuspended ceilings\nFaçades and external cladding\n"
        "Doors and windows",
    ),
    "mep-works": (
        "ننفّذ أنظمة الكهرباء والسباكة والتكييف والتهوية وفق المخططات المعتمدة، مع تنسيق مسارات التمديدات قبل "
        "الصب والتشطيب.\n\nتُختبر الأنظمة وتُشغّل تجريبياً قبل التسليم، ويتسلّم المالك مخططات التنفيذ الفعلية.",
        "We install electrical, plumbing, air-conditioning and ventilation systems to the approved drawings, with "
        "service routes coordinated before concrete and finishes.\n\nSystems are tested and commissioned before "
        "handover, and the owner receives as-built drawings.",
        "التمديدات والتوزيع الكهربائي والإنارة\nشبكات المياه والصرف\nأنظمة التكييف والتهوية\n"
        "أنظمة الإنذار ومكافحة الحريق\nالاختبار والتشغيل التجريبي",
        "Electrical distribution and lighting\nWater supply and drainage\nAir-conditioning and ventilation\n"
        "Fire alarm and fire fighting\nTesting and commissioning",
    ),
    "infrastructure-works": (
        "ننفّذ أعمال البنية التحتية التي تخدم المشاريع والمرافق: الطرق الداخلية، وشبكات المياه والصرف، وتمديدات "
        "الخدمات.\n\nنخطط لهذه الأعمال بعناية لأنها تُدفن تحت الأرض ويصعب تعديلها لاحقاً، فالدقة فيها من البداية "
        "توفّر الكثير.",
        "We build the infrastructure that serves projects and facilities: internal roads, water and drainage "
        "networks, and utility services.\n\nThis work is planned with particular care because it is buried and "
        "hard to change later; getting it right from the start saves a great deal.",
        "أعمال الطرق والأسفلت والأرصفة\nشبكات المياه والصرف الصحي\nتصريف مياه الأمطار\n"
        "تمديدات الكهرباء والاتصالات\nأعمال الحفر والردم والتسوية",
        "Roads, asphalt and kerbs\nWater and sewerage networks\nStormwater drainage\n"
        "Power and telecom ducts\nEarthworks and grading",
    ),
    "renovation-maintenance": (
        "نعيد تأهيل المباني القائمة وتحديثها: معالجة الشروخ والرطوبة، وتجديد التشطيبات، وتحديث الأنظمة، مع الحد من "
        "تأثير الأعمال على المستخدمين.\n\nنبدأ بمعاينة فنية للمبنى، ثم نقترح خطة عمل واضحة بالأولويات والتكلفة.",
        "We rehabilitate and upgrade existing buildings: treating cracks and damp, renewing finishes and updating "
        "systems, while keeping disruption to occupants low.\n\nWe start with a technical survey, then propose a "
        "clear plan of priorities and costs.",
        "المعاينة الفنية وتقييم الحالة\nمعالجة الشروخ والرطوبة\nتجديد التشطيبات والواجهات\n"
        "تحديث الأنظمة الكهروميكانيكية\nعقود الصيانة الدورية",
        "Technical survey and condition assessment\nCrack and damp treatment\nRenewed finishes and façades\n"
        "MEP upgrades\nPlanned maintenance contracts",
    ),
}

VALUES = {
    "Integrity": ("نلتزم بالشفافية في الأسعار والجداول والتقارير.", "Transparent pricing, schedules and reports."),
    "Precision": ("نعمل بالمخطط والقياس، لا بالتقدير.", "We work to drawings and measurements, not estimates."),
    "Safety": ("لا عمل في موقع غير آمن.", "No work starts on an unsafe site."),
    "Commitment": ("ما نتفق عليه في العقد نسلّمه في الموقع.", "What we agree in the contract, we deliver on site."),
    "Excellence": ("نراجع أعمالنا باستمرار لنرفع معاييرنا.", "We review our work constantly to raise the bar."),
}

STAT_VALUES = {
    "Projects completed": 120,
    "Years of experience": 15,
    "Engineers & technicians": 85,
    "On-time delivery": 96,
}

PROJECTS = [
    # slug, subject, category_en, status, year, (title ar,en), (location ar,en), area, services, featured
    (
        "waha-residential-tower",
        "tower",
        "Residential",
        "completed",
        2024,
        ("برج الواحة السكني", "Al-Waha Residential Tower"),
        ("الرياض", "Riyadh"),
        "18,500 m²",
        ["general-contracting", "civil-structural-works", "mep-works"],
        True,
    ),
    (
        "nukhba-commercial-center",
        "office",
        "Commercial",
        "in_progress",
        None,
        ("مركز النخبة التجاري", "Al-Nukhba Commercial Center"),
        ("جدة", "Jeddah"),
        "24,000 m²",
        ["general-contracting", "architectural-finishing"],
        True,
    ),
    (
        "yasmin-villas",
        "villa",
        "Residential",
        "completed",
        2023,
        ("فلل حي الياسمين", "Al-Yasmin Villas"),
        ("الرياض", "Riyadh"),
        "6,200 m²",
        ["general-contracting", "architectural-finishing"],
        True,
    ),
    (
        "industrial-warehouses",
        "warehouse",
        "Industrial",
        "completed",
        2023,
        ("مستودعات المنطقة الصناعية", "Industrial Zone Warehouses"),
        ("الدمام", "Dammam"),
        "32,000 m²",
        ["civil-structural-works", "mep-works"],
        True,
    ),
    (
        "rayyan-roads-utilities",
        "infrastructure",
        "Infrastructure",
        "in_progress",
        None,
        ("طرق وشبكات مخطط الريان", "Al-Rayyan Roads & Utilities"),
        ("بريدة", "Buraydah"),
        "4.5 km",
        ["infrastructure-works"],
        True,
    ),
    (
        "ufuq-office-building",
        "office",
        "Commercial",
        "completed",
        2022,
        ("مبنى مكاتب الأفق", "Al-Ufuq Office Building"),
        ("الخبر", "Al Khobar"),
        "9,800 m²",
        ["general-contracting", "mep-works"],
        False,
    ),
    (
        "school-renovation",
        "interior",
        "Commercial",
        "completed",
        2024,
        ("إعادة تأهيل مبنى تعليمي", "Education Building Rehabilitation"),
        ("الرياض", "Riyadh"),
        "5,400 m²",
        ["renovation-maintenance", "architectural-finishing"],
        False,
    ),
    (
        "pedestrian-bridge",
        "infrastructure",
        "Infrastructure",
        "upcoming",
        None,
        ("جسر عبور المشاة", "Pedestrian Bridge"),
        ("الدمام", "Dammam"),
        "120 m",
        ["civil-structural-works", "infrastructure-works"],
        False,
    ),
]

PROJECT_TEXT = {
    "Residential": (
        "مشروع سكني نُفّذ بإشراف هندسي متواصل، مع تركيز على جودة الهيكل وراحة السكان ودقة التشطيبات.",
        "A residential project delivered under continuous engineering supervision, focused on structural quality, "
        "comfort for residents and precise finishes.",
    ),
    "Commercial": (
        "مبنى تجاري صُمّم للاستخدام المكثف، نُسّقت فيه الأعمال الإنشائية والكهروميكانيكية لتسليم المساحات في الموعد.",
        "A commercial building designed for intensive use, with structural and MEP works coordinated to hand over "
        "space on schedule.",
    ),
    "Industrial": (
        "منشأة صناعية بمساحات تخزين واسعة وهياكل بأبحر كبيرة، نُفّذت مع مراعاة متطلبات التشغيل والسلامة.",
        "An industrial facility with large storage areas and long-span structures, built around operational and "
        "safety requirements.",
    ),
    "Infrastructure": (
        "أعمال بنية تحتية تخدم المخطط والمرافق المحيطة، نُفّذت على مراحل للحد من تأثيرها على الحركة.",
        "Infrastructure serving the district and surrounding facilities, phased to limit disruption to traffic.",
    ),
}
PROJECT_SCOPE = (
    "إدارة المشروع والتخطيط الزمني\nالأعمال الإنشائية\nالأعمال الكهروميكانيكية\nالتشطيبات\nضبط الجودة والتسليم",
    "Project management and scheduling\nStructural works\nMEP works\nFinishes\nQuality control and handover",
)

TEAM = [
    ("م. خالد العتيبي", "Eng. Khalid Al-Otaibi", "المدير التنفيذي", "Chief Executive Officer"),
    ("م. سارة القحطاني", "Eng. Sara Al-Qahtani", "مديرة المشاريع", "Projects Director"),
    ("م. عبدالله الشهري", "Eng. Abdullah Al-Shehri", "مدير الجودة والسلامة", "Quality & Safety Manager"),
    ("م. ريم الدوسري", "Eng. Reem Al-Dosari", "مهندسة التصميم الإنشائي", "Structural Design Engineer"),
]

CERTS = [
    ("ترخيص مزاولة أعمال المقاولات (مثال)", "Contracting licence (example)", "الجهة المختصة", "Issuing authority"),
    ("شهادة نظام إدارة الجودة (مثال)", "Quality management certificate (example)", "جهة المنح", "Certification body"),
    ("شهادة نظام إدارة السلامة (مثال)", "Safety management certificate (example)", "جهة المنح", "Certification body"),
]

TESTIMONIALS = [
    (
        "أ. فهد",
        "Mr. Fahad",
        "مالك مشروع سكني",
        "Residential project owner",
        "",
        "التزم الفريق بالجدول الزمني من اليوم الأول، وكانت التقارير الأسبوعية واضحة. تسلّمنا المشروع كما اتفقنا تماماً.",
        "The team kept to the schedule from day one and the weekly reports were clear. We received the project "
        "exactly as agreed.",
        5,
    ),
    (
        "م. نورة",
        "Eng. Noura",
        "مديرة مرافق",
        "Facilities manager",
        "شركة تطوير (مثال)",
        "أعجبتنا طريقة إدارة الموقع ومستوى السلامة، وكانت معالجة الملاحظات سريعة ودقيقة.",
        "We were impressed by how the site was run and by the safety standards. Snag items were handled quickly "
        "and precisely.",
        5,
    ),
    (
        "أ. ماجد",
        "Mr. Majed",
        "مستثمر عقاري",
        "Property investor",
        "",
        "شريك تنفيذ موثوق. الأسعار كانت واضحة منذ البداية دون مفاجآت أثناء العمل.",
        "A reliable delivery partner. Pricing was clear from the start, with no surprises during the work.",
        4,
    ),
]


class Command(BaseCommand):
    help = "Fill the site with flagged, bilingual demo content (remove with --clear)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear", action="store_true", help="Remove demo projects, team, certificates and testimonials."
        )

    def handle(self, *args, clear=False, **options):
        if clear:
            self._clear()
            return
        call_command("seed_content", verbosity=0)
        with transaction.atomic():
            self._company()
            self._services()
            self._values()
            self._stats()
            self._team()
            self._certs()
            self._projects()
            self._testimonials()
        # The older "[SAMPLE]" layout projects are superseded by the demo projects.
        Project.objects.filter(title_en__startswith="[SAMPLE]").delete()
        self.stdout.write(self.style.SUCCESS("Demo content ready. Everything added is flagged as placeholder."))

    # -- sections ------------------------------------------------------------
    def _set(self, obj, field, pair):
        changed = False
        for lang, value in zip(("ar", "en"), pair, strict=True):
            name = f"{field}_{lang}"
            if needs_fill(getattr(obj, name, "")):
                setattr(obj, name, value)
                changed = True
        return changed

    def _company(self):
        c = CompanyProfile.load()
        for field, pair in COMPANY.items():
            self._set(c, field, pair)
        for field, value in DEMO_CONTACT.items():
            if not getattr(c, field):
                setattr(c, field, value)
        c.is_placeholder = True
        c.save()
        if not c.working_hours.exists():
            for day in (0, 1, 2, 3, 4):
                WorkingHours.objects.create(company=c, day=day, opens=dt.time(8), closes=dt.time(17))
            for day in (5, 6):
                WorkingHours.objects.create(company=c, day=day, is_closed=True)
        self.stdout.write("  company profile, contact details (demo) and working hours")

    def _services(self):
        for slug, (d_ar, d_en, s_ar, s_en) in SERVICES.items():
            svc = Service.objects.filter(slug=slug).first()
            if not svc:
                continue
            self._set(svc, "description", (d_ar, d_en))
            if not svc.scope_ar:
                svc.scope_ar, svc.scope_en = s_ar, s_en
            svc.save()
        self.stdout.write("  service descriptions and scope")

    def _values(self):
        for v in Highlight.objects.filter(kind=Highlight.Kind.VALUE):
            pair = VALUES.get(v.title_en)
            if pair and not v.description_ar:
                v.description_ar, v.description_en = pair
                v.save()

    def _stats(self):
        for s in Statistic.objects.all():
            if s.value == 0 and s.label_en in STAT_VALUES:
                s.value = STAT_VALUES[s.label_en]
                s.is_placeholder = True
                s.save()
        self.stdout.write("  statistics (demo figures, flagged)")

    def _team(self):
        if TeamMember.objects.exists():
            return
        for i, (n_ar, n_en, p_ar, p_en) in enumerate(TEAM):
            m = TeamMember(name_ar=n_ar, name_en=n_en, position_ar=p_ar, position_en=p_en, order=i, is_placeholder=True)
            m.photo.save(f"team-{i}.jpg", ContentFile(demo_art.portrait(40 + i)), save=False)
            m.save()
        self.stdout.write(f"  {len(TEAM)} team members")

    def _certs(self):
        if Certification.objects.exists():
            return
        for i, (n_ar, n_en, i_ar, i_en) in enumerate(CERTS):
            Certification.objects.create(
                name_ar=n_ar, name_en=n_en, issuer_ar=i_ar, issuer_en=i_en, order=i, is_placeholder=True
            )
        self.stdout.write(f"  {len(CERTS)} certificates")

    def _projects(self):
        cats = {c.title_en: c for c in ProjectCategory.objects.all()}
        made = 0
        for i, (slug, subject, cat, status, year, title, loc, area, services, featured) in enumerate(PROJECTS):
            full_slug = DEMO_SLUG_PREFIX + slug
            if Project.objects.filter(slug=full_slug).exists():
                continue
            text = PROJECT_TEXT[cat]
            p = Project(
                slug=full_slug,
                title_ar=title[0],
                title_en=title[1],
                summary_ar=text[0],
                summary_en=text[1],
                description_ar=text[0] + "\n\n" + COMPANY["about"][0].split("\n\n")[1],
                description_en=text[1] + "\n\n" + COMPANY["about"][1].split("\n\n")[1],
                scope_ar=PROJECT_SCOPE[0],
                scope_en=PROJECT_SCOPE[1],
                location_ar=loc[0],
                location_en=loc[1],
                category=cats.get(cat),
                status=status,
                completion_date=dt.date(year, 6, 1) if year else None,
                start_date=dt.date((year or 2025) - 2, 3, 1),
                area=area,
                featured=featured,
                order=i,
                is_placeholder=True,
                cover_alt_ar=f"رسم معماري توضيحي: {title[0]}",
                cover_alt_en=f"Architectural illustration: {title[1]}",
            )
            p.cover_image.save(f"{slug}.jpg", ContentFile(demo_art.SUBJECTS[subject](100 + i)), save=False)
            p.save()
            p.services.set(Service.objects.filter(slug__in=services))
            gallery = [subject, subject, "interior", "office" if subject != "office" else "tower"]
            for g, kind in enumerate(gallery):
                img = ProjectImage(project=p, order=g, alt_ar="رسم معماري توضيحي", alt_en="Architectural illustration")
                img.image.save(f"{slug}-{g}.jpg", ContentFile(demo_art.SUBJECTS[kind](1000 + i * 10 + g)), save=False)
                img.save()
            made += 1
        self.stdout.write(f"  {made} projects with drawings and galleries")

    def _testimonials(self):
        if Testimonial.objects.filter(is_placeholder=True).exists():
            return
        for i, (n_ar, n_en, p_ar, p_en, company, c_ar, c_en, rating) in enumerate(TESTIMONIALS):
            Testimonial.objects.create(
                name_ar=n_ar,
                name_en=n_en,
                position_ar=p_ar,
                position_en=p_en,
                company_ar=company,
                company_en="Development company (example)" if company else "",
                content_ar=c_ar,
                content_en=c_en,
                rating=rating,
                consent_confirmed=True,
                is_placeholder=True,
                order=i,
            )
        self.stdout.write(f"  {len(TESTIMONIALS)} testimonials (demo)")

    def _clear(self):
        n_p, _ = Project.objects.filter(slug__startswith=DEMO_SLUG_PREFIX).delete()
        n_t, _ = Testimonial.objects.filter(is_placeholder=True).delete()
        n_m, _ = TeamMember.objects.filter(is_placeholder=True).delete()
        n_c, _ = Certification.objects.filter(is_placeholder=True).delete()
        c = CompanyProfile.load()
        for field in DEMO_CONTACT:
            if str(getattr(c, field) or "") in {str(v) for v in DEMO_CONTACT.values()}:
                setattr(c, field, None if field in ("latitude", "longitude") else "")
        if c.address_en and "demo" in c.address_en:
            c.address_ar = c.address_en = ""
        c.save()
        Statistic.objects.filter(is_placeholder=True).update(value=0)
        self.stdout.write(
            self.style.SUCCESS(
                f"Removed demo records (projects/images: {n_p}, testimonials: {n_t}, team: {n_m}, certificates: {n_c}) "
                "and demo contact details. Draft text stays flagged as placeholder for you to edit."
            )
        )
