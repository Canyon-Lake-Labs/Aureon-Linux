# Gaming on Aureon

Aureon ships a working gaming stack and keeps the desktop out of the way. Gaming
Mode is optional: it launches Steam Big Picture as a normal full-screen
application and closing it returns to Plasma. Nothing replaces SDDM, KWin, or
your Plasma configuration.

## What is installed

| Component | Purpose |
|---|---|
| MangoHud | Vulkan/OpenGL performance overlay |
| GameMode | On-demand CPU governor and process priority |
| GOverlay | Graphical MangoHud/vkBasalt configuration |
| Vulkan tools | `vulkaninfo`, `vulkan-overlay-layer` |
| Mesa Vulkan drivers | RADV (AMD), ANV (Intel), lavapipe (software) |
| DXVK | Direct3D 9/10/11 → Vulkan |
| vkBasalt | Vulkan post-processing (CAS, FXAA, SMAA) |
| Wine / Winetricks | Windows compatibility layer |
| Lutris | Game library manager for Wine, emulators, native |
| OBS Studio | Recording and streaming |

## What is a one-click install

**Steam** is a non-free package (`steam-installer`) in Debian. Aureon enables the
i386 architecture and installs it from the Gaming Center or:

```bash
aureon gaming install steam
```

Steam then downloads Valve's client from Valve on first launch. Proton runtimes
are installed by Steam, not by Aureon.

**Heroic Games Launcher, Bottles, and Discord** are proprietary or
third-party-hosted applications. Aureon installs them from **Flathub** only
after you enable Flathub and accept the sandbox model:

```bash
aureon software          # or the Software Center → Flatpak → Enable Flathub
flatpak install flathub com.heroicgameslauncher.hgl
flatpak install flathub com.usebottles.bottles
flatpak install flathub com.discordapp.Discord
```

**Gamescope** is not packaged in Debian 13. When a compatible build is available
from a trusted source, Aureon's Gaming Mode uses it automatically; otherwise it
uses Steam's own full-screen mode. No third-party repository is added silently.

## Steam and Proton

1. Install Steam: `aureon gaming install steam`.
2. Launch Steam and sign in.
3. **Steam → Settings → Compatibility → Enable Steam Play for all other titles**.
4. Choose **Proton Experimental** (recommended default) or a stable Proton.
5. Per game: **Properties → Compatibility → Force the use of a specific tool**.

To capture a Proton log, set this launch option:

```
PROTON_LOG=1 %command%
```

The log appears in your home directory as `steam-<appid>.log`. Proton prefixes
live under `~/.steam/steam/steamapps/compatdata/<appid>/pfx`.

### Common launch options

```
gamemoderun %command%                                  # GameMode
MANGOHUD=1 %command%                                   # overlay
DXVK_HUD=fps,frametimes %command%                      # DXVK HUD
WINE_FULLSCREEN_FSR=1 %command%                        # FSR (where supported)
```

Aureon's Gaming Center can generate a launcher with these variables applied, so
you do not have to edit every game manually.

## Performance profiles

Profiles live in `~/.config/aureon/gaming.json` and set environment variables and
a prefix command. They do **not** change global system settings.

| Profile | Behaviour |
|---|---|
| Balanced | GameMode prefix, overlays off — the default |
| Performance | GameMode, MangoHud (FPS/frametime/temps/load), Mesa threading |
| Diagnostics | MangoHud + DXVK HUD + DXVK/VKD3D logging |

Change the active profile in the Gaming Center or:

```bash
aureon gaming profile --set Performance
```

Create a launcher for any command:

```bash
aureon-gaming          # Profiles → Create game launcher
```

The launcher writes `~/.local/bin/aureon-game-<name>` and a `.desktop` entry.

## Gaming Mode

```bash
aureon gaming mode
```

This applies the active profile and starts `steam -bigpicture` (or `gamescope`
when installed). It is a user application; it cannot break the KDE session. To
exit, quit Big Picture or press `Alt+F4`.

Handheld-friendly use: enable Steam Big Picture, set KDE's display scaling, and
use the on-screen keyboard. A dedicated handheld image is **not** provided at
1.0.

## Vulkan diagnostics

```bash
vulkaninfo --summary
aureon gaming vulkan
```

A healthy system lists your GPU and one ICD: `radv` (AMD), `intel_icd` (Intel),
or `nvidia_icd` (NVIDIA). If only `lavapipe` appears, the real driver is missing
or masked.

Check the graphics stack:

```bash
glxinfo -B                 # OpenGL renderer
vulkaninfo --summary       # Vulkan devices
lspci -nnk | grep -A3 VGA  # kernel driver in use
```

## Controllers

Steam Input handles most controllers. For non-Steam games, install
`antimicrox` or use SDL's built-in mapping. Bluetooth controllers pair through
**System Settings → Bluetooth**; the `bluez` and `bluedevil` packages are
installed.

## NVIDIA

See [nvidia.md](nvidia.md). In short:

```bash
aureon drivers nvidia     # prompts for the license, then installs
sudo reboot
```

## Anti-cheat and unsupported titles

Aureon does not bypass anti-cheat. Titles whose anti-cheat does not support
Linux/Proton will not run. Do not expect every Windows game to work; check
ProtonDB before buying.

## Reporting a gaming problem

Include:

```bash
aureon doctor
aureon gaming status
vulkaninfo --summary
uname -a
```

and the game name, Proton version, and launch options. Never paste account
tokens or full Steam logs containing personal paths without redacting them.
