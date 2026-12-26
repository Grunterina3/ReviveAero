#!/usr/bin/env python3
"""Boot the live ISO in QEMU and photograph every stage. GPL-3.0-or-later.

usage: boot-test.py ISO bios|uefi OUTDIR
Drives the VM over QMP (keys, mouse, screenshots) and runs commands inside it
through the QEMU guest agent that the live image ships. With DEBS=disc.img in
the environment, the packages on that disc are installed into the running live
system first and a fresh session is started (quick look at theme changes).
"""
import base64, json, os, pathlib, socket, subprocess, sys, tempfile, time

iso, fw, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
tmp = tempfile.mkdtemp()
W, H = 1600, 900
cmd = ["qemu-system-x86_64", "-m", "6144", "-smp", "4", "-cdrom", iso, "-boot", "d", "-display", "none",
       "-device", f"virtio-vga,xres={W},yres={H}", "-usb", "-device", "usb-tablet",
       "-qmp", f"unix:{tmp}/qmp,server,nowait", "-device", "virtio-serial",
       "-chardev", f"socket,path={tmp}/ga,server=on,wait=off,id=ga",
       "-device", "virtserialport,chardev=ga,name=org.qemu.guest_agent.0",
       "-nic", "user,model=virtio-net-pci", "-serial", f"file:{out}/serial.log"]
if os.path.exists("/dev/kvm"):
    cmd += ["-accel", "kvm", "-cpu", "host"]
DEBS = os.environ.get("DEBS")
if DEBS:
    cmd += ["-drive", f"file={DEBS},format=raw,if=virtio,readonly=on"]
if fw == "uefi":
    cmd += ["-bios", "/usr/share/ovmf/OVMF.fd"]
vm = subprocess.Popen(cmd)
time.sleep(1.5)
q = socket.socket(socket.AF_UNIX); q.connect(f"{tmp}/qmp"); qf = q.makefile("rw")
t0 = time.time()


def qmp(c, **a):
    qf.write(json.dumps({"execute": c, "arguments": a}) + "\n"); qf.flush()
    while True:
        r = json.loads(qf.readline())
        if "return" in r or "error" in r:
            return r


qf.readline(); qmp("qmp_capabilities")
from PIL import Image


def shot(name):
    p = f"{tmp}/s.ppm"
    qmp("screendump", filename=p); time.sleep(0.4)
    im = Image.open(p).convert("RGB"); im.save(out / f"{name}.jpg", quality=92)
    print(f"{time.time()-t0:6.1f}s {name} {im.size}", flush=True)
    return im


def key(*ks):
    qmp("send-key", keys=[{"type": "qcode", "data": k} for k in ks]); time.sleep(0.25)


def move(x, y):
    qmp("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / W)}},
                                    {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / H)}}])
    time.sleep(0.25)


def click(x, y, button="left", n=1):
    move(x, y)
    for _ in range(n):
        for down in (True, False):
            qmp("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": button}}]); time.sleep(0.06)
    time.sleep(0.3)


