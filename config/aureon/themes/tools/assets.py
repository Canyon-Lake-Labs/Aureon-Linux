# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Asset writers for the theme generator: colour schemes, SVG art, sounds."""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


def rgb(c):
    return "%d,%d,%d" % tuple(c)


def hexc(c):
    return "#%02x%02x%02x" % tuple(c)


def mix(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def colors_file(scheme_name, p):
    """Return a complete KDE .colors file for palette p."""
    win, view, text, dim = p["win"], p["view"], p["text"], p["dim"]
    acc, acct, btn = p["accent"], p["accent_text"], p["btn"]
    alt = mix(win, text, 0.06)
    hover = mix(acc, (255, 255, 255), 0.35)

    def sec(name, bg, fg, bga=None):
        return (f"[Colors:{name}]\nBackgroundAlternate={rgb(bga or alt)}\n"
                f"BackgroundNormal={rgb(bg)}\nDecorationFocus={rgb(acc)}\n"
                f"DecorationHover={rgb(hover)}\nForegroundActive={rgb(mix(acc, fg, .3))}\n"
                f"ForegroundInactive={rgb(dim)}\nForegroundLink={rgb(mix(acc, (0, 90, 255), .4))}\n"
                f"ForegroundNegative=218,68,83\nForegroundNeutral=246,116,0\n"
                f"ForegroundNormal={rgb(fg)}\nForegroundPositive=39,174,96\n"
                f"ForegroundVisited=155,89,182\n\n")

    out = f"[General]\nColorScheme={scheme_name}\nName={scheme_name}\nshadeSortColumn=true\n\n"
    out += sec("Button", btn, text)
    out += sec("Selection", acc, acct, mix(acc, (0, 0, 0), .2))
    out += sec("Tooltip", mix(win, (0, 0, 0) if p["dark"] else (255, 255, 255), .15), text)
    out += sec("View", view, text, mix(view, text, .05))
    out += sec("Window", win, text)
    out += sec("Complementary", mix(win, (0, 0, 0), .3), (240, 240, 240))
    out += sec("Header", p["panel"], text if p["dark"] else text)
    out += ("[Colors:Header][Inactive]\nBackgroundNormal=%s\nForegroundNormal=%s\n\n"
            % (rgb(mix(p["panel"], win, .5)), rgb(dim)))
    out += (f"[WM]\nactiveBackground={rgb(p['panel'] if p['dark'] else acc)}\n"
            f"activeForeground={rgb((240, 240, 240) if p['dark'] or sum(acc) < 450 else (20, 20, 20))}\n"
            f"inactiveBackground={rgb(mix(win, (0, 0, 0), .08))}\ninactiveForeground={rgb(dim)}\n"
            f"activeBlend={rgb(acc)}\ninactiveBlend={rgb(dim)}\n")
    return out


def desktoptheme_colors(p):
    """`colors` file of a Plasma desktop theme (overrides the panel palette)."""
    return (f"[Colors:Window]\nBackgroundNormal={rgb(p['panel'])}\n"
            f"ForegroundNormal={rgb((245, 245, 245) if sum(p['panel']) < 450 else (20, 20, 20))}\n"
            f"DecorationHover={rgb(p['accent'])}\nDecorationFocus={rgb(p['accent'])}\n\n"
            f"[Colors:Button]\nBackgroundNormal={rgb(p['btn'])}\nForegroundNormal={rgb(p['text'])}\n"
            f"DecorationHover={rgb(p['accent'])}\nDecorationFocus={rgb(p['accent'])}\n\n"
            f"[Colors:View]\nBackgroundNormal={rgb(p['view'])}\nForegroundNormal={rgb(p['text'])}\n"
            f"DecorationHover={rgb(p['accent'])}\nDecorationFocus={rgb(p['accent'])}\n")


def _grad(id_, a, b, vertical=True):
    xy = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return (f'<linearGradient id="{id_}" {xy}><stop offset="0" stop-color="{hexc(a)}"/>'
            f'<stop offset="1" stop-color="{hexc(b)}"/></linearGradient>')


def wallpaper_svg(theme_id, p, w=1920, h=1080):
    """Abstract original wallpaper: sky gradient, layered dunes/waves, a sun disc."""
    s, g = p["sky"], p["ground"]
    seed = sum(ord(c) for c in theme_id) % 7
    dunes = ""
    for i in range(4):
        y = h * (0.58 + i * 0.1)
        amp = h * (0.06 + 0.015 * ((i + seed) % 3))
        shade = mix(g[0], g[1], i / 3)
        pts = [f"M0,{h}", f"L0,{y:.0f}"]
        for x in range(0, w + 120, 120):
            yy = y + amp * math.sin(x / w * (2.2 + 0.5 * i) * math.pi + seed + i)
            pts.append(f"L{x},{yy:.0f}")
        pts.append(f"L{w},{h} Z")
        dunes += f'<path d="{" ".join(pts)}" fill="{hexc(shade)}" opacity="{0.95 - i * 0.05:.2f}"/>'
    sx, sy = w * (0.25 + 0.1 * seed % 0.5), h * 0.34
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{_grad("sky", s[0], s[1])}<radialGradient id="sun"><stop offset="0" stop-color="#fff" '
            f'stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{h * .28:.0f}" fill="url(#sun)"/>'
            f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{h * .07:.0f}" fill="#fff" opacity=".85"/>'
            f'{dunes}</svg>')


