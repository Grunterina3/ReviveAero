"""Underwater kit: caustic light, corals, modelled reef fish. GPL-3.0-or-later."""
import math
import numpy as np
from kit import *
PI2 = 2 * math.pi


def caustic_col(m, col, k=1.0, scale=0.9):
    """Multiply a colour by moving-water light patterns, seen from above."""
    geo = m.n("NewGeometry"); mp = m.n("Mapping", Vector=geo.outputs["Position"]); mp.inputs["Scale"].default_value = (1, 1, .35)
    ns = m.n("TexNoise", Vector=mp, Scale=scale * .8, Detail=2.0); add = m.t.nodes.new("ShaderNodeVectorMath"); add.operation = "MULTIPLY_ADD"
    m.link(ns.outputs["Color"], add.inputs[0]); add.inputs[1].default_value = (1.1, 1.1, 1.1); m.link(mp, add.inputs[2])
    v = m.t.nodes.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = scale; m.link(add, v.inputs["Vector"])
    r = m.ramp(v.outputs["Distance"], [(0.0, (1, 1, 1)), (0.09, (.42, .42, .42)), (0.35, (.12, .12, .12))])
    up = m.n("SeparateXYZ", Vector=geo.outputs["Normal"]); u = m.n("Math", Value=up.outputs["Z"]); u.operation = "MULTIPLY_ADD"; u.inputs[1].default_value = .8; u.inputs[2].default_value = .25; u.use_clamp = True
    f = m.n("Math", Value=r); f.operation = "MULTIPLY"; m.link(u, f.inputs[1])
    f2 = m.n("Math", Value=f); f2.operation = "MULTIPLY_ADD"; f2.inputs[1].default_value = 2.3 * k; f2.inputs[2].default_value = .72
    mx = m.t.nodes.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; m.link(col, mx.inputs[0]); m.t.links.new(f2.outputs[0], mx.inputs["Scale"]); return mx


def reef_mat(name, c0, c1, scale=3.0, rough=.55, bump=.4, k=1.0, attr=None, sss=0.0):
    m = Mat(name)
    if attr: fac = m.attr(attr).outputs["Fac"]; tex = m.n("TexNoise", Scale=scale * 6, Detail=3.0)
    else: tex = m.n("TexNoise", Scale=scale, Detail=5.0); fac = tex.outputs[0]
    col = m.ramp(fac, [(.25, c0), (.75, c1)]); p = m.n("BsdfPrincipled", Roughness=rough); m.link(caustic_col(m, col, k), p.inputs["Base Color"])
    b = m.n("Bump", Strength=bump, Distance=.05); m.t.links.new(tex.outputs[0], b.inputs["Height"]); m.t.links.new(b.outputs[0], p.inputs["Normal"]); return m.surf(p)


def branch_coral(rng, mat, h=1.0, depth=5, spread=.55, r0=.075, n0=6):
    V, F, T = [], [], []; N = 8
    def tube(p, d, l, r, lv):
        d = d / np.linalg.norm(d); a = np.cross(d, [.3, .5, .81]); a /= np.linalg.norm(a); b = np.cross(d, a); base = len(V); S = 5
        bend = rng.normal(0, .10, 3)
        for s in range(S + 1):
            t = s / S; c = p + d * l * t + bend * l * t * t; rr = r * (1 - .28 * t) * (1 if lv < depth or t < .8 else .75)
            for q in range(N): an = q / N * PI2; V.append(c + rr * (a * math.cos(an) + b * math.sin(an))); T.append(min(1, (lv + t) / (depth + 1)))
        F.extend((base + s * N + q, base + s * N + (q + 1) % N, base + (s + 1) * N + (q + 1) % N, base + (s + 1) * N + q) for s in range(S) for q in range(N))
        e = p + d * l + bend * l; i = len(V); V.append(e + d * r * .5); T.append(min(1, (lv + 1) / (depth + 1)))
        F.extend((base + S * N + q, base + S * N + (q + 1) % N, i, i) for q in range(N))
        if lv < depth:
            for _ in range(rng.integers(2, 4)):
                nd = d + rng.normal(0, spread, 3); nd[2] = abs(nd[2]) * .7 + .35; tube(e - d * r * .3, nd, l * rng.uniform(.66, .92), r * .72, lv + 1)
    for _ in range(n0):
        a = rng.random() * PI2; tube(np.zeros(3), np.array([math.cos(a) * .7, math.sin(a) * .7, 1]), h * .27, r0 * h, 0)
    F4 = [f for f in F if f[2] != f[3]]; F3 = [f[:3] for f in F if f[2] == f[3]]
    # one mesh, tips as degenerate-free quads
    F4 += [(a, b, c, c) for a, b, c in F3]
    me = mesh("coral", V, [f for f in F4 if f[2] != f[3]], mat, attrs={"t": T}); mesh_t = mesh("coraltips", V, F3, mat, attrs={"t": T}); mesh_t.parent = me
    return me


