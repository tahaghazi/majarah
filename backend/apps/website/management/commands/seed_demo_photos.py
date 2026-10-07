"""
Replace the demo projects' and services' drawings with real construction photos.

Photos come from apps/website/demo_photos.json: CC0 / public-domain images from
StockSnap and rawpixel (found via Openverse), with source and creator recorded
for each. They show other people's buildings, so:
  * they are attached only to records flagged as placeholder (the demo
    projects and seeded services), which disappear at launch, and
  * they must be replaced with the company's own project photos before the
    site goes live.

Requires internet access.

    python manage.py seed_demo_content   # first, if the demo projects don't exist yet
    python manage.py seed_demo_photos
"""

import io
import json
import urllib.request
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image

from apps.projects.models import Project, ProjectImage
from apps.services.models import Service
from apps.website.models import SiteSettings

MANIFEST = Path(__file__).resolve().parents[2] / "demo_photos.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36",
    "Referer": "https://stocksnap.io/",
}


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    data = urllib.request.urlopen(req, timeout=60).read()
    # Re-encode: strips metadata and guarantees a clean JPEG for the validators/renditions.
    with Image.open(io.BytesIO(data)) as img:
        img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=88, optimize=True, progressive=True)
    return buf.getvalue()


class Command(BaseCommand):
    help = "Attach CC0 construction photos to the demo projects and services (needs internet)."

    def handle(self, *args, **options):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        done = 0

        for slug, photos in manifest["projects"].items():
            project = Project.objects.filter(slug=f"demo-{slug}").first()
            if not project:
                self.stdout.write(self.style.WARNING(f"  skipped demo-{slug} (run seed_demo_content first)"))
                continue
            if not project.is_placeholder:
                raise CommandError(f"{project.slug} is not flagged as placeholder; refusing to attach stock photos.")
            cover, *gallery = photos
            project.cover_image.save(f"{slug}.jpg", ContentFile(download(cover["url"])), save=False)
            project.cover_alt_ar = project.title_ar
            project.cover_alt_en = cover.get("title") or project.title_en
            project.save()
            project.images.all().delete()
            for i, photo in enumerate(gallery):
                img = ProjectImage(project=project, order=i, alt_en=photo.get("title") or "", alt_ar=project.title_ar)
                img.image.save(f"{slug}-{i}.jpg", ContentFile(download(photo["url"])), save=False)
                img.save()
            done += 1
            self.stdout.write(f"  {project.title_en}: cover + {len(gallery)} gallery photos")

        for slug, photo in manifest["services"].items():
            service = Service.objects.filter(slug=slug).first()
            if not service:
                continue
            if not service.is_placeholder:
                self.stdout.write(self.style.WARNING(f"  skipped service {slug}: already marked as real content"))
                continue
            service.cover_image.save(f"service-{slug}.jpg", ContentFile(download(photo["url"])), save=False)
            service.save()
            self.stdout.write(f"  service: {service.title_en}")

        settings_obj = SiteSettings.load()
        if not settings_obj.about_image:
            settings_obj.about_image.save("about.jpg", ContentFile(download(manifest["about"]["url"])), save=True)

        self.stdout.write(
            self.style.SUCCESS(
                f"Attached photos to {done} demo projects and the services. All are CC0 stock photos "
                "(credits: docs/DEMO_PHOTO_CREDITS.md) and stay flagged as demo content."
            )
        )
