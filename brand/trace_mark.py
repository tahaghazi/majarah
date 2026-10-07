"""
Vectorise the logo mark into a layered SVG (navy shapes, gold shapes, star sparks).

The supplied logo is a raster mock-up, so this traces each colour family as a
clean shape layer with vtracer and re-applies the logo's gradients in SVG.
Layer ids (mj-navy, mj-gold, mj-spark) let the website animate them separately.

    pip install vtracer numpy scipy pillow
    python brand/extract_logo.py "<logo>.jpeg"   # makes logo-mark-transparent.png
    python brand/trace_mark.py                    # writes logo-mark.svg + logo-mark-reversed.svg
"""

import os
import re
from pathlib import Path

import numpy as np
import vtracer
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).parent
SCALE = 2

VARIANTS = {
    # name: (navy gradient stops, gold stops, spark colour)
    "logo-mark": (["#4f8ccc", "#1f539f", "#123686", "#0a2263"], ["#b08a38", "#d2b068", "#ead39b"], "#ffffff"),
    "logo-mark-reversed": (["#a9d0f5", "#5b9ae0", "#2f6fc4", "#1d4fa3"], ["#c9a24e", "#e2c27c", "#f6e3b0"], "#ffffff"),
}


def masks():
    src = Image.open(HERE / "logo-mark-transparent.png").convert("RGBA")
    up = src.resize((src.width * SCALE, src.height * SCALE), Image.LANCZOS)
    a = np.asarray(up).astype(float) / 255
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    solid = al > 0.45
    gold = solid & (r > b + 0.10) & (r >= g * 0.9)
    navy = solid & ~gold
    holes = ndi.binary_fill_holes(solid) & ~solid
    lab, n = ndi.label(holes)
    sizes = ndi.sum(holes, lab, range(1, n + 1))
    spark = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if 12 < s < 1200])
    return up.size, {"navy": navy, "gold": gold, "spark": spark}


def trace(mask, speckle):
    im = Image.fromarray(np.where(mask, 0, 255).astype("uint8")).filter(ImageFilter.MedianFilter(3))
    tmp_png, tmp_svg = HERE / "_mask.png", HERE / "_mask.svg"
    im.convert("RGB").save(tmp_png)
    vtracer.convert_image_to_svg_py(
        str(tmp_png), str(tmp_svg), colormode="binary", mode="spline", filter_speckle=speckle,
        corner_threshold=60, length_threshold=4.0, max_iterations=10, splice_threshold=45, path_precision=1,
    )
    s = tmp_svg.read_text()
    os.remove(tmp_png)
    os.remove(tmp_svg)
    # Bake the translate() into a single combined path per layer.
    out = []
    for d, x, y in re.findall(r'<path d="([^"]+)"[^>]*transform="translate\(([-\d.]+),([-\d.]+)\)"', s):
        out.append(f'<path transform="translate({x} {y})" d="{d.strip()}"/>')
    return "".join(out)


def build():
    (w, h), m = masks()
    layers = {"navy": trace(m["navy"], 8), "gold": trace(m["gold"], 8), "spark": trace(m["spark"], 2)}
    for name, (navy, gold, spark) in VARIANTS.items():
        cx, cy, rr = w * 0.36, h * 0.62, w * 0.75
        stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, 0.3, 0.65, 1), navy))
        gstops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, 0.55, 1), gold))
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Al-Majarah Lines Contracting">'
            f"<defs>"
            f'<radialGradient id="mjN" cx="{cx:.0f}" cy="{cy:.0f}" r="{rr:.0f}" gradientUnits="userSpaceOnUse">{stops}</radialGradient>'
            f'<linearGradient id="mjG" x1="0" y1="{h}" x2="0" y2="0" gradientUnits="userSpaceOnUse">{gstops}</linearGradient>'
            f'<clipPath id="mjNc">{layers["navy"]}</clipPath>'
            f'<clipPath id="mjGc">{layers["gold"]}</clipPath>'
            f"</defs>"
            f'<g id="mj-navy"><rect width="{w}" height="{h}" fill="url(#mjN)" clip-path="url(#mjNc)"/></g>'
            f'<g id="mj-gold"><rect width="{w}" height="{h}" fill="url(#mjG)" clip-path="url(#mjGc)"/></g>'
            f'<g id="mj-spark" fill="{spark}">{layers["spark"]}</g>'
            f"</svg>"
        )
        (HERE / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(name, len(svg) // 1024, "KB")


WORDMARK_VARIANTS = {
    # name: colours for (dark navy text, mid-blue text, gold text)
    "logo-wordmark": ("#0a2470", "#1f5aa0", "#b8923e"),
    "logo-wordmark-reversed": ("#f3f1ea", "#9cc6f0", "#e2c27c"),
}


def build_wordmark():
    src = Image.open(HERE / "logo-wordmark-transparent.png").convert("RGBA")
    up = src.resize((src.width * SCALE, src.height * SCALE), Image.LANCZOS)
    a = np.asarray(up).astype(float) / 255
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    solid = al > 0.5
    gold = solid & (r > b + 0.10) & (r >= g * 0.9)
    blue = solid & ~gold
    # "للمقاولات" is a lighter blue than the rest of the lettering.
    mid = blue & (b > 0.42) & (np.maximum(r, g) > 0.22)
    navy = blue & ~mid
    w, h = up.size
    layers = {"navy": trace(navy, 6), "mid": trace(mid, 6), "gold": trace(gold, 6)}
    for name, (c_navy, c_mid, c_gold) in WORDMARK_VARIANTS.items():
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="خطوط المجرة للمقاولات — Al-Majarah Lines Contracting">'
            f'<g id="mj-w-navy" fill="{c_navy}">{layers["navy"]}</g>'
            f'<g id="mj-w-mid" fill="{c_mid}">{layers["mid"]}</g>'
            f'<g id="mj-w-gold" fill="{c_gold}">{layers["gold"]}</g>'
            f"</svg>"
        )
        (HERE / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(name, len(svg) // 1024, "KB")


if __name__ == "__main__":
    build()
    build_wordmark()
