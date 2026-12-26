"""Garden Skyline: solarpunk glass-and-garden towers behind a river and a
sunny field. All buildings are invented. GPL-3.0-or-later.
usage: city.py OUT.jpg W H SAMPLES"""
import sys, math, time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *

W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
AZ, EL, HF, PIT = -70, 38, 54, 6.0
SK = dict(cover=0.41, scale=0.6, seed=6, top=3000, sunaz=AZ, sunel=EL, alt=3, steps=170, sx=16)
reset(W, H, SPP)
rng = np.random.default_rng(12)
world(sky("env", 2048, 1024, "city", **{**SK, "steps": 80, "disc": 0}), AZ, EL, sun=5.5)
camera((0, 0, 5.4), PIT, 0, HF)
PI2 = 2 * math.pi

white = principled("white", (0.82, 0.84, 0.85), 0.28, coat=0.4)
g = grass_mat()
lm = grass_mat((0.03, 0.13, 0.006), (0.24, 0.52, 0.03))
solar = principled("solar", (0.01, 0.03, 0.12), 0.08, metal=0.3, coat=1.0)


def facade():
    m = Mat("glass"); lw = m.n("LayerWeight", Blend=0.35); co = m.n("TexCoord")
    br = m.n("TexNoise", Vector=co.outputs["Object"], Scale=0.22, Detail=3.0)
    body = m.ramp(br, [(0.3, (0.01, 0.13, 0.30)), (0.7, (0.03, 0.34, 0.52))])
    d = m.n("BsdfPrincipled", Base_Color=body, Roughness=0.25)
    gl = m.n("BsdfGlossy", Color=(0.66, 0.90, 1.0, 1), Roughness=0.015)
    f = m.n("Math", Value=lw.outputs["Facing"]); f.operation = "MULTIPLY_ADD"
    f.inputs[1].default_value = 0.55; f.inputs[2].default_value = 0.42
    return m.surf(m.mix(d, gl, f))


glass = facade()
bushes = [leaf_ball(rng, 300, 1.0, 0.20, lm) for _ in range(5)]
BP, BS = [], []                       # every bush in the scene: positions, sizes


def ring(cx, cy, z, rx, ry, tw=0.0, n=72, e=2.0, lobes=0, la=0.0):
    a = np.linspace(0, PI2, n, endpoint=False); c, k = np.cos(a), np.sin(a)
    r = (np.abs(c) ** e + np.abs(k) ** e) ** (-1 / e) * (1 + la * np.cos(lobes * a))
    x, y = rx * r * c, ry * r * k
    return np.stack([cx + x * math.cos(tw) - y * math.sin(tw), cy + x * math.sin(tw) + y * math.cos(tw), np.full(n, float(z))], 1)


def loft(rings, mat, name):
    n = len(rings[0]); i = np.arange(n); j = (i + 1) % n
    F = [np.stack([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i], 1) for k in range(len(rings) - 1)]
    return mesh(name, np.concatenate(rings), np.concatenate(F), mat)


def disc(r, mat, name):
    n = len(r); i = np.arange(n)
    return mesh(name, np.concatenate([r, r.mean(0, keepdims=True)]), np.stack([i, (i + 1) % n, np.full(n, n)], 1), mat)


def rod(a, b, r, mat=None):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=12)
    o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(mat or white)
    return o


PROF = {
    "bullet": lambda t: (1 - max(0, (t - .55) / .45) ** 2.2 * .82) * (.92 + .08 * math.cos(t * 3)),
    "bulge": lambda t: .66 + .44 * math.sin(math.pi * (t * .80 + .12)),
    "taper": lambda t: 1.08 - .52 * t ** 1.25,
    "leaf": lambda t: .62 + .52 * math.sin(math.pi * (t * .72 + .10)) - .33 * max(0, t - .80) / .2,
}


