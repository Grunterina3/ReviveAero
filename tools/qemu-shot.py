#!/usr/bin/env python3
"""Boot an ISO in QEMU (BIOS or UEFI), wait, take a screenshot via QMP.
usage: qemu-shot.py ISO OUT.png [--uefi] [--wait SECONDS] [--keys KEY,KEY...] [--res WxH]"""
import json, os, socket, subprocess, sys, tempfile, time
iso, out = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
wait = float(args[args.index("--wait") + 1]) if "--wait" in args else 8
keys = args[args.index("--keys") + 1].split(",") if "--keys" in args else []
sock = tempfile.mktemp(prefix="qmp")
cmd = ["qemu-system-x86_64", "-m", "512", "-cdrom", iso, "-boot", "d", "-display", "none",
       "-device", "VGA,vgamem_mb=32", "-qmp", f"unix:{sock},server,nowait", "-no-reboot"]
if os.path.exists("/dev/kvm"):
    cmd += ["-accel", "kvm"]
if "--uefi" in args:
    cmd += ["-bios", "/usr/share/ovmf/OVMF.fd"]
q = subprocess.Popen(cmd)
for _ in range(50):
    if os.path.exists(sock): break
    time.sleep(0.1)
s = socket.socket(socket.AF_UNIX); s.connect(sock); f = s.makefile("rw")
def call(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); call("qmp_capabilities")
time.sleep(wait)
for k in keys:
    call("send-key", keys=[{"type": "qcode", "data": k}]); time.sleep(0.4)
ppm = out + ".ppm"
call("screendump", filename=ppm)
time.sleep(0.5)
call("quit"); q.wait(timeout=10)
from PIL import Image
Image.open(ppm).save(out); os.remove(ppm)
print("screenshot", out, Image.open(out).size)
