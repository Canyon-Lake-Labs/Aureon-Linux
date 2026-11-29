# Aureon Delfino theme catalog

Eight original KDE Plasma 6 desktop experiences. Aureon KDE is the flagship and the default; the other seven are selectable in the Theme Manager. Artwork is original Aureon work; no
third-party trademarks, wallpapers, sounds or binaries are included.

| id | Name | Group | Variants |
|----|------|-------|----------|
| xp | Aureon Luna | Windows-inspired | blue, silver, olive |
| 7 | Aureon Aero | Windows-inspired | aero |
| 10 | Aureon Metro | Windows-inspired | dark |
| 11 | Aureon Fluent | Windows-inspired | center, left, dark |
| ubuntu | Aureon Ubuntu | Ubuntu-inspired | dark |
| ubuntu-unity | Aureon Unity | Ubuntu-inspired | dark |
| ubuntu-classic | Aureon Classic | Ubuntu-inspired | light |
| kde | Aureon KDE (default, flagship) | Native | dark, light |

## Layout of a theme directory

`theme.json`, `layout.js` (Plasma panel script), `colors/`, `wallpapers/`, `previews/`,
`icons/`, `plasma/desktoptheme/`, `sounds/`. `tools/` regenerates everything
(`python3 tools/generate.py`).

## theme.json (schema `aureon-theme/1`)

Validated by `aureonlib.themes.validate_manifest`. Top-level keys: `schema`, `id`, `name`,
`family` (windows|ubuntu|native), `order`, `version`, `license`, `author`, `description`,
`resource_level`, `default`, `default_variant`, `variants`, `requires`, `appearance`,
`layout`, `behavior`, optional `verification`.

- `variants.<id>`: `name`, `color_scheme(_file)`, `plasma_style(_dir)`, `wallpaper`, `start_icon`,
  `preview`, `preview_svg`, `preview_kind`, `dark`, `alignment`. Paths are relative and may not escape the theme.
  `preview` is a generated Aureon illustration (`previews/<variant>.png`, rendered from `preview_svg`),
  not a screenshot. Older `live-*.png` QEMU captures remain in `previews/` as historical references
  but are no longer referenced by the manifest.
- `requires`: `tools` (nested list = alternatives), `optional_tools`, `plasmoids`,
  `optional_plasmoids`, `plasma_min`.
- `appearance`: `window_decoration`, `icons[]`, `cursor{candidates,size}`, `sounds`, `plasma_style_base`.
- `layout`: panel script and parameters injected into the script as `AUREON`.
- `behavior`: `animation_factor`, `single_click`, `blur`, and an allow-listed `config[]` of
  `{file, group, key, value}` entries.
- `verification` (optional): `status` (`live-tested`, `partial`, `untested`), `tested_on`
  (`YYYY-MM-DD`, not in the future), `environment`, `notes`, and `variants[]`. An absent block
  means untested; imported themes cannot self-certify. The Theme Manager displays this record.

The generator emits `verification.status = "partial"` for every theme: the visual refresh has not
been re-captured in QEMU, so nothing is marked `live-tested`. Capture fresh screenshots, then
update the verification record deliberately. Physical-hardware behavior is outside any record.

User themes live in `~/.local/share/aureon/themes/<id>/` and can be imported or exported as
zip files; they cannot shadow built-in ids.
