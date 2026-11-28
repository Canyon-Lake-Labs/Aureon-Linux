#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Aureon Linux v1.2 "Aurora" asset generator.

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
    ramp = ramp.point(lambda v: int((v / 255.0) ** 2.1 * 255 * strength))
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
        y = y_base + math.sin(i * 0.55 + phase) * amplitude + math.sin(i * 0.17 + phase) * amplitude * 0.35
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


def grain(img, amount=8):
    noise = Image.effect_noise(img.size, 22).convert("L")
    noise = noise.point(lambda v: 128 + (v - 128) * amount // 10)
    return Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.028)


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


# ---------------------------------------------------------------- logo
def logo_mark(size=512) -> Image.Image:
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((8, 8, s - 8, s - 8), fill=VOID + (255,))
    d.ellipse((26, 26, s - 26, s - 26), fill=DEEP + (255,))
    k = s / 512
    # rear aurora veil
    d.polygon([(30 * k, 370 * k), (150 * k, 300 * k), (256 * k, 390 * k),
               (400 * k, 280 * k), (490 * k, 350 * k), (490 * k, 500 * k), (30 * k, 500 * k)],
              fill=(10, 40, 56, 255))
    # A arcs, approximated with wide lines and round caps
    d.line([(128 * k, 392 * k), (232 * k, 150 * k), (256 * k, 120 * k),
            (280 * k, 150 * k), (384 * k, 392 * k)],
           fill=ION + (255,), width=int(54 * k), joint="curve")
    d.line([(188 * k, 392 * k), (240 * k, 220 * k), (256 * k, 196 * k),
            (272 * k, 220 * k), (324 * k, 392 * k)],
           fill=PLASMA + (255,), width=int(10 * k), joint="curve")
    d.line([(150 * k, 316 * k), (362 * k, 316 * k)], fill=ION_LIGHT + (255,), width=int(6 * k))
    d.ellipse((226 * k, 286 * k, 286 * k, 346 * k), fill=ION + (255,))
    d.ellipse((244 * k, 304 * k, 268 * k, 328 * k), fill=STAR + (255,))
    # stars
    for x, y, r in ((156, 170, 3), (386, 208, 2), (348, 132, 3), (118, 262, 2)):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=STAR + (200,))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def logomark_draw(d, size, cx, cy, scale=1.2):
    r = size * 0.5 * scale
    left, top = cx - r, cy - r
    d.ellipse((left, top, cx + r, cy + r), fill=VOID)
    d.ellipse((left + r * 0.04, top + r * 0.04, cx + r * 0.96, cy + r * 0.96), fill=DEEP)
    k = (r * 2) / 512
    pts = [(left + x * k, top + y * k) for x, y in
           ((128, 392), (232, 150), (256, 120), (280, 150), (384, 392))]
    d.line(pts, fill=ION, width=max(2, int(54 * k)), joint="curve")
    pts2 = [(left + x * k, top + y * k) for x, y in
            ((188, 392), (240, 220), (256, 196), (272, 220), (324, 392))]
    d.line(pts2, fill=PLASMA, width=max(1, int(10 * k)), joint="curve")
    d.line([(left + 150 * k, top + 316 * k), (left + 362 * k, top + 316 * k)],
           fill=ION_LIGHT, width=max(1, int(6 * k)))
    d.ellipse((left + 226 * k, top + 286 * k, left + 286 * k, top + 346 * k), fill=ION)
    d.ellipse((left + 244 * k, top + 304 * k, left + 268 * k, top + 328 * k), fill=STAR)