class Agent:
    def __init__(self):
        self.s = None

    def _call(self, c, timeout=10, **a):
        s = socket.socket(socket.AF_UNIX); s.settimeout(timeout); s.connect(f"{tmp}/ga")
        s.sendall((json.dumps({"execute": c, "arguments": a}) + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            buf += s.recv(65536)
        s.close()
        return json.loads(buf.splitlines()[-1])

    def wait(self, limit):
        end = time.time() + limit
        while time.time() < end:
            try:
                if "return" in self._call("guest-ping", timeout=3):
                    return True
            except OSError:
                pass
            time.sleep(2)
        return False

    def sh(self, script, user=False, wait=True, limit=60):
        if user:   # run inside the live user's Plasma session
            script = ("export XDG_RUNTIME_DIR=/run/user/$(id -u aero) WAYLAND_DISPLAY=wayland-0 DISPLAY=:0 "
                      "XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 QT_QPA_PLATFORM=wayland HOME=/home/aero "
                      "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u aero)/bus; cd /home/aero; "
                      "eval $(tr '\\0' '\\n' < /proc/$(pgrep -u aero -x plasmashell | head -1)/environ | grep -E '^(QT_STYLE|XDG_CONFIG_DIRS|XDG_DATA_DIRS|XAUTHORITY|WAYLAND_DISPLAY)=' | sed 's/^/export /'); "
                      f"setpriv --reuid aero --regid $(id -g aero) --init-groups sh -c '{script}'")
        r = self._call("guest-exec", path="/bin/sh", arg=["-c", script], **{"capture-output": True})
        if "error" in r:
            return str(r)
        pid = r["return"]["pid"]
        end = time.time() + limit
        while wait and time.time() < end:
            st = self._call("guest-exec-status", pid=pid)["return"]
            if st["exited"]:
                return "".join(base64.b64decode(st.get(k, "")).decode(errors="replace") for k in ("out-data", "err-data"))
            time.sleep(0.5)
        return ""


ga = Agent()
time.sleep(5 if fw == "bios" else 9)
shot("01-boot-menu")
key("ret")
for i in range(6):
    time.sleep(2.5); shot(f"02-splash-{i}")
up = ga.wait(180)
print("guest agent:", up, flush=True)
for _ in range(60):
    if up and ga.sh("pgrep -u aero -x plasmashell").strip():
        break
    time.sleep(2)
time.sleep(25)
if up and DEBS:
    log = ga.sh("mkdir -p /mnt/d; mount /dev/vda /mnt/d; apt-get update -q 2>&1 | tail -3; "
                "DEBIAN_FRONTEND=noninteractive apt-get install -y -q --reinstall --no-install-recommends "
                "-o Dpkg::Options::=--force-confnew $(ls /mnt/d/*.deb) 2>&1 | tail -60", limit=600)
    log += ga.sh("echo ---PLYMOUTH; plymouth-set-default-theme; ls -l /usr/share/plymouth/themes/ /etc/alternatives/default.plymouth; cat /etc/plymouth/plymouthd.conf; "
                 "find /usr/lib -path '*plymouth*' -name '*.so' | xargs dpkg -S; lsinitramfs /boot/initrd.img-* | grep -i plymouth; sed -n 1,200p /usr/share/initramfs-tools/hooks/plymouth", limit=120)
    (out / "install.txt").write_text(log)
    ga.sh("systemctl stop sddm; pkill -u aero; sleep 2; cd /home/aero && rm -rf .config .cache .local/share/kscreen .local/share/plasma* .local/share/k* .local/state; systemctl start sddm")
    for _ in range(60):
        time.sleep(2)
        if ga.sh("pgrep -u aero -x plasmashell").strip():
            break
    time.sleep(30)
shot("03-first-desktop")
if up:
    (out / "log.txt").write_text(ga.sh(
        "journalctl -b --no-pager -p warning | tail -150; echo ---; journalctl -b --no-pager | grep -iE 'plasmashell|kwin|qml|sddm|aurorae|kvantum|reviveaero' | tail -300; "
        "echo ---; systemctl --failed --no-pager; echo ---; cat /home/aero/.config/kwinrc /home/aero/.config/kdeglobals /home/aero/.config/Kvantum/kvantum.kvconfig /home/aero/.config/plasma-org.kde.plasma.desktop-appletsrc", limit=60))
    ga.sh("pkill -f reviveaero-welcome")
    ga.sh("(kwriteconfig6 --file kwinrc --group Compositing --key LatencyPolicy Low; reviveaero-effects on) >/dev/null 2>&1", user=True)
    time.sleep(6)
    (out / "kwin.txt").write_text(ga.sh("dbus-send --session --print-reply --dest=org.kde.KWin /Effects org.freedesktop.DBus.Properties.Get string:org.kde.kwin.Effects string:loadedEffects; "
        "for e in blur contrast; do dbus-send --session --print-reply --dest=org.kde.KWin /Effects org.kde.kwin.Effects.isEffectSupported string:$e; dbus-send --session --print-reply --dest=org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect string:$e; done; "
        "dbus-send --session --print-reply --dest=org.kde.KWin /KWin org.kde.KWin.supportInformation; cat ~/.config/kwinrc; ls ~/.local/share/kactivitymanagerd/resources; reviveaero-effects status", user=True))
    time.sleep(3); shot("04-desktop-full-glass")
    click(24, H - 20); time.sleep(4); shot("05-start-menu")
    move(330, H - 300); time.sleep(1.5); shot("05b-start-menu-hover")
    click(80, H - 125); time.sleep(3); shot("05c-all-programs")
    for k in "kat": key(k)
    time.sleep(3); shot("05d-search"); key("esc"); key("esc"); time.sleep(1)
    ga.sh("dolphin /usr/share/wallpapers >/dev/null 2>&1 &", user=True, wait=False); time.sleep(10); shot("06-files")
    ga.sh("systemsettings kcm_colors >/dev/null 2>&1 &", user=True, wait=False); time.sleep(12); shot("07-settings")
    ga.sh("konsole >/dev/null 2>&1 &", user=True, wait=False); time.sleep(8)
    ga.sh("kate >/dev/null 2>&1 &", user=True, wait=False); time.sleep(8); shot("08-windows")
    move(230, H - 20); time.sleep(3); shot("09-taskbar-hover")
    ga.sh("pkill kate; pkill konsole; pkill systemsettings; pkill dolphin"); time.sleep(3)
    click(800, 420, "right"); time.sleep(3); shot("10-context-menu"); key("esc")
    ga.sh("reviveaero-welcome >/dev/null 2>&1 &", user=True, wait=False); time.sleep(9); shot("11-welcome")
    ga.sh("pkill -f reviveaero-welcome")
    ga.sh("WAYLAND_DEBUG=1 reviveaero-install 2>&1 | grep -iE \"app_id|qml|warn|error\" | head -60 >/tmp/cal.txt &", user=True, wait=False); time.sleep(20); shot("12-installer")
    (out / "cal.txt").write_text(ga.sh("cat /tmp/cal.txt")); ga.sh("pkill calamares"); time.sleep(2)
    extra = pathlib.Path(__file__).with_name("boot-test-extra.py")
    if extra.exists():
        exec(extra.read_text())
    ga.sh("loginctl lock-sessions"); time.sleep(6); shot("13-lock-screen")
    ga.sh("rm -f /etc/sddm.conf.d/zz-reviveaero-live.conf; systemctl restart sddm"); time.sleep(12); shot("14-login")
    (out / "log2.txt").write_text(ga.sh("journalctl -b --no-pager | grep -iE 'plasmashell|kwin|qml|sddm|aurorae|kvantum|reviveaero|calamares|python3' | tail -400", limit=60))
qmp("quit"); vm.wait(timeout=20)
