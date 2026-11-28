# Aureon visual identity (v1.2 "Aurora")

Source of truth: `config/branding/generate-assets-v2.py` and `config/branding/logo/*.svg`.

## Mark
Flat, two solid colours: ink disc `#0B1220`, ion `#38E1FF`. One chevron "A" stroke
(56/512 weight, round caps/joins) plus one star dot. No gradients, no text, no detail
below 26/512 units, so it holds at 32 px and 512 px. The wordmark is the mark plus
"AUREON" (`#F8FAFC`) and "LINUX" (ion) set in Inter/DejaVu Sans.

## Icons
One ink rounded square (22% radius), one ion glyph, 7% round-capped strokes, filled
shapes only for dots and the Control grid. Filenames/paths are unchanged.

## Wallpapers (3840x2160)
`aureon-aurora`, `-aurora-light`, `-nebula`, `-quantum`, `-minimal`. Rendered at
1920x1080, upscaled, then zero-mean grain (also dithers banding). Each layers: base
gradient, soft glows, restrained blurred ribbons, thin orbital ellipses with one glowing
node, smooth dunes. Focus sits right of centre; the left third and bottom edge stay quiet
for icons and the KDE panel.

## Limitations
Procedural only; ribbons are still sine-derived. Light wallpaper's dune edges show a thin
darker outline. Boot/Plymouth/SDDM/installer art reuses `logomark_draw` and was
regenerated but not visually reviewed or boot-tested.