# ---------------------------------------------------------------- wallpaper
def wallpaper(variant="aurora", size=(3840, 2160)) -> Image.Image:
    target = size
    w, h = 1920, 1080
    if variant == "light":
        img = gradient((w, h), (232, 244, 250), (186, 219, 232)).convert("RGBA")
        img.alpha_composite(glow((w, h), (w * .66, h * .30), w * .55, (255, 255, 255), 0.9))
        img.alpha_composite(glow((w, h), (w * .22, h * .70), w * .45, AURORA, 0.28))
    elif variant == "nebula":
        img = gradient((w, h), (7, 5, 16), (26, 9, 44)).convert("RGBA")
        img.alpha_composite(glow((w, h), (w * .68, h * .34), w * .50, PLASMA, 0.38))
        img.alpha_composite(glow((w, h), (w * .25, h * .72), w * .42, ION, 0.18))
    elif variant == "quantum":
        img = gradient((w, h), (3, 8, 15), (8, 24, 38)).convert("RGBA")
        img.alpha_composite(glow((w, h), (w * .52, h * .48), w * .46, ION, 0.20))
        img.alpha_composite(glow((w, h), (w * .82, h * .22), w * .28, PLASMA, 0.22))
    else:
        img = gradient((w, h), (4, 9, 17), (7, 31, 45)).convert("RGBA")
        img.alpha_composite(glow((w, h), (w * .58, h * .40), w * .55, ION, 0.25))
        img.alpha_composite(glow((w, h), (w * .20, h * .78), w * .42, AURORA, 0.22))
        img.alpha_composite(glow((w, h), (w * .86, h * .70), w * .22, PLASMA, 0.16))

    stars(img, 240 if variant != "light" else 40, seed=42, top=0.72)

    if variant == "light":
        soft_aurora(img, [
            (h * .60, h * .08, h * .09, AURORA, 2, 46),
            (h * .71, h * .06, h * .06, ION, 7, 38),
        ], blur=34)
        d = ImageDraw.Draw(img, "RGBA")
        ridge(d, (w, h), h * .88, h * .08, (88, 138, 158), 4, 15, 170)
        ridge(d, (w, h), h * .96, h * .05, (38, 82, 100), 9, 12, 220)
    elif variant == "nebula":
        soft_aurora(img, [
            (h * .55, h * .10, h * .11, PLASMA, 3, 52),
            (h * .68, h * .08, h * .07, (236, 72, 153), 11, 30),
            (h * .48, h * .06, h * .045, ION, 8, 32),
        ], blur=40)
        d = ImageDraw.Draw(img, "RGBA")
        ridge(d, (w, h), h * .90, h * .09, (18, 12, 32), 5, 13, 220)
    elif variant == "quantum":
        d = ImageDraw.Draw(img, "RGBA")
        # orbital rings and measurement grid
        for i, (rx, ry, alpha) in enumerate(((560, 210, 90), (720, 300, 55), (420, 150, 70))):
            d.ellipse((w * .52 - rx, h * .48 - ry, w * .52 + rx, h * .48 + ry),
                      outline=ION + (alpha,), width=2)
        for i in range(18):
            y = h * .16 + i * h * .045
            d.line([(0, y), (w, y)], fill=ION + (10,), width=1)
        for i in range(28):
            x = i * w / 28
            d.line([(x, 0), (x, h)], fill=ION + (9,), width=1)
        soft_aurora(img, [(h * .78, h * .05, h * .05, ION, 12, 26)], blur=28)
        d = ImageDraw.Draw(img, "RGBA")
        ridge(d, (w, h), h * .98, h * .06, (3, 10, 16), 6, 12, 240)
    else:
        soft_aurora(img, [
            (h * .52, h * .11, h * .12, AURORA, 4, 58),
            (h * .65, h * .08, h * .09, ION, 9, 48),
            (h * .43, h * .06, h * .055, PLASMA, 14, 30),
        ], blur=38)
        d = ImageDraw.Draw(img, "RGBA")
        ridge(d, (w, h), h * .86, h * .11, (10, 38, 50), 3, 15, 180)
        ridge(d, (w, h), h * .94, h * .07, (5, 20, 30), 8, 12, 235)
        ridge(d, (w, h), h * 1.2, h * .05, (2, 8, 14), 17, 11, 255)

    img = grain(img.convert("RGB"))
    img = vignette(img, 0.45 if variant != "light" else 0.18)
    return img.resize(target, Image.Resampling.LANCZOS)


