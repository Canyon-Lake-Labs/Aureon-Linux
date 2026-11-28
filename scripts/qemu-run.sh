#!/bin/bash
# SPDX-License-Identifier: LicenseRef-CLL-2.0
# Copyright (c) 2026 Canyon Lake Labs
# Boot an Aureon ISO under QEMU/KVM and capture a screenshot.
# Runs inside the aureon-qemu container (see qemu-smoke-test.sh).
set -Eeuo pipefail

ISO="${1:?usage: qemu-run.sh ISO OUTDIR}"
OUT="${2:?usage: qemu-run.sh ISO OUTDIR}"
mkdir -p "$OUT"
rm -f "$OUT"/serial.log "$OUT"/monitor.sock "$OUT"/live-screen.ppm "$OUT"/live-screen.png

ACCEL="tcg"
CPU="max"
if [[ -e /dev/kvm ]]; then
    ACCEL="kvm"
    CPU="host"
fi

# OVMF firmware (UEFI). Fall back to BIOS if unavailable.
OVMF_CODE=""
for c in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd \
         /usr/share/OVMF/OVMF_CODE_4M.ms.fd; do
    [[ -f "$c" ]] && { OVMF_CODE="$c"; break; }
done

VARS_ARGS=()
if [[ -n "$OVMF_CODE" ]]; then
    cp /usr/share/OVMF/OVMF_VARS_4M.fd "$OUT/OVMF_VARS.fd" 2>/dev/null || \
        cp /usr/share/OVMF/OVMF_VARS.fd "$OUT/OVMF_VARS.fd"
    VARS_ARGS=(-drive "if=pflash,format=raw,unit=0,readonly=on,file=$OVMF_CODE"
               -drive "if=pflash,format=raw,unit=1,file=$OUT/OVMF_VARS.fd")
    echo "Firmware: UEFI ($OVMF_CODE)"
else
    echo "Firmware: BIOS (OVMF not found)"
fi

echo "Acceleration: $ACCEL"
qemu-system-x86_64 \
    -machine pc,accel="$ACCEL" \
    -cpu "$CPU" \
    -m 4096 -smp 2 \
    "${VARS_ARGS[@]}" \
    -drive file="$ISO",media=cdrom,readonly=on,if=ide \
    -boot d \
    -device VGA,edid=on,xres=1600,yres=900 \
    -vnc 127.0.0.1:1 \
    -monitor unix:"$OUT/monitor.sock",server,nowait \
    -serial file:"$OUT/serial.log" \
    -netdev user,id=n0 -device e1000,netdev=n0 \
    -no-reboot \
    >"$OUT/qemu.log" 2>&1 &
QPID=$!
echo "$QPID" > "$OUT/qemu.pid"

monitor() {
    printf '%s\n' "$1" | socat - UNIX-CONNECT:"$OUT/monitor.sock" >/dev/null 2>&1 || true
}

cleanup() {
    kill "$QPID" 2>/dev/null || true
    wait "$QPID" 2>/dev/null || true
}
trap cleanup EXIT

READY=0
DEADLINE=$((SECONDS + 420))
while (( SECONDS < DEADLINE )); do
    if ! kill -0 "$QPID" 2>/dev/null; then
        echo "QEMU exited early"
        break
    fi
    if [[ -f "$OUT/serial.log" ]]; then
        if grep -qE "Reached target graphical.target|Startup finished|Reached target multi-user.target" \
             "$OUT/serial.log" 2>/dev/null; then
            READY=1
            break
        fi
    fi
    sleep 5
done

# Give Plasma/SDDM time to paint even if the serial marker was suppressed.
if (( READY == 0 )); then
    echo "No serial marker; waiting for the desktop to settle."
    sleep 180
else
    echo "Graphical target reached; waiting 25s for the desktop to paint."
    sleep 25
fi

monitor "screendump $OUT/live-screen.ppm"
sleep 3
monitor "info status" || true
monitor "quit"
sleep 2
cleanup
trap - EXIT

echo
echo "==> Serial log (tail)"
tail -40 "$OUT/serial.log" 2>/dev/null || true

echo
echo "==> Screenshot analysis"
python3 - "$OUT/live-screen.ppm" "$OUT/live-screen.png" <<'PY'
import sys
from PIL import Image, ImageStat
src, dst = sys.argv[1], sys.argv[2]
try:
    img = Image.open(src).convert("RGB")
except Exception as exc:
    print(f"FAIL: could not read screenshot: {exc}")
    raise SystemExit(2)
img.save(dst)
stat = ImageStat.Stat(img)
mean = sum(stat.mean) / 3
std = sum(stat.stddev) / 3
# Count teal/cyan UI accents and any bright desktop content.
px = img.resize((320, 180)).load()
teal = bright = 0
for y in range(180):
    for x in range(320):
        r, g, b = px[x, y]
        if g > 110 and b > 100 and r < 110 and (g - r) > 35:
            teal += 1
        if (r + g + b) / 3 > 70:
            bright += 1
print(f"screenshot: {img.size[0]}x{img.size[1]}  mean={mean:.1f} std={std:.1f} "
      f"bright_px={bright} teal_px={teal}")
if mean < 6 or bright < 200:
    print("FAIL: screen appears black or blank")
    raise SystemExit(2)
if teal < 40:
    print("WARN: few teal accent pixels; inspect the screenshot")
print("PASS: live screen rendered a non-blank desktop")
PY

echo
echo "Artifacts: $OUT/live-screen.png, $OUT/serial.log, $OUT/qemu.log"
