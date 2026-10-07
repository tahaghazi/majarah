"""
Extract transparent logo assets from the supplied logo image (white background).

The artwork itself is not modified: near-white paper is converted to alpha
("colour to alpha"), and the mark / wordmark are cropped from the original.

    python brand/extract_logo.py "WhatsApp Image 2026-10-03 at 12.31.58 AM.jpeg"

Note: the source is a JPEG mock-up. For print or very large display, ask the
designer for the original vector (SVG/AI/PDF) files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).parent


def bbox(a, region):
    x0, y0, x1, y1 = region
    ys, xs = np.where(a[y0:y1, x0:x1].min(axis=2) < 0.80)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1


def color_to_alpha(sub):
    alpha = np.clip((np.max(1 - sub, axis=2) - 0.03) / 0.97, 0, 1)
    safe = np.where(alpha > 0, alpha, 1)[..., None]
    rgb = np.clip((sub - (1 - alpha[..., None])) / safe, 0, 1)
    return Image.fromarray((np.dstack([rgb, alpha]) * 255).round().astype("uint8"), "RGBA")


def main(src):
    a = np.asarray(Image.open(src).convert("RGB")).astype(float) / 255
    regions = {
        "logo-full-transparent": (240, 60, 1180, 700),
        "logo-mark-transparent": (240, 60, 1180, 510),
        "logo-wordmark-transparent": (240, 520, 1180, 700),
    }
    for name, region in regions.items():
        x0, y0, x1, y1 = bbox(a, region)
        p = 10
        color_to_alpha(a[y0 - p : y1 + p, x0 - p : x1 + p]).save(OUT / f"{name}.png", optimize=True)
        print("wrote", name)


if __name__ == "__main__":
    main(sys.argv[1])
