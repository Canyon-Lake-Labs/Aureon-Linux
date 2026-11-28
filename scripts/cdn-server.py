#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
"""Minimal static origin for the Aureon CDN behind the Cloudflare tunnel.

Serves /apt (signed APT archive) and /iso (release images). It is intentionally
read-only and bound to localhost; Cloudflare terminates TLS.
"""
from __future__ import annotations

import http.server
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("AUREON_CDN_ROOT", "/mnt/cll-storage/aureon/cdn")).resolve()
PORT = int(os.environ.get("AUREON_CDN_PORT", "8088"))
LOG = ROOT / "access.log"


class _LimitedReader:
    """Read exactly *remaining* bytes then close the underlying file."""

    def __init__(self, fh, remaining):
        self.fh = fh
        self.remaining = remaining

    def read(self, amount=-1):
        if self.remaining <= 0:
            return b""
        if amount < 0 or amount > self.remaining:
            amount = self.remaining
        data = self.fh.read(amount)
        self.remaining -= len(data)
        return data

    def close(self):
        self.fh.close()


class Handler(http.server.SimpleHTTPRequestHandler):
    server_version = "AureonCDN/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        """Serve files, with byte range support for resumable ISO downloads."""
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            return super().send_head()
        try:
            size = os.path.getsize(path)
            fh = open(path, "rb")
        except OSError:
            return super().send_head()
        range_header = self.headers.get("Range", "")
        match = re.match(r"^bytes=(\d*)-(\d*)$", range_header.strip())
        if match:
            start_s, end_s = match.groups()
            if start_s:
                start = int(start_s)
                end = int(end_s) if end_s else size - 1
            else:
                # Suffix range: bytes=-N means the last N bytes.
                length = int(end_s) if end_s else 0
                start = max(0, size - length)
                end = size - 1
            if start >= size or start > end:
                fh.close()
                self.send_error(416, "Requested Range Not Satisfiable")
                return None
            end = min(end, size - 1)
            fh.seek(start)
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(end - start + 1))
            self.end_headers()
            return _LimitedReader(fh, end - start + 1)
        self.send_response(200)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(size))
        self.end_headers()
        return fh

    def end_headers(self):
        path = self.path.split("?", 1)[0].lower()
        if path.endswith((".iso", ".deb", ".gz", ".zst")):
            self.send_header("Cache-Control", "public, max-age=86400, immutable")
        elif path.endswith(("InRelease", "Release", "Release.gpg", "Packages")):
            self.send_header("Cache-Control", "public, max-age=300")
        else:
            self.send_header("Cache-Control", "public, max-age=600")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def log_message(self, fmt, *args):
        line = "%s - - [%s] %s\n" % (self.address_string(), self.log_date_time_string(), fmt % args)
        try:
            with LOG.open("a") as fh:
                fh.write(line)
        except OSError:
            pass


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    LOG.touch(exist_ok=True)
    os.chdir(ROOT)
    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as httpd:
        print(f"Aureon CDN serving {ROOT} on 127.0.0.1:{PORT}", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