def tower(cx, cy, h, r, shape, twist=0.0, garden=6, e=2.3, lobes=0, la=0.0, asp=1.0, crown="garden", fh=3.6):
    h, r = h * .60, r * .80            # keeps every crown inside the frame
    nf = max(3, int(h / fh)); prof = PROF[shape]; N = 72; i = np.arange(N); j = (i + 1) % N
    skin, V, F = [], [], []; b = 0
    for f in range(nf + 1):
        t = f / nf; R = r * prof(t); tw = twist * t; z = f * fh
        R_ = lambda k, zz, n=N: ring(cx, cy, zz, R * k, R * asp * k, tw, n, e, lobes, la)
        skin.append(R_(1, z))
        ter = f % garden == garden - 1 and f < nf - 1
        ex, th = (1.20, .9) if ter else (1.045, .55)
        V += [R_(.9, z - th / 2), R_(ex, z - th / 2), R_(ex, z + th / 2), R_(.9, z + th / 2)]
        F += [np.stack([b + q * N + i, b + q * N + j, b + (q + 1) * N + j, b + (q + 1) * N + i], 1) for q in range(3)]
        b += 4 * N
        if ter:                       # a planted terrace, some of it hanging over the edge
            k = max(8, int(PI2 * R * 1.1 / 1.9)); p = R_(1.11, z + th / 2 + .35, k); p = p[rng.random(k) < .86]
            BP.append(p + rng.normal(0, .25, p.shape) * [1, 1, .4]); BS.append(rng.uniform(.75, 1.55, len(p)))
            q = p[rng.random(len(p)) < .45] - [0, 0, 1.1]; q = q + (q - [cx, cy, 0]) * [.035, .035, 0]
            BP.append(q); BS.append(rng.uniform(.5, .9, len(q)))
    loft(skin, glass, "tower"); disc(skin[-1], white, "roof")
    mesh("slabs", np.concatenate(V), np.concatenate(F), white, smooth=False)
    A = np.stack(skin); M = 24 if r > 9 else 16; V, F = [], []; m = len(A); k = np.arange(m - 1)
    for q in range(M):                # slim vertical fins
        l = A[:, q * N // M]; d = l - [cx, cy, 0]; d[:, 2] = 0; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
        b = 2 * m * q; V += [l, l + d * .55]; F.append(np.stack([b + k, b + k + 1, b + m + k + 1, b + m + k], 1))
    mesh("fins", np.concatenate(V), np.concatenate(F), white, smooth=False)
    R, z = r * prof(1), nf * fh
    if crown == "garden":
        k = int(26 + R * 5); a, q = rng.random(k) * PI2, np.sqrt(rng.random(k)) * R * .85
        BP.append(np.stack([cx + np.cos(a) * q, cy + np.sin(a) * q * asp, np.full(k, z + .8)], 1)); BS.append(rng.uniform(1.0, 2.1, k))
    elif crown == "ring":             # a tilted solar halo on struts
        a = np.linspace(0, PI2, 73)[:-1]
        tor = lambda w, zz: np.stack([cx + np.cos(a) * (R * 1.5 + w), cy + np.sin(a) * (R * 1.5 + w), z + zz + 2.4 * np.cos(a)], 1)
        loft([tor(-1.6, 9), tor(1.6, 10.4)], solar, "halo"); loft([tor(1.6, 10.4), tor(2.0, 9.9), tor(-1.6, 8.6), tor(-1.6, 9)], white, "halo")
        for q in range(6):
            c, s_ = math.cos(q / 6 * PI2), math.sin(q / 6 * PI2)
            rod((cx + c * R * .8, cy + s_ * R * .8, z), (cx + c * R * 1.5, cy + s_ * R * 1.5, z + 9.2 + 2.4 * c), .28)
    elif crown == "spire":
        loft([ring(cx, cy, z + dz, max(.12, R * k), max(.12, R * k), 0, 24) for dz, k in ((0, .5), (4, .3), (12, .12), (34, .015))], white, "spire")


tower(22, 265, 176, 15, "bullet", garden=7, crown="spire")
tower(62, 250, 132, 19, "bulge", twist=1.3, garden=5, e=2.8, lobes=3, la=.07)
tower(-14, 290, 128, 15, "taper", twist=1.7, garden=6, e=3.6, crown="ring")
tower(100, 285, 150, 15, "leaf", garden=6, asp=.62, twist=.35)
tower(134, 262, 88, 17, "bulge", garden=4, crown="ring")
tower(-46, 300, 84, 17, "bulge", garden=4, twist=.6, e=3)
tower(-78, 330, 112, 12, "bullet", garden=6)
tower(170, 330, 120, 14, "taper", twist=1.2, garden=6, e=3.2)
for x, y, h, r, sh in [(-108, 420, 95, 13, "taper"), (-60, 430, 150, 13, "bullet"), (0, 440, 165, 15, "leaf"), (48, 430, 190, 14, "taper"),
                       (90, 450, 175, 15, "bullet"), (150, 440, 160, 14, "bulge"), (205, 420, 105, 15, "bullet"), (-150, 460, 70, 16, "bulge"),
                       (245, 460, 130, 14, "taper")]:
    tower(x, y, h, r, sh, garden=6, twist=rng.uniform(0, 1), crown=str(rng.choice(["garden", "spire"])))
for i in range(13):                   # low terraces along the far bank
    tower(-120 + i * 25 + rng.uniform(-5, 5), rng.uniform(215, 232), rng.uniform(11, 26), rng.uniform(9, 13), "bulge", garden=2, asp=rng.uniform(.6, 1), e=2.6)
dome = principled("dome", (0.75, 0.93, 1.0), 0.02, trans=0.75, ior=1.12, coat=1)
for x, y, r in [(-34, 206, 11), (42, 200, 8), (112, 208, 12)]:      # garden domes
    sphere((x, y, .5), r, dome, 48)
    a, q = rng.random(9) * PI2, rng.random(9) * r * .55
    BP.append(np.stack([x + np.cos(a) * q, y + np.sin(a) * q, np.full(9, 2.)], 1)); BS.append(rng.uniform(1.5, 3, 9))
    for t in range(1, 4):
        z, c = r * math.sin(t * .38) + .5, r * math.cos(t * .38) * 1.012
        loft([ring(x, y, z - .15, c, c, 0, 48), ring(x, y, z + .15, c, c, 0, 48)], white, "rib")
for x, y, h, ph in [(-128, 250, 74, .4), (-160, 330, 82, 1.2), (205, 275, 84, .9), (-97, 238, 60, 2.0)]:      # wind turbines
    loft([ring(x, y, 0, 1.7, 1.7, 0, 20), ring(x, y, h, .8, .8, 0, 20)], white, "mast"); sphere((x, y - 1.6, h), 1.5, white, 24)
    for q in range(3):
        a = ph + q * 2.0944; V = []; n = np.array([-math.sin(a), 0, math.cos(a)])
        for t in np.linspace(0, 1, 9):
            w = 2.0 * (1 - t) ** .8 * min(1, .4 + t * 6) + .12; c = np.array([x + math.cos(a) * h * .48 * t, y - 2.4, h + math.sin(a) * h * .48 * t])
            V += [c - n * w * .3, c + n * w * .7]
        mesh("blade", V, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)], white)


