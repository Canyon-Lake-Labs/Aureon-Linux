#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Generate the Aureon Linux visual assets.

This script is the canonical source for every raster asset shipped by the
distribution.  It is deterministic: running it twice produces byte-identical
images, which keeps ISO builds reproducible.

Usage:  python3 generate-assets.py [--out DIR]
Requires: Pillow >= 10
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- palette
OBSIDIAN = (10, 15, 26)
DEEP = (6, 11, 18)
MIDNIGHT = (14, 34, 48)
TEAL = (31, 209, 199)
TEAL_DEEP = (15, 118, 110)
TEAL_LIGHT = (143, 245, 236)
GOLD = (232, 163, 61)
GOLD_LIGHT = (255, 217, 138)
MIST = (230, 237, 243)
SLATE = (143, 163, 184)
WHITE = (255, 255, 255)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- helpers
def lerp(a: int, b: int, t: float) -> int:
    return int(round(a + (b - a) * t))


def mix(c1, c2, t: float):
    return tuple(lerp(c1[i], c2[i], t) for i in range(3))


def vertical_gradient(size, top, bottom) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = mix(top, bottom, y / max(1, h - 1))
    return img.resize((w, h), Image.Resampling.BILINEAR)


def radial_glow(size, center, radius, color, strength=1.0) -> Image.Image:
    """Return an RGBA image with a soft radial glow (fast, mask-based)."""
    from PIL import ImageOps
    w, h = size
    r = max(2, int(radius))
    ramp = ImageOps.invert(Image.radial_gradient("L").resize((r * 2, r * 2),
                                                             Image.Resampling.BILINEAR))
    ramp = ramp.point(lambda v: int((v / 255.0) ** 2.2 * 255 * strength))
    layer = Image.new("RGBA", (r * 2, r * 2), color + (0,))
    layer.putalpha(ramp)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(layer, (int(center[0] - r), int(center[1] - r)))
    return canvas.filter(ImageFilter.GaussianBlur(max(2, radius // 20)))



def ridge(draw: ImageDraw.ImageDraw, size, base_y: float, amp: float,
          color, seed: int, points: int = 14, alpha: int = 255):
    """Draw a stylised canyon ridge across the image."""
    w, h = size
    rng = random.Random(seed)
    pts = [(0, h)]
    step = w / points
    for i in range(points + 1):
        x = i * step
        fade = 0.4 + 0.6 * abs(math.sin(i * 0.7 + seed))
        y = base_y - amp * fade * (0.55 + rng.random() * 0.45)
        pts.append((x, y))
    pts.append((w, h))
    draw.polygon(pts, fill=color + (alpha,))


def stars(img: Image.Image, count: int, seed: int, top_fraction=0.55):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    for _ in range(count):
        x = rng.randrange(w)
        y = rng.randrange(int(h * top_fraction))
        r = rng.choice([1, 1, 1, 2])
        a = rng.randint(20, 90)
        d.ellipse((x, y, x + r, y + r), fill=(220, 240, 255, a))


def grain(img: Image.Image, amount=6) -> Image.Image:
    noise = Image.effect_noise(img.size, 24).convert("L")
    noise = noise.point(lambda v: 128 + (v - 128) * amount // 10)
    return Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.035)


def vignette(img: Image.Image, strength=0.55) -> Image.Image:
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-w * 0.25, -h * 0.35, w * 1.25, h * 1.35), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(min(w, h) // 8))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(img, black, mask.point(lambda v: int(255 - (255 - v) * strength)))


def save(img: Image.Image, path: Path, quality=95):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".png":
        img.save(path, "PNG", optimize=True)
    else:
        img.save(path, "JPEG", quality=quality, subsampling=0, optimize=True)
    print(f"  {path}")


# ---------------------------------------------------------------- logo
def logo_mark(size=512) -> Image.Image:
    """Raster version of config/branding/logo/aureon-mark.svg (2x supersampled)."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    margin = int(s * 0.03)
    d.rounded_rectangle((margin, margin, s - margin, s - margin),
                        radius=int(s * 0.22), fill=OBSIDIAN + (255,))
    # arch
    scale = s / 512
    arch = [(104, 404), (232, 118), (244, 96), (256, 92), (268, 96),
            (280, 118), (408, 404), (340, 404), (300, 310), (212, 310), (172, 404)]
    # teal gradient fill via mask
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).polygon([(x * scale, y * scale) for x, y in arch], fill=255)
    grad = vertical_gradient((s, s), TEAL_LIGHT, TEAL_DEEP)
    img.paste(grad, (0, 0), mask)
    cut = [(256, 186), (292, 276), (220, 276)]
    d.polygon([(x * scale, y * scale) for x, y in cut], fill=OBSIDIAN + (255,))
    d.ellipse((int(222 * scale), int(266 * scale), int(290 * scale), int(334 * scale)),
              fill=GOLD + (255,))
    d.rectangle((int(120 * scale), int(300 * scale), int(392 * scale), int(307 * scale)),
                fill=GOLD_LIGHT + (255,))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def logomark_draw(d, size, cx, cy, scale=1.0, colors=True):
    """Draw the mark directly for compositing onto wallpapers."""
    r = size * 0.5 * scale
    left, top = cx - r, cy - r
    d.rounded_rectangle((left, top, cx + r, cy + r), radius=r * 0.44,
                        fill=OBSIDIAN if colors else None,
                        outline=TEAL if not colors else None, width=max(1, int(r * 0.02)))
    k = (r * 2) / 512
    arch = [(104, 404), (232, 118), (244, 96), (256, 92), (268, 96),
            (280, 118), (408, 404), (340, 404), (300, 310), (212, 310), (172, 404)]
    d.polygon([(left + x * k, top + y * k) for x, y in arch], fill=TEAL)
    cut = [(256, 186), (292, 276), (220, 276)]
    d.polygon([(left + x * k, top + y * k) for x, y in cut], fill=OBSIDIAN)
    d.ellipse((left + 222 * k, top + 266 * k, left + 290 * k, top + 334 * k), fill=GOLD)
    d.rectangle((left + 120 * k, top + 300 * k, left + 392 * k, top + 307 * k), fill=GOLD_LIGHT)


# ---------------------------------------------------------------- wallpaper
def wallpaper(size=(3840, 2160), variant="dark") -> Image.Image:
    target = size
    size = (1920, 1080)  # render at FHD, upscale for 4K output (fast + smooth)
    w, h = size
    if variant == "light":
        base_top, base_bottom = (236, 244, 248), (198, 219, 226)
    elif variant == "aurora":
        base_top, base_bottom = (4, 10, 16), (8, 40, 46)
    elif variant == "canyon":
        base_top, base_bottom = (14, 10, 16), (46, 27, 24)
    else:
        base_top, base_bottom = DEEP, MIDNIGHT

    img = vertical_gradient(size, base_top, base_bottom).convert("RGBA")
    lights = Image.new("RGBA", size, (0, 0, 0, 0))

    if variant == "light":
        lights.alpha_composite(radial_glow(size, (w * 0.66, h * 0.30), w * 0.55,
                                           (255, 255, 255), 0.85))
        lights.alpha_composite(radial_glow(size, (w * 0.30, h * 0.72), w * 0.45,
                                           TEAL, 0.22))
    elif variant == "canyon":
        lights.alpha_composite(radial_glow(size, (w * 0.70, h * 0.34), w * 0.42,
                                           GOLD, 0.28))
        lights.alpha_composite(radial_glow(size, (w * 0.22, h * 0.60), w * 0.50,
                                           (200, 90, 50), 0.18))
    else:
        lights.alpha_composite(radial_glow(size, (w * 0.62, h * 0.38), w * 0.52,
                                           TEAL, 0.30))
        lights.alpha_composite(radial_glow(size, (w * 0.28, h * 0.72), w * 0.38,
                                           TEAL_DEEP, 0.35))
        lights.alpha_composite(radial_glow(size, (w * 0.72, h * 0.70), w * 0.20,
                                           GOLD, 0.16))
    img.alpha_composite(lights)

    if variant != "light":
        stars(img, 260 if w >= 3000 else 140, seed=7,
              top_fraction=0.62)

    d = ImageDraw.Draw(img, "RGBA")
    if variant == "light":
        ridge(d, size, h * 0.78, h * 0.10, (120, 165, 175), 3, 16, 150)
        ridge(d, size, h * 0.86, h * 0.075, (74, 122, 134), 9, 14, 190)
        ridge(d, size, h * 0.94, h * 0.055, (30, 74, 86), 5, 12, 230)
    elif variant == "canyon":
        ridge(d, size, h * 0.80, h * 0.12, (82, 40, 30), 4, 15, 170)
        ridge(d, size, h * 0.90, h * 0.085, (48, 24, 22), 11, 13, 220)
        ridge(d, size, h * 0.98, h * 0.06, (18, 10, 12), 2, 11, 255)
    else:
        ridge(d, size, h * 0.80, h * 0.115, (18, 52, 62), 4, 15, 165)
        ridge(d, size, h * 0.88, h * 0.08, (12, 36, 44), 11, 13, 210)
        ridge(d, size, h * 0.96, h * 0.055, (6, 18, 24), 2, 11, 250)

    # horizon glow
    if variant != "light":
        sun_r = w * 0.032
        sx, sy = w * 0.62, h * 0.585
        d.ellipse((sx - sun_r * 2.6, sy - sun_r * 2.6, sx + sun_r * 2.6, sy + sun_r * 2.6),
                  fill=GOLD + (18,))
        d.ellipse((sx - sun_r, sy - sun_r, sx + sun_r, sy + sun_r), fill=GOLD + (235,))
        for i in range(9):
            yy = sy + sun_r + i * sun_r * 0.42
            alpha = max(0, 90 - i * 10)
            d.rectangle((sx - sun_r * 5 - i * 40, yy, sx + sun_r * 5 + i * 40, yy + 2),
                        fill=GOLD_LIGHT + (alpha,))

    img = grain(img.convert("RGB"))
    img = vignette(img, 0.45 if variant != "light" else 0.18)
    return img.resize(target, Image.Resampling.LANCZOS)


def wallpaper_minimal(size=(3840, 2160)):
    target = size
    size = (1920, 1080)
    w, h = size
    img = vertical_gradient(size, (8, 13, 22), (12, 26, 36)).convert("RGBA")
    img.alpha_composite(radial_glow(size, (w / 2, h / 2), w * 0.42, TEAL, 0.20))
    d = ImageDraw.Draw(img, "RGBA")
    logomark_draw(d, w * 0.115, w / 2, h * 0.46, 1.0)
    f1 = font(int(w * 0.026), bold=True)
    f2 = font(int(w * 0.0105))
    text = "AUREON"
    tw = d.textlength(text, font=f1)
    # letterspacing
    x = w / 2 - (tw + 12 * 6) / 2
    for ch in text:
        d.text((x, h * 0.555), ch, font=f1, fill=MIST)
        x += d.textlength(ch, font=f1) + 12
    sub = "L I N U X   ·   C A S C A D E"
    tw2 = d.textlength(sub, font=f2)
    d.text((w / 2 - tw2 / 2, h * 0.615), sub, font=f2, fill=TEAL)
    img = grain(img.convert("RGB"))
    return vignette(img, 0.55).resize(target, Image.Resampling.LANCZOS)


# ---------------------------------------------------------------- icons
def rounded_icon(size, bg, draw_fn):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s, s), radius=int(s * 0.23), fill=bg + (255,))
    draw_fn(d, s)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def icon_welcome(d, s):
    d.ellipse((s * .20, s * .26, s * .80, s * .86), fill=GOLD + (255,))
    d.rectangle((0, s * .60, s, s * .72), fill=OBSIDIAN + (255,))
    d.polygon([(0, s * .60), (s * .5, s * .72), (s, s * .60), (s, s), (0, s)], fill=TEAL_DEEP + (255,))
    d.polygon([(0, s * .70), (s * .35, s * .78), (s * .65, s * .74), (s, s * .80), (s, s), (0, s)],
              fill=OBSIDIAN + (255,))


def icon_software(d, s):
    d.rounded_rectangle((s * .16, s * .34, s * .84, s * .84), radius=s * .07, fill=TEAL + (255,))
    d.arc((s * .30, s * .16, s * .70, s * .56), 180, 360, fill=MIST + (255,), width=int(s * .055))
    d.rectangle((s * .44, s * .52, s * .56, s * .68), fill=OBSIDIAN + (255,))
    d.ellipse((s * .38, s * .46, s * .62, s * .58), fill=OBSIDIAN + (255,))


def icon_system(d, s):
    d.rounded_rectangle((s * .22, s * .22, s * .78, s * .78), radius=s * .05, fill=TEAL_DEEP + (255,))
    d.rounded_rectangle((s * .34, s * .34, s * .66, s * .66), radius=s * .03, fill=GOLD + (255,))
    for i in range(3):
        p = s * (.30 + i * .16)
        d.rectangle((p, s * .10, p + s * .06, s * .22), fill=TEAL + (255,))
        d.rectangle((p, s * .78, p + s * .06, s * .90), fill=TEAL + (255,))
        d.rectangle((s * .10, p, s * .22, p + s * .06), fill=TEAL + (255,))
        d.rectangle((s * .78, p, s * .90, p + s * .06), fill=TEAL + (255,))


def icon_updates(d, s):
    d.arc((s * .18, s * .18, s * .82, s * .82), 40, 320, fill=TEAL + (255,), width=int(s * .10))
    d.polygon([(s * .72, s * .12), (s * .92, s * .34), (s * .64, s * .38)], fill=GOLD + (255,))
    d.polygon([(s * .28, s * .88), (s * .08, s * .66), (s * .36, s * .62)], fill=GOLD + (255,))


def icon_gaming(d, s):
    d.rounded_rectangle((s * .10, s * .36, s * .90, s * .74), radius=s * .19, fill=TEAL + (255,))
    d.ellipse((s * .16, s * .30, s * .36, s * .52), fill=TEAL + (255,))
    d.ellipse((s * .64, s * .30, s * .84, s * .52), fill=TEAL + (255,))
    d.rectangle((s * .25, s * .50, s * .39, s * .60), fill=OBSIDIAN + (255,))
    d.rectangle((s * .28, s * .47, s * .36, s * .63), fill=OBSIDIAN + (255,))
    d.ellipse((s * .64, s * .49, s * .70, s * .55), fill=GOLD + (255,))
    d.ellipse((s * .72, s * .55, s * .78, s * .61), fill=GOLD + (255,))


def icon_terminal(d, s):
    d.rounded_rectangle((s * .10, s * .18, s * .90, s * .82), radius=s * .08, fill=OBSIDIAN + (255,))
    d.rectangle((s * .10, s * .18, s * .90, s * .32), fill=TEAL_DEEP + (255,))
    d.line([(s * .26, s * .46), (s * .40, s * .56), (s * .26, s * .66)], fill=TEAL + (255,), width=int(s * .045))
    d.line([(s * .48, s * .68), (s * .68, s * .68)], fill=GOLD + (255,), width=int(s * .045))


ICONS = {
    "aureon-welcome": (GOLD, icon_welcome),
    "aureon-software": (TEAL_DEEP, icon_software),
    "aureon-system": (MIDNIGHT, icon_system),
    "aureon-updates": (MIDNIGHT, icon_updates),
    "aureon-gaming": (OBSIDIAN, icon_gaming),
    "aureon-terminal": (MIDNIGHT, icon_terminal),
}


# ---------------------------------------------------------------- boot art
def grub_background(size=(1920, 1080)):
    img = wallpaper((3840, 2160), "dark").resize(size, Image.Resampling.LANCZOS)
    # darken the menu area on the left for legibility
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rectangle((0, 0, size[0] * 0.52, size[1]), fill=(4, 9, 15, 150))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    d = ImageDraw.Draw(img)
    logomark_draw(d, size[1] * 0.10, size[0] * 0.83, size[1] * 0.20, 1.0)
    f = font(44, bold=True)
    d.text((size[0] * 0.83 - d.textlength("AUREON", font=f) / 2, size[1] * 0.30),
           "AUREON", font=f, fill=MIST)
    f2 = font(20)
    sub = "Linux 1.0 · Cascade"
    d.text((size[0] * 0.83 - d.textlength(sub, font=f2) / 2, size[1] * 0.335),
           sub, font=f2, fill=TEAL)
    return img.convert("RGB")


def login_background(size=(2560, 1440)):
    img = wallpaper((3840, 2160), "aurora").resize(size, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", size, (3, 7, 12, 90))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def installer_art(size=(1200, 800)):
    w, h = size
    img = vertical_gradient(size, (5, 10, 18), (10, 30, 40)).convert("RGBA")
    img.alpha_composite(radial_glow(size, (w * 0.24, h * 0.22), w * 0.55, TEAL, 0.22))
    img.alpha_composite(radial_glow(size, (w * 0.82, h * 0.78), w * 0.40, GOLD, 0.12))
    d = ImageDraw.Draw(img, "RGBA")
    ridge(d, size, h * 0.92, h * 0.10, (10, 32, 40), 6, 14, 200)
    ridge(d, size, h * 0.99, h * 0.06, (4, 14, 20), 3, 11, 240)
    logomark_draw(d, w * 0.15, w * 0.50, h * 0.34, 1.0)
    f = font(int(w * 0.043), bold=True)
    t = "AUREON"
    tw = sum(d.textlength(ch, font=f) + 7 for ch in t)
    x = w / 2 - tw / 2
    for ch in t:
        d.text((x, h * 0.50), ch, font=f, fill=MIST)
        x += d.textlength(ch, font=f) + 7
    f2 = font(int(w * 0.0155), bold=True)
    sub = "LINUX 1.0  ·  CASCADE"
    d.text((w / 2 - d.textlength(sub, font=f2) / 2, h * 0.565), sub, font=f2, fill=TEAL)
    f3 = font(int(w * 0.0135))
    line = "A Debian-based desktop by Canyon Lake Labs"
    d.text((w / 2 - d.textlength(line, font=f3) / 2, h * 0.605), line, font=f3, fill=SLATE)
    return grain(img.convert("RGB")).resize(size, Image.Resampling.LANCZOS)


def plymouth_logo(size=256):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    logomark_draw(d, size * 0.94, size / 2, size / 2, 1.0)
    return img


def iso_cover(size=(1600, 900)):
    img = wallpaper((3200, 1800), "canyon").resize(size, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", size, (4, 8, 14, 80))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    d = ImageDraw.Draw(img)
    logomark_draw(d, size[1] * 0.24, size[0] * 0.20, size[1] * 0.42, 1.0)
    f = font(int(size[1] * 0.085), bold=True)
    d.text((size[0] * 0.35, size[1] * 0.34), "AUREON", font=f, fill=MIST)
    f2 = font(int(size[1] * 0.032), bold=True)
    d.text((size[0] * 0.355, size[1] * 0.46), "LINUX 1.0  ·  CASCADE", font=f2, fill=TEAL)
    f3 = font(int(size[1] * 0.022))
    d.text((size[0] * 0.355, size[1] * 0.53),
           "A Debian-based desktop for work, play, and everything between.",
           font=f3, fill=SLATE)
    d.text((size[0] * 0.355, size[1] * 0.80),
           "Canyon Lake Labs", font=font(int(size[1] * 0.025), bold=True), fill=GOLD)
    return img.convert("RGB")


# ---------------------------------------------------------------- sounds
def _tone(freq, seconds, rate=44100, amp=0.22, decay=3.2):
    n = int(seconds * rate)
    out = []
    for i in range(n):
        t = i / rate
        env = math.exp(-decay * t) * min(1.0, t * 400)
        # a little second harmonic keeps it from sounding like a test tone
        v = (math.sin(2 * math.pi * freq * t) * 0.85 +
             math.sin(2 * math.pi * freq * 2 * t) * 0.15) * env * amp
        out.append(v)
    return out


def _mix(buf_len, parts):
    buf = [0.0] * buf_len
    for offset, samples in parts:
        for i, v in enumerate(samples):
            j = offset + i
            if j < buf_len:
                buf[j] += v
    return buf


def _write_wav(path: Path, samples, rate=44100):
    import wave
    import struct
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(1e-9, max(abs(v) for v in samples))
    norm = 0.85 / peak if peak > 0.85 else 1.0
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * norm)) * 32767))
                               for v in samples))


def make_sounds(out: Path):
    rate = 44100
    specs = {
        "desktop-login": (1.6, [(0.00, _tone(523.25, 0.9)), (0.20, _tone(783.99, 1.2))]),
        "desktop-logout": (1.4, [(0.00, _tone(783.99, 0.8)), (0.18, _tone(523.25, 1.0))]),
        "message": (0.9, [(0.00, _tone(880.0, 0.35, amp=0.18)), (0.12, _tone(1174.66, 0.55, amp=0.14))]),
        "bell": (0.8, [(0.00, _tone(1046.5, 0.7, amp=0.16))]),
        "complete": (1.5, [(0.00, _tone(523.25, 0.6)), (0.10, _tone(659.25, 0.7)),
                           (0.20, _tone(783.99, 1.1))]),
        "error": (0.6, [(0.00, _tone(196.0, 0.45, amp=0.20, decay=5.0)),
                        (0.18, _tone(146.83, 0.4, amp=0.18, decay=5.0))]),
        "dialog-warning": (0.7, [(0.00, _tone(440.0, 0.3, amp=0.16)),
                                 (0.22, _tone(440.0, 0.35, amp=0.16))]),
    }
    for name, (length, parts) in specs.items():
        buf = _mix(int(length * rate), [(int(o * rate), s) for o, s in parts])
        _write_wav(out / f"{name}.wav", buf, rate)
        print(f"  {out / (name + '.wav')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".", help="output root")
    args = ap.parse_args()
    out = Path(args.out)

    print("Aureon asset generation")
    save(wallpaper(variant="dark"), out / "wallpapers/aureon-cascade-dark.png")
    save(wallpaper(variant="light"), out / "wallpapers/aureon-cascade-light.png")
    save(wallpaper(variant="aurora"), out / "wallpapers/aureon-aurora.png")
    save(wallpaper(variant="canyon"), out / "wallpapers/aureon-canyon.png")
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

    make_sounds(out / "sounds")

    print("done")


if __name__ == "__main__":
    main()
