"""
Generated "blueprint" illustrations for demo content.

Demo projects need images, but stock photos of real buildings would imply work
the company has not done. These are clearly drawings: white and gold line
elevations on a navy drafting grid, with dimension lines and a title block,
in the brand palette. Rendered at 2x and downsampled for clean anti-aliasing.
"""

import io
import random

from PIL import Image, ImageDraw, ImageFilter

W, H = 1600, 1066
S = 2  # supersampling factor

NAVY_TOP = (14, 38, 104)
NAVY_BOTTOM = (6, 17, 54)
GRID_FINE = (60, 100, 170)
GRID_MAJOR = (80, 125, 195)
LINE = (226, 236, 250)
LINE_SOFT = (150, 185, 225)
GOLD = (214, 178, 102)


class Sheet:
    def __init__(self, seed: int):
        self.r = random.Random(seed)
        self.img = Image.new("RGB", (W * S, H * S))
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self._background()

    # -- primitives -------------------------------------------------------
    def px(self, v):
        return int(v * S)

    def line(self, pts, color=LINE, w=2.0, alpha=255):
        self.d.line([(self.px(x), self.px(y)) for x, y in pts], fill=(*color, alpha), width=max(1, self.px(w)))

    def rect(self, x0, y0, x1, y1, color=LINE, w=2.0, alpha=255, fill=None):
        self.d.rectangle(
            [self.px(x0), self.px(y0), self.px(x1), self.px(y1)],
            outline=(*color, alpha),
            width=max(1, self.px(w)),
            fill=fill,
        )

    def _background(self):
        for y in range(H * S):
            t = y / (H * S)
            c = tuple(int(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t) for i in range(3))
            self.d.line([(0, y), (W * S, y)], fill=c)
        for x in range(0, W, 24):
            self.line([(x, 0), (x, H)], GRID_FINE, 1, 38 if x % 120 else 70)
        for y in range(0, H, 24):
            self.line([(0, y), (W, y)], GRID_FINE, 1, 38 if y % 120 else 70)
        # Sheet border and title block (drawing conventions)
        self.rect(36, 36, W - 36, H - 36, LINE_SOFT, 2, 150)
        self.rect(W - 360, H - 140, W - 36, H - 36, LINE_SOFT, 2, 150)
        self.line([(W - 360, H - 100), (W - 36, H - 100)], LINE_SOFT, 1.5, 120)
        self.line([(W - 200, H - 100), (W - 200, H - 36)], LINE_SOFT, 1.5, 120)
        for i in range(3):
            x = W - 340 + i * 40
            self.line([(x, H - 70), (x + 26, H - 70)], LINE_SOFT, 3, 110)
        self.line([(W - 180, H - 120), (W - 60, H - 120)], GOLD, 3, 200)

    def ground(self, y, x0=90, x1=W - 90):
        self.line([(x0, y), (x1, y)], LINE, 3)
        for x in range(int(x0), int(x1), 18):
            self.line([(x, y + 4), (x - 10, y + 14)], LINE_SOFT, 1.2, 140)

    def dim_h(self, x0, x1, y):
        self.line([(x0, y), (x1, y)], GOLD, 1.5, 220)
        for x in (x0, x1):
            self.line([(x - 6, y + 6), (x + 6, y - 6)], GOLD, 2, 230)
            self.line([(x, y - 14), (x, y + 14)], GOLD, 1, 160)

    def dim_v(self, x, y0, y1):
        self.line([(x, y0), (x, y1)], GOLD, 1.5, 220)
        for y in (y0, y1):
            self.line([(x - 6, y + 6), (x + 6, y - 6)], GOLD, 2, 230)
            self.line([(x - 14, y), (x + 14, y)], GOLD, 1, 160)

    def window_grid(self, x0, y0, x1, y1, cols, rows, gap=6, alpha=200):
        cw = (x1 - x0 - gap * (cols + 1)) / cols
        rh = (y1 - y0 - gap * (rows + 1)) / rows
        for c in range(cols):
            for r in range(rows):
                wx = x0 + gap + c * (cw + gap)
                wy = y0 + gap + r * (rh + gap)
                self.rect(wx, wy, wx + cw, wy + rh, LINE_SOFT, 1.2, alpha)

    def tree(self, x, base, size):
        self.line([(x, base), (x, base - size * 0.6)], LINE_SOFT, 1.5, 180)
        self.d.ellipse(
            [
                self.px(x - size * 0.45),
                self.px(base - size * 1.25),
                self.px(x + size * 0.45),
                self.px(base - size * 0.45),
            ],
            outline=(*LINE_SOFT, 180),
            width=self.px(1.5),
        )

    def render(self) -> bytes:
        out = self.img.resize((W, H), Image.LANCZOS).filter(ImageFilter.SMOOTH_MORE)
        buf = io.BytesIO()
        out.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        return buf.getvalue()


