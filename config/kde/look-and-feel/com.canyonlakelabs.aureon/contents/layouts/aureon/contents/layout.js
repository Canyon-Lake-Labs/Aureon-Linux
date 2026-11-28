// Aureon Linux default Plasma layout — Canyon Lake Labs.
// Applied on first login by the Aureon look-and-feel package. If Plasma
// rejects this script it falls back to its stock panel; it never blocks login.

var plasma = getApiVersion(1);

var layout = new Layout("org.kde.plasma.desktop.defaultPanel");
layout.title = "Aureon";

var panel = new Panel;
panel.location = "bottom";
panel.height = Math.round(gridUnit * 2.6);
panel.alignment = "center";
panel.hiding = "none";

panel.addWidget("org.kde.plasma.kickoff");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:systemsettings.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:firefox-esr.desktop",
    "applications:aureon-software.desktop"
].join(","));
tasks.writeConfig("showOnlyCurrentDesktop", "false");

panel.addWidget("org.kde.plasma.marginsseparator");

var tray = panel.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("extraItems", [
    "org.kde.plasma.notifications",
    "org.kde.plasma.volume",
    "org.kde.plasma.networkmanagement",
    "org.kde.plasma.bluetooth",
    "org.kde.plasma.battery",
    "org.kde.plasma.mediacontroller"
].join(","));

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");

panel.addWidget("org.kde.plasma.showdesktop");
