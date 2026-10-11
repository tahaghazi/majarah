"""The Hugging Face Space build file must stay in step with the root demo Dockerfile."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = "# --- Frontend build"


def _body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    assert MARKER in text, f"{path} lost the '{MARKER}' marker"
    return text[text.index(MARKER) :]


def test_huggingface_dockerfile_matches_root_dockerfile():
    assert _body(ROOT / "deploy" / "huggingface" / "Dockerfile") == _body(ROOT / "Dockerfile"), (
        "deploy/huggingface/Dockerfile differs from Dockerfile below the source stage; copy the changes across."
    )