def blob_coral(rng, mat, r=1.0, kind="brain"):
    def fn(u, v):
        a, e = u * PI2, v * math.pi * .56; x, y, z = np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e)
        n = fbm2(x * 2 + z, y * 2 - z, int(rng.integers(99)), 3, 1.1) * .16
        w = fbm2(x * 5 + z * 3, y * 5 - z * 3, 5, 3, 1.4); g = np.abs(np.sin(w * 9 + 4 * x)) ** .7 * (.045 if kind == "brain" else .0)
        k = r * (1 + n + g) ; return x * k * 1.15, y * k * 1.15, z * k * .8
    return grid(220, 120, fn, "blob", mat)


def fan_coral(rng, mat, h=1.0):
    V, F = [], []
    def go(p, d, l, w, lv):
        q = p + d * l; n = np.array([-d[1], d[0]]); b = len(V)
        for c, s in ((p, 1), (q, .75)): V.extend([(c[0] - n[0] * w * s, 0, c[1] - n[1] * w * s), (c[0] + n[0] * w * s, 0, c[1] + n[1] * w * s)])
        F.append((b, b + 1, b + 3, b + 2))
        if lv < 8:
            for sg in (-1, 1):
                a = sg * rng.uniform(.15, .5); dd = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); go(q, dd, l * rng.uniform(.72, .92), w * .74, lv + 1)
    go(np.zeros(2), np.array([0, 1.]), h * .2, h * .02, 0); return mesh("fan", V, F, mat, smooth=False)


def anemone(rng, mat, n=130, h=.5):
    V, F, T = [], [], []; N = 6; S = 7
    for _ in range(n):
        a, q = rng.random() * PI2, math.sqrt(rng.random()) * h * .55; b = len(V); ld = np.array([math.cos(a), math.sin(a)]) * (q / h) * 1.1 + rng.normal(0, .22, 2); l = h * rng.uniform(.75, 1.15)
        for s in range(S + 1):
            t = s / S; c = np.array([math.cos(a) * q + ld[0] * l * t * t, math.sin(a) * q + ld[1] * l * t * t, l * t]); r = h * .034 * (1 - .35 * t) * (1.5 if s == S - 1 else .5 if s == S else 1)
            for k in range(N): V.append((c[0] + r * math.cos(k / N * PI2), c[1] + r * math.sin(k / N * PI2), c[2])); T.append(t)
        F.extend((b + s * N + k, b + s * N + (k + 1) % N, b + (s + 1) * N + (k + 1) % N, b + (s + 1) * N + k) for s in range(S) for k in range(N))
    return mesh("anemone", V, F, mat, attrs={"t": T})


