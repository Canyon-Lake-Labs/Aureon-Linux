#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Regenerate the Delfino theme catalog (run from anywhere).

    QT_QPA_PLATFORM=offscreen python3 generate.py

Writes <theme>/theme.json, layout.js, colors, wallpapers, previews, start
icons, desktop themes and sound themes next to this tools/ directory.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import assets  # noqa: E402
import layouts  # noqa: E402
from definitions import THEMES  # noqa: E402

ROOT = HERE.parent
VERSION = "1.3.0"
START_KIND = {"xp": "pill", "7": "orb", "10": "grid", "11": "round",
              "ubuntu": "dots", "ubuntu-unity": "ring", "ubuntu-classic": "gear", "kde": "ring"}
PINNED = ["applications:systemsettings.desktop", "applications:org.kde.dolphin.desktop",
          "applications:firefox-esr.desktop", "applications:aureon-software.desktop"]
PLACES = ["file:///$HOME", "file:///$HOME/Documents", "file:///$HOME/Downloads",
          "file:///$HOME/Pictures"]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def render_png(svg: Path, png: Path, w: int, h: int) -> None:
    from PySide6.QtCore import QByteArray
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    QGuiApplication.instance() or QGuiApplication([])
    r = QSvgRenderer(QByteArray(svg.read_bytes()))
    img = QImage(w, h, QImage.Format_RGB32)
    p = QPainter(img)
    r.render(p)
    p.end()
    if not img.save(str(png)):
        raise SystemExit(f"cannot write {png}")


def scheme_name(t, vid):
    base = "".join(w[0].upper() + w[1:] for w in t["name"].split())
    return base if len(t["variants"]) == 1 else f"{base}{vid.capitalize()}"


