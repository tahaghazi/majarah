"""seed_demo_photos attaches stock photos only to placeholder records (download mocked)."""

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.projects.models import Project
from apps.services.models import Service

from .factories import image_bytes

pytestmark = pytest.mark.django_db


@pytest.fixture
def fake_download(monkeypatch):
    monkeypatch.setattr(
        "apps.website.management.commands.seed_demo_photos.download",
        lambda url: image_bytes("JPEG", size=(1200, 800)),
    )


def test_attaches_photos_to_demo_projects_and_services(fake_download):
    call_command("seed_demo_content", verbosity=0)
    call_command("seed_demo_photos", verbosity=0)
    tower = Project.objects.get(slug="demo-waha-residential-tower")
    assert tower.cover_width == 1200
    assert tower.images.count() == 3
    assert all(Service.objects.get(slug=s).cover_image for s in ("general-contracting", "mep-works"))


def test_refuses_to_put_stock_photos_on_real_projects(fake_download):
    call_command("seed_demo_content", verbosity=0)
    Project.objects.filter(slug="demo-waha-residential-tower").update(is_placeholder=False)
    with pytest.raises(CommandError):
        call_command("seed_demo_photos", verbosity=0)
