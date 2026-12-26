"""Rising Bubbles: big glossy air bubbles under a glittering surface."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sea import *
import cv2
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP, bounces=14); rng = np.random.default_rng(31)
bpy.context.scene.cycles.transmission_bounces = 14
def water(az, el):
    """Radiance seen underwater toward (azimuth, elevation) in radians."""
    up = np.clip(np.sin(el), -1, 1); base = np.stack([np.interp(up, (-1, -.2, .15, .5, 1), c) for c in ((.0, .001, .010, .06, .45), (.02, .10, .33, .72, 1.25), (.13, .32, .72, 1.0, 1.35))], -1)
    k = np.clip((up - .12) / .5, 0, 1); d = 1 / np.maximum(up, .06); x, y = np.cos(az) * d, np.sin(az) * d
    n = np.abs(fbm2(x * 1.3 + .4 * fbm2(x, y, 4, 3, 1.1), y * 1.3, 3, 4, 1.0)); gl = np.exp(-n * 7) * k; return base + gl[..., None] * np.float32([.9, 1.2, 1.15]) * 1.0
eh, ew = 1024, 2048; el, az = np.meshgrid(np.linspace(math.pi / 2, -math.pi / 2, eh), np.linspace(-math.pi, math.pi, ew), indexing="ij")
world(water(az, el).astype(np.float32), -25, 70, sun=0); HF, PIT = 62, 17; camera((0, 0, 0), PIT, 0, HF, focus=7, fstop=1.4)
l = bpy.data.lights.new("a", "AREA"); l.size = 4; l.energy = 900; lo = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(lo); lo.location = (-4, 3, 9); lo.rotation_euler = (Vector((0, 7, 1)) - lo.location).to_track_quat("-Z", "Y").to_euler()
air = principled("air", (1, 1, 1), 0.0, trans=1.0, ior=.752)
def bub(x, y, z, r, sq=1.0):
    o = sphere((x, y, z), r, air, 128 if r > .15 else 32)
    if r > .3:
        n = o.data; co = np.empty(len(n.vertices) * 3, np.float32); n.vertices.foreach_get("co", co); co = co.reshape(-1, 3); q = co / r; k = 1 + .035 * fbm2(q[:, 0] + q[:, 2], q[:, 1] - q[:, 2], int(rng.integers(50)), 2, 1.0); n.vertices.foreach_set("co", (co * k[:, None]).ravel())
    o.scale = (1, 1, sq)
for a in [(-1.35, 6.6, 1.75, 1.05, .90), (1.95, 7.6, 3.0, .72, .88), (.95, 6.2, .75, .46, .92), (-3.4, 8.4, 3.6, .60, .9), (3.35, 7.0, 1.15, .40, .92), (-2.9, 6.4, .35, .30, .94), (.35, 7.8, 4.1, .34, .9), (-.15, 5.0, .15, .17, 1), (2.2, 5.2, 2.1, .13, 1), (4.3, 8.6, 4.4, .55, .88), (-4.6, 8.0, 1.4, .26, 1)]: bub(*a)
for cx, cy, n in ((-2.2, 9, 60), (.6, 10, 80), (3.0, 11, 70), (-4.8, 12, 60), (5.2, 9.5, 40)):
    for i in range(n): t = rng.random() ** .8; bub(cx + .32 * math.sin(t * 6 + cx) + rng.normal(0, .13), cy + rng.normal(0, .3), -2.2 + 9.0 * t, rng.uniform(.018, .085) * (.5 + t))
fg = render(); x, y = np.meshgrid((np.arange(W) + .5) / W - .5, ((np.arange(H) + .5) - H / 2) / W); f = .5 / math.tan(math.radians(HF / 2)); p = math.radians(PIT); dx, dy, dz = x, f * math.cos(p) + y * math.sin(p), f * math.sin(p) - y * math.cos(p); L = np.sqrt(dx ** 2 + dy ** 2 + dz ** 2)
bg = water(np.arctan2(dx, dy), np.arcsin(dz / L)).astype(np.float32); bg = cv2.GaussianBlur(bg, (0, 0), W / 900)
im = over(fg, bg) + rays(W, H, 9, 34, .45) * np.float32([.07, .20, .22]); np.save(TMP / "bubbles.npy", im.astype(np.float16)); save(grade(im, .95, bloom=.22, sat=1.08), sys.argv[1])