def wallpaper_minimal(size=(3840, 2160)) -> Image.Image:
    target = size
    w, h = 1920, 1080
    img = gradient((w, h), (4, 8, 15), (9, 26, 38)).convert("RGBA")
    img.alpha_composite(glow((w, h), (w / 2, h / 2), w * .45, ION, 0.18))
    d = ImageDraw.Draw(img, "RGBA")
    logomark_draw(d, w * .14, w / 2, h * .44, 1.2)
    f = font(int(w * .030), bold=True)
    t = "AUREON"
    tw = sum(d.textlength(ch, font=f) + 14 for ch in t)
    x = w / 2 - tw / 2
    for ch in t:
        d.text((x, h * .56), ch, font=f, fill=STAR)
        x += d.textlength(ch, font=f) + 14
    f2 = font(int(w * .011), bold=True)
    sub = "L I N U X   1 . 2   ·   A U R O R A"
    d.text((w / 2 - d.textlength(sub, font=f2) / 2, h * .625), sub, font=f2, fill=ION)
    return vignette(grain(img.convert("RGB")), 0.55).resize(target, Image.Resampling.LANCZOS)


# ---------------------------------------------------------------- icons
def rounded_icon(size, bg, draw_fn):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s, s), radius=int(s * .24), fill=bg + (255,))
    d.rounded_rectangle((s * .03, s * .03, s * .97, s * .97), radius=int(s * .23),
                        outline=ION + (26,), width=max(1, int(s * .006)))
    draw_fn(d, s)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def icon_welcome(d, s):
    d.ellipse((s*.18, s*.34, s*.82, s*.90), fill=ION + (255,))
    d.rectangle((s*.06, s*.58, s*.94, s*.66), fill=VOID + (255,))
    d.polygon([(s*.06,s*.66),(s*.50,s*.78),(s*.94,s*.66),(s*.94,s*.94),(s*.06,s*.94)], fill=PLASMA_DEEP + (255,))
    d.polygon([(s*.06,s*.76),(s*.36,s*.84),(s*.64,s*.80),(s*.94,s*.86),(s*.94,s*.94),(s*.06,s*.94)], fill=VOID + (255,))


def icon_software(d, s):
    d.rounded_rectangle((s*.16,s*.30,s*.84,s*.84), radius=s*.09, fill=ION + (255,))
    d.arc((s*.30,s*.12,s*.70,s*.52), 180, 360, fill=STAR + (255,), width=int(s*.05))
    d.rounded_rectangle((s*.38,s*.48,s*.62,s*.68), radius=s*.03, fill=VOID + (255,))
    d.ellipse((s*.44,s*.42,s*.56,s*.54), fill=PLASMA + (255,))


def icon_system(d, s):
    d.rounded_rectangle((s*.20,s*.20,s*.80,s*.80), radius=s*.08, fill=NAVY + (255,))
    d.rounded_rectangle((s*.34,s*.34,s*.66,s*.66), radius=s*.04, fill=ION + (255,))
    for i in range(3):
        p = s*(.28+i*.16)
        for box in ((p,s*.08,p+s*.06,s*.20),(p,s*.80,p+s*.06,s*.92),
                    (s*.08,p,s*.20,p+s*.06),(s*.80,p,s*.92,p+s*.06)):
            d.rectangle(box, fill=AURORA + (255,))


def icon_updates(d, s):
    d.arc((s*.16,s*.16,s*.84,s*.84), 35, 325, fill=ION + (255,), width=int(s*.10))
    d.polygon([(s*.70,s*.10),(s*.94,s*.34),(s*.62,s*.38)], fill=PLASMA + (255,))
    d.polygon([(s*.30,s*.90),(s*.06,s*.66),(s*.38,s*.62)], fill=AURORA + (255,))


