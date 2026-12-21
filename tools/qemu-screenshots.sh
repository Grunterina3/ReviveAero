#!/bin/sh
# Boot an ISO in QEMU and save a screenshot every few seconds.
# Draft from phase 1; phase 6 adds stage detection and keyboard driving.
#
#   tools/qemu-screenshots.sh reviveaero.iso bios|uefi OUTDIR [SECONDS]
set -eu
ISO=$1; FW=$2; OUT=$3; DURATION=${4:-420}; EVERY=${EVERY:-8}
mkdir -p "$OUT"
SOCK=$(mktemp -u /tmp/qmp.XXXXXX)

FWARGS=""
if [ "$FW" = uefi ]; then
    cp /usr/share/OVMF/OVMF_VARS_4M.fd /tmp/vars.fd
    FWARGS="-drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,file=/tmp/vars.fd"
fi
ACCEL="-accel tcg"; [ -w /dev/kvm ] && ACCEL="-accel kvm -cpu host"

# shellcheck disable=SC2086
qemu-system-x86_64 $ACCEL -m 4096 -smp 2 $FWARGS \
    -cdrom "$ISO" -boot d \
    -device virtio-vga -display none \
    -audiodev none,id=snd0 -device intel-hda -device hda-output,audiodev=snd0 \
    -qmp unix:"$SOCK",server,nowait &
QPID=$!
sleep 2

python3 - "$SOCK" "$OUT" "$DURATION" "$EVERY" <<'EOF'
import json, socket, sys, time
sock, out, duration, every = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
s = socket.socket(socket.AF_UNIX); s.connect(sock); f = s.makefile("rw")
def cmd(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a} if a else {"execute": c}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
json.loads(f.readline()); cmd("qmp_capabilities")
t0 = time.time(); n = 0
while time.time() - t0 < duration:
    cmd("screendump", filename=f"{out}/shot-{n:03d}.ppm"); n += 1
    time.sleep(every)
cmd("quit")
EOF
wait $QPID || true
for p in "$OUT"/*.ppm; do convert "$p" "${p%.ppm}.png" && rm "$p"; done
ls "$OUT" | wc -l