def start_icon_svg(p, kind):
    """Original launcher glyph (not a trademark lookalike): shape per family."""
    c, c2 = hexc(p["start"]), hexc(mix(p["start"], (255, 255, 255), .45))
    d = hexc(mix(p["start"], (0, 0, 0), .35))
    body = {
        "orb": f'<circle cx="32" cy="32" r="28" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
               f'<ellipse cx="32" cy="20" rx="20" ry="11" fill="#fff" opacity=".35"/>'
               f'<path d="M32 16l4 10 11 1-8 8 3 11-10-6-10 6 3-11-8-8 11-1z" fill="#fff" opacity=".9"/>',
        "pill": f'<rect x="3" y="12" width="58" height="40" rx="18" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
                f'<path d="M20 22l8 20 4-12 4 12 8-20" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>',
        "grid": f'<rect x="8" y="8" width="22" height="22" fill="{c}"/><rect x="34" y="8" width="22" height="22" fill="{c}"/>'
                f'<rect x="8" y="34" width="22" height="22" fill="{c}"/><rect x="34" y="34" width="22" height="22" fill="{c}"/>',
        "round": f'<rect x="8" y="8" width="22" height="22" rx="5" fill="url(#g)"/><rect x="34" y="8" width="22" height="22" rx="5" fill="url(#g)"/>'
                 f'<rect x="8" y="34" width="22" height="22" rx="5" fill="url(#g)"/><rect x="34" y="34" width="22" height="22" rx="5" fill="url(#g)"/>',
        "dots": "".join(f'<circle cx="{16 + 16 * i}" cy="{16 + 16 * j}" r="5" fill="{c}"/>'
                        for i in range(3) for j in range(3)),
        "ring": f'<circle cx="32" cy="32" r="22" fill="none" stroke="{c}" stroke-width="8"/>'
                f'<circle cx="32" cy="32" r="8" fill="{c2}"/>',
        "gear": f'<path d="M32 6l6 6 8-2 2 8 8 4-4 8 4 8-8 4-2 8-8-2-6 6-6-6-8 2-2-8-8-4 4-8-4-8 8-4 2-8 8 2z" '
                f'fill="url(#g)" stroke="{d}" stroke-width="2"/><circle cx="32" cy="32" r="9" fill="#fff" opacity=".85"/>',
    }[kind]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/>'
            f'<stop offset="1" stop-color="{c}"/></linearGradient></defs>{body}</svg>')


