# Aureon Delfino theme catalog

Eight original KDE Plasma 6 desktop experiences. Artwork is original Aureon work; no
third-party trademarks, wallpapers, sounds or binaries are included.

| id | Name | Group | Variants |
|----|------|-------|----------|
| xp | Aureon Luna | Windows-inspired | blue, silver, olive |
| 7 | Aureon Aero (default) | Windows-inspired | aero |
| 10 | Aureon Metro | Windows-inspired | dark |
| 11 | Aureon Fluent | Windows-inspired | center, left, dark |
| ubuntu | Aureon Ubuntu | Ubuntu-inspired | dark |
| ubuntu-unity | Aureon Unity | Ubuntu-inspired | dark |
| ubuntu-classic | Aureon Classic | Ubuntu-inspired | light |
| kde | Aureon KDE | Native | dark, light |

## Layout of a theme directory

`theme.json`, `layout.js` (Plasma panel script), `colors/`, `wallpapers/`, `previews/`,
`icons/`, `plasma/desktoptheme/`, `sounds/`. `tools/` regenerates everything
(`python3 tools/generate.py`).

## theme.json (schema `aureon-theme/1`)

Validated by `aureonlib.themes.validate_manifest`. Top-level keys: `schema`, `id`, `name`,
`family` (windows|ubuntu|native), `order`, `version`, `license`, `author`, `description`,
`resource_level`, `default`, `default_variant`, `variants`, `requires`, `appearance`,
`layout`, `behavior`.

- `variants.<id>`: `name`, `color_scheme(_file)`, `plasma_style(_dir)`, `wallpaper`, `start_icon`,
  `preview`, `preview_svg`, `dark`, `alignment`. Paths are relative and may not escape the theme.
- `requires`: `tools` (nested list = alternatives), `optional_tools`, `plasmoids`,
  `optional_plasmoids`, `plasma_min`.
- `appearance`: `window_decoration`, `icons[]`, `cursor{candidates,size}`, `sounds`, `plasma_style_base`.
- `layout`: panel script and parameters injected into the script as `AUREON`.
- `behavior`: `animation_factor`, `single_click`, `blur`, and an allow-listed `config[]` of
  `{file, group, key, value}` entries.

User themes live in `~/.local/share/aureon/themes/<id>/` and can be imported or exported as
zip files; they cannot shadow built-in ids.
