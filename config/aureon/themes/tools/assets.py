# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Asset writers for the theme generator: colour schemes, SVG art, sounds."""
from __future__ import annotations

import math
import random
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


def _noise_pattern(pid, seed=7, n=90):
    """Tiny deterministic speckle tile (SVG only, no filters) for a subtle grain."""
    rng = random.Random(seed)
    dots = "".join(
        f'<rect x="{rng.randrange(96)}" y="{rng.randrange(96)}" width="1.5" height="1.5" '
        f'fill="{"#fff" if rng.random() < .5 else "#000"}" opacity="{rng.uniform(.3, 1):.2f}"/>'
        for _ in range(n))
    return f'<pattern id="{pid}" width="96" height="96" patternUnits="userSpaceOnUse">{dots}</pattern>'


def _stops(*items):
    return "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in items)


def _lin(id_, x2, y2, *items):
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{_stops(*items)}</linearGradient>'


def _rad(id_, *items):
    return f'<radialGradient id="{id_}">{_stops(*items)}</radialGradient>'


def _wave_path(w, y, amp, th, phase, k):
    """Closed ribbon between two cubic curves, used for aurora and swooshes."""
    y2 = y + th
    return (f'M0,{y:.0f} C{w*.25:.0f},{y-amp:.0f} {w*.5:.0f},{y+amp:.0f} {w*.75:.0f},{y-amp*phase:.0f} '
            f'S{w*.95:.0f},{y+amp*.4:.0f} {w},{y-amp*.3:.0f} L{w},{y2-amp*.3:.0f} '
            f'C{w*.95:.0f},{y2+amp*.4:.0f} {w*.75:.0f},{y2-amp*phase:.0f} {w*.5:.0f},{y2+amp:.0f} '
            f'S{w*.25:.0f},{y2-amp:.0f} 0,{y2:.0f} Z')


def _wp_kde(p, w, h, k):
    """Aurora over an engineering-grid lake: original Aureon flagship art."""
    dark, acc = p["dark"], p["accent"]
    s = p["sky"]
    hy = h * .62
    top = mix(s[0], (0, 0, 0), .25) if dark else s[0]
    hor = mix(s[0], s[1], .55)
    lake = mix(p["ground"][1], (0, 0, 0), .2) if dark else mix(p["ground"][0], (255, 255, 255), .25)
    gl = hexc(mix(acc, (255, 255, 255), .2))
    ink = hexc(acc) if dark else hexc(mix(acc, (0, 0, 0), .35))
    ao = 1 if dark else .55
    defs = (_lin(k + "sky", 0, 1, (0, hexc(top), 1), (1, hexc(hor), 1))
            + _lin(k + "lake", 0, 1, (0, hexc(mix(hor, lake, .5)), 1), (1, hexc(lake), 1))
            + _lin(k + "au", 0, 1, (0, gl, 0), (.45, hexc(acc), .55 * ao), (1, "#7cffd8", 0))
            + _lin(k + "au2", 0, 1, (0, "#7cffd8", 0), (.5, "#3aa8ff", .4 * ao), (1, hexc(acc), 0))
            + _rad(k + "hz", (0, gl, .55 * ao), (1, gl, 0))
            + _noise_pattern(k + "nz"))
    rng = random.Random(sum(map(ord, "kde")))
    b = [f'<rect width="{w}" height="{hy:.0f}" fill="url(#{k}sky)"/>',
         f'<rect y="{hy:.0f}" width="{w}" height="{h-hy:.0f}" fill="url(#{k}lake)"/>']
    if dark:
        for _ in range(70):
            b.append(f'<circle cx="{rng.randrange(w)}" cy="{rng.randrange(int(hy*.8))}" r="{rng.choice([1, 1, 1.5, 2])}" '
                     f'fill="#fff" opacity="{rng.uniform(.2, .7):.2f}"/>')
    # fine engineering grid across the sky
    grid = "".join(f'<path d="M{x},0V{hy:.0f}" />' for x in range(0, w, 120)) \
        + "".join(f'<path d="M0,{y}H{w}" />' for y in range(0, int(hy), 120))
    b.append(f'<g stroke="{ink}" stroke-width="1" opacity="{.07 if dark else .1}">{grid}</g>')
    bands = [(hy * .50, h * .10, h * .16, .9, "au"), (hy * .36, h * .07, h * .12, 1.2, "au2"),
             (hy * .62, h * .05, h * .08, .7, "au2")]
    aur = ""
    for y, amp, th, ph, gid in bands:
        aur += f'<path d="{_wave_path(w, y, amp, th, ph, k)}" fill="url(#{k}{gid})"/>'
        for _ in range(34):  # curtain rays
            x = rng.randrange(w)
            aur += (f'<path d="M{x},{y:.0f}V{y-rng.randrange(60, 220):.0f}" stroke="{hexc(acc)}" '
                    f'stroke-width="{rng.choice([1, 2, 3])}" opacity="{.10*ao:.2f}"/>')
    b.append(aur)
    b.append(f'<ellipse cx="{w*.5:.0f}" cy="{hy:.0f}" rx="{w*.55:.0f}" ry="{h*.10:.0f}" fill="url(#{k}hz)"/>')
    # lake reflection (mirrored aurora, dimmer)
    b.append(f'<g transform="translate(0,{2*hy:.0f}) scale(1,-1)" opacity=".28">{aur}</g>')
    b.append(f'<rect y="{hy:.0f}" width="{w}" height="{h-hy:.0f}" fill="url(#{k}lake)" opacity=".55"/>')
    # perspective lake grid
    lines = ""
    for i in range(1, 13):
        y = hy + (h - hy) * (i / 12) ** 2
        lines += f'<path d="M0,{y:.0f}H{w}" opacity="{.18 + .015 * i:.2f}"/>'
    for j in range(-14, 15):
        lines += f'<path d="M{w/2:.0f},{hy:.0f}L{w/2 + j * 190:.0f},{h}" opacity="{.28 if j % 4 == 0 else .14}"/>'
    b.append(f'<g stroke="{ink}" stroke-width="1">{lines}</g>')
    b.append(f'<path d="M0,{hy:.0f}H{w}" stroke="{gl}" stroke-width="1.5" opacity=".6"/>')
    # bathymetry contour rings, lower right
    rings = "".join(f'<ellipse cx="{w*.76:.0f}" cy="{h*.86:.0f}" rx="{90 + i * 62}" ry="{(90 + i * 62) * .17:.0f}" '
                    f'opacity="{.22 - i * .022:.2f}"/>' for i in range(7))
    b.append(f'<g fill="none" stroke="{gl}" stroke-width="1.2">{rings}</g>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".06"/>')
    return defs, "".join(b)


