#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Host-side QEMU/KVM smoke test for an Aureon ISO.
#   ./scripts/qemu-smoke-test.sh out/aureon-linux-1.0-cascade-amd64.iso [OUTDIR]
set -Eeuo pipefail

ISO="${1:?usage: qemu-smoke-test.sh ISO [OUTDIR]}"
ISO=$(realpath "$ISO")
OUT="${2:-$(dirname "$ISO")/qemu-test}"
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

mkdir -p "$OUT"

if ! command -v docker >/dev/null 2>&1; then
    echo "error: docker is required for the QEMU smoke test" >&2
    exit 2
fi

echo "==> Building QEMU test container"
docker build -t aureon-qemu:test -f "$HERE/Dockerfile.qemu" "$HERE" >/dev/null

KVM_ARGS=()
if [[ -e /dev/kvm ]]; then KVM_ARGS=(--device /dev/kvm); fi

echo "==> Booting $ISO"
docker run --rm "${KVM_ARGS[@]}" \
    -v "$ISO":/iso/aureon.iso:ro \
    -v "$OUT":/out \
    -v "$HERE":/scripts:ro \
    aureon-qemu:test \
    /scripts/qemu-run.sh /iso/aureon.iso /out