def preview_svg(t, vid, p):
    """Desktop mock-up reflecting the real layout parameters of the theme."""
    W, H = 640, 360
    s, g = p["sky"], p["ground"]
    pos, launcher = t["position"], t["launcher"]
    align = p.get("align", t["alignment"])
    ph = 28 if t["panel_height"] < 2.7 else 34
    pan = hexc(p["panel"])
    op = "0.72" if t["translucent"] else "1"
    txt = "#fff" if sum(p["panel"]) < 450 else "#222"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<defs>{_grad("sky", s[0], s[1])}{_grad("gr", g[0], g[1])}</defs>',
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
           f'<path d="M0,{H*.65} Q{W*.3},{H*.5} {W*.6},{H*.68} T{W},{H*.6} V{H} H0Z" fill="url(#gr)"/>']
    # window
    wx, wy, ww, wh = 150, 70, 340, 190
    r = 10 if t["floating"] or t["translucent"] else 2
    out.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="{r}" fill="{hexc(p["win"])}" '
               f'stroke="{hexc(mix(p["win"], (0, 0, 0), .35))}"/>')
    out.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="22" rx="{r}" fill="{hexc(p["accent"])}"/>')
    left = t["decoration"]["left"]
    bx = wx + ww - 14
    for col in ("#e5534b", "#e0b000", "#46a758"):
        out.append(f'<circle cx="{bx}" cy="{wy + 11}" r="5" fill="{col}" opacity=".9"/>')
        bx -= 15
    if left:
        out.append(f'<circle cx="{wx + 12}" cy="{wy + 11}" r="5" fill="#fff" opacity=".8"/>')
    out.append(f'<rect x="{wx + 14}" y="{wy + 36}" width="150" height="9" rx="3" fill="{hexc(p["text"])}" opacity=".7"/>')
    out.append(f'<rect x="{wx + 14}" y="{wy + 54}" width="270" height="7" rx="3" fill="{hexc(p["dim"])}" opacity=".6"/>')
    out.append(f'<rect x="{wx + 14}" y="{wy + 70}" width="230" height="7" rx="3" fill="{hexc(p["dim"])}" opacity=".6"/>')
    out.append(f'<rect x="{wx + 14}" y="{wy + wh - 40}" width="70" height="22" rx="4" fill="{hexc(p["accent"])}"/>')

    def icons(x0, y0, n, vertical, gap=30):
        s_ = ""
        for i in range(n):
            x, y = (x0, y0 + i * gap) if vertical else (x0 + i * gap, y0)
            s_ += f'<rect x="{x}" y="{y}" width="20" height="20" rx="5" fill="{hexc(p["accent"])}" opacity="{.9 - i * .1:.2f}"/>'
        return s_

    def start(x, y):
        return f'<circle cx="{x + 11}" cy="{y + 11}" r="11" fill="{hexc(p["start"])}"/><circle cx="{x + 11}" cy="{y + 8}" r="6" fill="#fff" opacity=".4"/>'

    if pos == "bottom":
        fl = 8 if t["floating"] else 0
        x0 = 6 + (fl * 2); wpan = W - 2 * x0
        y0 = H - ph - fl
        out.append(f'<rect x="{x0}" y="{y0}" width="{wpan}" height="{ph}" rx="{12 if t["floating"] else 0}" fill="{pan}" opacity="{op}"/>')
        n = 4
        if align == "center":
            total = 26 * (n + 1)
            sx = (W - total) / 2
            out.append(start(sx, y0 + (ph - 22) / 2) + icons(sx + 30, y0 + (ph - 20) / 2, n, False, 26))
        else:
            out.append(start(x0 + 6, y0 + (ph - 22) / 2))
            if t["task_text"]:
                for i in range(3):
                    out.append(f'<rect x="{x0 + 40 + i * 78}" y="{y0 + 4}" width="72" height="{ph - 8}" rx="3" fill="#fff" opacity="{.3 if i else .55}"/>')
            else:
                out.append(icons(x0 + 40, y0 + (ph - 20) / 2, n, False, 26))
        out.append(f'<rect x="{W - x0 - 70}" y="{y0 + 10}" width="60" height="8" rx="3" fill="{txt}" opacity=".8"/>')
    elif pos == "top":
        out.append(f'<rect width="{W}" height="22" fill="{pan}"/>')
        out.append(f'<rect x="8" y="6" width="{60 if launcher != "kickerdash" else 44}" height="9" rx="3" fill="{txt}" opacity=".85"/>')
        out.append(f'<rect x="{W/2 - 25}" y="6" width="50" height="9" rx="3" fill="{txt}" opacity=".85"/>')
        out.append(f'<rect x="{W - 78}" y="6" width="70" height="9" rx="3" fill="{txt}" opacity=".7"/>')
        if launcher == "kickerdash":  # dock
            dw = 190
            out.append(f'<rect x="{(W-dw)/2}" y="{H-50}" width="{dw}" height="40" rx="12" fill="{pan}" opacity=".85"/>')
            out.append(icons((W - dw) / 2 + 12, H - 40, 5, False, 34))
        else:
            out.append(f'<rect y="{H-22}" width="{W}" height="22" fill="{pan}"/>')
            for i in range(3):
                out.append(f'<rect x="{8 + i * 90}" y="{H-18}" width="84" height="14" rx="2" fill="#fff" opacity="{.5 if i == 0 else .25}"/>')
    else:  # left launcher
        out.append(f'<rect width="{W}" height="20" fill="{pan}" opacity=".9"/>')
        out.append(f'<rect width="54" y="20" height="{H-20}" fill="{pan}" opacity=".92"/>')
        out.append(icons(17, 34, 7, True, 40))
    out.append('</svg>')
    return "".join(out)