def S_(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixa(a, b, t): return np.float32(a) * (1 - t[..., None]) + np.float32(b) * t[..., None]


# ------------------------------------------------------------------- fish --
# Skin and fins are painted as 2K textures (scales, gill covers, fin rays)
# on modelled bodies. u: 0 snout .. 1 tail base; v: -1 belly .. 1 back.
SHAPE = dict(tang=(.60, .13), angel=(.62, .17), butterfly=(.62, .12), chromis=(.40, .14))
PROFILE = {"tang": ((0, .05, .11, .18, .30, .48, .66, .80, .90, 1), (.05, .17, .38, .64, .90, 1, .93, .62, .29, .16)),
           "angel": ((0, .04, .10, .20, .40, .60, .78, .90, 1), (.09, .26, .50, .80, 1, .96, .68, .32, .20)),
           "butterfly": ((0, .05, .10, .15, .26, .45, .65, .82, .92, 1), (.04, .08, .15, .40, .78, 1, .95, .60, .28, .19)),
           "chromis": ((0, .05, .14, .34, .52, .72, .90, 1), (.08, .34, .66, 1, .96, .68, .30, .22))}
EYE = {"tang": (.175, .52), "angel": (.150, .40), "butterfly": (.165, .34), "chromis": (.12, .30)}


def wnoise(shape, cells, seed, octaves=3):
    """Smooth noise in -1..1 (cubic-resized random grids)."""
    import cv2
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); a = 1.0
    for o in range(octaves):
        g = r.uniform(-1, 1, (cells * 2 ** o + 3, cells * 2 ** (o + 1) + 3)).astype(np.float32)
        out += a * cv2.resize(g, shape[::-1], interpolation=cv2.INTER_CUBIC); a *= .5
    return out / 1.75


def save_tex(rgb, name):
    import cv2
    s = np.clip(rgb, 0, 1); s = np.where(s <= .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055)
    p = str(TMP / f"{name}{os.getpid()}.png"); cv2.imwrite(p, (s[::-1, :, ::-1] * 255 + .5).astype(np.uint8)); return p


