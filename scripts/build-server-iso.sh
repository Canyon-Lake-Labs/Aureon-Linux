#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Aureon Linux Server — host-side ISO build entry point.
#
# Reuses the aureon-builder image (build/Dockerfile.builder) and a disposable
# privileged container, exactly like build/build-iso.sh. The host needs only
# Docker or Podman. Output: <out>/aureon-server-<version>-<codename>-amd64.iso
#
# Environment:
#   AUREON_OUT_DIR    output directory       (default: <repo>/out)
#   AUREON_CACHE_DIR  apt/debootstrap cache  (default: <repo>/build/cache)
#   AUREON_MIRROR     Debian mirror
#   AUREON_GPG_PRIVATE_KEY  optional archive signing key (never written to the ISO)
set -Eeuo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../VERSION
source "$BASE/VERSION"

OUT="${AUREON_OUT_DIR:-$BASE/out}"
CACHE="${AUREON_CACHE_DIR:-$BASE/build/cache}"
MIRROR="${AUREON_MIRROR:-https://mirror.rackspace.com/debian}"

if command -v docker >/dev/null 2>&1; then RUNTIME=docker
elif command -v podman >/dev/null 2>&1; then RUNTIME=podman
else echo "error: docker or podman is required." >&2; exit 2; fi

mkdir -p "$OUT" "$CACHE/apt" "$CACHE/debootstrap"

echo "==> Aureon Linux Server ${AUREON_VERSION} (${AUREON_CODENAME})"
echo "    output: $OUT"

echo "==> Building build container"
"$RUNTIME" build \
    --build-arg "DEBIAN_MIRROR=${MIRROR}" \
    -t "aureon-builder:${AUREON_VERSION}" \
    -f "$BASE/build/Dockerfile.builder" "$BASE/build"

TTY_ARGS=()
if [[ -t 0 ]]; then TTY_ARGS=(-it); fi

# --privileged is needed for chroot/bind mounts in the disposable container only.
"$RUNTIME" run --rm "${TTY_ARGS[@]}" --privileged \
    --hostname aureon-builder \
    -e "AUREON_MIRROR=${MIRROR}" \
    -e AUREON_GPG_PRIVATE_KEY \
    -v "$BASE":/src:ro \
    -v "$OUT":/out \
    -v "$CACHE":/cache \
    "aureon-builder:${AUREON_VERSION}" \
    /src/scripts/build-server-inner.sh

echo
echo "==> Build complete"
ls -lh "$OUT"/aureon-server-*.iso "$OUT"/aureon-server-*.sha256 2>/dev/null || true