def build(tid, t):
    d = ROOT / tid
    variants = {}
    for vid, p in t["variants"].items():
        sn = scheme_name(t, vid)
        write(d / "colors" / f"{sn}.colors", assets.colors_file(sn, p))
        wp = d / "wallpapers" / f"{vid}.svg"
        write(wp, assets.wallpaper_svg(tid + vid, p))
        render_png(wp, wp.with_suffix(".png"), 1920, 1080)
        write(d / "icons" / f"start-{vid}.svg", assets.start_icon_svg(p, START_KIND[tid]))
        pv = d / "previews" / f"{vid}.svg"
        write(pv, assets.preview_svg(t, vid, p))
        render_png(pv, pv.with_suffix(".png"), 640, 360)
        dt = f"aureon-{tid}-{vid}"
        write(d / "plasma/desktoptheme" / dt / "metadata.json", json.dumps({
            "KPlugin": {"Id": dt, "Name": f"{t['name']} {p['name']}",
                        "Description": f"Panel colours for {t['name']}",
                        "Version": VERSION, "License": "LicenseRef-CLL-2.0",
                        "Authors": [{"Name": "Canyon Lake Labs"}]}}, indent=2) + "\n")
        write(d / "plasma/desktoptheme" / dt / "colors", assets.desktoptheme_colors(p))
        v = dict(name=p["name"], color_scheme=sn, color_scheme_file=f"colors/{sn}.colors",
                 plasma_style=dt, plasma_style_dir=f"plasma/desktoptheme/{dt}",
                 wallpaper=f"wallpapers/{vid}.png", start_icon=f"icons/start-{vid}.svg",
                 preview=f"previews/{vid}.png", preview_svg=f"previews/{vid}.svg",
                 dark=p["dark"])
        if "align" in p:
            v["alignment"] = p["align"]
        variants[vid] = v
    snd = f"aureon-{tid}"
    for ev in assets.SOUND_EVENTS:
        assets.write_sound(d / "sounds" / snd / "stereo" / f"{ev}.wav", tid, ev)
    write(d / "sounds" / snd / "index.theme",
          f"[Sound Theme]\nName={t['name']} Sounds\nComment=Original Aureon tones\n"
          f"Directories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
    write(d / "layout.js", layouts.script(tid))

    dec = t["decoration"]
    cfg = [
        ("kdeglobals", "KDE", "AnimationDurationFactor", str(t["anim"])),
        ("kdeglobals", "KDE", "SingleClick", str(t["single_click"]).lower()),
        ("kwinrc", "org.kde.kdecoration2", "ButtonsOnLeft", dec["left"]),
        ("kwinrc", "org.kde.kdecoration2", "ButtonsOnRight", dec["right"]),
        ("kwinrc", "org.kde.kdecoration2", "BorderSize", dec["border"]),
        ("kwinrc", "org.kde.kdecoration2", "BorderSizeAuto", "false"),
        ("kwinrc", "Plugins", "blurEnabled", str(t["blur"]).lower()),
        ("kwinrc", "Plugins", "contrastEnabled", str(t["translucent"]).lower()),
    ]
    theme = {
        "schema": 1, "id": tid, "name": t["name"], "family": t["family"], "order": t["order"],
        "version": VERSION, "license": "LicenseRef-CLL-2.0", "author": "Canyon Lake Labs",
        "description": t["description"], "resource_level": t["resource"],
        "default": tid == "7",
        "default_variant": t["default_variant"], "variants": variants,
        "requires": {
            "tools": ["kwriteconfig6", "kreadconfig6", "plasma-apply-colorscheme",
                      "plasma-apply-desktoptheme", "plasma-apply-wallpaperimage",
                      "plasma-apply-cursortheme", ["qdbus6", "qdbus-qt6", "qdbus"]],
            "optional_tools": ["kquitapp6", "kstart", "systemctl"],
            "plasmoids": sorted({"org.kde.plasma.icontasks", "org.kde.plasma.taskmanager",
                                 "org.kde.plasma.systemtray", "org.kde.plasma.digitalclock",
                                 f"org.kde.plasma.{t['launcher']}"}),
            "optional_plasmoids": (["org.kde.plasma.appmenu"] if tid == "ubuntu-unity" else [])
                                  + (["org.kde.plasma.quicklaunch"] if tid == "ubuntu-classic" else []),
            "plasma_min": "6.0",
        },
        "appearance": {
            "window_decoration": {"library": dec["library"], "theme": dec["theme"]},
            "icons": t["icons"],
            "cursor": {"candidates": t["cursors"], "size": t["cursor_size"]},
            "sounds": {"theme": snd, "dir": f"sounds/{snd}"},
            "plasma_style_base": t["plasma_style"],
        },
        "layout": {
            "script": "layout.js", "launcher": t["launcher"], "alignment": t["alignment"],
            "position": t["position"], "panel_height": t["panel_height"],
            "floating": t["floating"], "translucent": t["translucent"],
            "task_text": t["task_text"], "tray": t["tray_extra"],
            "pinned": PINNED, "places": PLACES,
        },
        "behavior": {
            "animation_factor": t["anim"], "single_click": t["single_click"],
            "blur": t["blur"],
            "config": [dict(file=f, group=g, key=k, value=v) for f, g, k, v in cfg],
        },
    }
    live_variants = []
    for vid, v in theme["variants"].items():
        live = d / "previews" / f"live-{vid}.png"
        if live.is_file():
            v["preview"] = f"previews/{live.name}"
            v["preview_kind"] = "qemu-live-screenshot"
            live_variants.append(vid)
    if live_variants and len(live_variants) == len(theme["variants"]):
        theme["verification"] = {
            "status": "live-tested",
            "tested_on": "2026-11-29",
            "environment": "QEMU/KVM, 4 vCPU, 4 GiB RAM, 1280x800 VNC, Plasma 6 Wayland",
            "variants": live_variants,
            "notes": ("Captured from a running live Aureon Delfino Plasma session in QEMU. "
                      "The screenshot is a real desktop capture, not an illustration. "
                      "It was recorded on the pre-beta development image; the same theme "
                      "code is included in 1.3.1-beta2. Physical hardware is not covered."),
        }
    write(d / "theme.json", json.dumps(theme, indent=2) + "\n")


def main():
    for tid, t in THEMES.items():
        build(tid, t)
        print("generated", tid)


if __name__ == "__main__":
    main()
