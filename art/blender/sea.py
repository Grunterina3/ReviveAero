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


def fish_pattern(kind, u, v):
    """u: 0 snout .. 1 tail base; v: -1 belly .. 1 back. Returns linear RGB."""
    n = 0 * u
    if kind == "tang":
        c = mixa((.95, .60, .010), (1.0, .62, .012), S_(-1, .8, v)); return mixa(c, (.95, .92, .80), S_(.05, .0, np.abs(v)) * S_(.90, .93, u))
    if kind == "angel":            # emperor-style diagonal stripes, dark mask
        st = np.sin((v * .55 + u * .28) * 40 + n * .5); c = mixa((.015, .05, .42), (1.0, .62, .02), S_(-.12, .28, st))
        c = mixa(c, (.02, .16, .60), S_(.34, .27, u)); c = mixa(c, (.004, .008, .05), S_(.045, .025, np.abs(u - .16 - .02 * v))); c = mixa(c, (.01, .02, .10), S_(.05, .03, np.abs(u - .335 + .06 * v ** 2)))
        c = mixa(c, (.85, .88, .92), S_(.10, .06, u)); return mixa(c, (1.0, .60, .02), S_(.93, .97, u))
    if kind == "butterfly":
        c = mixa((.90, .90, .84), (1.0, .66, .02), S_(.35, .85, u + v * .22)); ln = np.abs(((u * 1.0 + np.abs(v) * .20) * 13) % 1 - .5); c = mixa(c, (.25, .22, .18), S_(.10, .03, ln) * S_(.24, .32, u) * S_(.85, .7, u) * .7)
        c = mixa(c, (.01, .01, .012), S_(.050, .035, np.abs(u - .165 - .03 * v))); return mixa(c, (.01, .01, .012), S_(.045, .025, np.abs(u - .93)))
    c = mixa((.55, .90, .85), (.04, .42, .55), S_(-.8, .6, v)); return mixa(c, (.2, .75, .62), S_(.2, .0, np.abs(v - .1)) * .5)


SHAPE = dict(tang=(.60, .13, .30), angel=(.62, .16, .34), butterfly=(.62, .12, .30), chromis=(.40, .14, .26))


