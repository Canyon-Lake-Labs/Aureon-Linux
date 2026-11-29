# Theme visual references

These are notes from a visual-reference pass. The screenshots themselves are
**not** shipped and are not known to be licensed for redistribution. They were
used only to observe spacing, contrast, hierarchy and corner-radius behavior.

# Aureon Theme Observations

## 1. Observed traits

**Windows 7**
- Bottom taskbar, full width, glossy translucent glass; Start orb at far left.
- Small-radius windows; Aero blur chrome. Start menu is a two-column list with a search box at the bottom.
- Icons are tight and left-aligned. Accent is a saturated blue/teal. Text is thin and small.

**Windows 10**
- Flat bottom taskbar with a search field. Start menu has an app list plus a tile grid.
- Square corners everywhere. The Action Center is a full-height side panel.
- Accent is a single flat blue that marks active toggles. Icons are evenly spaced.

**Windows 11**
- Centered taskbar icons. A floating Start panel has large rounded corners (~8–12px).
- Translucent, mica-style surfaces. Pinned apps sit in a roomy grid with generous padding.
- Light text weight; accent is used sparingly.

**Ubuntu 24.04**
- Thin top bar (clock centered, status icons right) plus a left dock running the full height.
- Dark aubergine palette with an orange accent. The dock has small active-app indicators.
- Icons are evenly spaced, with a separator before the mounted drives. Windows have medium rounded corners.

**XFCE**
- Top panel with a task list, plus a small centered bottom dock. Dense and utilitarian.
- Window chrome is a plain title bar with centered text and small controls on the right.
- Corners are nearly square. Typography is regular weight. Accent is a thin blue focus ring.

**Bazzite KDE desktop**
- Bottom taskbar, left-anchored launchers, tray on the right.
- Dark navy/purple palette with a lavender accent. Windows have small rounded corners and header-bar tabs.
- Content cards are rounded with subtle fills. Bold titles over lighter body text.

**Bazzite GNOME**
- Top bar plus a floating, pill-shaped bottom dock with a strong rounded radius.
- Running apps show a dot under the icon. The overview shows window thumbnails with a centered search field.
- Dark gradient background. Menus are rounded dark panels with divider-grouped text items.

## 2. Design rules for Aureon

1. **Pick one primary shell axis.** Use one bottom dock for launching and running apps. Put system status in a minimal top or tray strip. Do not duplicate launchers in both places.
2. **Use one corner-radius scale.** Use about 6px for controls, 10px for windows and menus, and a full pill for the dock. Apply it consistently.
3. **Use a single accent color.** Reserve it for focus, active toggles and running-app indicators. Everything else stays neutral.
4. **Keep the type hierarchy light.** Use regular weight for body text, semibold only for titles, and a tight size scale. Keep generous, even icon spacing with a divider between groups.
5. **Keep window chrome quiet.** Use a flat title bar with a clear active/inactive contrast and low-contrast controls. Use translucency only on transient surfaces such as menus and the launcher.

## 3. Do not copy

- **Logos and marks:** the Windows flag/orb, the Ubuntu circle-of-friends, the Bazzite logo, the Xfce mouse, KDE and GNOME marks, and the Ubuntu crown/wallpaper emblem.
- **Wallpapers:** the Windows Bloom and Win7 landscape, the Ubuntu 24.04 default art, and the Bazzite backgrounds.
- **Icons:** app icons (Edge, Firefox, Steam and so on), the Windows system icon sets, and the Yaru, Adwaita and Breeze folder and app icon sets.
- **Fonts:** Segoe UI, Ubuntu Font, and any other proprietary or licensed typefaces seen in the screenshots. Pick an openly licensed font after checking its license.
- **Trade dress:** the Win7 glass Start orb and menu layout, the Win11 centered Start panel arrangement, the Ubuntu left-dock with aubergine-and-orange palette, and the Bazzite menu structure.
- **Licensing:** these screenshots are references only. I have no information that they are licensed for redistribution, so do not ship them or derive assets from them.