def _wp_dunes_svg(theme_id, p, w=1920, h=1080):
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


def _bg(k, p, x2=0, y2=1, t0=0, t1=1):
    s = p["sky"]
    return _lin(k + "bg", x2, y2, (0, hexc(s[0]), 1), (1, hexc(s[1]), 1))


def _wp_xp(p, w, h, k):
    """Bright rolling hills, soft clouds and a warm sun glow."""
    s, g = p["sky"], p["ground"]
    defs = (_bg(k, p) + _rad(k + "sun", (0, "#fff6d0", .9), (1, "#fff6d0", 0))
            + _lin(k + "h1", 0, 1, (0, hexc(mix(g[0], (255, 255, 255), .15)), 1), (1, hexc(g[1]), 1))
            + _lin(k + "h2", 0, 1, (0, hexc(g[0]), 1), (1, hexc(mix(g[1], (0, 0, 0), .2)), 1))
            + _noise_pattern(k + "nz"))
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>',
         f'<circle cx="{w*.8:.0f}" cy="{h*.22:.0f}" r="{h*.38:.0f}" fill="url(#{k}sun)"/>']
    for cx, cy, sc in ((.2, .2, 1), (.52, .13, .7), (.7, .3, .9), (.35, .38, .6)):
        for dx, dy, r in ((0, 0, 70), (70, 14, 55), (-70, 16, 50), (28, 28, 60)):
            b.append(f'<ellipse cx="{w*cx + dx*sc:.0f}" cy="{h*cy + dy*sc:.0f}" rx="{r*sc*1.5:.0f}" ry="{r*sc*.62:.0f}" '
                     f'fill="#fff" opacity=".42"/>')
    b.append(f'<path d="M0,{h*.74:.0f} C{w*.2:.0f},{h*.55:.0f} {w*.45:.0f},{h*.62:.0f} {w*.7:.0f},{h*.7:.0f} '
             f'S{w*.95:.0f},{h*.6:.0f} {w},{h*.62:.0f} V{h} H0Z" fill="url(#{k}h1)"/>')
    b.append(f'<path d="M0,{h*.88:.0f} C{w*.3:.0f},{h*.72:.0f} {w*.6:.0f},{h*.9:.0f} {w},{h*.78:.0f} V{h} H0Z" fill="url(#{k}h2)"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".04"/>')
    return defs, "".join(b)


def _wp_aero(p, w, h, k):
    """Deep blue-to-cyan field with light fans, glossy swooshes and bokeh."""
    rng = random.Random(7)
    defs = (_bg(k, p, 1, 1) + _lin(k + "ray", 0, 1, (0, "#fff", .0), (.5, "#bfeaff", .22), (1, "#fff", 0))
            + _lin(k + "sw", 1, 0, (0, "#fff", 0), (.5, "#cdefff", .32), (1, "#fff", 0))
            + _noise_pattern(k + "nz"))
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>']
    ox, oy = w * .12, h * 1.05
    for i in range(6):
        a1, a2 = -.2 + i * .23, -.2 + i * .23 + .09
        b.append(f'<path d="M{ox:.0f},{oy:.0f} L{ox + 2400 * math.cos(-a1 - .5):.0f},{oy + 2400 * math.sin(-a1 - .5):.0f} '
                 f'L{ox + 2400 * math.cos(-a2 - .5):.0f},{oy + 2400 * math.sin(-a2 - .5):.0f}Z" fill="url(#{k}ray)"/>')
    for y, amp, th, ph in ((h * .55, h * .12, h * .14, .8), (h * .68, h * .09, h * .08, 1.1)):
        b.append(f'<path d="{_wave_path(w, y, amp, th, ph, k)}" fill="url(#{k}sw)"/>')
    for _ in range(22):
        b.append(f'<circle cx="{rng.randrange(w)}" cy="{rng.randrange(h)}" r="{rng.randrange(14, 70)}" fill="#fff" opacity="{rng.uniform(.04, .13):.2f}"/>')
    b.append(f'<path d="M0,{h*.9:.0f} C{w*.3:.0f},{h*.78:.0f} {w*.6:.0f},{h*.95:.0f} {w},{h*.82:.0f} V{h} H0Z" fill="{hexc(p["ground"][1])}" opacity=".55"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".05"/>')
    return defs, "".join(b)


def _wp_metro(p, w, h, k):
    """Flat angular facets and a tile lattice; hard edges, no gloss."""
    s, acc = p["sky"], p["accent"]
    defs = _bg(k, p, 1, 1) + _noise_pattern(k + "nz")
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>']
    for pts, t, o in (((0, h, w * .45, 0, w * .75, 0, w * .3, h), .25, .35),
                      ((w * .55, h, w, h * .15, w, h * .6, w * .85, h), .5, .3),
                      ((0, h * .35, w * .3, 0, 0, 0), .4, .4)):
        coords = " ".join(f"{pts[i]:.0f},{pts[i+1]:.0f}" for i in range(0, len(pts), 2))
        b.append(f'<polygon points="{coords}" fill="{hexc(mix(s[1], (255, 255, 255), t))}" opacity="{o}"/>')
    rng = random.Random(10)
    for i in range(6):
        for j in range(3):
            b.append(f'<rect x="{w*.58 + i*128}" y="{h*.1 + j*128}" width="118" height="118" '
                     f'fill="{hexc(acc)}" opacity="{rng.choice([.05, .08, .14, .2]):.2f}"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".04"/>')
    return defs, "".join(b)


