# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Plasma layout scripts (JavaScript) for each theme.

The theme manager prepends `var AUREON = {...};` (validated JSON, never
user-supplied text) and sends the script to plasmashell through
org.kde.PlasmaShell.evaluateScript.
"""

PRELUDE = r'''// Aureon Delfino layout script. AUREON is injected by aureon-theme-manager:
//   {launcher, icon, pinned[], alignment, panel_height, floating, translucent,
//    task_text, tray, places[]}
var plasma = getApiVersion(1);

function attempt(label, fn) {
    try { fn(); } catch (e) { print("aureon: " + label + " unsupported: " + e); }
}

function clearPanels() {
    panels().forEach(function (p) { p.remove(); });
}

function newPanel(loc, height) {
    var p = new Panel;
    p.location = loc;
    p.height = Math.round(gridUnit * height);
    p.hiding = "none";
    return p;
}

function addLauncher(panel, widgetId, withIcon) {
    var w = panel.addWidget(widgetId);
    w.currentConfigGroup = ["General"];
    if (withIcon && AUREON.icon) {
        w.writeConfig("icon", AUREON.icon);
        w.writeConfig("useCustomButtonImage", "true");
        w.writeConfig("customButtonImage", AUREON.icon);
    }
    return w;
}

function addTasks(panel, withText) {
    var t = panel.addWidget(withText ? "org.kde.plasma.taskmanager" : "org.kde.plasma.icontasks");
    t.currentConfigGroup = ["General"];
    if (AUREON.pinned && AUREON.pinned.length)
        t.writeConfig("launchers", AUREON.pinned.join(","));
    t.writeConfig("showOnlyCurrentDesktop", "false");
    t.writeConfig("iconOnly", withText ? "false" : "true");
    t.writeConfig("maxStripes", "1");
    return t;
}

function addTray(panel, mode) {
    var tray = panel.addWidget("org.kde.plasma.systemtray");
    tray.currentConfigGroup = ["General"];
    var items = ["org.kde.plasma.notifications", "org.kde.plasma.volume",
                 "org.kde.plasma.networkmanagement"];
    if (mode !== "compact")
        items = items.concat(["org.kde.plasma.bluetooth", "org.kde.plasma.battery",
                              "org.kde.plasma.mediacontroller"]);
    tray.writeConfig("extraItems", items.join(","));
    return tray;
}

function addClock(panel, withDate) {
    var c = panel.addWidget("org.kde.plasma.digitalclock");
    c.currentConfigGroup = ["Appearance"];
    c.writeConfig("showDate", withDate ? "true" : "false");
    return c;
}

function spacer(panel) { return panel.addWidget("org.kde.plasma.panelspacer"); }

function styleBar(panel) {
    attempt("floating", function () { panel.floating = !!AUREON.floating; });
    attempt("opacity", function () {
        panel.opacity = AUREON.translucent ? "translucent" : "adaptive";
    });
}

function quicklaunch(panel, urls) {
    var q = panel.addWidget("org.kde.plasma.quicklaunch");
    q.currentConfigGroup = ["General"];
    q.writeConfig("launcherUrls", urls.join(","));
    return q;
}

clearPanels();
'''

BODIES = {}

BODIES["xp"] = r'''
var bar = newPanel("bottom", AUREON.panel_height);
styleBar(bar);
addLauncher(bar, "org.kde.plasma.kicker", true);
addTasks(bar, true);
addTray(bar, "compact");
addClock(bar, false);
'''

BODIES["7"] = r'''
var bar = newPanel("bottom", AUREON.panel_height);
styleBar(bar);
addLauncher(bar, "org.kde.plasma.kickoff", true);
addTasks(bar, false);
addTray(bar, "full");
addClock(bar, true);
bar.addWidget("org.kde.plasma.showdesktop");
'''

BODIES["10"] = r'''
var bar = newPanel("bottom", AUREON.panel_height);
styleBar(bar);
addLauncher(bar, "org.kde.plasma.kickoff", true);
addTasks(bar, false);
addTray(bar, "full");
addClock(bar, true);
bar.addWidget("org.kde.plasma.showdesktop");
'''

BODIES["11"] = r'''
var bar = newPanel("bottom", AUREON.panel_height);
styleBar(bar);
if (AUREON.alignment === "center") spacer(bar);
addLauncher(bar, "org.kde.plasma.kickoff", true);
addTasks(bar, false);
if (AUREON.alignment === "center") spacer(bar);
addTray(bar, "full");
addClock(bar, true);
'''

BODIES["ubuntu"] = r'''
var top = newPanel("top", AUREON.panel_height);
attempt("opacity", function () { top.opacity = "opaque"; });
addLauncher(top, "org.kde.plasma.kickerdash", true);
spacer(top);
addClock(top, true);
spacer(top);
addTray(top, "full");

var dock = newPanel("bottom", 3.4);
styleBar(dock);
attempt("fit", function () { dock.lengthMode = "fit"; dock.alignment = "center"; });
addTasks(dock, false);
'''

BODIES["ubuntu-unity"] = r'''
var top = newPanel("top", 1.8);
attempt("opacity", function () { top.opacity = "opaque"; });
top.addWidget("org.kde.plasma.appmenu");
spacer(top);
addTray(top, "full");
addClock(top, false);

var side = newPanel("left", AUREON.panel_height);
attempt("opacity", function () { side.opacity = AUREON.translucent ? "translucent" : "opaque"; });
addLauncher(side, "org.kde.plasma.kickerdash", true);
addTasks(side, false);
'''

BODIES["ubuntu-classic"] = r'''
var top = newPanel("top", AUREON.panel_height);
addLauncher(top, "org.kde.plasma.kicker", true);
quicklaunch(top, AUREON.places);
quicklaunch(top, ["applications:systemsettings.desktop", "applications:org.kde.konsole.desktop"]);
spacer(top);
addTray(top, "compact");
addClock(top, true);

var bottom = newPanel("bottom", 1.9);
addTasks(bottom, true);
bottom.addWidget("org.kde.plasma.pager");
bottom.addWidget("org.kde.plasma.showdesktop");
'''

BODIES["kde"] = r'''
var bar = newPanel("bottom", AUREON.panel_height);
styleBar(bar);
bar.alignment = "left";
addLauncher(bar, "org.kde.plasma.kickoff", false);
addTasks(bar, false);
bar.addWidget("org.kde.plasma.marginsseparator");
addTray(bar, "full");
addClock(bar, true);
bar.addWidget("org.kde.plasma.showdesktop");
'''


def script(theme_id):
    return PRELUDE + BODIES[theme_id].lstrip("\n")
