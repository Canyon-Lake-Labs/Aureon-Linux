# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Source-of-truth definitions for the Delfino theme catalog.

generate.py turns these into theme.json, colour schemes, wallpapers,
previews and sound themes. All artwork is original Aureon work.
"""

# Palette keys: win (window bg), view (content bg), text, dim (inactive text),
# accent (selection/focus), accent_text, btn (button bg), panel (taskbar bg),
# panel2 (wallpaper gradient end), dark (bool).
THEMES = {
    "xp": dict(
        name="Aureon Luna", family="windows", order=10, resource="low",
        description="Classic bright-blue desktop: a tall bottom taskbar, a green Start "
                    "button on the left, text task buttons and a left-side title-bar "
                    "icon layout. Blue, Silver and Olive variants.",
        launcher="kicker", alignment="left", position="bottom",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="Normal",
                        left="M", right="IAX"),
        plasma_style="breeze-light", icons=["Aureon", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.5, single_click=False, blur=False, translucent=False, floating=False,
        panel_height=2.9, task_text=True, tray_extra="compact",
        default_variant="blue",
        variants=dict(
            blue=dict(name="Blue", win=(236, 233, 216), view=(255, 255, 255), text=(0, 0, 0),
                      dim=(110, 110, 110), accent=(49, 106, 197), accent_text=(255, 255, 255),
                      btn=(236, 233, 216), panel=(36, 94, 220), panel2=(30, 120, 255),
                      sky=((58, 110, 210), (150, 200, 250)), ground=((70, 150, 40), (40, 110, 30)),
                      start=(60, 160, 60), dark=False),
            silver=dict(name="Silver", win=(238, 238, 244), view=(255, 255, 255), text=(0, 0, 0),
                        dim=(110, 110, 120), accent=(120, 130, 160), accent_text=(255, 255, 255),
                        btn=(238, 238, 244), panel=(150, 155, 180), panel2=(190, 195, 215),
                        sky=((140, 150, 190), (220, 225, 240)), ground=((110, 140, 110), (80, 110, 90)),
                        start=(60, 160, 60), dark=False),
            olive=dict(name="Olive", win=(236, 233, 216), view=(255, 255, 255), text=(0, 0, 0),
                       dim=(110, 110, 100), accent=(130, 150, 80), accent_text=(255, 255, 255),
                       btn=(236, 233, 216), panel=(120, 140, 70), panel2=(170, 185, 110),
                       sky=((110, 140, 80), (200, 215, 150)), ground=((120, 150, 50), (80, 110, 40)),
                       start=(60, 160, 60), dark=False)),
    ),
    "7": dict(
        name="Aureon Aero", family="windows", order=20, resource="medium",
        description="Glassy translucent taskbar with large icon-only task buttons, a "
                    "round Start orb on the left, blurred window backgrounds and a "
                    "show-desktop sliver at the right. The default Delfino experience.",
        launcher="kickoff", alignment="left", position="bottom",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="Normal",
                        left="", right="IAX"),
        plasma_style="breeze-dark", icons=["Aureon", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.8, single_click=False, blur=True, translucent=True, floating=False,
        panel_height=2.8, task_text=False, tray_extra="full",
        default_variant="aero",
        variants=dict(
            aero=dict(name="Aero", win=(214, 224, 238), view=(255, 255, 255), text=(20, 24, 32),
                      dim=(100, 110, 125), accent=(51, 153, 255), accent_text=(255, 255, 255),
                      btn=(228, 235, 245), panel=(40, 80, 120), panel2=(90, 170, 230),
                      sky=((20, 90, 160), (120, 210, 240)), ground=((20, 120, 90), (10, 70, 60)),
                      start=(40, 140, 230), dark=False)),
    ),
    "10": dict(
        name="Aureon Metro", family="windows", order=30, resource="low",
        description="Flat, square design: dark taskbar with a search-style launcher, "
                    "flat Start menu, no blur and minimal animation. Accent-coloured "
                    "title bars and squared controls.",
        launcher="kickoff", alignment="left", position="bottom",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="None",
                        left="", right="IAX"),
        plasma_style="breeze-dark", icons=["Aureon", "breeze-dark", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.4, single_click=False, blur=False, translucent=False, floating=False,
        panel_height=2.5, task_text=False, tray_extra="full",
        default_variant="dark",
        variants=dict(
            dark=dict(name="Dark", win=(32, 32, 32), view=(24, 24, 24), text=(240, 240, 240),
                      dim=(150, 150, 150), accent=(0, 120, 215), accent_text=(255, 255, 255),
                      btn=(51, 51, 51), panel=(20, 20, 20), panel2=(40, 90, 150),
                      sky=((10, 40, 90), (0, 120, 215)), ground=((0, 60, 120), (0, 30, 70)),
                      start=(0, 120, 215), dark=True)),
    ),
    "11": dict(
        name="Aureon Fluent", family="windows", order=40, resource="medium",
        description="Rounded, softly translucent design with a floating taskbar. "
                    "Icons and the Start button are centred by default; a "
                    "left-aligned option is provided.",
        launcher="kickoff", alignment="center", position="bottom",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="None",
                        left="", right="IAX"),
        plasma_style="breeze-light", icons=["Aureon", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.8, single_click=False, blur=True, translucent=True, floating=True,
        panel_height=2.6, task_text=False, tray_extra="full",
        default_variant="center",
        variants=dict(
            center=dict(name="Centered", align="center", win=(243, 243, 243), view=(255, 255, 255),
                        text=(26, 26, 26), dim=(110, 110, 110), accent=(0, 103, 192),
                        accent_text=(255, 255, 255), btn=(251, 251, 251), panel=(238, 240, 246),
                        panel2=(160, 190, 240), sky=((120, 150, 235), (225, 200, 250)),
                        ground=((70, 90, 200), (40, 50, 140)), start=(0, 103, 192), dark=False),
            left=dict(name="Left aligned", align="left", win=(243, 243, 243), view=(255, 255, 255),
                      text=(26, 26, 26), dim=(110, 110, 110), accent=(0, 103, 192),
                      accent_text=(255, 255, 255), btn=(251, 251, 251), panel=(238, 240, 246),
                      panel2=(160, 190, 240), sky=((120, 150, 235), (225, 200, 250)),
                      ground=((70, 90, 200), (40, 50, 140)), start=(0, 103, 192), dark=False),
            dark=dict(name="Dark centered", align="center", win=(32, 32, 32), view=(28, 28, 28),
                      text=(245, 245, 245), dim=(150, 150, 150), accent=(96, 165, 250),
                      accent_text=(10, 10, 10), btn=(45, 45, 45), panel=(30, 32, 40),
                      panel2=(40, 50, 110), sky=((20, 24, 70), (110, 70, 190)),
                      ground=((30, 30, 90), (15, 15, 50)), start=(96, 165, 250), dark=True)),
    ),
    "ubuntu": dict(
        name="Aureon Ubuntu", family="ubuntu", order=50, resource="medium",
        description="GNOME-inspired workflow: a top bar with an Activities launcher, "
                    "centred clock and system tray, plus a bottom dock of pinned "
                    "applications. Dark, warm-purple palette.",
        launcher="kickerdash", alignment="center", position="top",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="None",
                        left="", right="IAX"),
        plasma_style="breeze-dark", icons=["Aureon", "breeze-dark", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.7, single_click=False, blur=True, translucent=False, floating=True,
        panel_height=2.0, task_text=False, tray_extra="full",
        default_variant="dark",
        variants=dict(
            dark=dict(name="Dark", win=(48, 44, 52), view=(36, 33, 40), text=(240, 238, 242),
                      dim=(160, 155, 165), accent=(233, 120, 60), accent_text=(255, 255, 255),
                      btn=(64, 60, 70), panel=(30, 26, 34), panel2=(90, 40, 100),
                      sky=((70, 30, 90), (220, 110, 70)), ground=((60, 25, 70), (30, 12, 40)),
                      start=(233, 120, 60), dark=True)),
    ),
    "ubuntu-unity": dict(
        name="Aureon Unity", family="ubuntu", order=60, resource="medium",
        description="Vertical launcher bar pinned to the left edge, global menu in a "
                    "slim top bar and a full-screen dash for applications.",
        launcher="kickerdash", alignment="left", position="left",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="None",
                        left="", right="IAX"),
        plasma_style="breeze-dark", icons=["Aureon", "breeze-dark", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.7, single_click=False, blur=True, translucent=False, floating=False,
        panel_height=3.6, task_text=False, tray_extra="full",
        default_variant="dark",
        variants=dict(
            dark=dict(name="Dark", win=(52, 46, 56), view=(40, 36, 44), text=(240, 236, 240),
                      dim=(160, 152, 164), accent=(220, 100, 60), accent_text=(255, 255, 255),
                      btn=(68, 62, 74), panel=(40, 32, 44), panel2=(110, 50, 70),
                      sky=((90, 40, 80), (230, 120, 70)), ground=((70, 30, 70), (40, 16, 44)),
                      start=(220, 100, 60), dark=True)),
    ),
    "ubuntu-classic": dict(
        name="Aureon Classic", family="ubuntu", order=70, resource="low",
        description="Traditional two-panel desktop: top panel with Applications, "
                    "Places and System menus, clock and tray; bottom panel with a "
                    "window list and workspace switcher.",
        launcher="kicker", alignment="left", position="top",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="Normal",
                        left="", right="IAX"),
        plasma_style="breeze-light", icons=["Aureon", "breeze"],
        cursors=["Breeze_Snow", "breeze_cursors"], cursor_size=24,
        anim=0.3, single_click=False, blur=False, translucent=False, floating=False,
        panel_height=1.9, task_text=True, tray_extra="compact",
        default_variant="light",
        variants=dict(
            light=dict(name="Light", win=(240, 238, 232), view=(255, 255, 255), text=(40, 36, 32),
                       dim=(120, 114, 108), accent=(215, 110, 50), accent_text=(255, 255, 255),
                       btn=(232, 228, 220), panel=(214, 208, 198), panel2=(200, 150, 100),
                       sky=((140, 100, 70), (230, 190, 140)), ground=((90, 120, 60), (60, 90, 40)),
                       start=(215, 110, 50), dark=False)),
    ),
    "kde": dict(
        name="Aureon KDE", family="native", order=80, resource="low",
        description="Native Plasma fallback: the stock Plasma panel layout with the "
                    "Aureon colour scheme and wallpaper. Lowest risk; recommended if "
                    "another experience misbehaves.",
        launcher="kickoff", alignment="left", position="bottom",
        decoration=dict(library="org.kde.breeze", theme="Breeze", border="Normal",
                        left="M", right="IAX"),
        plasma_style="breeze", icons=["Aureon", "breeze"],
        cursors=["breeze_cursors", "Breeze_Snow"], cursor_size=24,
        anim=0.6, single_click=False, blur=False, translucent=False, floating=False,
        panel_height=2.6, task_text=False, tray_extra="full",
        default_variant="dark",
        variants=dict(
            dark=dict(name="Aureon Dark", win=(24, 36, 52), view=(14, 22, 34), text=(230, 237, 243),
                      dim=(143, 163, 184), accent=(56, 225, 255), accent_text=(5, 15, 25),
                      btn=(19, 29, 44), panel=(14, 22, 34), panel2=(21, 120, 116),
                      sky=((10, 30, 60), (30, 170, 190)), ground=((10, 50, 70), (5, 25, 40)),
                      start=(56, 225, 255), dark=True),
            light=dict(name="Aureon Light", win=(238, 242, 247), view=(255, 255, 255), text=(20, 30, 42),
                       dim=(100, 115, 130), accent=(0, 140, 170), accent_text=(255, 255, 255),
                       btn=(228, 234, 242), panel=(225, 232, 241), panel2=(120, 200, 215),
                       sky=((90, 160, 200), (220, 240, 245)), ground=((50, 130, 140), (30, 90, 100)),
                       start=(0, 140, 170), dark=False)),
    ),
}
