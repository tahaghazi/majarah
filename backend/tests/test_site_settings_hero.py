"""Hero background modes, hero video validation and the home statement."""

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.core.validators import sniff_video_type, validate_video_upload
from apps.website.models import SiteSettings

pytestmark = pytest.mark.django_db

MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
WEBM = bytes.fromhex("1a45dfa3") + b"\x00" * 64


def _upload(name, content):
    return SimpleUploadedFile(name, content, content_type="video/mp4")


@pytest.mark.parametrize("content,kind", [(MP4, "mp4"), (WEBM, "webm"), (b"<html>", None)])
def test_sniff_video_type(content, kind):
    assert sniff_video_type(_upload("v.mp4", content)) == kind


def test_video_validator_rejects_disguised_files():
    with pytest.raises(ValidationError):
        validate_video_upload(_upload("clip.mp4", b"MZ\x90\x00 not a video"))
    validate_video_upload(_upload("clip.mp4", MP4))


def test_site_payload_exposes_hero_settings(api):
    s = SiteSettings.load()
    s.hero_mode = SiteSettings.HeroMode.VIDEO
    s.hero_video = _upload("clip.mp4", MP4)
    s.statement_ar = "نبني بدقة."
    s.statement_en = "We build with precision."
    s.intro_animation = False
    s.save()
    data = api.get("/api/v1/site/?lang=en").json()["settings"]
    assert data["hero_mode"] == "video"
    assert data["hero_video"].endswith(".mp4") and "clip" not in data["hero_video"]
    assert data["statement"] == "We build with precision."
    assert data["intro_animation"] is False
    assert api.get("/api/v1/site/?lang=ar").json()["settings"]["statement"] == "نبني بدقة."


def test_defaults_are_illustration_and_animation_on(api):
    data = api.get("/api/v1/site/").json()["settings"]
    assert data["hero_mode"] == "illustration"
    assert data["hero_video"] is None
    assert data["intro_animation"] is True
