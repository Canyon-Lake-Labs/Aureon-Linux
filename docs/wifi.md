# Wi-Fi and Ethernet in Aureon 1.3.1-beta2

The setup image now carries the full common Debian 13 firmware and networking
stack rather than a small hand-picked subset.

## Included

- `NetworkManager`, `wpasupplicant`, `iw`, `wireless-regdb`, `rfkill`,
  `ethtool`, `nm-connection-editor`
- VPN integration: OpenVPN, OpenConnect and VPNC
- The free `firmware-linux-free` base plus selected non-free firmware for Intel, Realtek, Atheros, Broadcom, MediaTek, Marvell, Cavium,
  NetXon, QLogic, Netronome, Myricom, Libertas, ZD1211, TI, ath9k-USB and
  Carl9170 firmware where Debian packages it
- `firmware-sof-signed` and the upstream-compatible Gemini Lake
  `community/sof-glk.ri` link to `sof-apl.ri`
- Bluetooth firmware and PipeWire Bluetooth support

The manifests do not include NVIDIA proprietary firmware/drivers, the
interactive `firmware-ipw2x00` Intel license package, or the network-downloading
`firmware-b43-installer`. Those remain explicit user choices.

## Check the machine

```bash
aureon network status
aureon network diagnose
```

`diagnose` reads the real NetworkManager state, device list, `rfkill`, `iw`
inventory, `wpa_supplicant` availability and kernel firmware errors. It does not
invent an interface or claim that absent hardware exists.

Useful lower-level checks:

```bash
nmcli general
nmcli device status
nmcli radio wifi
rfkill list
iw dev
iw reg get
sudo dmesg | grep -Ei 'iwlwifi|firmware|wpa'
```

## Repair a soft block

If `rfkill` shows **Soft blocked: yes**, run:

```bash
aureon network repair
```

or use **Network Manager → Diagnostics → Repair Wi-Fi**. The fixed
`/usr/libexec/aureon-helper` action runs only:

- `rfkill unblock wifi`
- `nmcli radio wifi on`

It does not change credentials, firewall rules, drivers or security settings.
A hard rfkill block is a physical switch/firmware setting and cannot be fixed by
software.

## The known Chromebook case

The reported `wlp0s12f0` state `20 (unavailable)` occurs after the driver and
firmware have loaded. The beta now guarantees that `wpasupplicant`, `iw`,
`rfkill`, `wireless-regdb` and the full firmware set are present, and gives a
clear repair/diagnostic path. It does **not** prove that a particular Chromebook
radio, regulatory domain, firmware revision and NetworkManager combination is
fixed. Physical testing is required.

If the interface is still unavailable after `aureon network repair`, collect:

```bash
aureon network diagnose
sudo dmesg | grep -Ei 'iwlwifi|firmware|rfkill'
sudo rfkill list
sudo nmcli device show wlp0s12f0
```

Do not disable AppArmor, Secure Boot or signature verification to work around a
radio problem.
