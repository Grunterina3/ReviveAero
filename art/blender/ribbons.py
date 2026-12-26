"""Aqua Ribbons: sheer glowing ribbons of light with bokeh (no 3D needed)."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, cv2, math
from kit import grade, save, fbm2, TMP
W, H = int(sys.argv[2]), int(sys.argv[3]); rng = np.random.default_rng(14); y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= W; A = H / W
st = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
def g(cx, cy, r): return np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r ** 2)[..., None]
im = np.float32([.003, .055, .20]) * np.ones((H, W, 1), np.float32); im += g(.30, .30, .42) * np.float32([.0, .30, .62]) + g(.78, .52, .40) * np.float32([.05, .42, .10]) + g(.62, .02, .40) * np.float32([.0, .16, .52]) + g(.08, .55, .25) * np.float32([0, .20, .34])
def ribbon(f, wd, col, seed, n=70, k=1.0):
    """A sheet: n fine strands between two curves, folded so edges catch light."""
    X = x[0]; global im; acc = np.zeros((H, W), np.float32); Y = y[:, :1]
    for i in range(n):
        s = i / (n - 1); c = f(X) + wd(X) * (s - .5 + .30 * np.sin(s * 5 + X * 7 + seed)) ; tw = .0010 + .0040 * abs(math.sin(s * 3.1 + seed)); a = (.35 + .65 * np.abs(np.sin(X * 5.2 + s * 2.6 + seed))) * (.4 + .6 * math.sin(math.pi * s)); acc += np.exp(-((Y - c) / tw) ** 2) * a / n * 2.6
    lo = f(X) - wd(X) * .5; hi = f(X) + wd(X) * .5; mn, mx = np.minimum(lo, hi), np.maximum(lo, hi); body = st(0, .004, y - mn) * st(0, .004, mx - y); sh = ((y - mn) / np.maximum(mx - mn, 1e-4)); acc += body * (.05 + .30 * (1 - sh) ** 3) * k; edge = np.exp(-((y - mn) / .0011) ** 2) * 1.3 + np.exp(-((y - mx) / .0009) ** 2) * .5; acc += edge * (.35 + .65 * np.abs(np.sin(X * 4 + seed)))
    fade = st(-.02, .18, X) * .55 + .45; im = im + (acc * fade)[..., None] * np.float32(col)
ribbon(lambda X: .33 + .085 * np.sin(X * 4.4 + .4) - .05 * X, lambda X: .10 * np.sin(X * 3.0 + .5) + .035, (.20, .85, 1.15), .3); ribbon(lambda X: .37 + .10 * np.sin(X * 3.5 + 1.5) - .10 * X, lambda X: .13 * np.cos(X * 2.7) + .02, (.12, .62, 1.10), 2.1); ribbon(lambda X: .27 + .075 * np.sin(X * 5.0 + 2.6) + .10 * X, lambda X: .085 * np.sin(X * 3.8 + 2) + .02, (.50, 1.0, .28), 4.0, k=.8); ribbon(lambda X: .40 + .06 * np.sin(X * 6 + 4.0) - .16 * X, lambda X: .05 * np.cos(X * 4 + 1), (.75, 1.05, 1.15), 5.5, 40, .6)
q = 1; bw, bh = W // q, H // q; lay = np.zeros((bh, bw, 3), np.float32)
for i in range(120):
    t = rng.random(); cx = rng.random(); cy = .30 + .10 * math.sin(cx * 4.4 + .4) + rng.normal(0, .13); r = rng.uniform(.004, .030) * (1 if t > .15 else 1.7); b = rng.uniform(.04, .30) * (.010 / r) ** .35; c = np.float32([(.35, .9, 1.2), (.6, 1.1, .4), (1, 1.1, 1.2)][rng.integers(3)]) * b
    tmp = np.zeros((bh, bw), np.float32); D = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) * bw; R = r * bw; tmp = np.clip(R - D, 0, 1) * (1 + .7 * np.clip((D - R * .92) / (R * .03), 0, 1)); lay += tmp[..., None] * c
im = im + cv2.resize(cv2.GaussianBlur(lay, (0, 0), bw / 1100), (W, H))
for i in range(34):
    cx, cy = rng.random(), .30 + rng.normal(0, .11); r = rng.uniform(.004, .016); d2 = ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2; k = np.exp(-d2 * 14) + .5 * np.exp(-np.abs(x - cx) / r * 2.2 - (np.abs(y - cy) / (r * .06)) ** 2) + .5 * np.exp(-np.abs(y - cy) / r * 2.2 - (np.abs(x - cx) / (r * .06)) ** 2); im = im + k[..., None] * np.float32([.9, 1.05, 1.1]) * rng.uniform(.5, 1.2)
np.save(TMP / "ribbons.npy", im.astype(np.float16)); save(grade(im.astype(np.float32), 1.0, bloom=.30, sat=1.06, vignette=.25), sys.argv[1])