def fish(kind, rng, swim=.12):
    """Unit-length fish pointing to -X. Real mesh: body, rayed fins, eyes."""
    from scipy.interpolate import PchipInterpolator as PI
    D, wid, _ = SHAPE[kind]; nu, nv = 260, 120; u = np.linspace(0, 1, nu) ** 1.15
    pu, ph = {"tang": ((0, .05, .11, .18, .30, .48, .66, .80, .90, 1), (.05, .17, .38, .64, .90, 1, .93, .62, .29, .16)),
              "angel": ((0, .04, .10, .20, .40, .60, .78, .90, 1), (.07, .24, .50, .80, 1, .96, .68, .32, .20)),
              "butterfly": ((0, .05, .10, .15, .26, .45, .65, .82, .92, 1), (.04, .08, .15, .40, .78, 1, .95, .60, .28, .19)),
              "chromis": ((0, .05, .14, .34, .52, .72, .90, 1), (.08, .34, .66, 1, .96, .68, .30, .22))}[kind]
    h = D * .5 * PI(pu, ph)(u); w = wid * .5 * PI((0, .05, .15, .30, .5, .75, .92, 1), (.10, .34, .78, 1, .88, .45, .16, .09))(u); h[0] *= .3; w[0] *= .3
    X = -.44 + .82 * u; bend = lambda x: swim * (np.maximum(x + .1, 0) ** 2) * 1.6
    a = np.linspace(0, PI2, nv, endpoint=False); ca, sa = np.cos(a), np.sin(a); V, C = [], []
    for i in range(nu): V.append(np.stack([np.full(nv, X[i]), bend(X[i]) + w[i] * np.sign(ca) * np.abs(ca) ** .85, h[i] * sa * np.where(sa < 0, .94, 1)], 1))
    V = np.concatenate(V); U = np.repeat(u, nv); Vv = np.tile(sa, nu); i = np.arange(nv); j = (i + 1) % nv
    F = np.concatenate([np.stack([k * nv + i, k * nv + j, (k + 1) * nv + j, (k + 1) * nv + i], 1) for k in range(nu - 1)])
    col = fish_pattern(kind, U, Vv)
    m = Mat("fishskin"); at = m.t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; uv = m.t.nodes.new("ShaderNodeAttribute"); uv.attribute_name = "suv"
    sc = m.t.nodes.new("ShaderNodeTexVoronoi"); sc.inputs["Scale"].default_value = 1.0; m.link(uv.outputs["Vector"], sc.inputs["Vector"])
    bp = m.n("Bump", Strength=.22, Distance=.004); m.t.links.new(sc.outputs["Distance"], bp.inputs["Height"])
    p = m.n("BsdfPrincipled", Roughness=.30); p.inputs["Coat Weight"].default_value = .5; p.inputs["Subsurface Weight"].default_value = .12; p.inputs["Subsurface Radius"].default_value = (.03, .02, .01)
    m.link(caustic_col(m, at.outputs["Color"], .55, 1.6), p.inputs["Base Color"]); m.t.links.new(bp.outputs[0], p.inputs["Normal"]); skin = m.surf(p)
    body = mesh("fish", V, F, skin, attrs={"col": col, "suv": np.stack([U * 62, Vv * 62 * D * .75, 0 * U], 1)})
    # fins: thin rayed membranes
    fm = Mat("fin"); fa = fm.t.nodes.new("ShaderNodeAttribute"); fa.attribute_name = "col"; dp = fm.n("BsdfPrincipled", Base_Color=fa.outputs["Color"], Roughness=.35); tl = fm.n("BsdfTranslucent", Color=fa.outputs["Color"]); tr = fm.n("BsdfTransparent")
    fa2 = fm.attr("alpha"); fin = fm.surf(fm.mix(tr, fm.mix(dp, tl, .45), fa2.outputs["Fac"]))
    fc = {"tang": (1.0, .70, .03), "angel": (.02, .10, .45), "butterfly": (1.0, .68, .04), "chromis": (.25, .75, .75)}[kind]; tc = {"angel": (1.0, .62, .03)}.get(kind, fc)
    def membrane(root, tip, c, rays=16, y0=0.0, name="fin"):
        """root(t), tip(t) -> (x, z); y follows the body bend."""
        M, K = 90, 14; V, C, A = [], [], []
        for q in range(M):
            t = q / (M - 1); r, e = np.array(root(t)), np.array(tip(t))
            for k in range(K):
                s = k / (K - 1); pt = r * (1 - s) + e * s; ray = .5 + .5 * math.cos(t * rays * PI2); V.append((pt[0], bend(pt[0]) + y0 * s + .003 * ray * s, pt[1])); C.append(np.float32(c) * (.72 + .38 * ray) * (1 - .15 * s)); A.append((.96 - .42 * s) * (.80 + .20 * ray) + .1 * (s > .93))
        F = [(q * K + k, q * K + k + 1, (q + 1) * K + k + 1, (q + 1) * K + k) for q in range(M - 1) for k in range(K - 1)]
        o = mesh(name, V, F, fin, attrs={"col": np.array(C), "alpha": np.array(A)}); o.parent = body; return o
    H = lambda uu, s: float(np.interp(uu, u, h)) * s; XX = lambda uu: -.44 + .82 * uu
    lf = {"tang": .10, "angel": .11, "butterfly": .10, "chromis": .09}[kind]
    membrane(lambda t: (XX(.20 + .74 * t), H(.20 + .74 * t, .96)), lambda t: (XX(.27 + .78 * t), H(.20 + .74 * t, .96) + lf * (math.sin(math.pi * min(1, t * .93 + .10)) ** .55) * (1 + .5 * t)), fc, 20)
    membrane(lambda t: (XX(.46 + .48 * t), -H(.46 + .48 * t, .90)), lambda t: (XX(.52 + .53 * t), -H(.46 + .48 * t, .90) - lf * (math.sin(math.pi * min(1, t * .90 + .12)) ** .55) * (1 + .4 * t)), fc, 13)
    fk = {"chromis": .10, "tang": .035}.get(kind, .012); th = .055 * D * 1.3
    membrane(lambda t: (.375, th * (2 * t - 1)), lambda t: (.57 - fk * (1 - (2 * t - 1) ** 2) * 1.2 + .015 * abs(2 * t - 1), (.17 if kind != "chromis" else .15) * (2 * t - 1)), tc, 11)
    for sg in (-1, 1):             # pectoral fins
        M, K = 40, 10; V, C, A = [], [], []; r = np.array([XX(.34), sg * (np.interp(.34, u, w) * .96), -.02])
        for q in range(M):
            t = q / (M - 1); an = -.55 + 1.0 * t; ln = .16 * (.65 + .5 * math.sin(math.pi * (t * .8 + .1)))
            for k in range(K): s = k / (K - 1); ray = .5 + .5 * math.cos(t * 9 * PI2); V.append(r + np.array([ln * s * math.cos(an), sg * (.055 * s), ln * s * math.sin(an) + (t - .5) * .03])); C.append(np.float32(fc) * (.8 + .3 * ray)); A.append((.75 - .4 * s) * (.75 + .25 * ray))
        o = mesh("pec", V, [(q * K + k, q * K + k + 1, (q + 1) * K + k + 1, (q + 1) * K + k) for q in range(M - 1) for k in range(K - 1)], fin, attrs={"col": np.array(C), "alpha": np.array(A)}); o.parent = body
    ex, ez = {"tang": (.175, .16), "angel": (.155, .13), "butterfly": (.165, .10), "chromis": (.12, .08)}[kind]; R = .023 if kind != "chromis" else .026
    gm = principled("eyeblack", (.004, .005, .007), .04, coat=1.0); im = principled("iris", {"tang": (.10, .08, .05), "angel": (.75, .40, .03)}.get(kind, (.45, .38, .22)), .15, coat=1.0)
    for sg in (-1, 1):
        y = sg * (np.interp(ex, u, w) * .93); z = H(ex, 1) * ez / .30
        for rr, mt, dy in ((R, im, -.45), (R * .80, gm, -.02)):
            o = sphere((XX(ex), y + sg * rr * dy, z), rr, mt, 32); o.scale = (1, .62, 1); o.parent = body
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