def _wp_fluent(p, w, h, k):
    """Soft overlapping rounded ribbons and light blooms."""
    s, g, acc = p["sky"], p["ground"], p["accent"]
    dark = p["dark"]
    defs = (_bg(k, p, 1, 1) + _rad(k + "bl", (0, hexc(mix(acc, (255, 255, 255), .5)), .7), (1, hexc(acc), 0))
            + _lin(k + "rb", 1, 1, (0, hexc(mix(g[0], (255, 255, 255), .35)), .55), (1, hexc(acc), .25))
            + _noise_pattern(k + "nz"))
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>',
         f'<circle cx="{w*.25:.0f}" cy="{h*.25:.0f}" r="{h*.6:.0f}" fill="url(#{k}bl)" opacity="{.5 if dark else .8}"/>',
         f'<circle cx="{w*.85:.0f}" cy="{h*.9:.0f}" r="{h*.55:.0f}" fill="url(#{k}bl)" opacity=".5"/>']
    for i, (cx, cy, rw, rot) in enumerate(((.5, .55, 1400, -24), (.55, .6, 1200, -24), (.6, .65, 1000, -24), (.4, .3, 800, 18))):
        b.append(f'<rect x="{w*cx - rw/2:.0f}" y="{h*cy - 90:.0f}" width="{rw}" height="180" rx="90" '
                 f'transform="rotate({rot} {w*cx:.0f} {h*cy:.0f})" fill="url(#{k}rb)" opacity="{.9 - i*.15:.2f}"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".04"/>')
    return defs, "".join(b)


def _wp_ubuntu(p, w, h, k):
    """Aubergine gradient with flat diagonal wedges and a warm corner glow."""
    s = p["sky"]
    defs = (_lin(k + "bg", 1, 1, (0, hexc(mix(s[0], (0, 0, 0), .25)), 1), (.6, hexc(s[0]), 1), (1, hexc(mix(s[0], s[1], .35)), 1))
            + _rad(k + "gl", (0, hexc(s[1]), .75), (1, hexc(s[1]), 0)) + _noise_pattern(k + "nz"))
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>',
         f'<circle cx="{w}" cy="{h}" r="{h*.95:.0f}" fill="url(#{k}gl)"/>',
         f'<polygon points="0,{h*.58:.0f} {w*.5:.0f},{h} 0,{h}" fill="#fff" opacity=".05"/>',
         f'<polygon points="0,{h*.8:.0f} {w*.35:.0f},{h} 0,{h}" fill="#000" opacity=".18"/>',
         f'<polygon points="{w*.62:.0f},0 {w},0 {w},{h*.46:.0f}" fill="#000" opacity=".28"/>',
         f'<polygon points="{w*.7:.0f},0 {w},0 {w},{h*.3:.0f}" fill="#fff" opacity=".04"/>',
         f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".06"/>']
    return defs, "".join(b)


def _wp_unity(p, w, h, k):
    """Warm magenta-to-orange sweep with concentric launcher rings."""
    s = p["sky"]
    defs = _lin(k + "bg", 1, .6, (0, hexc(mix(s[0], (0, 0, 0), .15)), 1), (1, hexc(s[1]), 1)) + _noise_pattern(k + "nz")
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>']
    for i in range(7):
        b.append(f'<circle cx="{w*.22:.0f}" cy="{h*.82:.0f}" r="{120 + i*95}" fill="none" stroke="#fff" stroke-width="2" opacity="{.12 - i*.012:.3f}"/>')
    for i, x in enumerate((.45, .6, .75)):
        b.append(f'<polygon points="{w*x:.0f},0 {w*(x+.08):.0f},0 {w*(x-.25):.0f},{h} {w*(x-.33):.0f},{h}" fill="#fff" opacity="{.05 - i*.01:.2f}"/>')
    rng = random.Random(33)
    for _ in range(14):
        b.append(f'<circle cx="{rng.randrange(w)}" cy="{rng.randrange(h)}" r="{rng.randrange(20, 80)}" fill="{hexc(p["accent"])}" opacity="{rng.uniform(.03, .09):.2f}"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".06"/>')
    return defs, "".join(b)