def paint_skin(kind, hu):
    """Colour and height maps, 2048 x 1024; hu(u) is half the body height."""
    N, M = 2048, 1024; u = np.broadcast_to(np.linspace(0, 1, N, dtype=np.float32), (M, N)).copy(); v = np.broadcast_to(np.linspace(-1, 1, M, dtype=np.float32)[:, None], (M, N)).copy()
    x = u * .82; z = v * hu(u[0])[None, :].astype(np.float32); n1 = wnoise((M, N), 5, 3); n2 = wnoise((M, N), 24, 9, 2)
    line = lambda d, w: S_(w, w * .35, np.abs(d))
    gill = .285 - .055 * (v - .05) ** 2 * 1.5                         # gill cover edge
    if kind == "angel":              # emperor angelfish: fine tilted lines, masked eye
        q = z * 1.0 - .20 * (x - .30) - .16 * (x - .30) ** 2 + .0035 * n1; st = np.sin(q * PI2 / .0305 + .5 * n2)
        c = mixa((.012, .045, .36), (1.0, .66, .035), S_(-.10, .22, st + .10 * n2))
        c = mixa(c, (.010, .035, .26), S_(.05, -.25, v + .55) * S_(.9, .55, u) * .85)                  # dark belly
        c = mixa(c, (1.0, .60, .02), S_(.90, .97, u))
        sh = .405 - .07 * v ** 2; c = mixa(c, (.004, .008, .035), S_(.050, .040, np.abs(u - sh + .035)) * S_(-.62, -.35, v))   # shoulder patch
        c = mixa(c, (.05, .42, .95), line(u - sh - .012, .009) * S_(-.62, -.35, v))
        face = S_(gill + .012, gill - .004, u); c = mixa(c, mixa((.05, .22, .42), (.10, .36, .62), S_(-.6, .7, v + .3 * n1)), face)
        mk = u - (.150 + .035 * v + .02 * v ** 2); c = mixa(c, (.004, .008, .035), S_(.050, .042, np.abs(mk)) * face)
        for e in (-.054, .054): c = mixa(c, (.05, .50, 1.0), line(mk - e, .007) * face)
        c = mixa(c, (.72, .78, .80), S_(.085, .045, u + .04 * v))
    elif kind == "tang":
        c = mixa((.93, .50, .006), (1.0, .66, .012), S_(-1, .6, v + .25 * n1)); c = mixa(c, (.72, .30, .004), S_(.2, .9, wnoise((M, N), 12, 5)) * .28)
        c = mixa(c, (.96, .92, .82), S_(.07, .02, np.abs(v)) * S_(.885, .91, u) * S_(.985, .965, u)); c = mixa(c, (.88, .52, .10), S_(.09, .02, u) * .6)
    elif kind == "butterfly":
        c = mixa((.88, .88, .84), (1.0, .64, .015), S_(.38, .92, u + v * .24 + .05 * n1))
        k = x * 1.0 + np.abs(z + .02) * .75 + .004 * n1; c = mixa(c, (.16, .15, .17), S_(.55, .92, np.cos(k * PI2 / .052)) * S_(.27, .33, u) * S_(.86, .74, u) * .72)
        c = mixa(c, (.006, .006, .008), S_(.046, .036, np.abs(u - .165 - .035 * v))); c = mixa(c, (.98, .95, .85), line(u - .215 - .035 * v, .006))
        c = mixa(c, (.006, .006, .008), S_(.040, .030, np.abs(u - .925))); c = mixa(c, (1.0, .60, .02), S_(.965, .975, u)); c = mixa(c, (.75, .52, .22), S_(.07, .02, u) * .7)
    else:
        c = mixa((.60, .92, .86), (.035, .40, .56), S_(-.8, .6, v + .2 * n1)); c = mixa(c, (.2, .80, .70), S_(.25, .0, np.abs(v - .1)) * .5)
    # overlapping scales
    sx, sz = (.0115, .0100) if kind != "chromis" else (.018, .015)
    H1 = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1; body = S_(gill + .0, gill + .05, u)
    gx, gz = x / sx + .10 * n2, z / sz; r = np.ones_like(gx); cx, row = np.zeros_like(gx), np.zeros_like(gx); done = np.zeros(gx.shape, bool); i0 = np.floor(gx)
    for di in (-1, 0, 1, 2):              # rounded scales; those nearer the head lie on top
        ci = i0 + di; off = .5 * (ci % 2); cj = np.round(gz - off) + off; d = np.hypot((gx - ci) * .62, (gz - cj) * 1.0) / .80
        hit = (d < 1) & ~done; r = np.where(hit, d, r); cx = np.where(hit, ci, cx); row = np.where(hit, cj, row); done |= hit
    dome = np.clip(1 - r * r, 0, 1); edge = S_(.70, 1.0, r)
    c = c * (1 + ((H1(cx, row) - .5) * .16 - edge * .26 + (dome - .5) * .12) * (.25 + .75 * body))[..., None]
    g = np.abs(u - gill); gm = S_(.95, .7, np.abs(v)); c = c * (1 - .50 * S_(.010, .001, g) * gm)[..., None] * (1 + .16 * S_(.030, .008, np.abs(u - gill + .020)) * gm)[..., None]
    lat = np.abs(v - (.42 - .5 * (u - .45) ** 2 - .28 * S_(.6, 1, u))); c = c * (1 - .16 * S_(.020, .004, lat) * body)[..., None]        # lateral line
    mo = np.abs(v + .30 + 2.2 * u); c = c * (1 - .75 * S_(.10, .02, mo) * S_(.055, .045, u))[..., None]                                  # mouth
    ex, ev = EYE[kind]; d = np.hypot((u - ex) * .82, z - ev * float(hu(np.array([ex]))[0])); c = c * (1 - .35 * S_(.040, .026, d))[..., None]
    c = c * (.80 + .20 * S_(-1.0, .1, v))[..., None]
    hgt = dome * (.30 + .70 * body) * .55 + .45 * S_(-.012, .004, gill - u + .0) * gm - .5 * S_(.10, .02, mo) * S_(.055, .045, u)
    return save_tex(c, kind + "skin"), save_tex(np.repeat(np.clip(hgt * .8 + .1, 0, 1)[..., None] ** 2.2, 3, 2), kind + "hgt")


