# Fastfetch

Aureon ships a plain, monochrome Fastfetch setup.

- Logo: `config/branding/ascii-logo.txt`, installed as
  `/usr/share/aureon/ascii-logo.txt`. Plain ASCII only: no ANSI escapes,
  colors, Unicode, or emoji.
- Config: `config/fastfetch/config.jsonc`, loaded with
  `fastfetch --config <path>`; it reads the logo with `"type": "file-raw"`.
- Fields: OS, Kernel, Desktop, Session (window manager), CPU, GPU, Memory,
  Disk (`/`), Uptime, Packages. Logo colors are set to the terminal default,
  bright/bold logo coloring is disabled, and the logo is loaded as `file-raw`
  so it stays plain.

The ISO build installs both files; new users get the config through `/etc/skel`.
The layout targets the Fastfetch version in Debian 13 and uses only stable
module options. Validate on an installed system with
`fastfetch --config /path/to/config.jsonc`.