def _wp_classic(p, w, h, k):
    """Warm sand hills with topographic contour lines."""
    s, g = p["sky"], p["ground"]
    defs = _bg(k, p) + _noise_pattern(k + "nz")
    b = [f'<rect width="{w}" height="{h}" fill="url(#{k}bg)"/>']
    for i in range(4):
        y = h * (.5 + i * .12)
        pts = [f"M0,{h}", f"L0,{y:.0f}"] + [f"L{x},{y + h*.05*math.sin(x/w*(2+i)*math.pi + i):.0f}" for x in range(0, w + 120, 120)] + [f"L{w},{h} Z"]
        b.append(f'<path d="{" ".join(pts)}" fill="{hexc(mix(g[0], g[1], i/3))}" opacity=".9"/>')
    for i in range(14):
        y = h * .3 + i * 34
        pts = " ".join(f"{x},{y + 18*math.sin(x/220 + i*.4):.0f}" for x in range(0, w + 40, 40))
        b.append(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="1.2" opacity=".12"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#{k}nz)" opacity=".05"/>')
    return defs, "".join(b)


_WALLPAPERS = {"kde": _wp_kde, "xp": _wp_xp, "7": _wp_aero, "10": _wp_metro, "11": _wp_fluent,
               "ubuntu": _wp_ubuntu, "ubuntu-unity": _wp_unity, "ubuntu-classic": _wp_classic}


def wallpaper_parts(theme_id, p, w=1920, h=1080, k="w"):
    """(defs, body) of the theme wallpaper; k prefixes ids so it can be embedded."""
    return _WALLPAPERS[theme_id](p, w, h, k)


def wallpaper_svg(theme_id, p, w=1920, h=1080):
    """Per-theme original wallpaper (SVG shapes and gradients only)."""
    defs, body = wallpaper_parts(theme_id, p, w, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{defs}</defs>{body}</svg>')


def start_icon_svg(p, kind):
    """Original launcher glyph (not a trademark lookalike): shape per family."""
    c, c2 = hexc(p["start"]), hexc(mix(p["start"], (255, 255, 255), .45))
    d = hexc(mix(p["start"], (0, 0, 0), .35))
    body = {
        "orb": f'<circle cx="32" cy="32" r="28" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
               f'<ellipse cx="32" cy="19" rx="20" ry="11" fill="#fff" opacity=".35"/>'
               f'<path d="M32 14l14 18-14 18-14-18z" fill="#fff" opacity=".9"/>'
               f'<path d="M32 22l6 10-6 10-6-10z" fill="{d}" opacity=".55"/>',
        "pill": f'<rect x="3" y="12" width="58" height="40" rx="18" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
                f'<rect x="3" y="14" width="58" height="14" rx="14" fill="#fff" opacity=".3"/>'
                f'<path d="M18 42V34M28 42V28M38 42V22M48 42V16" stroke="#fff" stroke-width="5" stroke-linecap="round"/>',
        "tiles": f'<rect x="6" y="6" width="32" height="32" fill="{c}"/><rect x="42" y="6" width="16" height="16" fill="{c2}"/>'
                 f'<rect x="42" y="26" width="16" height="12" fill="{c}"/><rect x="6" y="42" width="16" height="16" fill="{c2}"/>'
                 f'<rect x="26" y="42" width="32" height="16" fill="{c}"/>',
        "petal": f'<rect x="10" y="10" width="44" height="44" rx="14" transform="rotate(45 32 32)" fill="url(#g)"/>'
                 f'<circle cx="32" cy="32" r="9" fill="#fff" opacity=".9"/>',
        "dots": "".join(f'<circle cx="{16 + 16 * i}" cy="{16 + 16 * j}" r="5" fill="{c}"/>'
                        for i in range(3) for j in range(3)),
        "hex": f'<path d="M32 5l23 13v28L32 59 9 46V18z" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
               f'<path d="M22 34l10-10 10 10" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
        "wave": f'<circle cx="32" cy="32" r="28" fill="url(#g)" stroke="{d}" stroke-width="2"/>'
                f'<path d="M10 40q11-14 22 0t22 0M12 28q10-12 20 0t20 0" fill="none" stroke="#fff" stroke-width="4" '
                f'stroke-linecap="round" opacity=".9"/><circle cx="32" cy="32" r="28" fill="none" stroke="#fff" opacity=".25"/>',
        "gear": f'<path d="M32 6l6 6 8-2 2 8 8 4-4 8 4 8-8 4-2 8-8-2-6 6-6-6-8 2-2-8-8-4 4-8-4-8 8-4 2-8 8 2z" '
                f'fill="url(#g)" stroke="{d}" stroke-width="2"/><circle cx="32" cy="32" r="9" fill="#fff" opacity=".85"/>',
    }[kind]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/>'
            f'<stop offset="1" stop-color="{c}"/></linearGradient></defs>{body}</svg>')


FONT = "DejaVu Sans, Noto Sans, Liberation Sans, sans-serif"


def _t(x, y, text, size=10, fill="#fff", anchor="start", weight="normal", op=1):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" opacity="{op}">{text}</text>')


def _shadow(x, y, w, h, r, layers=7, spread=2.2, dy=4, op=.045):
    """Soft drop shadow from stacked translucent rounded rects (no filters)."""
    return "".join(
        f'<rect x="{x - i * spread:.1f}" y="{y + dy - i * spread * .7:.1f}" width="{w + 2 * i * spread:.1f}" '
        f'height="{h + 2 * i * spread:.1f}" rx="{r + i * spread:.1f}" fill="#000" opacity="{op}"/>'
        for i in range(layers, 0, -1))


def _app_icon(x, y, sz, col, op=1, r=None):
    r = sz * .26 if r is None else r
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{sz}" height="{sz}" rx="{r:.1f}" fill="{col}" opacity="{op}"/>'
            f'<rect x="{x + sz*.2:.1f}" y="{y + sz*.2:.1f}" width="{sz*.6:.1f}" height="{sz*.22:.1f}" rx="{sz*.08:.1f}" '
            f'fill="#fff" opacity="{.5 * op:.2f}"/>')


def _lum(c):
    return sum(c) < 400


