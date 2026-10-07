"""
(Re)generate responsive WebP renditions for every stored image.

Renditions are created automatically on save; run this after a bulk import,
after changing RENDITION_WIDTHS, or after moving media to a new storage.

    python manage.py build_renditions            # only missing renditions
    python manage.py build_renditions --force    # rebuild everything
"""

from django.apps import apps
from django.core.management.base import BaseCommand

from apps.core.renditions import generate_renditions, rendition_fields


class Command(BaseCommand):
    help = "Generate missing (or, with --force, all) responsive image renditions."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Rebuild renditions that already exist.")

    def handle(self, *args, force=False, **options):
        total = 0
        for model in apps.get_models():
            fields = rendition_fields(model)
            if not fields:
                continue
            for obj in model._default_manager.all().iterator():
                for field in fields:
                    file = getattr(obj, field.name)
                    if file:
                        total += len(generate_renditions(file, force=force))
        self.stdout.write(self.style.SUCCESS(f"Wrote {total} rendition file(s)."))
