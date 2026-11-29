// Aureon Delfino layout script. AUREON is injected by aureon-theme-manager:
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