def _window(tid, t, p, x, y, w, h, title, active=True):
    """Window with drop shadow, rounded corners, theme-specific title bar and file-manager body."""
    win, view, acc = hexc(p["win"]), hexc(p["view"]), p["accent"]
    r = {"xp": 8, "7": 9, "10": 0, "11": 10, "ubuntu": 11, "ubuntu-unity": 6, "ubuntu-classic": 4, "kde": 9}[tid]
    th = {"xp": 26, "7": 26, "10": 26, "11": 28, "ubuntu": 28, "ubuntu-unity": 24, "ubuntu-classic": 24, "kde": 28}[tid]
    o = [_shadow(x, y, w, h, r, op=.05 if active else .03), f'<g opacity="{1 if active else .8}">']
    o.append(f'<clipPath id="c{x}{y}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>')
    o.append(f'<g clip-path="url(#c{x}{y})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{view}"/>')
    # sidebar + content
    o.append(f'<rect x="{x}" y="{y + th}" width="78" height="{h - th}" fill="{win}"/>')
    o.append(f'<rect x="{x + 78}" y="{y + th}" width="1" height="{h - th}" fill="{hexc(mix(p["win"], (0, 0, 0), .15))}"/>')
    for i in range(5):
        sy = y + th + 14 + i * 20
        if i == 1:
            o.append(f'<rect x="{x + 6}" y="{sy - 5}" width="66" height="16" rx="{min(r, 5)}" fill="{hexc(acc)}" opacity=".28"/>')
        o.append(_app_icon(x + 10, sy - 2, 10, hexc(acc), .85, 3))
        o.append(f'<rect x="{x + 26}" y="{sy}" width="{34 - (i % 3) * 7}" height="5" rx="2" fill="{hexc(p["text"])}" opacity=".55"/>')
    names = ("Home", "Docs", "Pics", "Music", "Video", "Apps")
    for i in range(6):
        cx, cy = x + 100 + (i % 3) * 78, y + th + 18 + (i // 3) * 62
        if i == 0:
            o.append(f'<rect x="{cx - 8}" y="{cy - 6}" width="62" height="56" rx="{min(r, 6)}" fill="{hexc(acc)}" opacity=".22"/>')
        o.append(f'<rect x="{cx}" y="{cy + 4}" width="46" height="30" rx="4" fill="{hexc(mix(acc, p["view"], .2))}"/>')
        o.append(f'<rect x="{cx}" y="{cy}" width="20" height="8" rx="3" fill="{hexc(mix(acc, p["view"], .2))}"/>')
        o.append(f'<rect x="{cx + 4}" y="{cy + 10}" width="38" height="4" rx="2" fill="#fff" opacity=".4"/>')
        o.append(_t(cx + 23, cy + 46, names[i], 9, hexc(p["text"]), "middle", op=.85))
    bw = 64
    o.append(f'<rect x="{x + w - bw - 14}" y="{y + h - 32}" width="{bw}" height="22" rx="{min(r, 5)}" fill="{hexc(acc)}"/>')
    o.append(_t(x + w - bw / 2 - 14, y + h - 17, "Apply", 10, hexc(p["accent_text"]), "middle", "bold"))
    # title bar
    tc = hexc(p["panel"]) if p["dark"] else hexc(acc)
    ink = "#fff"
    if tid == "xp":
        o.append(f'<defs>{_lin("xt" + str(x), 0, 1, (0, hexc(mix(acc, (255, 255, 255), .45)), 1), (.15, hexc(mix(acc, (255, 255, 255), .15)), 1), (.6, hexc(acc), 1), (1, hexc(mix(acc, (0, 0, 0), .2)), 1))}</defs>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="url(#xt{x})"/>')
    elif tid == "7":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="{hexc(mix(p["win"], acc, .35))}"/>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th / 2}" fill="#fff" opacity=".45"/>')
        ink = hexc(p["text"])
    elif tid == "10":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="{hexc(acc)}"/>')
    elif tid == "11":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="{hexc(mix(p["win"], (255, 255, 255), .5 if not p["dark"] else .0))}"/>')
        ink = hexc(p["text"])
    elif tid == "ubuntu-classic":
        o.append(f'<defs>{_lin("ct" + str(x), 0, 1, (0, "#fff", 1), (1, hexc(mix(p["win"], (0, 0, 0), .1)), 1))}</defs>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="url(#ct{x})"/>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="3" fill="{hexc(acc)}"/>')
        ink = hexc(p["text"])
    elif tid == "kde":
        o.append(f'<defs>{_lin("kt" + str(x), 0, 1, (0, hexc(mix(p["panel"], p["accent"], .12)), 1), (1, hexc(p["panel"]), 1))}</defs>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="url(#kt{x})"/>')
        o.append(f'<rect x="{x}" y="{y + th - 2}" width="{w}" height="2" fill="{hexc(acc)}" opacity=".8"/>')
        ink = "#fff" if p["dark"] else "#fff"
        if not p["dark"]:
            o[-2] = f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="{hexc(mix(p["panel"], (255, 255, 255), .2))}"/>'
            ink = hexc(p["text"])
    else:  # ubuntu, unity: dark header
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{th}" fill="{hexc(mix(p["panel"], p["win"], .3))}"/>')
    o.append('</g>')
    # title text + window buttons
    cy = y + th / 2
    if tid in ("11", "ubuntu", "kde"):
        o.append(_t(x + w / 2, cy + 3.5, title, 10.5, ink, "middle", "bold"))
    else:
        tx = x + (30 if tid in ("xp", "10", "7") else 60 if tid == "ubuntu-unity" else 12)
        o.append(_t(tx, cy + 3.5, title, 10.5, ink, "start", "bold"))
    if tid in ("xp", "7", "10", "ubuntu-classic"):
        o.append(_app_icon(x + 9, cy - 7, 14, "#fff", .9, 4) if tid != "ubuntu-classic" else "")
    bx = x + w - 12
    if tid == "10":
        for i, bg in enumerate(("#e81123", "none", "none")):
            o.append(f'<rect x="{x + w - 30 * (i + 1)}" y="{y}" width="30" height="{th}" fill="{bg}"/>')
            o.append(f'<rect x="{x + w - 30 * (i + 1) + 11}" y="{cy - 4}" width="8" height="8" fill="none" stroke="#fff" stroke-width="1.2"/>')
    elif tid in ("xp", "7", "ubuntu-classic", "11"):
        for i, col in enumerate(("#d9412a", hexc(acc), hexc(acc))):
            sq = 17 if tid == "xp" else 14
            bxx = x + w - 8 - (i + 1) * (sq + 3) + 3
            if tid == "11":
                o.append(f'<rect x="{bxx + 3}" y="{cy - 1}" width="8" height="2" fill="{ink}" opacity=".7"/>')
            else:
                o.append(f'<rect x="{bxx}" y="{cy - sq / 2}" width="{sq}" height="{sq}" rx="{3 if tid != "7" else 4}" '
                         f'fill="{col if tid != "ubuntu-classic" else hexc(mix(p["win"], (0, 0, 0), .15))}" '
                         f'stroke="#fff" stroke-opacity=".6"/>')
    elif tid == "ubuntu-unity":
        for i, col in enumerate(("#e5534b", "#8a8290", "#8a8290")):
            o.append(f'<circle cx="{x + 12 + i * 16}" cy="{cy}" r="5" fill="{col}"/>')
    else:  # ubuntu, kde: round buttons
        for i, col in enumerate((hexc(acc) if tid == "kde" else "#e5534b", "#8a8290", "#8a8290")):
            o.append(f'<circle cx="{x + w - 14 - i * 18}" cy="{cy}" r="6" fill="{col}" opacity=".9"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="{hexc(mix(p["win"], (0, 0, 0), .45))}" stroke-opacity=".6"/>')
    o.append('</g>')
    return "".join(o)


