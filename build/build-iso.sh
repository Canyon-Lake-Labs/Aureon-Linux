#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Aureon Linux — host-side ISO build entry point.
#
# Builds inside a disposable, privileged Debian container so the host does not
# need root, debootstrap, or any distribution-specific tooling. Only Docker (or
# a Docker-compatible runtime) is required.
#
# Environment:
#   AUREON_OUT_DIR       output directory          (default: <repo>/out)
#   AUREON_CACHE_DIR     apt/debootstrap cache     (default: <repo>/build/cache)
#   AUREON_SOFTWARE_DIR  path to the software repo (default: ../software)
#   AUREON_MIRROR        Debian mirror             (default: osuosl)
#   AUREON_KEEP_WORK     set to 1 to keep /work inside the container (debug)
set -Eeuo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../VERSION
source "$BASE/VERSION"

SOFTWARE="${AUREON_SOFTWARE_DIR:-$(cd "$BASE/../software" 2>/dev/null && pwd || true)}"
OUT="${AUREON_OUT_DIR:-$BASE/out}"
CACHE="${AUREON_CACHE_DIR:-$BASE/build/cache}"
MIRROR="${AUREON_MIRROR:-https://mirror.rackspace.com/debian}"

if [[ -z "${SOFTWARE}" || ! -d "${SOFTWARE}" ]]; then
    echo "error: software repository not found." >&2
    echo "       clone https://github.com/Canyon-Lake-Labs/software next to Aureon Linux," >&2
    echo "       or set AUREON_SOFTWARE_DIR." >&2
    exit 2
fi

mkdir -p "$OUT" "$CACHE/apt" "$CACHE/debootstrap"

if command -v docker >/dev/null 2>&1; then
    RUNTIME=docker
elif command -v podman >/dev/null 2>&1; then
    RUNTIME=podman
else
    echo "error: docker or podman is required." >&2
    exit 2
fi

echo "==> Aureon Linux ${AUREON_VERSION} (${AUREON_CODENAME})"
echo "    Aureon Linux:   $BASE"
echo "    software: $SOFTWARE"
echo "    output:   $OUT"
echo "    mirror:   $MIRROR"

echo "==> Building build container"
"$RUNTIME" build \
    --build-arg "DEBIAN_MIRROR=${MIRROR}" \
    -t "aureon-builder:${AUREON_BUILD_TAG:-$AUREON_VERSION}" \
    -f "$BASE/build/Dockerfile.builder" "$BASE/build"

# --privileged is required for loop mounts, chroot, and mknod inside the
# disposable build container. It is not used by the resulting ISO.
TTY_ARGS=()
if [[ -t 0 ]]; then TTY_ARGS=(-it); fi

"$RUNTIME" run --rm "${TTY_ARGS[@]}" --privileged \
    --hostname aureon-builder \
    -e "AUREON_MIRROR=${MIRROR}" \
    -e "AUREON_KEEP_WORK=${AUREON_KEEP_WORK:-0}" \
    -e AUREON_GPG_PRIVATE_KEY \
    -v "$BASE":/src:ro \
    -v "$SOFTWARE":/software:ro \
    -v "$OUT":/out \
    -v "$CACHE":/cache \
    "aureon-builder:${AUREON_BUILD_TAG:-$AUREON_VERSION}" \
    /src/scripts/build-iso-inner.sh

echo
echo "==> Build complete"
ls -lh "$OUT"/*.iso "$OUT"/*.sha256 2>/dev/null || true