# ---- an elevated rail with a sleek white train, sweeping past the city
def rail(t): return np.array([-190 + 420 * t, 208 - 26 * math.sin(math.pi * t) + 6 * math.sin(6 * t), 12 + 3 * math.sin(math.pi * t)])


ts = np.linspace(0, 1, 160); P = np.array([rail(t) for t in ts]); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
S = np.stack([-D[:, 1], D[:, 0], 0 * D[:, 0]], 1)


def sweep(P, S, prof, mat, name, sc=None):
    n = len(prof); sc = np.ones(len(P)) if sc is None else sc
    V = [p + s * a * k + np.array([0, 0, b * k]) for p, s, k in zip(P, S, sc) for a, b in prof]
    F = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(len(P) - 1) for q in range(n)]
    return mesh(name, V, F, mat)


sweep(P, S, [(-1.6, 0), (1.6, 0), (1.1, -1.4), (-1.1, -1.4)], white, "rail").data.shade_flat()
for t in np.linspace(.03, .97, 16):
    p = rail(t); loft([ring(p[0], p[1], z, r, r, 0, 16) for z, r in ((0, .75), (p[2] - 2.5, .75), (p[2] - 1.2, 1.4))], white, "pier")
tt = np.linspace(.43, .60, 60); TP = np.array([rail(t) for t in tt]); TS = np.stack([np.interp(tt, ts, S[:, k]) for k in range(3)], 1)
sc = np.minimum(1, np.sqrt(np.maximum(.02, np.minimum(tt - .43, .60 - tt) / .012)))
sg = lambda v: math.copysign(abs(v) ** .7, v)
sweep(TP, TS, [(1.7 * sg(math.cos(a)), 2.0 + 1.75 * sg(math.sin(a))) for a in np.linspace(0, PI2, 25)[:-1]], white, "train", sc)
sweep(TP[3:-3], TS[3:-3], [(-1.73, 2.0), (-1.73, 2.9), (1.73, 2.9), (1.73, 2.0)], solar, "windows")

# ---- river, banks and field
mesh("river", [(-900, 60, 0), (900, 60, 0), (900, 192, 0), (-900, 192, 0)], [(0, 1, 2, 3)],
     water_mat((0.004, 0.10, 0.14), 0.30, 0.35, 0.03, (1, 2.4, 1)), smooth=False)
soil = principled("soil", (0.06, 0.17, 0.01), .9)