def _tray(xr, cy, ink, two_line=True, n=3):
    o = []
    for i in range(n):
        o.append(f'<circle cx="{xr - 52 - i * 11}" cy="{cy}" r="3" fill="{ink}" opacity=".75"/>')
    if two_line:
        o.append(_t(xr - 8, cy - 1, "10:42", 8.5, ink, "end", "bold"))
        o.append(_t(xr - 8, cy + 8, "Nov 29", 7, ink, "end", op=.75))
    else:
        o.append(_t(xr - 8, cy + 3, "10:42", 8.5, ink, "end", "bold"))
    return "".join(o)


def _tasks(x, cy, sz, gap, acc, n=4, active=1, glow=None, text=False, ink="#fff", r=None):
    o = []
    cols = [acc, (240, 170, 60), (90, 190, 120), (200, 90, 140), (120, 120, 220)]
    for i in range(n):
        ix = x + i * (sz + gap + (46 if text else 0))
        c = hexc(mix(cols[i % 5], (255, 255, 255), .1))
        if text:
            o.append(f'<rect x="{ix}" y="{cy - sz / 2 - 2}" width="{sz + 42}" height="{sz + 4}" rx="3" '
                     f'fill="#fff" opacity="{.28 if i == active else .1}"/>')
            o.append(_app_icon(ix + 3, cy - sz / 2 + 1, sz - 2, c, 1, 3))
            o.append(_t(ix + sz + 4, cy + 3, ("Files", "Web", "Mail", "Term")[i % 4], 8, ink))
        else:
            if i == active:
                if glow:
                    o.append(f'<rect x="{ix - 4}" y="{cy - sz / 2 - 4}" width="{sz + 8}" height="{sz + 8}" rx="6" fill="{glow}" opacity=".4"/>')
                o.append(f'<rect x="{ix}" y="{cy + sz / 2 + 2}" width="{sz}" height="2.5" rx="1.2" fill="{hexc(acc)}"/>')
            o.append(_app_icon(ix, cy - sz / 2, sz, c, 1, r))
    return "".join(o)


def _bar_xp(t, p, W, H):
    acc, h = p["accent"], 30
    pan = p["panel"]
    o = [f'<defs>{_lin("xb", 0, 1, (0, hexc(mix(pan, (255, 255, 255), .35)), 1), (.12, hexc(mix(pan, (255, 255, 255), .1)), 1), (.85, hexc(pan), 1), (1, hexc(mix(pan, (0, 0, 0), .25)), 1))}'
         f'{_lin("xs", 0, 1, (0, "#7fd66a", 1), (.5, hexc(p["start"]), 1), (1, hexc(mix(p["start"], (0, 0, 0), .3)), 1))}</defs>',
         f'<rect x="0" y="{H - h}" width="{W}" height="{h}" fill="url(#xb)"/>',
         f'<rect x="0" y="{H - h}" width="{W}" height="1" fill="#fff" opacity=".5"/>',
         f'<path d="M0 {H - h} H92 Q106 {H - h / 2} 92 {H} H0 Z" fill="url(#xs)"/>',
         f'<path d="M4 {H - h + 2} H88 Q94 {H - h + 5} 94 {H - h + 9} H4 Z" fill="#fff" opacity=".28"/>',
         f'<rect x="12" y="{H - h / 2 - 6}" width="5" height="5" rx="1" fill="#fff"/><rect x="19" y="{H - h / 2 - 6}" width="5" height="5" rx="1" fill="#fff" opacity=".8"/>'
         f'<rect x="12" y="{H - h / 2 + 1}" width="5" height="5" rx="1" fill="#fff" opacity=".8"/><rect x="19" y="{H - h / 2 + 1}" width="5" height="5" rx="1" fill="#fff" opacity=".6"/>',
         _t(34, H - h / 2 + 4, "start", 12, "#fff", weight="bold"),
         _tasks(106, H - h / 2, 14, 4, acc, 3, 1, text=True),
         f'<rect x="{W - 118}" y="{H - h}" width="118" height="{h}" fill="{hexc(mix(pan, (0, 0, 0), .15))}" opacity=".8"/>',
         _tray(W, H - h / 2, "#fff", False)]
    return "".join(o)


def _bar_7(t, p, W, H):
    acc, h, m = p["accent"], 38, 8
    o = [f'<defs>{_lin("ab", 0, 1, (0, hexc(mix(p["panel"], (255, 255, 255), .5)), .75), (.5, hexc(p["panel"]), .6), (1, hexc(mix(p["panel"], (0, 0, 0), .3)), .85))}'
         f'{_rad("ao", (0, "#fff", .9), (.35, hexc(p["start"]), 1), (1, hexc(mix(p["start"], (0, 0, 0), .45)), 1))}</defs>',
         _shadow(m, H - h - m, W - 2 * m, h, 12, 4, 2, 2, .06),
         f'<rect x="{m}" y="{H - h - m}" width="{W - 2 * m}" height="{h}" rx="12" fill="url(#ab)" stroke="#fff" stroke-opacity=".55"/>',
         f'<rect x="{m + 2}" y="{H - h - m + 1}" width="{W - 2 * m - 4}" height="{h / 2 - 2}" rx="10" fill="#fff" opacity=".22"/>',
         f'<circle cx="{m + 26}" cy="{H - m - h / 2}" r="19" fill="{hexc(p["start"])}" opacity=".35"/>',
         f'<circle cx="{m + 26}" cy="{H - m - h / 2}" r="15" fill="url(#ao)" stroke="#fff" stroke-opacity=".8"/>',
         f'<circle cx="{m + 26}" cy="{H - m - h / 2}" r="5" fill="#fff" opacity=".85"/>',
         _tasks(m + 62, H - m - h / 2, 22, 11, acc, 5, 1, hexc(acc), r=6),
         _tray(W - m, H - m - h / 2, hexc(p["text"]) if not p["dark"] else "#fff")]
    return "".join(o)


