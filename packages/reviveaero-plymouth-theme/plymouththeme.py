#!/usr/bin/env python3
"""Build the ReviveAero Plymouth theme (script module).

usage: plymouththeme.py DESIGN_DIR OUTDIR    (writes OUTDIR/reviveaero/)

The splash: the deep-water backdrop, the ReviveAero orb with a pulsing aqua
halo, and a soft band of light sweeping across the orb's glass. The sweep is
pre-rendered into frames (Plymouth scripts can't mask images). Also handles
the disk-encryption password prompt and boot messages.
Needs: a C compiler, rsvg-convert, python3-pil.
"""
import io, os, pathlib, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter

DESIGN, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) / "reviveaero"
FRAMES = 48       # one sweep cycle; the script advances a frame every 3 refreshes (~3 s at 50 Hz)
SIZE = 320


def svg_png(path, w):
    return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(w), str(path)],
                                                capture_output=True, check=True).stdout)).convert("RGBA")


def sweep_frames():
    orb = svg_png(DESIGN / "logo/reviveaero-emblem.svg", SIZE)
    alpha = orb.getchannel("A")
    frames = []
    sweep_len = 32
    for k in range(FRAMES):
        f = orb.copy()
        if k < sweep_len:
            t = k / (sweep_len - 1)
            band = Image.new("L", (SIZE * 2, SIZE * 2), 0)
            d = ImageDraw.Draw(band)
            cx = int(-SIZE * 0.5 + t * SIZE * 2.0)
            for w, a in ((84, 70), (54, 130), (26, 215)):
                d.rectangle((cx - w, 0, cx + w, SIZE * 2), fill=a)
            band = band.filter(ImageFilter.GaussianBlur(14)).rotate(-28, resample=Image.BICUBIC)
            band = band.crop((SIZE // 2, SIZE // 2, SIZE // 2 + SIZE, SIZE // 2 + SIZE))
            band = ImageChops.multiply(band, alpha)
            white = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
            white.putalpha(band)
            f = Image.alpha_composite(f, white)
        frames.append(f)
    return frames


def glow():
    g = Image.new("RGBA", (SIZE * 2, SIZE * 2), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((SIZE * 0.55, SIZE * 0.55, SIZE * 1.45, SIZE * 1.45), fill=(82, 212, 250, 210))
    return g.filter(ImageFilter.GaussianBlur(SIZE * 0.16))


def screen_sweep():
    """A tall, soft column of light that drifts across the whole screen."""
    w, h = 256, 64
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    import math
    for x in range(w):
        a = math.exp(-((x - w / 2) / (w * 0.18)) ** 2)
        for y in range(h):
            px[x, y] = (200, 245, 255, int(255 * a))
    return im


def entry_box():
    """Glass password field."""
    w, h = 420, 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=10, fill=(6, 48, 94, 170), outline=(143, 230, 255, 220), width=2)
    d.rounded_rectangle((4, 4, w - 5, h // 2), radius=8, fill=(255, 255, 255, 30))
    return im


def bullet():
    im = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((3, 3, 19, 19), fill=(31, 189, 240, 255), outline=(255, 255, 255, 230), width=2)
    d.ellipse((7, 5, 15, 10), fill=(255, 255, 255, 170))
    return im


def lock():
    im = Image.new("RGBA", (40, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc((8, 2, 32, 30), 180, 360, fill=(232, 252, 255, 255), width=5)
    d.line((8, 16, 8, 22), fill=(232, 252, 255, 255), width=5)
    d.line((32, 16, 32, 22), fill=(232, 252, 255, 255), width=5)
    d.rounded_rectangle((3, 20, 37, 46), radius=6, fill=(31, 168, 230, 255), outline=(255, 255, 255, 230), width=2)
    d.rounded_rectangle((6, 22, 34, 31), radius=4, fill=(255, 255, 255, 90))
    return im


SCRIPT = r"""// ReviveAero Plymouth splash. Code GPL-3.0-or-later, artwork CC-BY-SA-4.0.

sw = Window.GetWidth();
sh = Window.GetHeight();
Window.SetBackgroundTopColor(0.05, 0.36, 0.59);
Window.SetBackgroundBottomColor(0.01, 0.08, 0.17);

bg = Sprite(Image("background.png").Scale(sw, sh));
bg.SetZ(-100);

size = Math.Int(Math.Min(sw, sh) * 0.26);
cx = Math.Int(sw / 2);
cy = Math.Int(sh * 0.42);

halo = Sprite(Image("glow.png").Scale(size * 2, size * 2));
halo.SetPosition(cx - size, cy - size, 1);

for (i = 0; i < FRAMES; i++)
    frames[i] = Image("orb-" + i + ".png").Scale(size, size);
orb = Sprite(frames[0]);
orb.SetPosition(cx - size / 2, cy - size / 2, 2);

// a broad, faint column of light drifting across the screen
sweep = Sprite(Image("sweep.png").Scale(Math.Int(sw * 0.45), sh));
sweep.SetZ(-50);
sweep.SetY(0);

tick = 0;
fun refresh_callback() {
    tick++;
    orb.SetImage(frames[Math.Int(tick / 3) % FRAMES]);
    halo.SetOpacity(0.55 + 0.35 * Math.Sin(tick * 0.045));
    phase = (tick % 360) / 360;
    sweep.SetX(-sw * 0.45 + phase * sw * 1.45);
    sweep.SetOpacity(0.16 * Math.Sin(phase * 3.14159));
}
Plymouth.SetRefreshFunction(refresh_callback);

// ----- boot progress: a thin aqua line that grows under the orb -----
track = Sprite(Image("progress-track.png").Scale(Math.Int(size * 1.4), 4));
track.SetPosition(cx - size * 0.7, cy + size * 0.78, 3);
fill_img = Image("progress-fill.png");
fill = Sprite();
fill.SetPosition(cx - size * 0.7, cy + size * 0.78, 4);
fun progress_callback(duration, progress) {
    w = Math.Int(size * 1.4 * progress);
    if (w > 0) fill.SetImage(fill_img.Scale(w, 4));
}
Plymouth.SetBootProgressFunction(progress_callback);

// ----- messages -----
msg = Sprite();
msg.SetPosition(0, sh * 0.86, 10);
fun message_callback(text) {
    img = Image.Text(text, 0.91, 0.99, 1.0, 1, "Open Sans 13");
    msg.SetImage(img);
    msg.SetX(cx - img.GetWidth() / 2);
}
Plymouth.SetMessageFunction(message_callback);

// ----- password prompt (encrypted disks) -----
box_img = Image("entry.png");
bullet_img = Image("bullet.png");
lock_img = Image("lock.png");
box = Sprite();
lock = Sprite();
prompt = Sprite();
bullets = [];

fun hide_prompt() {
    box.SetOpacity(0); lock.SetOpacity(0); prompt.SetOpacity(0);
    for (i = 0; bullets[i]; i++) bullets[i].SetOpacity(0);
}

fun password_callback(text, count) {
    by = cy + size * 0.95;
    box.SetImage(box_img);
    box.SetPosition(cx - box_img.GetWidth() / 2, by, 20);
    box.SetOpacity(1);
    lock.SetImage(lock_img);
    lock.SetPosition(cx - box_img.GetWidth() / 2 - lock_img.GetWidth() - 14, by + 2, 20);
    lock.SetOpacity(1);
    t = Image.Text(text, 0.91, 0.99, 1.0, 1, "Open Sans 12");
    prompt.SetImage(t);
    prompt.SetPosition(cx - t.GetWidth() / 2, by - t.GetHeight() - 10, 20);
    prompt.SetOpacity(1);
    for (i = 0; bullets[i]; i++) bullets[i].SetOpacity(0);
    n = Math.Min(count, 16);
    for (i = 0; i < n; i++) {
        if (!bullets[i]) bullets[i] = Sprite(bullet_img);
        bullets[i].SetPosition(cx - box_img.GetWidth() / 2 + 16 + i * 24, by + 15, 21);
        bullets[i].SetOpacity(1);
    }
}
Plymouth.SetDisplayPasswordFunction(password_callback);

fun normal_callback() { hide_prompt(); }
Plymouth.SetDisplayNormalFunction(normal_callback);
""".replace("FRAMES", str(FRAMES))

PLYMOUTH = """[Plymouth Theme]
Name=ReviveAero
Description=A glowing glass orb with a soft light sweep over deep water
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/reviveaero
ScriptFile=/usr/share/plymouth/themes/reviveaero/reviveaero.script
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        exe = tmp / "boot"
        subprocess.run([os.environ.get("CC", "cc"), "-O2", "-ffast-math", "-o", str(exe), str(DESIGN / "scenes/boot.c"), "-lm"], check=True)
        subprocess.run([str(exe), "1920", "1080", "7", str(tmp / "bg.ppm")], check=True)
        Image.open(tmp / "bg.ppm").convert("RGB").save(OUT / "background.png")
    for i, f in enumerate(sweep_frames()):
        f.save(OUT / f"orb-{i}.png")
    glow().save(OUT / "glow.png")
    screen_sweep().save(OUT / "sweep.png")
    entry_box().save(OUT / "entry.png")
    bullet().save(OUT / "bullet.png")
    lock().save(OUT / "lock.png")
    Image.new("RGBA", (8, 4), (232, 252, 255, 60)).save(OUT / "progress-track.png")
    Image.new("RGBA", (8, 4), (82, 212, 250, 255)).save(OUT / "progress-fill.png")
    (OUT / "reviveaero.script").write_text(SCRIPT)
    (OUT / "reviveaero.plymouth").write_text(PLYMOUTH)
    print("plymouth theme ->", OUT)


if __name__ == "__main__":
    main()
