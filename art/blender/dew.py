"""Dewdrops: water beads on fresh blades of grass, sky and sun behind."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
import cv2
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP, bounces=14); rng = np.random.default_rng(6); bpy.context.scene.cycles.transmission_bounces = 14
AZ, EL = -48, 36; env = np.minimum(sky("env", 1024, 512, "dew", cover=.40, scale=.6, seed=6, top=3000, sunaz=AZ, sunel=EL, steps=70, disc=0), 6); v = np.linspace(1, -1, 512)[:, None, None]
gr = np.float32([.10, .40, .02]) * (1 + .5 * np.exp(-((v + .15) / .2) ** 2)); k = np.clip(-v / .06, 0, 1); env = (env * (1 - k) + gr * k).astype(np.float32); world(env, AZ, EL, sun=5.5, sun_size=.03)
camera((0, 0, 0), 0, 0, 34, focus=5.0, fstop=.42)
m = Mat("leaf"); tc = m.attr("across"); ln = m.attr("along"); sn = m.n("Math", Value=tc.outputs["Fac"]); sn.operation = "MULTIPLY"; sn.inputs[1].default_value = 58; si = m.n("Math", Value=sn); si.operation = "SINE"
nz = m.n("TexNoise", Vector=m.n("TexCoord").outputs["Object"], Scale=9.0, Detail=4.0); s2 = m.n("Math", Value=si); s2.operation = "MULTIPLY_ADD"; s2.inputs[1].default_value = .22; m.link(nz, s2.inputs[2])
col = m.ramp(s2, [(.25, (.045, .24, .008)), (.55, (.13, .46, .015)), (.85, (.34, .70, .06))]); b = m.n("Bump", Strength=.35, Distance=.012); m.t.links.new(si.outputs[0], b.inputs["Height"])
p = m.n("BsdfPrincipled", Base_Color=col, Roughness=.32); m.t.links.new(b.outputs[0], p.inputs["Normal"]); p.inputs["Coat Weight"].default_value = .35; leaf = m.surf(m.mix(p, m.n("BsdfTranslucent", Color=col), .40))
wm = Mat("w"); gs = wm.n("BsdfGlass", Roughness=0.0, IOR=1.333); lp = wm.n("LightPath")
water = wm.surf(wm.mix(gs, wm.n("BsdfTransparent", Color=(.93, .98, .95, 1)), lp.outputs["Is Shadow Ray"]))      # light passes through the drops
def blade(p0, p1, p2, w0, roll, drops=0, rr=(.03, .16)):
    p0, p1, p2 = map(np.float64, (p0, p1, p2)); N, M = 260, 41; V, A, L = [], [], []; fr = []
    for i in range(N):
        t = i / (N - 1); c = p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t; d = 2 * (p1 - p0) * (1 - t) + 2 * (p2 - p1) * t; d /= np.linalg.norm(d); s = np.cross(d, [math.sin(roll), -math.cos(roll) * .55, .9]); s /= np.linalg.norm(s); n = np.cross(s, d); n = n if (np.dot(n, fr[-1][2]) if fr else n[2]) > 0 else -n; s = np.cross(d, n); w = w0 * (1 - t ** 2.6) + .004; fr.append((c, s, n, w))
        for j in range(M): q = j / (M - 1) * 2 - 1; V.append(c + s * q * w + n * (.30 * w * abs(q) ** 1.6)); A.append(q); L.append(t)
    F = [(i * M + j, i * M + j + 1, (i + 1) * M + j + 1, (i + 1) * M + j) for i in range(N - 1) for j in range(M - 1)]; mesh("blade", V, F, leaf, attrs={"across": A, "along": L}); put = []
    for _ in range(drops * 14):
        if len(put) >= drops: break
        i = int(rng.uniform(.03, .95) * N); c, s, n, w = fr[i]; q = rng.uniform(-.8, .8); r = rr[0] + (rr[1] - rr[0]) * rng.random() ** 3.2; pt = c + s * q * w + n * (.30 * w * abs(q) ** 1.6)
        if all(np.linalg.norm(pt - x) > (r + y) * 1.12 for x, y in put):
            put.append((pt, r)); o = sphere(pt + n * r * .52, r, water, 64 if r > .05 else 24); o.rotation_euler = Vector(n).to_track_quat("Z", "Y").to_euler(); o.scale = (1.06, 1.06, .74)
blade((-3.4, 4.3, -1.35), (-.6, 5.0, .55), (2.5, 5.7, .05), .36, .3, 95, (.018, .17))
blade((3.2, 5.5, -1.7), (1.3, 5.3, .5), (-1.6, 5.9, 1.25), .27, -.5, 60, (.015, .12))
blade((-2.6, 7.2, -2), (-1.7, 7.0, .6), (-2.7, 6.8, 2.1), .26, .8, 30, (.03, .11)); blade((1.4, 8.6, -2.2), (2.6, 8.4, .8), (3.6, 8.2, 1.4), .30, -.2, 26, (.03, .12)); blade((.1, 9.6, -2.4), (.5, 9.6, .4), (-.6, 9.4, 1.9), .26, .4, 14, (.04, .12)); blade((-1.3, 3.3, -1.3), (.4, 3.5, -.72), (2.0, 3.9, -1.0), .16, .2, 20, (.012, .06))
c = (1.62, 5.52, -.36); 
fg = render(); y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(0, 1, W)[None, :, None]; st = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
bg = np.float32([.10, .46, 1.0]) * (1 - st(.0, .65, y)) + np.float32([.52, .88, 1.05]) * st(0, .65, y); t = st(.52, .92, y + .06 * np.sin(x * 5 + 1)); bg = bg * (1 - t) + np.float32([.22, .62, .035]) * t; g = np.exp(-(((x - .16) * 1.78) ** 2 + (y - .10) ** 2) / .10); bg = bg + g * np.float32([.9, .85, .6]); bg = np.broadcast_to(bg, (H, W, 3)).astype(np.float32).copy()
q = 1; bw, bh = W // q, H // q; lay = np.zeros((bh, bw, 3), np.float32)
for _ in range(95):
    cx, cy, r = rng.random() * bw, rng.random() * bh, bw * rng.uniform(.010, .042); cl_ = np.float32([.9, 1.0, .55] if cy > bh * .5 else [.95, 1.0, 1.05]) * rng.uniform(.05, .26); tmp = np.zeros((bh, bw), np.float32); D = np.hypot(*np.meshgrid(np.arange(bw) - cx, np.arange(bh) - cy)); tmp = (np.clip(r - D, 0, 1) * (1 + .5 * np.clip((D - r * .93) / (r * .03), 0, 1))).astype(np.float32); lay += tmp[..., None] * cl_
bg += cv2.resize(cv2.GaussianBlur(lay, (0, 0), bw / 900), (W, H)); im = over(fg, bg); np.save(TMP / "dew.npy", im.astype(np.float16)); save(grade(im, 1.0, bloom=.24, sat=1.08), sys.argv[1])
