"""Responsive image renditions generated on save and advertised via srcset."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from PIL import Image

from apps.core.renditions import RENDITION_WIDTHS, rendition_name, rendition_widths
from apps.core.serializers import image_payload
from apps.projects.models import Project

from .factories import ProjectFactory, image_bytes

pytestmark = pytest.mark.django_db


def _project_with_cover(width: int, height: int) -> Project:
    # Assigning an uploaded file mirrors the admin form (fills width/height fields).
    project = ProjectFactory()
    project.cover_image = SimpleUploadedFile("cover.jpg", image_bytes("JPEG", size=(width, height)), "image/jpeg")
    project.save()
    assert project.cover_width == width
    return project


def test_rendition_widths_only_downscale():
    assert rendition_widths(None) == []
    assert rendition_widths(400) == []
    assert rendition_widths(1000) == [480, 960]
    assert rendition_widths(10_000) == list(RENDITION_WIDTHS)


def test_renditions_are_created_on_save_as_webp():
    project = _project_with_cover(1100, 700)
    storage = project.cover_image.storage
    for width in (480, 960):
        name = rendition_name(project.cover_image.name, width)
        assert storage.exists(name)
        with storage.open(name) as fh, Image.open(fh) as img:
            assert img.format == "WEBP"
            assert img.width == width
    assert not storage.exists(rendition_name(project.cover_image.name, 1440))


def test_small_images_get_no_renditions_but_keep_original_in_srcset():
    project = _project_with_cover(300, 200)
    payload = image_payload(project.cover_image, width=300, height=200)
    assert [s["width"] for s in payload["srcset"]] == [300]
    assert payload["srcset"][0]["url"] == payload["url"]


def test_srcset_excludes_huge_originals():
    project = _project_with_cover(1100, 700)
    # Pretend the original is enormous: it must not be offered to browsers.
    payload = image_payload(project.cover_image, width=9000, height=6000)
    widths = [s["width"] for s in payload["srcset"]]
    assert widths == list(RENDITION_WIDTHS)
    assert all(s["url"].endswith(".webp") for s in payload["srcset"])


def test_srcset_includes_original_when_close_to_largest_rendition():
    project = _project_with_cover(1100, 700)
    payload = image_payload(project.cover_image, width=1100, height=700, alt="Facade")
    assert [s["width"] for s in payload["srcset"]] == [480, 960, 1100]
    assert payload["alt"] == "Facade"


def test_missing_image_serialises_to_none():
    assert image_payload(None) is None


def test_build_renditions_command_backfills(settings):
    project = _project_with_cover(1100, 700)
    storage = project.cover_image.storage
    target = rendition_name(project.cover_image.name, 480)
    storage.delete(target)
    assert not storage.exists(target)
    call_command("build_renditions")
    assert storage.exists(target)