def hz(x, y):
    return (1.55 + .16 * fbm2(x, y, 3, 4, .09) - 1.9 * np.clip((y - 44 - 7 * np.sin(x * .05 + 1)) / 24, 0, 1) ** 1.6
            + 1.1 * np.exp(-(((x + 21) / 13) ** 2 + ((y - 26) / 13) ** 2)) + .8 * np.exp(-(((x - 24) / 14) ** 2 + ((y - 30) / 10) ** 2)))


def ground(u, v):
    y = .3 + 74 * v ** 1.8; x = (u - .5) * (16 + 2 * y); return x, y, hz(x, y)


grid(300, 400, ground, "ground", soil)
grid(300, 40, lambda u, v: ((u - .5) * 1100, 188 + 330 * v, np.minimum(1.2, v * 60) + 0 * u), "bank", soil)
near = [tuft(64, .17, .27, .0085, g, rng) for _ in range(5)]
mid = [tuft(44, .42, .30, .02, g, rng) for _ in range(4)]
far = [tuft(34, 1.6, .8, .09, g, rng) for _ in range(3)]


def field(n, y0, y1, p, src, s0, s1, name, h=hz):
    y = (y0 ** p + (y1 ** p - y0 ** p) * rng.random(n)) ** (1 / p); x = (rng.random(n) - .5) * (2.5 + 1.2 * y)
    z = h(x, y); k = z > .12; x, y, z = x[k], y[k], z[k]; n = len(x)
    rot = np.stack([rng.normal(0, .1, n), rng.normal(0, .1, n), rng.random(n) * PI2], 1)
    scatter(name, np.stack([x, y, z - .01], 1), rot, rng.uniform(s0, s1, n) * (.85 + .25 * fbm2(x, y, 9, 3, .18)), src)


field(60000, 1.6, 15, 1.35, near, .7, 1.25, "gn")
field(110000, 13, 72, 1.4, mid, .7, 1.3, "gm")
field(45000, 189, 330, 1.2, far, .8, 1.4, "gf", lambda x, y: np.minimum(1.2, (y - 188) * .2))
dy = (2.2 ** 1.3 + (34 ** 1.3 - 2.2 ** 1.3) * rng.random(1100)) ** (1 / 1.3); dx = (rng.random(1100) - .5) * (2.5 + 1.2 * dy)
k = fbm2(dx, dy, 23, 3, .2) > 0; dx, dy = dx[k], dy[k]; n = len(dx)
scatter("daisies", np.stack([dx, dy, hz(dx, dy)], 1), np.stack([0 * dx, 0 * dx, rng.random(n) * PI2], 1), rng.uniform(1, 1.4, n), [daisy(rng) for _ in range(4)])

trunk = principled("trunk", (.10, .055, .03), .8); tp, tr = [], []
for _ in range(210):                  # tree line on the far bank
    r = rng.uniform(2.0, 4.0); tp.append((rng.uniform(-240, 260), rng.uniform(193, 212), 1 + r * 1.5)); tr.append(r)
for x, y, r in [(-27, 50, 2.1), (-33, 46, 2.7), (-22.5, 54, 1.6), (31, 50, 2.3), (37, 47, 2.9), (27, 55, 1.6)]:      # near trees
    z = float(hz(np.array(float(x)), np.array(float(y)))); rod((x, y, z), (x, y, z + r * 1.7), .07 * r, trunk)
    for _ in range(9):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        tp.append((x + d[0] * r * .62, y + d[1] * r * .62, z + r * 1.9 + d[2] * r * .5)); tr.append(r * .55)
BP.append(np.array(tp)); BS.append(np.array(tr))
bp, bs = np.concatenate(BP), np.concatenate(BS); n = len(bp); print("bushes", n, flush=True)
scatter("bush", bp, np.stack([rng.normal(0, .3, n), rng.normal(0, .3, n), rng.random(n) * PI2], 1), bs, bushes)

bm = bubble_mat()
for x, y, z, r in [(-5.9, 11, 8.3, .80), (-7.6, 15, 4.6, .42), (-2.6, 12, 5.0, .26), (6.9, 13, 9.6, .46), (-3.5, 9, 3.4, .16), (4.6, 10, 3.5, .20), (-6.2, 12, 3.4, .22), (-2.2, 11, 9.5, .22)]:
    sphere((x, y, z), r, bm)
t = time.time(); fg = render(); print("render", time.time() - t, flush=True)
fg = haze(fg, depth(), (0.52, 0.80, 1.0), 1050, 90)
im = over(fg, sky("cam", W, H, "city", hfov=HF, pitch=PIT, **SK))
np.save(TMP / "city.npy", im.astype(np.float16))
save(grade(im, 1.0, bloom=.16, sat=1.10), sys.argv[1])