def icon_gaming(d, s):
    d.rounded_rectangle((s*.08,s*.34,s*.92,s*.76), radius=s*.20, fill=ION + (255,))
    d.ellipse((s*.14,s*.28,s*.36,s*.52), fill=ION + (255,))
    d.ellipse((s*.64,s*.28,s*.86,s*.52), fill=ION + (255,))
    d.rectangle((s*.24,s*.48,s*.40,s*.60), fill=VOID + (255,))
    d.rectangle((s*.27,s*.45,s*.37,s*.63), fill=VOID + (255,))
    d.ellipse((s*.66,s*.47,s*.73,s*.54), fill=STAR + (255,))
    d.ellipse((s*.74,s*.54,s*.81,s*.61), fill=PLASMA + (255,))


def icon_terminal(d, s):
    d.rounded_rectangle((s*.08,s*.16,s*.92,s*.84), radius=s*.09, fill=VOID + (255,))
    d.rectangle((s*.08,s*.16,s*.92,s*.30), fill=NAVY + (255,))
    for i, col in enumerate((ION, PLASMA, AURORA)):
        d.ellipse((s*(.13+i*.07), s*.20, s*(.17+i*.07), s*.24), fill=col + (255,))
    d.line([(s*.24,s*.46),(s*.40,s*.56),(s*.24,s*.66)], fill=ION + (255,), width=int(s*.045))
    d.line([(s*.48,s*.68),(s*.72,s*.68)], fill=AURORA + (255,), width=int(s*.045))


def icon_laptop(d, s):
    d.rounded_rectangle((s*.18,s*.24,s*.82,s*.64), radius=s*.04, fill=ION + (255,))
    d.rectangle((s*.24,s*.30,s*.76,s*.58), fill=VOID + (255,))
    d.rounded_rectangle((s*.08,s*.66,s*.92,s*.80), radius=s*.05, fill=NAVY + (255,))
    d.rectangle((s*.42,s*.71,s*.58,s*.75), fill=PLASMA + (255,))


def icon_hardware(d, s):
    d.rounded_rectangle((s*.18,s*.26,s*.82,s*.74), radius=s*.05, fill=NAVY + (255,))
    d.rounded_rectangle((s*.28,s*.36,s*.50,s*.50), radius=s*.02, fill=ION + (255,))
    d.rounded_rectangle((s*.56,s*.36,s*.72,s*.46), radius=s*.02, fill=AURORA + (255,))
    d.rounded_rectangle((s*.28,s*.56,s*.72,s*.64), radius=s*.02, fill=PLASMA + (255,))
    for i in range(4):
        x=s*(.24+i*.14); d.rectangle((x,s*.16,x+s*.05,s*.26), fill=ION+(255,))


def icon_tuner(d, s):
    d.ellipse((s*.16,s*.16,s*.84,s*.84), outline=ION+(255,), width=int(s*.06))
    d.ellipse((s*.30,s*.30,s*.70,s*.70), outline=PLASMA+(255,), width=int(s*.04))
    d.line([(s*.50,s*.50),(s*.78,s*.22)], fill=STAR+(255,), width=int(s*.045))
    d.ellipse((s*.44,s*.44,s*.56,s*.56), fill=AURORA+(255,))


def icon_control(d, s):
    d.rounded_rectangle((s*.14,s*.14,s*.86,s*.86), radius=s*.10, fill=NAVY + (255,))
    for x,y,color in ((.28,.28,ION),(.56,.28,AURORA),(.28,.56,PLASMA),(.56,.56,ION_LIGHT)):
        d.rounded_rectangle((s*x,s*y,s*(x+.16),s*(y+.16)), radius=s*.035, fill=color + (255,))
    d.ellipse((s*.78,s*.78,s*.86,s*.86), fill=ION + (255,))


def icon_network(d, s):
    d.ellipse((s*.08,s*.08,s*.92,s*.92), fill=NAVY + (255,))
    for r in (.35,.24,.13):
        d.arc((s*(.5-r),s*(.5-r),s*(.5+r),s*(.5+r)), 210, 330, fill=ION + (200,), width=int(s*.035))
    d.ellipse((s*.44,s*.44,s*.56,s*.56), fill=AURORA + (255,))
    d.line([(s*.5,s*.56),(s*.72,s*.78)], fill=ION_LIGHT+(255,), width=int(s*.025))