def paint_fin(kind, part, rays):
    """Rayed fin; t (x axis) along the root, s (y axis) from root to tip."""
    N, M = 1536, 384; t = np.broadcast_to(np.linspace(0, 1, N, dtype=np.float32), (M, N)); s = np.broadcast_to(np.linspace(0, 1, M, dtype=np.float32)[:, None], (M, N)); n1 = wnoise((M, N), 4, 7)
    fc = {"tang": (1.0, .62, .012), "angel": (.012, .05, .34), "butterfly": (1.0, .64, .03), "chromis": (.12, .58, .62)}[kind]
    c = np.broadcast_to(np.float32(fc), (M, N, 3)).copy()
    if kind == "angel" and part == "tail": c[:] = (1.0, .60, .02)
    if kind == "angel" and part == "dorsal":
        c = mixa(c, (1.0, .64, .04), S_(-.05, .25, np.sin((s * 3.1 + t * 2.6 + .06 * n1) * PI2)) * S_(.10, .22, t) * S_(1.0, .82, s)); c = mixa(c, (.05, .42, .95), S_(.93, .965, s))
    if kind == "angel" and part == "anal": c = mixa(c, (.05, .36, .85), S_(.35, .8, np.sin((s * 4.6 + .1 * n1) * PI2)) * .8); c = mixa(c, (.05, .42, .95), S_(.93, .965, s))
    if kind == "butterfly" and part in ("dorsal", "anal"): c = mixa(c, (.006, .006, .008), S_(.86, .89, s) * S_(.975, .955, s)); c = mixa(c, (.95, .90, .75), S_(.97, .985, s))
    if kind == "butterfly" and part == "tail": c = mixa(c, (.006, .006, .008), S_(.055, .035, np.abs(s - .72))); c = mixa(c, (.85, .84, .78), S_(.78, .82, s))
    ph = t * rays; br = np.abs(np.sin(ph * PI2 / 2)) ** 1.5 * S_(.95, .45, s) + np.abs(np.sin(ph * PI2)) ** 1.5 * S_(.25, .8, s); ray = S_(.75, 1.0, br); web = S_(0, .5, np.abs((ph % 1) - .5) * 2)
    seg = .5 + .5 * np.sin(s * 95 + 3 * n1); c = c * (.74 + .30 * ray + .10 * web - .07 * seg * ray + .06 * n1)[..., None] * (1.05 - .22 * S_(.25, 0, s))[..., None]
    return save_tex(c, kind + part), save_tex(np.repeat(np.clip(.25 + .6 * ray, 0, 1)[..., None] ** 2.2, 3, 2), kind + part + "h")


def tex_mat(name, col, hgt, bump, dist, rough, coat, trans=0.0, sss=0.0, k=.5, clear=0.0):
    m = Mat(name); at = m.t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "tuv"; im = {}
    for key, p in (("c", col), ("h", hgt)):
        nd = m.t.nodes.new("ShaderNodeTexImage"); nd.image = bpy.data.images.load(p); nd.image.pack(); nd.extension = "EXTEND"; nd.interpolation = "Cubic"; m.t.links.new(at.outputs["Vector"], nd.inputs["Vector"]); im[key] = nd
    bp = m.n("Bump", Strength=bump, Distance=dist); m.t.links.new(im["h"].outputs["Color"], bp.inputs["Height"]); cc = caustic_col(m, im["c"].outputs["Color"], k, 1.6)
    p = m.n("BsdfPrincipled", Roughness=rough); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .12; p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.03, .02, .01)
    m.link(cc, p.inputs["Base Color"]); m.t.links.new(bp.outputs[0], p.inputs["Normal"])
    if not trans: return m.surf(p)
    tl = m.n("BsdfTranslucent"); m.t.links.new(im["c"].outputs["Color"], tl.inputs["Color"]); both = m.mix(p, tl, trans); return m.surf(m.mix(both, m.n("BsdfTransparent"), clear) if clear else both)


