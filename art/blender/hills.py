"""Morning Hills: real grass over rolling hills under a volumetric sky."""
import sys, numpy as np, math, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
W, H = int(sys.argv[2]), int(sys.argv[3]); SPP = int(sys.argv[4])
AZ, EL, HF, PIT = -78, 34, 58, 6.5
SK = dict(cover=0.40, scale=0.7, seed=5, top=3400, sunaz=AZ, sunel=EL, alt=3, steps=170, sx=33)
s = reset(W, H, SPP); rng = np.random.default_rng(4)
world(sky("env", 2048, 1024, "hills", **{**SK, "steps": 80, "disc": 0}), AZ, EL, sun=6.0)


def hz(x, y):
    d = np.maximum(y, 0)
    near = -0.2 - 0.9 * np.exp(-((x + 9) / 12) ** 2) * 0
    a = 3.9 * np.exp(-(((x + 16) / 15) ** 2 + ((y - 32) / 13) ** 2)) + 3.0 * np.exp(-(((x - 27) / 17) ** 2 + ((y - 46) / 15) ** 2)) - 0.9 * np.exp(-(((x - 3) / 7) ** 2 + ((y - 24) / 14) ** 2))
    b = 5.2 * np.exp(-(((x + 42) / 34) ** 2 + ((y - 105) / 26) ** 2)) + 6.2 * np.exp(-(((x - 28) / 44) ** 2 + ((y - 145) / 30) ** 2))
    c = 9.5 * np.exp(-(((x + 95) / 80) ** 2 + ((y - 270) / 55) ** 2)) + 9 * np.exp(-(((x - 120) / 90) ** 2 + ((y - 300) / 60) ** 2))
    return near + a + b + c + 0.22 * fbm2(x, y, 3, 4, 0.07) - 0.010 * d


soil = principled("soil", (0.045, 0.13, 0.008), 0.9)
grid(500, 900, lambda u, v: (lambda y: (lambda x: (x, y, hz(x, y)))((u - 0.5) * (16 + 2.0 * y)))(0.3 + 420 * v ** 2.2), "ground", soil)
cam = camera((0, 0, hz(np.array(0.), np.array(0.)) + 1.55), PIT, 0, HF, focus=16, fstop=1.6)
g = grass_mat()
near = [tuft(70, 0.17, 0.30, 0.0085, g, rng) for _ in range(5)]
mid = [tuft(46, 0.42, 0.34, 0.020, g, rng) for _ in range(4)]
far = [tuft(34, 1.5, 0.55, 0.085, g, rng) for _ in range(3)]


def field(n, y0, y1, p, src, s0, s1, name):
    u = rng.random(n); y = (y0 ** p + (y1 ** p - y0 ** p) * u) ** (1 / p)
    x = (rng.random(n) - 0.5) * (2.5 + 1.28 * y)
    patch = 0.85 + 0.25 * fbm2(x, y, 9, 3, 0.18)
    rot = np.stack([rng.normal(0, .10, n), rng.normal(0, .10, n), rng.random(n) * 6.283], 1)
    scatter(name, np.stack([x, y, hz(x, y) - 0.01], 1), rot, rng.uniform(s0, s1, n) * patch, src)


field(60000, 1.0, 14, 1.35, near, 0.7, 1.25, "gn")
field(130000, 12, 75, 1.45, mid, 0.7, 1.3, "gm")
field(120000, 65, 420, 1.5, far, 0.7, 1.35, "gf")
dn = 900; dy = (1.6 ** 1.3 + (30 ** 1.3 - 1.6 ** 1.3) * rng.random(dn)) ** (1 / 1.3); dx = (rng.random(dn) - .5) * (2.5 + 1.28 * dy)
keep = fbm2(dx, dy, 21, 3, 0.22) > -0.05; dx, dy = dx[keep], dy[keep]
scatter("daisies", np.stack([dx, dy, hz(dx, dy)], 1), np.stack([0 * dx, 0 * dx, rng.random(len(dx)) * 6.28], 1), rng.uniform(1.0, 1.45, len(dx)), [daisy(rng) for _ in range(4)])
bm = bubble_mat()
for x, y, z, r in [(3.1, 8.5, 3.25, .62), (-4.4, 10, 2.1, .42), (5.6, 13, 2.35, .40), (-1.5, 9, 3.7, .20), (1.2, 7, 1.15, .13), (-2.4, 7, 1.4, .10), (4.4, 9, 4.3, .17), (-6.8, 14, 4.8, .36), (0.5, 12, 2.6, .12)]:
    sphere((x, y, z), r, bm)
t = time.time(); fg = render(); print("render", time.time() - t)
bg = sky("cam", W, H, "hills", hfov=HF, pitch=PIT, **SK)
im = over(fg, bg)
np.save(TMP / "hills.npy", im.astype(np.float16))
save(grade(im, 1.0, bloom=0.16, sat=1.03), sys.argv[1])
