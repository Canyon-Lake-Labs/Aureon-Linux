#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Aureon Linux v1.3 "Delfino" asset generator.

Deterministic source for every raster shipped by the distribution. Output
paths are stable across releases so the ISO/KDE/Calamares configs do not need
to change when the visual identity evolves.
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- palette
VOID = (5, 7, 13)
DEEP = (8, 16, 28)
NAVY = (10, 26, 42)
ION = (56, 225, 255)
ION_DEEP = (14, 165, 183)
ION_LIGHT = (165, 243, 252)
PLASMA = (139, 92, 246)
PLASMA_DEEP = (76, 29, 149)
AURORA = (94, 234, 212)
STAR = (248, 250, 252)
SLATE = (138, 155, 176)
MIST = (230, 237, 243)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)
    except OSError:
        return ImageFont.load_default()


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient(size, top, bottom) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = mix(top, bottom, y / max(1, h - 1))
    return img.resize((w, h), Image.Resampling.BILINEAR)


def glow(size, center, radius, color, strength=1.2) -> Image.Image:
    from PIL import ImageOps
    w, h = size
    r = max(2, int(radius))
    ramp = ImageOps.invert(Image.radial_gradient("L").resize((r * 2, r * 2), Image.Resampling.BILINEAR))
    # radial_gradient only reaches ~179 at the square's edge midpoints; rescale so
    # the falloff hits zero inside the layer instead of leaving a visible box.
    ramp = ramp.point(lambda v: int((max(0, v - 78) / 177.0) ** 2.1 * 255 * min(1.0, strength)))
    layer = Image.new("RGBA", (r * 2, r * 2), color + (0,))
    layer.putalpha(ramp)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(layer, (int(center[0] - r), int(center[1] - r)))
    return canvas.filter(ImageFilter.GaussianBlur(max(2, radius // 18)))


def ribbon(draw, size, y_base, amplitude, thickness, color, seed, alpha=120, points=26):
    """Soft sine-like aurora ribbon."""
    w, h = size
    rng = random.Random(seed)
    phase = rng.random() * 6.28
    top, bottom = [], []
    for i in range(points + 1):
        x = i * w / points
        y = (y_base + math.sin(i * 0.55 + phase) * amplitude * 0.7
             + math.sin(i * 0.17 + phase) * amplitude * 0.45
             + math.sin(i * 0.31 + phase * 1.7) * amplitude * 0.35)
        top.append((x, y))
        bottom.append((x, y + thickness + math.sin(i * 0.9) * thickness * 0.22))
    draw.polygon(top + bottom[::-1], fill=color + (alpha,))


def ridge(draw, size, base_y, amp, color, seed, points=16, alpha=255):
    w, h = size
    rng = random.Random(seed)
    pts = [(0, h)]
    for i in range(points + 1):
        x = i * w / points
        y = base_y - amp * (0.5 + rng.random() * 0.5) * (0.4 + 0.6 * abs(math.sin(i * 0.8 + seed)))
        pts.append((x, y))
    pts.append((w, h))
    draw.polygon(pts, fill=color + (alpha,))


def stars(img, count, seed, top=0.7):
    rng = random.Random(seed)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    w, h = img.size
    for _ in range(count):
        x, y = rng.randrange(w), rng.randrange(int(h * top))
        r = rng.choice([1, 1, 1, 2])
        d.ellipse((x, y, x + r, y + r), fill=STAR + (rng.randint(30, 150),))
    img.alpha_composite(layer)


def soft_aurora(img, specs, blur=30):
    """Draw translucent ribbons on their own layer, then blur + composite.

    Drawing RGBA directly on an RGBA canvas replaces the destination alpha;
    the later RGB conversion then discards transparency and produces flat
    bands. This helper keeps the light soft and atmospheric.
    """
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    for (y, amp, thick, color, seed, alpha) in specs:
        ribbon(d, img.size, y, amp, thick, color, seed, alpha)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)
    # A second, tighter pass adds the bright aurora core.
    core = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(core, "RGBA")
    for (y, amp, thick, color, seed, alpha) in specs:
        ribbon(d, img.size, y, amp, thick * 0.32, color, seed, min(90, alpha))
    img.alpha_composite(core.filter(ImageFilter.GaussianBlur(max(3, blur // 4))))


def vignette(img, strength=0.55):
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse((-w * 0.25, -h * 0.35, w * 1.25, h * 1.35), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(min(w, h) // 8))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(img, black, mask.point(lambda v: int(255 - (255 - v) * strength)))


def save(img, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    print(f"  {path}")


def orbit(img, center, rx, ry, angle, color, alpha, width=2, nodes=()):
    """Thin antialiased elliptical orbit (supersampled), optional glowing nodes (angles in deg)."""
    ss = 2
    w, h = img.size
    cx, cy = center[0] * ss, center[1] * ss
    layer = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((cx - rx * ss, cy - ry * ss, cx + rx * ss, cy + ry * ss),
              outline=color + (alpha,), width=max(1, int(width * ss)))
    for t in nodes:
        x = cx + rx * ss * math.cos(math.radians(t))
        y = cy + ry * ss * math.sin(math.radians(t))
        for r, a in ((16, alpha // 5), (9, alpha // 2), (4, 255)):
            d.ellipse((x - r * ss, y - r * ss, x + r * ss, y + r * ss), fill=color + (a,))
    layer = layer.rotate(angle, center=(cx, cy), resample=Image.Resampling.BICUBIC)
    img.alpha_composite(layer.resize((w, h), Image.Resampling.LANCZOS))


def hills(img, base, amp, color, seed, alpha=255):
    """Smooth layered dunes: a few low-frequency sines, softly edged."""
    w, h = img.size
    rng = random.Random(seed)
    terms = [(rng.uniform(.8, 1.6), rng.random() * 6.28, .55),
             (rng.uniform(2.2, 3.4), rng.random() * 6.28, .30),
             (rng.uniform(5.0, 7.0), rng.random() * 6.28, .15)]
    pts = [(0, h)]
    for x in range(0, w + 8, 8):
        u = x / w * 2 * math.pi
        v = sum(a * math.sin(f * u + p) for f, p, a in terms)
        pts.append((x, base - amp * (0.5 + 0.5 * v)))
    pts.append((w, h))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts, fill=color + (alpha,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1.2)))


def grain(img, sigma=2.0):
    """Zero-mean monochrome grain (also dithers gradient banding)."""
    from PIL import ImageChops
    n = Image.effect_noise(img.size, sigma).convert("RGB")
    return ImageChops.add(img, n, 1.0, -128)


def finish(img, size, vig=0.25, grain_sigma=2.0):
    img = img.convert("RGB").resize(size, Image.Resampling.BICUBIC)
    if vig < 1.0:
        img = vignette(img, vig)
    return grain(img, grain_sigma)


# ---------------------------------------------------------------- logo
INK = (11, 18, 32)  # flat disc / icon background


def stroke_path(d, pts, width, fill):
    """Polyline with round caps and joins (PIL lines have neither)."""
    d.line(pts, fill=fill, width=int(width), joint="curve")
    r = width / 2
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def logomark_draw(d, size, cx, cy, scale=1.0):
    """Flat mark: ink disc, one chevron-A stroke, one star dot. 512-unit grid."""
    r = size * 0.5 * scale
    left, top = cx - r, cy - r
    k = (r * 2) / 512
    d.ellipse((left + 4 * k, top + 4 * k, left + 508 * k, top + 508 * k), fill=INK)
    pts = [(left + x * k, top + y * k) for x, y in ((136, 376), (256, 136), (376, 376))]
    stroke_path(d, pts, 56 * k, ION)
    d.ellipse((left + 230 * k, top + 298 * k, left + 282 * k, top + 350 * k), fill=ION)


def logo_mark(size=512) -> Image.Image:
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    logomark_draw(ImageDraw.Draw(img), s, s / 2, s / 2, 1.0)
    return img.resize((size, size), Image.Resampling.LANCZOS)



# ---------------------------------------------------------------- wallpaper
# Composition rules: focal light right of centre, quiet left third for desktop
# icons, calm dark/light base along the bottom edge for the KDE panel.
W, H = 1920, 1080  # working resolution; upscaled + grained at output size


def _wp_aurora(img):
    w, h = img.size
    img.alpha_composite(glow(img.size, (w * .60, h * .38), w * .55, ION, 0.22))
    img.alpha_composite(glow(img.size, (w * .22, h * .72), w * .42, AURORA, 0.18))
    img.alpha_composite(glow(img.size, (w * .88, h * .62), w * .22, PLASMA, 0.12))
    stars(img, 110, seed=42, top=0.5)
    soft_aurora(img, [
        (h * .50, h * .10, h * .11, AURORA, 4, 44),
        (h * .62, h * .07, h * .08, ION, 9, 36),
        (h * .42, h * .05, h * .05, PLASMA, 14, 22),
    ], blur=44)
    orbit(img, (w * .70, h * .40), 560, 180, 18, ION_LIGHT, 44, 1.5, nodes=(300,))
    orbit(img, (w * .70, h * .40), 820, 270, 18, ION_LIGHT, 22, 1.2)
    hills(img, h * .86, h * .10, (8, 34, 46), 3, 200)
    hills(img, h * .93, h * .07, (5, 22, 32), 8, 235)
    hills(img, h * 1.02, h * .05, (3, 12, 19), 17)


def _wp_light(img):
    w, h = img.size
    img.alpha_composite(glow(img.size, (w * .66, h * .26), w * .50, (255, 255, 255), 0.70))
    img.alpha_composite(glow(img.size, (w * .20, h * .68), w * .45, AURORA, 0.20))
    img.alpha_composite(glow(img.size, (w * .86, h * .60), w * .30, ION_LIGHT, 0.30))
    soft_aurora(img, [
        (h * .52, h * .08, h * .10, AURORA, 2, 40),
        (h * .64, h * .06, h * .07, ION, 7, 30),
        (h * .44, h * .05, h * .05, PLASMA, 13, 16),
    ], blur=46)
    slate = (70, 120, 150)
    orbit(img, (w * .68, h * .36), 560, 180, 18, slate, 56, 1.5, nodes=(300,))
    orbit(img, (w * .68, h * .36), 820, 270, 18, slate, 30, 1.2)
    hills(img, h * .86, h * .09, (182, 214, 228), 4, 190)
    hills(img, h * .93, h * .07, (146, 188, 208), 9, 215)
    hills(img, h * 1.02, h * .05, (104, 150, 174), 19)


def _wp_nebula(img):
    w, h = img.size
    img.alpha_composite(glow(img.size, (w * .68, h * .34), w * .55, PLASMA, 0.34))
    img.alpha_composite(glow(img.size, (w * .84, h * .56), w * .30, (190, 60, 140), 0.14))
    img.alpha_composite(glow(img.size, (w * .22, h * .70), w * .42, ION, 0.12))
    stars(img, 170, seed=7, top=0.7)
    soft_aurora(img, [
        (h * .54, h * .10, h * .11, PLASMA, 3, 46),
        (h * .66, h * .07, h * .06, (214, 90, 160), 11, 24),
        (h * .46, h * .05, h * .04, ION, 8, 22),
    ], blur=48)
    orbit(img, (w * .66, h * .38), 600, 210, -16, (196, 170, 255), 44, 1.5, nodes=(40,))
    hills(img, h * .92, h * .08, (16, 10, 30), 5, 225)
    hills(img, h * 1.01, h * .05, (8, 5, 16), 12)


def _wp_quantum(img):
    w, h = img.size
    c = (w * .54, h * .46)
    img.alpha_composite(glow(img.size, c, w * .42, ION, 0.20))
    img.alpha_composite(glow(img.size, (w * .82, h * .20), w * .28, PLASMA, 0.14))
    img.alpha_composite(glow(img.size, c, w * .06, (255, 255, 255), 0.55))
    rings = ((190, 70, 70, (200,)), (330, 118, 56, (70,)), (480, 168, 44, (250, 120)),
             (650, 228, 34, (20,)), (840, 296, 24, ()))
    for i, (rx, ry, a, nodes) in enumerate(rings):
        orbit(img, c, rx, ry, -14 if i % 2 == 0 else 22, ION_LIGHT, a, 1.4, nodes=nodes)
    soft_aurora(img, [(h * .80, h * .04, h * .05, ION, 12, 18)], blur=36)
    hills(img, h * 1.0, h * .06, (3, 10, 16), 6)


def _wp_minimal(img):
    w, h = img.size
    c = (w / 2, h * .47)
    img.alpha_composite(glow(img.size, c, w * .42, ION, 0.16))
    for r, a in ((260, 26), (400, 16), (560, 9)):
        orbit(img, c, r, r, 0, ION_LIGHT, a, 1.2)
    size = int(w * .115)
    mark = logo_mark(512).resize((size, size), Image.Resampling.LANCZOS)
    img.alpha_composite(mark, (int(c[0] - size / 2), int(c[1] - size / 2)))



def _wp_delfino(img):
    """Delfino: a quiet lake at first light, with teal water and a warm horizon."""
    w, h = img.size
    img.alpha_composite(glow(img.size, (w * .64, h * .30), w * .54, (90, 220, 198), 0.24))
    img.alpha_composite(glow(img.size, (w * .78, h * .40), w * .24, (246, 196, 112), 0.12))
    img.alpha_composite(glow(img.size, (w * .20, h * .70), w * .38, (40, 125, 160), 0.16))
    stars(img, 80, seed=19, top=0.42)
    soft_aurora(img, [
        (h * .46, h * .07, h * .08, (90, 220, 198), 21, 36),
        (h * .55, h * .05, h * .05, (246, 196, 112), 8, 18),
        (h * .38, h * .04, h * .04, (140, 170, 255), 5, 22),
    ], blur=48)
    orbit(img, (w * .64, h * .28), 430, 124, 18, (185, 247, 232), 34, 1.4, nodes=(180,))
    hills(img, h * .80, h * .08, (7, 38, 50), 11, 190)
    hills(img, h * .89, h * .06, (4, 24, 34), 4, 220)
    hills(img, h * 1.02, h * .05, (2, 12, 20), 23)


_WP_BASE = {
    "aurora": ((3, 9, 18), (6, 30, 42), _wp_aurora, 0.40),
    "light": ((238, 247, 251), (198, 225, 237), _wp_light, 1.0),
    "nebula": ((8, 5, 18), (22, 9, 40), _wp_nebula, 0.40),
    "quantum": ((3, 8, 15), (7, 22, 36), _wp_quantum, 0.40),
    "minimal": ((4, 8, 15), (9, 26, 38), _wp_minimal, 0.40),
    "delfino": ((2, 8, 15), (8, 34, 45), _wp_delfino, 0.42),
}


def wallpaper(variant="aurora", size=(3840, 2160)) -> Image.Image:
    top, bottom, paint, vig = _WP_BASE[variant]
    img = gradient((W, H), top, bottom).convert("RGBA")
    paint(img)
    return finish(img, size, vig=vig, grain_sigma=1.6 if variant == "light" else 2.0)


def wallpaper_minimal(size=(3840, 2160)) -> Image.Image:
    return wallpaper("minimal", size)


# ---------------------------------------------------------------- icons
# One language: ink rounded square, single ION glyph, round-capped strokes.
def rounded_icon(size, glyph_fn):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * .22), fill=INK + (255,))
    glyph_fn(d, s)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def _w(s):
    return s * .07


def _p(s, *pts):
    return [(s * x, s * y) for x, y in pts]


def _line(d, s, *pts):
    stroke_path(d, _p(s, *pts), _w(s), ION)


def _box(d, s, x0, y0, x1, y1, r=.05):
    d.rounded_rectangle((s*x0, s*y0, s*x1, s*y1), radius=s*r, outline=ION, width=int(_w(s)))


def _arc(d, s, box, a0, a1):
    d.arc(tuple(s * v for v in box), a0, a1, fill=ION, width=int(_w(s)))
    cx, cy = s * (box[0] + box[2]) / 2, s * (box[1] + box[3]) / 2
    r = s * (box[2] - box[0]) / 2
    for a in (a0, a1):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        d.ellipse((x - _w(s) / 2, y - _w(s) / 2, x + _w(s) / 2, y + _w(s) / 2), fill=ION)


def _dot(d, s, x, y, r):
    d.ellipse((s*(x-r), s*(y-r), s*(x+r), s*(y+r)), fill=ION)


def icon_welcome(d, s):
    _line(d, s, (.28, .74), (.5, .26), (.72, .74))
    _dot(d, s, .5, .62, .055)


def icon_software(d, s):
    _box(d, s, .26, .38, .74, .76, .06)
    _arc(d, s, (.38, .20, .62, .56), 180, 360)


def icon_system(d, s):
    _box(d, s, .30, .30, .70, .70, .05)
    for v in (.42, .58):
        _line(d, s, (v, .16), (v, .30)); _line(d, s, (v, .70), (v, .84))
        _line(d, s, (.16, v), (.30, v)); _line(d, s, (.70, v), (.84, v))


def icon_updates(d, s):
    _arc(d, s, (.24, .24, .76, .76), 20, 295)
    _line(d, s, (.50, .14), (.64, .25), (.52, .38))


def icon_gaming(d, s):
    _box(d, s, .16, .34, .84, .68, .15)
    _line(d, s, (.32, .44), (.32, .58)); _line(d, s, (.25, .51), (.39, .51))
    _dot(d, s, .62, .51, .04); _dot(d, s, .72, .51, .04)


def icon_terminal(d, s):
    _line(d, s, (.28, .34), (.46, .50), (.28, .66))
    _line(d, s, (.54, .68), (.74, .68))


def icon_laptop(d, s):
    _box(d, s, .24, .28, .76, .62, .04)
    _line(d, s, (.14, .74), (.86, .74))


def icon_hardware(d, s):
    _box(d, s, .18, .32, .82, .62, .04)
    for v in (.32, .50, .68):
        _line(d, s, (v, .62), (v, .74))


def icon_tuner(d, s):
    for y in (.32, .50, .68):
        _line(d, s, (.22, y), (.78, y))
    for x, y in ((.36, .32), (.62, .50), (.46, .68)):
        d.ellipse((s*(x-.08), s*(y-.08), s*(x+.08), s*(y+.08)), fill=INK, outline=ION, width=int(_w(s)))


def icon_control(d, s):
    for x, y in ((.24, .24), (.54, .24), (.24, .54), (.54, .54)):
        d.rounded_rectangle((s*x, s*y, s*(x+.22), s*(y+.22)), radius=s*.05, fill=ION)


def icon_network(d, s):
    d.ellipse((s*.24, s*.24, s*.76, s*.76), outline=ION, width=int(_w(s)))
    d.ellipse((s*.39, s*.24, s*.61, s*.76), outline=ION, width=int(_w(s) * .8))
    _line(d, s, (.24, .50), (.76, .50))


def icon_backup(d, s):
    _line(d, s, (.50, .66), (.50, .24))
    _line(d, s, (.36, .38), (.50, .24), (.64, .38))
    _line(d, s, (.24, .58), (.24, .76), (.76, .76), (.76, .58))


def icon_recovery(d, s):
    _line(d, s, (.50, .20), (.74, .30), (.74, .52), (.50, .80), (.26, .52), (.26, .30), (.50, .20))
    _line(d, s, (.40, .50), (.48, .58), (.62, .42))


def icon_cleaner(d, s):
    _line(d, s, (.26, .34), (.74, .34))
    _line(d, s, (.42, .34), (.42, .24), (.58, .24), (.58, .34))
    _line(d, s, (.33, .34), (.36, .76), (.64, .76), (.67, .34))


ICONS = {
    "aureon-welcome": icon_welcome,
    "aureon-software": icon_software,
    "aureon-system": icon_system,
    "aureon-updates": icon_updates,
    "aureon-gaming": icon_gaming,
    "aureon-terminal": icon_terminal,
    "aureon-laptop": icon_laptop,
    "aureon-hardware": icon_hardware,
    "aureon-tuner": icon_tuner,
    "aureon-control": icon_control,
    "aureon-network": icon_network,
    "aureon-backup": icon_backup,
    "aureon-recovery": icon_recovery,
    "aureon-cleaner": icon_cleaner,
}


# ---------------------------------------------------------------- boot art
def grub_background(size=(1920, 1080)):
    img = wallpaper("delfino", (3840, 2160)).resize(size, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rectangle((0, 0, size[0] * .64, size[1]), fill=(3, 7, 12, 178))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def login_background(size=(2560, 1440)):
    img = wallpaper("delfino", (3840, 2160)).resize(size, Image.Resampling.LANCZOS)
    return Image.alpha_composite(img.convert("RGBA"), Image.new("RGBA", size, (3, 7, 12, 70))).convert("RGB")


def installer_art(size=(1200, 800)):
    w, h = size
    img = gradient(size, (4, 8, 15), (8, 30, 42)).convert("RGBA")
    img.alpha_composite(glow(size, (w * .24, h * .22), w * .55, ION, 0.22))
    img.alpha_composite(glow(size, (w * .82, h * .78), w * .40, PLASMA, 0.18))
    d = ImageDraw.Draw(img, "RGBA")
    ridge(d, size, h * .92, h * .10, (8, 32, 42), 6, 14, 200)
    ridge(d, size, h * .99, h * .06, (3, 12, 18), 3, 11, 240)
    logomark_draw(d, w * .15, w * .50, h * .34, 1.2)
    f = font(int(w * .041), bold=True)
    t = "AUREON"
    tw = sum(d.textlength(ch, font=f) + 7 for ch in t)
    x = w / 2 - tw / 2
    for ch in t:
        d.text((x, h * .50), ch, font=f, fill=STAR)
        x += d.textlength(ch, font=f) + 7
    f2 = font(int(w * .015), bold=True)
    sub = "LINUX 1.3  ·  DELFINO"
    d.text((w / 2 - d.textlength(sub, font=f2) / 2, h * .565), sub, font=f2, fill=ION)
    f3 = font(int(w * .013))
    line = "A Debian-based desktop by Canyon Lake Labs"
    d.text((w / 2 - d.textlength(line, font=f3) / 2, h * .605), line, font=f3, fill=SLATE)
    return grain(img.convert("RGB"))


def plymouth_logo(size=256):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    logomark_draw(ImageDraw.Draw(img), size * .94, size / 2, size / 2, 1.2)
    return img


def iso_cover(size=(1600, 900)):
    img = wallpaper("nebula", (3200, 1800)).resize(size, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", size, (4, 8, 14, 40))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    # A soft left-side shade keeps cover text legible over the aurora.
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(int(size[0] * .68)):
        t = x / (size[0] * .68)
        sd.line([(x, 0), (x, size[1])], fill=(3, 7, 12, int(205 * (1 - t) ** 1.5)))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img)
    logomark_draw(d, size[1] * .26, size[0] * .20, size[1] * .42, 1.2)
    d.text((size[0] * .35, size[1] * .34), "AUREON", font=font(int(size[1] * .085), True), fill=STAR)
    d.text((size[0] * .355, size[1] * .46), "LINUX 1.3  ·  DELFINO",
           font=font(int(size[1] * .030), True), fill=ION)
    d.text((size[0] * .355, size[1] * .53),
           "A lighter, faster Debian desktop for laptops and gaming PCs.",
           font=font(int(size[1] * .021)), fill=SLATE)
    d.text((size[0] * .355, size[1] * .80), "Canyon Lake Labs",
           font=font(int(size[1] * .025), True), fill=AURORA)
    return img.convert("RGB")


# ---------------------------------------------------------------- sounds
def _tone(freq, seconds, rate=44100, amp=0.22, decay=3.0):
    out = []
    for i in range(int(seconds * rate)):
        t = i / rate
        env = math.exp(-decay * t) * min(1.2, t * 400)
        out.append((math.sin(2*math.pi*freq*t)*0.82 +
                    math.sin(2*math.pi*freq*2*t)*0.12 +
                    math.sin(2*math.pi*freq*0.5*t)*0.06) * env * amp)
    return out


def _mix(n, parts):
    buf = [0.0] * n
    for off, samples in parts:
        for i, v in enumerate(samples):
            if off + i < n:
                buf[off + i] += v
    return buf


def _wav(path, samples, rate=44100):
    import struct, wave
    peak = max(1e-9, max(abs(v) for v in samples))
    norm = 0.85 / peak if peak > 0.85 else 1.2
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v*norm))*32767)) for v in samples))


def sounds(out):
    rate = 44100
    specs = {
        "desktop-login": (1.8, [(0, _tone(659.25, 1.1)), (0.18, _tone(987.77, 1.3))]),
        "desktop-logout": (1.5, [(0, _tone(987.77, 0.8)), (0.16, _tone(659.25, 1.2))]),
        "message": (0.9, [(0, _tone(1174.66, 0.35, amp=.17)), (0.10, _tone(1567.98, 0.5, amp=.13))]),
        "bell": (0.9, [(0, _tone(1318.51, 0.8, amp=.15))]),
        "complete": (1.6, [(0, _tone(659.25, .5)), (.08, _tone(830.61, .6)), (.16, _tone(987.77, 1.1))]),
        "error": (0.7, [(0, _tone(220, .45, amp=.18, decay=5)), (.2, _tone(164.81, .4, amp=.16, decay=5))]),
        "dialog-warning": (0.8, [(0, _tone(493.88, .3, amp=.15)), (.22, _tone(493.88, .35, amp=.15))]),
    }
    for name, (length, parts) in specs.items():
        _wav(out / f"{name}.wav", _mix(int(length*rate), [(int(o*rate), s) for o, s in parts]), rate)
        print(f"  {out / (name + '.wav')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    out = Path(args.out)
    print("Aureon 1.3 Delfino asset generation")
    save(wallpaper("delfino"), out / "wallpapers/aureon-delfino.png")
    save(wallpaper("aurora"), out / "wallpapers/aureon-aurora.png")
    save(wallpaper("light"), out / "wallpapers/aureon-aurora-light.png")
    save(wallpaper("nebula"), out / "wallpapers/aureon-nebula.png")
    save(wallpaper("quantum"), out / "wallpapers/aureon-quantum.png")
    save(wallpaper_minimal(), out / "wallpapers/aureon-minimal.png")
    save(login_background(), out / "login/aureon-login.png")
    save(grub_background(), out / "grub/background.png")
    save(installer_art(), out / "installer/sidebar.png")
    save(plymouth_logo(), out / "plymouth/logo.png")
    save(iso_cover(), out / "release/aureon-cover.png")
    save(logo_mark(512), out / "logo/aureon-mark.png")
    save(logo_mark(1024), out / "installer/productLogo.png")
    for name, fn in ICONS.items():
        save(rounded_icon(256, fn), out / f"icons/{name}.png")
        save(rounded_icon(64, fn), out / f"icons/64/{name}.png")
    sounds(out / "sounds")
    print("done")


if __name__ == "__main__":
    main()