# -- subjects ------------------------------------------------------------


def tower(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    base = H - 190
    cx = r.randint(560, 900)
    w = r.randint(240, 320)
    floors = r.randint(16, 22)
    fh = (base - 170) / floors
    top = base - floors * fh
    x0, x1 = cx - w / 2, cx + w / 2
    s.rect(x0, top, x1, base, LINE, 3)
    for f in range(1, floors):
        s.line([(x0, top + f * fh), (x1, top + f * fh)], LINE_SOFT, 1.2, 170)
    s.window_grid(x0 + 10, top + 6, x1 - 10, base - fh, 6, floors - 1, gap=5, alpha=110)
    s.line([(x0 - 14, top), (x1 + 14, top)], LINE, 3)
    s.line([(cx, top), (cx, top - 70)], GOLD, 3, 230)  # crown mast
    s.rect(x0 + w * 0.3, base - fh * 1.2, x1 - w * 0.3, base, GOLD, 2.5, 230)  # entrance
    # Neighbouring lower block
    nx0 = x1 + 40
    nx1 = nx0 + r.randint(220, 300)
    nh = r.randint(230, 330)
    s.rect(nx0, base - nh, nx1, base, LINE, 2.5)
    s.window_grid(nx0 + 8, base - nh + 8, nx1 - 8, base - 40, 5, 6, alpha=110)
    s.ground(base)
    s.dim_v(x0 - 60, top, base)
    s.dim_h(x0, x1, base + 50)
    for tx in (x0 - 120, nx1 + 70, nx1 + 140):
        s.tree(tx, base, r.randint(48, 70))
    return s.render()


def villa(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    base = H - 220
    x0 = r.randint(260, 380)
    x1 = W - r.randint(380, 480)
    g = 230
    f1 = base - g
    s.rect(x0, f1, x1, base, LINE, 3)
    up_x0 = x0 + (x1 - x0) * r.uniform(0.18, 0.3)
    s.rect(up_x0, f1 - 200, x1 - 40, f1, LINE, 3)
    s.line([(up_x0 - 20, f1 - 200), (x1 - 20, f1 - 200)], LINE, 4)  # parapet
    s.line([(x0 - 20, f1), (up_x0, f1)], LINE, 4)
    # Openings
    for i in range(3):
        wx = x0 + 40 + i * 140
        s.rect(wx, base - 170, wx + 90, base - 50, LINE_SOFT, 2)
    s.rect(x1 - 210, base - 190, x1 - 120, base, GOLD, 2.5, 230)  # door
    for i in range(3):
        wx = up_x0 + 40 + i * 150
        if wx + 100 < x1 - 60:
            s.rect(wx, f1 - 150, wx + 100, f1 - 50, LINE_SOFT, 2)
    # Mashrabiya screen
    sx = x1 - 300
    for k in range(0, 120, 12):
        s.line([(sx + k, f1 - 170), (sx + k, f1 - 30)], GOLD, 1.2, 170)
    s.ground(base)
    s.dim_h(x0, x1, base + 60)
    s.dim_v(x0 - 60, f1 - 200, base)
    for tx in (x0 - 140, x1 + 90, x1 + 170):
        s.tree(tx, base, r.randint(60, 90))
    return s.render()


def office(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    base = H - 200
    x0, x1 = 200, W - 300
    hgt = r.randint(420, 520)
    top = base - hgt
    s.rect(x0, top, x1, base, LINE, 3)
    s.window_grid(x0 + 12, top + 12, x1 - 12, base - 90, 14, 7, gap=4, alpha=120)
    # Curtain-wall mullions accented in gold
    for k in range(4):
        x = x0 + (x1 - x0) * (k + 1) / 5
        s.line([(x, top), (x, base)], GOLD, 1.5, 160)
    s.rect(x0 - 30, top - 26, x1 + 30, top, LINE, 2.5)  # roof canopy
    s.rect((x0 + x1) / 2 - 90, base - 80, (x0 + x1) / 2 + 90, base, GOLD, 2.5, 230)
    s.ground(base)
    s.dim_h(x0, x1, base + 55)
    s.dim_v(x1 + 60, top, base)
    return s.render()


def warehouse(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    base = H - 220
    x0, x1 = 180, W - 260
    wall = r.randint(170, 220)
    bays = r.randint(5, 7)
    bw = (x1 - x0) / bays
    s.line([(x0, base), (x0, base - wall)], LINE, 3)
    s.line([(x1, base), (x1, base - wall)], LINE, 3)
    for b in range(bays):
        bx = x0 + b * bw
        s.line([(bx, base - wall), (bx + bw * 0.8, base - wall - 110), (bx + bw, base - wall)], LINE, 3)
        s.line([(bx + bw * 0.8, base - wall - 110), (bx + bw * 0.8, base - wall)], LINE_SOFT, 1.5, 170)
        # Truss diagonals
        for k in range(1, 4):
            px_ = bx + bw * 0.8 * k / 4
            s.line([(px_, base - wall), (px_, base - wall - 110 * k / 4)], LINE_SOFT, 1, 140)
        s.rect(bx + bw * 0.2, base - 150, bx + bw * 0.8, base, LINE_SOFT, 2)  # loading door
    s.line([(x0, base - wall), (x1, base - wall)], LINE, 3)
    s.line([(x0 + 20, base - wall - 18), (x1 - 20, base - wall - 18)], GOLD, 2, 200)
    s.ground(base)
    s.dim_h(x0, x1, base + 55)
    return s.render()


def infrastructure(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    horizon = r.randint(380, 440)
    vx = W / 2 + r.randint(-160, 160)
    s.line([(90, horizon), (W - 90, horizon)], LINE_SOFT, 1.5, 160)
    # Road in perspective
    for side in (-1, 1):
        s.line([(vx + side * 8, horizon), (W / 2 + side * 640, H - 60)], LINE, 3)
        s.line([(vx + side * 4, horizon), (W / 2 + side * 340, H - 60)], LINE_SOFT, 1.5, 170)
    for k in range(9):
        t0 = (k / 9) ** 1.6
        t1 = ((k + 0.5) / 9) ** 1.6
        y0 = horizon + (H - 60 - horizon) * t0
        y1 = horizon + (H - 60 - horizon) * t1
        x0 = vx + (W / 2 - vx) * t0
        x1 = vx + (W / 2 - vx) * t1
        s.line([(x0, y0), (x1, y1)], GOLD, 2 + 4 * t1, 230)
    # Bridge arches across the view
    by = horizon - 40
    for a in range(4):
        ax = 180 + a * 320
        pts = [(ax + k * 8, by + 90 - 90 * (1 - ((k * 8 - 160) / 160) ** 2)) for k in range(41)]
        s.line(pts, LINE, 2.5)
    s.line([(150, by), (W - 150, by)], LINE, 3)
    s.line([(150, by - 18), (W - 150, by - 18)], LINE_SOFT, 1.5, 170)
    # Utility manholes / survey marks
    for _ in range(6):
        x = r.randint(150, W - 150)
        y = r.randint(horizon + 160, H - 120)
        if abs(x - W / 2) > 260:
            s.d.ellipse(
                [s.px(x - 12), s.px(y - 6), s.px(x + 12), s.px(y + 6)], outline=(*LINE_SOFT, 180), width=s.px(1.5)
            )
    return s.render()


def interior(seed: int) -> bytes:
    s = Sheet(seed)
    r = s.r
    vx, vy = W / 2 + r.randint(-120, 120), H / 2 - 40
    bx0, by0, bx1, by1 = vx - 260, vy - 170, vx + 260, vy + 170
    s.rect(bx0, by0, bx1, by1, LINE, 2.5)
    for cx, cy in ((90, 70), (W - 90, 70), (90, H - 70), (W - 90, H - 70)):
        s.line([(cx, cy), (bx0 if cx < W / 2 else bx1, by0 if cy < H / 2 else by1)], LINE, 2.5)
    # Floor tiles
    for k in range(1, 8):
        t = k / 8
        y = by1 + (H - 70 - by1) * t
        s.line([(bx0 - (bx0 - 90) * t, y), (bx1 + (W - 90 - bx1) * t, y)], LINE_SOFT, 1, 120)
    for k in range(-4, 5):
        s.line([(vx + k * 65, by1), (W / 2 + k * 260, H - 70)], LINE_SOFT, 1, 120)
    # Back-wall window and a pendant light
    s.rect(vx - 150, by0 + 50, vx + 150, by0 + 230, GOLD, 2, 210)
    s.line([(vx, 70), (vx, by0 - 40)], LINE_SOFT, 1.2, 170)
    s.d.ellipse([s.px(vx - 26), s.px(by0 - 40), s.px(vx + 26), s.px(by0 - 10)], outline=(*GOLD, 220), width=s.px(2))
    return s.render()


def portrait(seed: int) -> bytes:
    """Neutral line-drawn bust for demo team members (not a likeness of anyone)."""
    r = random.Random(seed)
    size = 900
    img = Image.new("RGB", (size * S, size * S))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(size * S):
        t = y / (size * S)
        d.line(
            [(0, y), (size * S, y)], fill=tuple(int(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t) for i in range(3))
        )
    for k in range(0, size, 30):
        d.line([(k * S, 0), (k * S, size * S)], fill=(*GRID_FINE, 40))
        d.line([(0, k * S), (size * S, k * S)], fill=(*GRID_FINE, 40))
    cx = size / 2 + r.randint(-20, 20)
    d.ellipse([(cx - 120) * S, 210 * S, (cx + 120) * S, 470 * S], outline=(*LINE, 255), width=4 * S)
    d.arc([(cx - 290) * S, 520 * S, (cx + 290) * S, 1120 * S], 180, 360, fill=(*LINE, 255), width=4 * S)
    d.line([((cx - 60) * S, 470 * S), ((cx - 70) * S, 540 * S)], fill=(*LINE_SOFT, 200), width=3 * S)
    d.line([((cx + 60) * S, 470 * S), ((cx + 70) * S, 540 * S)], fill=(*LINE_SOFT, 200), width=3 * S)
    d.line([((cx - 220) * S, 820 * S), ((cx + 220) * S, 820 * S)], fill=(*GOLD, 200), width=3 * S)
    out = img.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=86, optimize=True)
    return buf.getvalue()


SUBJECTS = {
    "tower": tower,
    "villa": villa,
    "office": office,
    "warehouse": warehouse,
    "infrastructure": infrastructure,
    "interior": interior,
}