def fish(kind, rng, swim=.12):
    """Unit-length fish pointing to -X: painted body, rayed fins, wet eyes."""
    from scipy.interpolate import PchipInterpolator as PI
    D, wid = SHAPE[kind]; nu, nv = 260, 160; u = np.linspace(0, 1, nu) ** 1.15; hf = PI(*PROFILE[kind]); hu = lambda q: D * .5 * hf(q)
    h = hu(u); w = wid * .5 * PI((0, .05, .15, .30, .5, .75, .92, 1), (.12, .36, .78, 1, .88, .45, .16, .08))(u); h[0] *= .3; w[0] *= .3
    X = -.44 + .82 * u; bend = lambda x: swim * (np.maximum(x + .1, 0) ** 2) * 1.6
    a = np.linspace(0, PI2, nv, endpoint=False); a = a - .22 * np.sin(2 * a) * 0; ca, sa = np.cos(a), np.sin(a); V = []
    for i in range(nu): V.append(np.stack([np.full(nv, X[i]), bend(X[i]) + w[i] * np.sign(ca) * np.abs(ca) ** .85, h[i] * sa * np.where(sa < 0, .94, 1)], 1))
    V = np.concatenate(V); U = np.repeat(u, nv); Vv = np.tile(sa, nu); i = np.arange(nv); j = (i + 1) % nv
    F = np.concatenate([np.stack([k * nv + i, k * nv + j, (k + 1) * nv + j, (k + 1) * nv + i], 1) for k in range(nu - 1)])
    skin = tex_mat("skin-" + kind, *paint_skin(kind, hu), .55, .006, .34, .35, sss=.10)
    body = mesh("fish", V, F, skin, attrs={"tuv": np.stack([U, (Vv + 1) / 2, 0 * U], 1)})
    H = lambda uu, s: float(hu(uu)) * s; XX = lambda uu: -.44 + .82 * uu; mats = {}
    def membrane(part, root, tip, rays, M=150, K=22, y=None, scallop=.010):
        """root(t), tip(t) -> (x, z); the edge dips between rays, y follows the bend."""
        if part not in mats: mats[part] = tex_mat("fin-" + kind + part, *paint_fin(kind, part, rays), .5, .006, .42, .15, trans=.42, clear=.42 if part == 'pec' else 0)
        V, T = [], []
        for q in range(M):
            t = q / (M - 1); r, e = np.array(root(t), float), np.array(tip(t), float); d = e - r; L = np.linalg.norm(d) + 1e-9; e = e - d / L * scallop * (.5 - .5 * abs(math.cos(t * rays * math.pi)))
            for k in range(K):
                s = k / (K - 1); pt = r * (1 - s) + e * s; cur = (0, 0) if y is None else y(t, s); V.append((pt[0], bend(pt[0]) + (cur[0] if y else .006 * math.sin(t * 7 + s * 2) * s), pt[1])); T.append((t, s, 0))
        o = mesh("fin", V, [(q * K + k, q * K + k + 1, (q + 1) * K + k + 1, (q + 1) * K + k) for q in range(M - 1) for k in range(K - 1)], mats[part], attrs={"tuv": np.array(T)}); o.parent = body; return o
    lf = {"tang": .095, "angel": .10, "butterfly": .10, "chromis": .085}[kind]; prof = lambda t, a: (math.sin(math.pi * min(1, max(0, t * .90 + a))) ** .6) * (.75 + .6 * t)
    membrane("dorsal", lambda t: (XX(.22 + .73 * t), H(.22 + .73 * t, .93)), lambda t: (XX(.235 + .80 * t), H(.22 + .73 * t, .93) + lf * prof(t, .06) + .004), 24)
    membrane("anal", lambda t: (XX(.50 + .45 * t), -H(.50 + .45 * t, .87)), lambda t: (XX(.53 + .52 * t), -H(.50 + .45 * t, .87) - lf * prof(t, .10) * .95 - .004), 16)
    fk = {"chromis": .11, "tang": .035}.get(kind, .004); th = float(h[-1]) * .92; ty = .165 if kind != "chromis" else .15
    membrane("tail", lambda t: (.372, th * (2 * t - 1)), lambda t: (.565 - fk * (1 - (2 * t - 1) ** 2) * 1.2 - (.025 * abs(2 * t - 1) ** 3 if kind != "chromis" else 0), ty * math.sin((2 * t - 1) * 1.35) / math.sin(1.35)), 13)
    for sg in (-1, 1):                                                                # pectoral and pelvic fins
        r0 = np.array([XX(.335), -.045]); y0 = float(np.interp(.335, u, w)) * .95
        tip = lambda t: r0 + np.array([.135 * (.50 + .60 * math.sin(math.pi * (t * .75 + .12))) * math.cos(-.75 + 1.25 * t), .135 * (.50 + .60 * math.sin(math.pi * (t * .75 + .12))) * math.sin(-.75 + 1.25 * t)])
        membrane("pec", lambda t: r0 + np.array([0, (t - .5) * .045]), tip, 11, 90, 14, y=lambda t, s, sg=sg: (sg * (y0 + .060 * s - .02 * s * s),), scallop=.003)
        b0 = np.array([XX(.36), -H(.36, .86)]); y1 = float(np.interp(.36, u, w)) * .30
        membrane("pelvic", lambda t: b0 + np.array([.05 * t, .006 * t]), lambda t: b0 + np.array([.06 + .11 * (1 - t), -.105 * (1 - t) ** .8 - .012]), 6, 60, 12, y=lambda t, s, sg=sg: (sg * (y1 + .03 * s),), scallop=.004)
    ex, ev = EYE[kind]; R = .025 if kind != "chromis" else .027; z = H(ex, ev); yb = float(np.interp(ex, u, w)) * (1 - ev ** 2) ** .425
    gm = principled("pupil", (.002, .003, .004), .03, coat=1.0); im = principled("iris", {"tang": (.16, .10, .05), "angel": (.70, .36, .03), "butterfly": (.05, .04, .035)}.get(kind, (.45, .38, .22)), .12, coat=1.0)
    for sg in (-1, 1):
        for rr, mt, off in ((R, im, -.52), (R * .74, gm, -.18)):
            o = sphere((XX(ex), sg * (yb + rr * off), z), rr, mt, 48); o.scale = (1, .80, 1); o.parent = body
    return body


def place(o, loc, size, yaw=0, pitch=0, roll=0):
    o.location = loc; o.scale = (size,) * 3; o.rotation_euler = (math.radians(roll), math.radians(pitch), math.radians(yaw)); return o


def copy_tree(o):
    c = o.copy(); bpy.context.collection.objects.link(c)
    for k in o.children: q = k.copy(); bpy.context.collection.objects.link(q); q.parent = c
    return c


def rays(w, h, seed=0, n=26, cx=.5, spread=1.0):
    """Soft god rays falling from the surface (screen-space, additive)."""
    import cv2
    q = 4; W_, H_ = w // q, h // q; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); xx /= W_; yy /= H_; r = np.random.default_rng(seed); out = np.zeros((H_, W_), np.float32)
    ang = (xx - cx) / (yy + .55)
    for _ in range(n): a, ww = r.uniform(-1.1, 1.1) * spread, r.uniform(.008, .05); out += r.uniform(.3, 1) * np.exp(-((ang - a) / ww) ** 2) * np.exp(-yy * r.uniform(1.3, 2.6))
    return cv2.resize(cv2.GaussianBlur(out, (0, 0), 2), (w, h))[..., None]