# --- sounds ---------------------------------------------------------------

SOUND_EVENTS = ("desktop-login", "desktop-logout", "message-new-instant", "dialog-warning",
                "dialog-error", "bell")

# Per-theme tonal character: (base frequency Hz, waveform, attack/decay shape)
SOUND_STYLE = {
    "xp": (523.25, "sine", [1, 1.25, 1.5, 2]),
    "7": (440.0, "sine", [1, 1.5, 2, 2.5]),
    "10": (392.0, "tri", [1, 1.2, 1.5]),
    "11": (587.33, "sine", [1, 1.33, 1.67]),
    "ubuntu": (329.63, "tri", [1, 1.5, 1.25, 2]),
    "ubuntu-unity": (293.66, "sine", [1, 1.25, 1.5, 2]),
    "ubuntu-classic": (349.23, "square", [1, 1.5, 2]),
    "kde": (440.0, "sine", [1, 1.5, 2]),
}


def _wave(kind, ph):
    if kind == "sine":
        return math.sin(ph)
    if kind == "tri":
        return 2 / math.pi * math.asin(math.sin(ph))
    return 0.55 * (1 if math.sin(ph) >= 0 else -1)


def write_sound(path, theme_id, event):
    base, kind, steps = SOUND_STYLE[theme_id]
    rate = 22050
    seq = {"desktop-login": steps, "desktop-logout": list(reversed(steps)),
           "message-new-instant": steps[:2], "dialog-warning": [steps[1], steps[0]],
           "dialog-error": [steps[0] * 0.75, steps[0] * 0.6], "bell": [steps[-1]]}[event]
    note = 0.16 if event in ("desktop-login", "desktop-logout") else 0.12
    frames = bytearray()
    for mult in seq:
        n = int(rate * note)
        for i in range(n):
            env = min(1, i / (rate * .01)) * math.exp(-3.2 * i / n)
            v = 0.45 * env * (_wave(kind, 2 * math.pi * base * mult * i / rate)
                              + 0.25 * math.sin(2 * math.pi * base * mult * 2 * i / rate))
            frames += struct.pack("<h", int(max(-1, min(1, v)) * 32000))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(bytes(frames))
