"""Aurora: northern lights over snowy mountains and a still lake."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP); rng = np.random.default_rng(3); HF, PIT = 66, 11
A = str(TMP / "aurora"); subprocess.run([A, "env", "2048", "1024", str(TMP / "ae.pfm")], check=True); subprocess.run([A, "cam", str(W), str(H), str(TMP / "ac.pfm"), str(HF), str(PIT)], check=True)
world(read_pfm(TMP / "ae.pfm") * .8, 160, 28, sun=.16, sun_color=(.65, .85, 1.0)); camera((0, 0, 2.2), PIT, 0, HF)
def ridged(x, y, s, fr, o=6):
    out, a = 0, 1
    for k in range(o): out = out + a * (1 - np.abs(fbm2(x, y, s + k, 1, fr * 2 ** k))) ** 2; a *= .5
    return out / 1.97
def hz(x, y):
    r = ridged(x, y, 5, 1 / 420.); band = np.exp(-((y - 620) / 260) ** 2); val = 1 - .72 * np.exp(-((x - 60) / 210) ** 2)
    return -14 + 360 * band * val * np.clip(r - .22, 0, 1) ** 1.45 + 5 * fbm2(x, y, 9, 4, .02) * band
m = Mat("snow"); geo = m.n("NewGeometry"); sp = m.n("SeparateXYZ", Vector=geo.outputs["Normal"]); nz = m.n("TexNoise", Vector=geo.outputs["Position"], Scale=.045, Detail=8.0); a = m.n("Math", Value=nz); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .35; m.t.links.new(sp.outputs["Z"], a.inputs[2])
col = m.ramp(a, [(.66, (.018, .024, .034)), (.80, (.72, .80, .90))]); snow = m.surf(m.n("BsdfPrincipled", Base_Color=col, Roughness=.6))
grid(900, 520, lambda u, v: (lambda x, y: (x, y, hz(x, y)))((u - .5) * 2600, 250 + 900 * v), "mtn", snow)
mesh("lake", [(-3000, 1, 0), (3000, 1, 0), (3000, 2500, 0), (-3000, 2500, 0)], [(0, 1, 2, 3)], water_mat((.002, .008, .014), .55, .035, .008, (1, .28, 1)), smooth=False)
# spruces on two dark points of land
tr = principled("spruce", (.004, .012, .010), .9); sn = principled("snowy", (.30, .38, .46), .8)
def spruce():
    V, F = [], []
    for k in range(13):
        z = .10 + .88 * k / 13; r = .23 * (1 - k / 13) ** .85 + .012
        for q in range(15): a0 = q / 15 * 6.283 + k * 1.3; r1 = r * rng.uniform(.75, 1.15); b = len(V); V += [(0, 0, z + .075), (r1 * math.cos(a0 - .16), r1 * math.sin(a0 - .16), z - .035 - .05 * r1), (r1 * 1.1 * math.cos(a0), r1 * 1.1 * math.sin(a0), z - .05), (r1 * math.cos(a0 + .16), r1 * math.sin(a0 + .16), z - .035 - .05 * r1)]; F.append((b, b + 1, b + 2, b + 3))
    V += [(-.012, 0, 0), (.012, 0, 0), (.004, 0, .95), (-.004, 0, .95)]; F.append(tuple(range(len(V) - 4, len(V)))); return mesh("tree", V, F, tr, smooth=False)
def shore(x, y): return -1.2 + 5.5 * np.exp(-(((x + 78) / 44) ** 2 + ((y - 92) / 30) ** 2)) + 4.6 * np.exp(-(((x - 92) / 42) ** 2 + ((y - 112) / 26) ** 2)) + .3 * fbm2(x, y, 4, 4, .15)
grid(400, 200, lambda u, v: (lambda x, y: (x, y, shore(x, y)))((u - .5) * 420, 40 + 130 * v), "shore", sn)
n = 1400; x, y = (rng.random(n) - .5) * 330, 55 + 100 * rng.random(n); z = shore(x, y); k = z > .5; x, y, z = x[k], y[k], z[k]; scatter("trees", np.stack([x, y, z - .3], 1), np.stack([0 * x, 0 * x, rng.random(len(x)) * 6.28], 1), rng.uniform(6, 14, len(x)), [spruce() for _ in range(4)])
fg = render(); fg = haze(fg, depth(), (.020, .085, .13), 1500, 120); im = over(fg, read_pfm(TMP / "ac.pfm")); np.save(TMP / "aurora.npy", im.astype(np.float16)); save(grade(im, .62, bloom=.16, sat=1.08), sys.argv[1])