def _bar_10(t, p, W, H):
    acc, h = p["accent"], 32
    y = H - h
    o = [f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="{hexc(p["panel"])}"/>',
         f'<rect x="0" y="{y}" width="40" height="{h}" fill="{hexc(acc)}"/>',
         f'<rect x="13" y="{y + 9}" width="6" height="6" fill="#fff"/><rect x="21" y="{y + 9}" width="6" height="6" fill="#fff" opacity=".6"/>'
         f'<rect x="13" y="{y + 17}" width="6" height="6" fill="#fff" opacity=".6"/><rect x="21" y="{y + 17}" width="6" height="6" fill="#fff"/>',
         f'<rect x="48" y="{y + 6}" width="120" height="20" fill="#fff" opacity=".12"/>',
         _t(58, y + 20, "Search", 9, "#fff", op=.75)]
    for i in range(4):
        ix = 182 + i * 38
        o.append(f'<rect x="{ix}" y="{y}" width="34" height="{h}" fill="#fff" opacity="{.16 if i == 1 else 0}"/>')
        o.append(_app_icon(ix + 9, y + 8, 16, hexc(mix(acc, (255, 255, 255), .1 * i)), 1, 0))
        if i < 3:
            o.append(f'<rect x="{ix + 2}" y="{y + h - 3}" width="30" height="3" fill="{hexc(acc)}"/>')
    o.append(_tray(W, y + h / 2, "#fff"))
    return "".join(o)


def _bar_11(t, p, W, H):
    acc, h = p["accent"], 36
    dark = p["dark"]
    ink = "#fff" if dark else hexc(p["text"])
    mica = hexc(mix(p["panel"], p["accent"], .08))
    if t["alignment"] == "left":
        x0, w = 8, W - 16
    else:
        w = 300
        x0 = (W - w) / 2
    y = H - h - 8
    o = [_shadow(x0, y, w, h, 14, 5, 2, 3, .05),
         f'<rect x="{x0}" y="{y}" width="{w}" height="{h}" rx="14" fill="{mica}" opacity=".93" stroke="#fff" stroke-opacity="{.18 if dark else .7}"/>',
         f'<rect x="{x0 + 1}" y="{y + 1}" width="{w - 2}" height="{h / 2}" rx="13" fill="#fff" opacity="{.06 if dark else .35}"/>']
    sx = x0 + 18 if t["alignment"] == "left" else x0 + w / 2 - 6 * 28 / 2 + 6
    # start glyph: soft rounded squares
    cy = y + h / 2
    for dx, dy, op in ((0, 0, 1), (9, 0, .7), (0, 9, .7), (9, 9, 1)):
        o.append(f'<rect x="{sx - 9 + dx}" y="{cy - 9 + dy}" width="8" height="8" rx="3" fill="{hexc(p["start"])}" opacity="{op}"/>')
    o.append(_tasks(sx + 20, cy - 1, 20, 10, acc, 5, 1, r=7))
    o.append(f'<rect x="{W - 112}" y="{y}" width="104" height="{h}" rx="12" fill="{mica}" opacity=".9"/>')
    o.append(_tray(W - 8, cy, ink))
    return "".join(o)


def _bar_ubuntu(t, p, W, H):
    acc = p["accent"]
    ink = "#f3eef5"
    o = [f'<rect x="0" y="0" width="{W}" height="20" fill="{hexc(mix(p["panel"], (0, 0, 0), .3))}"/>',
         f'<rect x="8" y="4" width="64" height="12" rx="6" fill="#fff" opacity=".14"/>',
         _t(40, 13, "Activities", 8, ink, "middle", "bold"),
         _t(W / 2, 14, "Sun Nov 29  10:42", 8.5, ink, "middle", "bold")]
    for i in range(3):
        o.append(f'<circle cx="{W - 14 - i * 12}" cy="10" r="3" fill="{ink}" opacity=".8"/>')
    dw, dh = 262, 46
    x0, y0 = (W - dw) / 2, H - dh - 8
    o.append(_shadow(x0, y0, dw, dh, 18, 5, 2, 3, .06))
    o.append(f'<rect x="{x0}" y="{y0}" width="{dw}" height="{dh}" rx="18" fill="{hexc(mix(p["panel"], (255, 255, 255), .06))}" opacity=".92" stroke="#fff" stroke-opacity=".14"/>')
    o.append(_tasks(x0 + 16, y0 + dh / 2 - 2, 26, 8, acc, 6, 1, r=8))
    o.append(f'<circle cx="{x0 + dw - 20}" cy="{y0 + dh / 2}" r="10" fill="none" stroke="{ink}" stroke-opacity=".8" stroke-width="2" stroke-dasharray="3 3"/>')
    return "".join(o)


