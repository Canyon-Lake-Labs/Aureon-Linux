# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Unit tests for the pure logic in aureon-server-install / aureon-server-update.
Run: python3 -m unittest tests/test_server_install.py -v   (no root, no disks)"""
import importlib.machinery
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    path = os.path.join(ROOT, "config/server/bin", name)
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


inst = load("aureon-server-install")
upd = load("aureon-server-update")

LSBLK = {"blockdevices": [
    {"name": "sda", "path": "/dev/sda", "type": "disk", "size": 100 * 1024 ** 3, "model": "SSD ", "rm": False, "ro": False,
     "children": [{"name": "sda1", "type": "part", "mountpoints": ["/"]}]},
    {"name": "sdb", "path": "/dev/sdb", "type": "disk", "size": 64 * 1024 ** 3, "model": "USB", "rm": True, "ro": False,
     "children": [{"name": "sdb1", "type": "part", "label": "AUREON_SERVER", "mountpoints": []}]},
    {"name": "nvme0n1", "path": "/dev/nvme0n1", "type": "disk", "size": 500 * 1024 ** 3, "model": "N", "rm": False, "ro": False},
    {"name": "sdc", "path": "/dev/sdc", "type": "disk", "size": 2 * 1024 ** 3, "rm": False, "ro": False},
    {"name": "sr0", "path": "/dev/sr0", "type": "rom", "size": 1024 ** 3},
    {"name": "sdd", "path": "/dev/sdd", "type": "disk", "size": 50 * 1024 ** 3, "rm": False, "ro": False,
     "children": [{"name": "sdd1", "type": "part", "mountpoints": ["/mnt/data"]}]},
]}


class Installer(unittest.TestCase):
    def test_validators(self):
        self.assertTrue(inst.valid_hostname("aureon-1"))
        for bad in ("", "-a", "a_b", "A", "a" * 64, "a.b"):
            self.assertFalse(inst.valid_hostname(bad), bad)
        self.assertTrue(inst.valid_username("alice"))
        for bad in ("root", "Alice", "1a", "a b", "x" * 33, ""):
            self.assertFalse(inst.valid_username(bad), bad)

    def test_ssh_key(self):
        self.assertTrue(inst.valid_ssh_key("ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIabc user@host"))
        self.assertFalse(inst.valid_ssh_key("ssh-ed25519"))
        self.assertFalse(inst.valid_ssh_key("ssh-ed25519 AAAA\nssh-rsa BBBB"))
        self.assertFalse(inst.valid_ssh_key("hello world"))

    def test_timezone(self):
        self.assertTrue(inst.valid_timezone("UTC", root="/usr/share/zoneinfo") or not os.path.isdir("/usr/share/zoneinfo"))
        self.assertFalse(inst.valid_timezone("../etc/passwd"))
        self.assertFalse(inst.valid_timezone("/etc/passwd"))

    def test_part_path(self):
        self.assertEqual(inst.part_path("/dev/sda", 2), "/dev/sda2")
        self.assertEqual(inst.part_path("/dev/nvme0n1", 2), "/dev/nvme0n1p2")
        self.assertEqual(inst.part_path("/dev/mmcblk0", 1), "/dev/mmcblk0p1")

    def test_disk_protection(self):
        disks = {d["path"]: d for d in inst.parse_lsblk(LSBLK)}
        self.assertNotIn("/dev/sr0", disks)
        why = lambda p, live=(): inst.protected_reason(disks[p], live)
        self.assertIn("running system", why("/dev/sda"))
        self.assertIn("live", why("/dev/sdb"))
        self.assertIn("live medium", why("/dev/nvme0n1", {"/dev/nvme0n1"}))
        self.assertIn("smaller", why("/dev/sdc"))
        self.assertIn("mounted", why("/dev/sdd"))
        self.assertIsNone(why("/dev/nvme0n1"))

    def test_plan_uefi_bios(self):
        s, lay = inst.partition_plan("/dev/nvme0n1", True)
        self.assertIn(inst.ESP_GUID, s)
        self.assertEqual(lay, {"esp": "/dev/nvme0n1p1", "root": "/dev/nvme0n1p2"})
        s, lay = inst.partition_plan("/dev/sda", False)
        self.assertIn(inst.BIOS_GUID, s)
        self.assertNotIn(inst.ESP_GUID, s)
        self.assertEqual(lay["root"], "/dev/sda2")

    def test_plan_home_and_boot(self):
        s, lay = inst.partition_plan("/dev/sda", True, root_gib=20)
        self.assertEqual(lay["home"], "/dev/sda3")
        self.assertIn("size=20GiB", s)
        s, lay = inst.partition_plan("/dev/sda", False, boot=True)
        self.assertEqual((lay["boot"], lay["root"]), ("/dev/sda2", "/dev/sda3"))

    def test_fstab_crypttab(self):
        t = inst.make_fstab([("UUID=x", "/", "ext4", "errors=remount-ro", 1)])
        self.assertIn("UUID=x\t/\text4\terrors=remount-ro\t0\t1", t)
        self.assertEqual(inst.make_crypttab("r", "u"), "r UUID=u none luks,discard\n")

    def test_refuses_without_root_or_tty(self):
        if os.geteuid() != 0:
            self.assertEqual(inst.main(), 2)


class Updater(unittest.TestCase):
    def test_sources_default(self):
        old = upd.SOURCES_FILE
        upd.SOURCES_FILE = "/nonexistent"
        try:
            names = [n for n, _ in upd.configured_sources()]
        finally:
            upd.SOURCES_FILE = old
        self.assertEqual(names, ["github-pages", "canyon-lake-cdn", "jsdelivr"])

    def test_requires_root_for_apply(self):
        if os.geteuid() != 0:
            self.assertEqual(upd.main(["--apply"]), 2)

    def test_security_only_needs_apply(self):
        with self.assertRaises(SystemExit):
            upd.main(["--security-only"])


if __name__ == "__main__":
    unittest.main()
