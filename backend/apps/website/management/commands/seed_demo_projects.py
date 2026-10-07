"""
DEVELOPMENT ONLY — create obviously-labelled SAMPLE projects with generated
abstract artwork so portfolio layouts can be reviewed before real projects
exist. Every record is titled "Sample project" and flagged placeholder.

    python manage.py seed_demo_projects          # create
    python manage.py seed_demo_projects --clear  # remove them again
"""

import io
import random

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw, ImageFilter

from apps.projects.models import Project, ProjectCategory, ProjectImage
from apps.services.models import Service

MARK = "[SAMPLE]"
NAVY = (12, 31, 92)
BLUE = (29, 85, 146)
STEEL = (88, 128, 170)
GOLD = (184, 146, 62)
STONE = (236, 232, 224)


def _render(seed: int, size=(1600, 1066)) -> bytes:
    """Abstract architectural composition in the brand palette (clearly not a photo)."""
    rnd = random.Random(seed)
    w, h = size
    img = Image.new("RGB", size, STONE)
    d = ImageDraw.Draw(img)
    top, bottom = (rnd.choice([NAVY, BLUE, (20, 40, 80)]), STEEL)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    horizon = int(h * rnd.uniform(0.62, 0.74))
    x = rnd.randint(-80, 40)
    while x < w:
        bw = rnd.randint(110, 260)
        bh = rnd.randint(int(h * 0.25), int(h * 0.6))
        shade = rnd.choice([NAVY, (18, 46, 104), (34, 64, 120), (230, 226, 216)])
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=shade)
        line = GOLD if shade[0] < 100 else BLUE
        for fy in range(horizon - bh + 18, horizon - 10, 22):
            d.line([(x + 10, fy), (x + bw - 10, fy)], fill=tuple(int(c * 0.85) for c in line), width=2)
        if rnd.random() > 0.6:
            d.polygon(
                [(x, horizon - bh), (x + bw, horizon - bh), (x + bw // 2, horizon - bh - rnd.randint(30, 90))],
                fill=shade,
            )
        x += bw + rnd.randint(8, 40)
    d.rectangle([0, horizon, w, h], fill=(214, 208, 196))
    for i in range(5):
        y0 = horizon + 20 + i * 30
        d.line([(0, h), (w * (0.4 + 0.12 * i), y0)], fill=GOLD if i == 2 else NAVY, width=6 - i)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return buf.getvalue()


class Command(BaseCommand):
    help = "DEV ONLY: create clearly-labelled sample projects for layout review."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete sample projects instead.")
        parser.add_argument("--count", type=int, default=6)

    def handle(self, *args, clear=False, count=6, **options):
        if not settings.DEBUG:
            raise CommandError("Refusing to create sample projects when DEBUG is off.")
        if clear:
            n, _ = Project.objects.filter(title_en__startswith=MARK).delete()
            self.stdout.write(self.style.SUCCESS(f"Deleted {n} sample records."))
            return
        categories = list(ProjectCategory.objects.all())
        services = list(Service.objects.all())
        statuses = [Project.Status.COMPLETED, Project.Status.COMPLETED, Project.Status.IN_PROGRESS]
        for i in range(1, count + 1):
            title_en = f"{MARK} Sample project {i:02d}"
            if Project.objects.filter(title_en=title_en).exists():
                continue
            project = Project(
                title_ar=f"مشروع عيّنة {i:02d}",
                title_en=title_en,
                slug=f"sample-project-{i:02d}",
                summary_ar="مشروع تجريبي لمعاينة التصميم فقط — ليس مشروعاً حقيقياً.",
                summary_en="Demo record for design review only — not a real project.",
                description_ar="هذا سجل تجريبي يُستخدم لمعاينة التصميم.\n\nاحذفه قبل الإطلاق.",
                description_en="This is a demo record used to review the layout.\n\nDelete it before launch.",
                scope_ar="بند نطاق عمل تجريبي\nبند آخر",
                scope_en="Sample scope item\nAnother item",
                location_ar="موقع تجريبي",
                location_en="Sample location",
                status=statuses[i % len(statuses)],
                category=categories[i % len(categories)] if categories else None,
                featured=i <= 5,
                order=i,
                is_placeholder=True,
                cover_alt_ar="رسم تجريدي معماري",
                cover_alt_en="Abstract architectural illustration",
            )
            project.cover_image.save(f"sample-{i}.jpg", ContentFile(_render(i)), save=False)
            project.save()
            if services:
                project.services.set(random.Random(i).sample(services, k=min(2, len(services))))
            for g in range(4):
                img = ProjectImage(project=project, order=g, alt_en="Abstract illustration", alt_ar="رسم تجريدي")
                img.image.save(f"sample-{i}-{g}.jpg", ContentFile(_render(i * 100 + g)), save=False)
                img.save()
            self.stdout.write(f"  {title_en}")
        self.stdout.write(self.style.SUCCESS("Sample projects ready (flagged placeholder, titled [SAMPLE])."))