def _bar_unity(t, p, W, H):
    acc = p["accent"]
    ink = "#f3eef5"
    o = [f'<rect x="0" y="0" width="{W}" height="18" fill="{hexc(mix(p["panel"], (0, 0, 0), .35))}"/>',
         _t(52, 12, "File  Edit  View  Go", 8, ink),
         _t(W - 8, 12, "10:42", 8, ink, "end", "bold")]
    for i in range(3):
        o.append(f'<circle cx="{W - 52 - i * 11}" cy="9" r="2.8" fill="{ink}" opacity=".75"/>')
    o += [f'<defs>{_lin("ul", 1, 0, (0, hexc(mix(p["panel"], (255, 255, 255), .08)), .93), (1, hexc(mix(p["panel"], (0, 0, 0), .15)), .93))}</defs>',
          f'<rect x="0" y="18" width="46" height="{H - 18}" fill="url(#ul)"/>',
          f'<rect x="45" y="18" width="1" height="{H - 18}" fill="#fff" opacity=".12"/>',
          f'<rect x="0" y="18" width="46" height="40" fill="{hexc(acc)}"/>',
          f'<circle cx="23" cy="38" r="9" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="4 3"/>']
    for i in range(6):
        iy = 66 + i * 38
        if i == 1:
            o.append(f'<rect x="0" y="{iy - 5}" width="3" height="36" fill="{hexc(acc)}"/>')
            o.append(f'<rect x="3" y="{iy - 5}" width="43" height="36" fill="#fff" opacity=".08"/>')
        o.append(_app_icon(11, iy, 24, hexc(mix(acc, (240, 200, 120), (i % 3) * .3)), 1, 7))
    return "".join(o)


def _bar_classic(t, p, W, H):
    win, acc = p["win"], p["accent"]
    ink = hexc(p["text"])
    o = [f'<defs>{_lin("cb", 0, 1, (0, "#fff", 1), (1, hexc(mix(win, (0, 0, 0), .12)), 1))}</defs>',
         f'<rect x="0" y="0" width="{W}" height="24" fill="url(#cb)"/>',
         f'<rect x="0" y="24" width="{W}" height="1" fill="#000" opacity=".3"/>',
         _t(10, 16, "Applications", 8.5, ink, weight="bold"), _t(80, 16, "Places", 8.5, ink),
         _t(122, 16, "System", 8.5, ink)]
    for i in range(3):
        o.append(_app_icon(176 + i * 20, 5, 14, hexc(acc), .9, 3))
    o.append(_tray(W, 12, ink, False))
    y = H - 24
    o += [f'<rect x="0" y="{y}" width="{W}" height="24" fill="url(#cb)"/>',
          f'<rect x="0" y="{y}" width="{W}" height="1" fill="#000" opacity=".3"/>']
    for i in range(3):
        bx = 6 + i * 112
        o.append(f'<rect x="{bx}" y="{y + 3}" width="106" height="18" rx="3" fill="{"#fff" if i else hexc(mix(win, (0, 0, 0), .1))}" stroke="#000" stroke-opacity=".3"/>')
        o.append(_app_icon(bx + 4, y + 6, 11, hexc(acc), .9, 3))
        o.append(_t(bx + 20, y + 15, ("Documents", "Web Browser", "Terminal")[i], 8, ink))
    for i in range(4):
        o.append(f'<rect x="{W - 70 + (i % 2) * 14}" y="{y + 4 + (i // 2) * 8}" width="12" height="7" fill="{hexc(acc) if i == 0 else "#fff"}" stroke="#000" stroke-opacity=".3"/>')
    return "".join(o)


def _bar_kde(t, p, W, H):
    acc, h, m = p["accent"], 40, 10
    dark = p["dark"]
    ink = "#e8f6fa" if dark else hexc(p["text"])
    y = H - h - m
    pan = hexc(p["panel"])
    o = [_shadow(m, y, W - 2 * m, h, 14, 5, 2, 3, .06),
         f'<rect x="{m}" y="{y}" width="{W - 2 * m}" height="{h}" rx="14" fill="{pan}" opacity=".9" stroke="{hexc(acc)}" stroke-opacity=".35"/>',
         f'<rect x="{m + 1}" y="{y + 1}" width="{W - 2 * m - 2}" height="{h / 2}" rx="13" fill="#fff" opacity="{.07 if dark else .3}"/>']
    cy = y + h / 2
    # launcher: hex glyph in cyan
    pts = " ".join(f"{m + 24 + 10 * math.cos(math.radians(60 * k + 30)):.1f},{cy + 10 * math.sin(math.radians(60 * k + 30)):.1f}" for k in range(6))
    o.append(f'<circle cx="{m + 24}" cy="{cy}" r="16" fill="{hexc(acc)}" opacity=".18"/>')
    o.append(f'<polygon points="{pts}" fill="{hexc(acc)}"/>')
    o.append(f'<circle cx="{m + 24}" cy="{cy}" r="3.5" fill="{pan}"/>')
    o.append(_tasks(m + 54, cy - 1, 22, 12, acc, 5, 1, hexc(acc), r=7))
    o.append(f'<rect x="{W - 190}" y="{cy - 12}" width="1" height="24" fill="{ink}" opacity=".25"/>')
    o.append(_tray(W - m - 4, cy, ink))
    return "".join(o)


_BARS = {"xp": _bar_xp, "7": _bar_7, "10": _bar_10, "11": _bar_11, "ubuntu": _bar_ubuntu,
         "ubuntu-unity": _bar_unity, "ubuntu-classic": _bar_classic, "kde": _bar_kde}


def preview_svg(tid, t, vid, p):
    """Desktop mock-up at 640x360 that follows the theme's real layout parameters."""
    W, H = 640, 360
    wdefs, wbody = wallpaper_parts(tid, p, 1920, 1080, "w")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<defs>{wdefs}</defs><g transform="scale({W / 1920:.5f})">{wbody}</g>']
    if t["position"] == "left":
        fx, bx0 = 150, 76
    else:
        fx, bx0 = 200, 40
    top = {"top": 26, "left": 22}.get(t["position"], 12)
    out.append(_window(tid, t, p, bx0, top + 24, 270, 150, "Documents", False))
    out.append(_window(tid, t, p, fx, top + 52, 340, 190, t["name"], True))
    out.append(_BARS[tid](t, p, W, H))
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