def icon_backup(d, s):
    d.rounded_rectangle((s*.16,s*.24,s*.84,s*.82), radius=s*.06, fill=ION + (255,))
    d.rectangle((s*.16,s*.24,s*.84,s*.38), fill=PLASMA + (255,))
    d.rectangle((s*.30,s*.48,s*.70,s*.76), fill=VOID + (255,))
    d.rectangle((s*.40,s*.54,s*.60,s*.60), fill=AURORA + (255,))
    d.line([(s*.58,s*.30),(s*.72,s*.30)], fill=STAR+(255,), width=int(s*.025))


def icon_recovery(d, s):
    d.ellipse((s*.12,s*.12,s*.88,s*.88), outline=ION + (255,), width=int(s*.055))
    d.arc((s*.24,s*.24,s*.76,s*.76), 30, 300, fill=AURORA + (255,), width=int(s*.045))
    d.polygon([(s*.66,s*.16),(s*.88,s*.38),(s*.58,s*.42)], fill=PLASMA + (255,))
    d.rounded_rectangle((s*.44,s*.44,s*.56,s*.62), radius=s*.02, fill=STAR + (255,))
    d.ellipse((s*.46,s*.64,s*.54,s*.72), fill=STAR + (255,))


def icon_cleaner(d, s):
    d.rounded_rectangle((s*.24,s*.30,s*.62,s*.84), radius=s*.06, fill=ION + (255,))
    d.rectangle((s*.30,s*.18,s*.36,s*.34), fill=STAR + (255,))
    d.rectangle((s*.50,s*.18,s*.56,s*.34), fill=STAR + (255,))
    d.line([(s*.30,s*.50),(s*.56,s*.50)], fill=VOID+(255,), width=int(s*.035))
    d.line([(s*.30,s*.62),(s*.56,s*.62)], fill=VOID+(255,), width=int(s*.035))
    d.ellipse((s*.68,s*.66,s*.80,s*.78), fill=AURORA + (255,))


ICONS = {
    "aureon-welcome": (NAVY, icon_welcome),
    "aureon-software": (ION_DEEP, icon_software),
    "aureon-system": (VOID, icon_system),
    "aureon-updates": (VOID, icon_updates),
    "aureon-gaming": (VOID, icon_gaming),
    "aureon-terminal": (NAVY, icon_terminal),
    "aureon-laptop": (NAVY, icon_laptop),
    "aureon-hardware": (VOID, icon_hardware),
    "aureon-tuner": (VOID, icon_tuner),
    "aureon-control": (VOID, icon_control),
    "aureon-network": (NAVY, icon_network),
    "aureon-backup": (NAVY, icon_backup),
    "aureon-recovery": (VOID, icon_recovery),
    "aureon-cleaner": (NAVY, icon_cleaner),
}


# ---------------------------------------------------------------- boot art
def grub_background(size=(1920, 1080)):
    img = wallpaper("aurora", (3840, 2160)).resize(size, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rectangle((0, 0, size[0] * .64, size[1]), fill=(3, 7, 12, 178))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def login_background(size=(2560, 1440)):
    img = wallpaper("aurora", (3840, 2160)).resize(size, Image.Resampling.LANCZOS)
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
    sub = "LINUX 1.2  ·  AURORA"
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
    d.text((size[0] * .355, size[1] * .46), "LINUX 1.2  ·  AURORA",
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
    print("Aureon 1.2 Aurora asset generation")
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
    for name, (bg, fn) in ICONS.items():
        save(rounded_icon(256, bg, fn), out / f"icons/{name}.png")
        save(rounded_icon(64, bg, fn), out / f"icons/64/{name}.png")
    sounds(out / "sounds")
    print("done")


if __name__ == "__main__":
    main()
