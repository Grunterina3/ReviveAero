"""Coral Lagoon: sunlit reef with modelled fish. usage: lagoon.py OUT W H SPP"""
import sys, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sea import *
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP); rng = np.random.default_rng(8)
eh, ew = 256, 512; v = np.linspace(1, -1, eh)[:, None]; env = np.where(v > 0, 1, 0) * 0 + np.clip(v, 0, 1) ** .8
E = np.float32([.02, .22, .34]) * (1 - np.clip(v, 0, 1))[..., None] + np.float32([.55, 1.25, 1.40]) * (np.clip(v, 0, 1) ** 1.2)[..., None] + np.float32([.10, .16, .12]) * np.clip(-v, 0, 1)[..., None]
world(np.broadcast_to(E, (eh, ew, 3)).astype(np.float32).copy(), -30, 66, sun=4.6, strength=.75, sun_color=(1, .98, .88), sun_size=.03)
camera((0, 0, 1.55), 6.0, 0, 58, focus=6.2, fstop=5.0)
def hz(x, y): return -.35 + .10 * fbm2(x, y, 2, 4, .4) + .30 * np.exp(-((x + 5.5) / 3) ** 2) + .55 * np.exp(-((x - 5.4) / 2.6) ** 2 - ((y - 8) / 4) ** 2) + .02 * np.sin((x * .5 + y + .7 * fbm2(x, y, 7, 3, .3)) * 9)
grid(500, 500, lambda u, v: (lambda y: (lambda x: (x, y, hz(x, y)))((u - .5) * (6 + 1.5 * y)))(1.0 + 60 * v ** 2), "sand", reef_mat("sand", (.40, .33, .21), (.60, .52, .37), 14, .8, .25, .9))
Z = lambda x, y: float(hz(np.array(float(x)), np.array(float(y))))
mats = [reef_mat("c1", (.60, .05, .16), (1.0, .55, .50), attr="t"), reef_mat("c2", (.85, .25, .02), (1.0, .72, .28), attr="t"), reef_mat("c3", (.26, .10, .62), (.72, .55, 1.0), attr="t"), reef_mat("c4", (.05, .35, .55), (.45, .90, 1.0), attr="t"), reef_mat("c5", (.62, .52, .10), (.95, .92, .50), attr="t")]
br = [branch_coral(rng, m, 1.0, 4 if k != 2 else 5, .5) for k, m in enumerate(mats)]
bl = [blob_coral(rng, reef_mat("b1", (.22, .34, .06), (.62, .72, .20), 5, .6, .5)), blob_coral(rng, reef_mat("b2", (.50, .16, .30), (.88, .48, .56), 5, .6, .5)), blob_coral(rng, reef_mat("b3", (.45, .30, .10), (.80, .62, .30), 5, .6, .5))]
fans = [fan_coral(rng, reef_mat("f1", (.55, .02, .30), (.95, .22, .62), 5, .5, .1)), fan_coral(rng, reef_mat("f2", (.90, .40, .02), (1, .66, .12), 5, .5, .1))]
an = [anemone(rng, reef_mat("a1", (.10, .42, .28), (.92, .95, .62), attr="t")), anemone(rng, reef_mat("a2", (.48, .12, .42), (1.0, .72, .92), attr="t"))]
used = set()
def put(o, x, y, s, dz=0, yaw=None):
    c = copy_tree(o) if id(o) in used else o; used.add(id(o)); return place(c, (x, y, Z(x, y) + dz * s), s, rng.uniform(0, 360) if yaw is None else yaw)
layout = [(bl[0], -4.0, 7.4, .95), (bl[1], -5.6, 8.6, 1.25), (br[0], -3.0, 6.6, 1.15), (br[2], -4.9, 6.4, 1.2), (br[1], -6.3, 7.4, 1.5), (an[0], -2.5, 5.6, .85), (bl[2], -2.2, 6.9, .42), (br[4], -3.9, 5.5, .7), (an[1], -4.3, 5.2, .7),
          (bl[1], 4.6, 7.4, 1.0), (bl[0], 6.2, 8.4, 1.4), (br[1], 3.5, 6.6, 1.1), (br[3], 5.2, 6.2, 1.25), (br[2], 6.4, 7.0, 1.5), (br[0], 4.4, 5.6, .85), (an[1], 3.0, 5.7, .8), (bl[2], 2.4, 7.0, .5), (an[0], 3.7, 5.0, .6), (br[4], 2.0, 8.2, .8)]
for o, x, y, s in layout: put(o, x, y, s)
put(fans[0], -5.5, 7.7, 2.3, yaw=8); put(fans[1], 5.7, 7.6, 2.1, yaw=-12); put(fans[0], 3.2, 9, 1.7, yaw=5); put(fans[1], -2.9, 8.6, 1.5, yaw=14)
for _ in range(46):
    sg = rng.choice([-1, 1]); y = rng.uniform(9, 22); x = sg * rng.uniform(.25, .75) * y + rng.normal(0, .8); o = (br + bl)[rng.integers(8)]; put(o, x, y, rng.uniform(.8, 1.9))
F = {k: fish(k, rng, sw) for k, sw in (("tang", .10), ("angel", -.10), ("butterfly", .12), ("chromis", .14))}
place(F["tang"], (-1.45, 5.6, 2.40), 1.25, yaw=188, pitch=5); place(copy_tree(F["tang"]), (-3.0, 8.2, 3.2), 1.25, yaw=200, pitch=-6); place(copy_tree(F["tang"]), (-.2, 10.5, 2.7), 1.2, yaw=170, pitch=4)
place(F["angel"], (1.75, 6.0, 1.85), 1.35, yaw=-14, pitch=4)
place(F["butterfly"], (.15, 5.2, 1.15), .70, yaw=195, pitch=-7); place(copy_tree(F["butterfly"]), (-.62, 5.7, .85), .66, yaw=205, pitch=5); place(copy_tree(F["butterfly"]), (3.0, 7.2, 3.05), .85, yaw=8, pitch=-5)
# soft fill from beside the camera, like an underwater photographer's strobe
fl = bpy.data.lights.new("fill", "AREA"); fl.shape = "DISK"; fl.size = 2.4; fl.energy = 190; fl.specular_factor = .3; fl.color = (1, .96, .88); fo = bpy.data.objects.new("fill", fl); bpy.context.collection.objects.link(fo); fo.location = (-.6, -.8, 3.4)
fo.rotation_euler = (Vector((0, 6.4, 1.9)) - fo.location).to_track_quat("-Z", "Y").to_euler()
first = True
for i in range(34):
    p = (2.0 + rng.normal(0, 1.7), 11 + rng.normal(0, 1.5), 4.3 + rng.normal(0, .7)); o = F["chromis"] if first else copy_tree(F["chromis"]); first = False; place(o, p, rng.uniform(.40, .56), yaw=rng.normal(-8, 10), pitch=rng.normal(3, 7))
# the surface overhead, glittering
sm = Mat("surface"); e = sm.n("Emission", Strength=1.0); m0 = sm.n("RGB"); m0.outputs[0].default_value = (.50, .95, 1.0, 1); sm.link(caustic_col(sm, m0, 0, .55), e.inputs["Color"])
geo = sm.n("NewGeometry"); vor = sm.t.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "SMOOTH_F1"; vor.inputs["Scale"].default_value = .55; ns = sm.n("TexNoise", Vector=geo.outputs["Position"], Scale=.5, Detail=4.0); sm.link(ns.outputs["Color"], vor.inputs["Vector"]); vor.inputs["Scale"].default_value = 7
r = sm.ramp(vor.outputs["Distance"], [(.10, (.03, .42, .62)), (.42, (.14, .74, .90)), (.62, (1.5, 1.9, 1.9))]); sm.link(r, e.inputs["Color"])
mesh("surf", [(-80, -5, 7), (80, -5, 7), (80, 120, 7), (-80, 120, 7)], [(0, 1, 2, 3)], sm.surf(e), smooth=False).visible_shadow = False
ab = principled("airbubble", (1, 1, 1), 0.0, trans=1.0, ior=.752)
for i in range(60): t = rng.random(); sphere((-.2 + .30 * math.sin(t * 9) + rng.normal(0, .10), 7.4 + rng.normal(0, .2), .4 + 6.2 * t), rng.uniform(.02, .075) * (1 + t), ab, 24)
for i in range(26): t = rng.random(); sphere((2.55 + .18 * math.sin(t * 7) + rng.normal(0, .06), 5.4, .3 + 4.6 * t), rng.uniform(.015, .05) * (1 + t), ab, 24)
t = time.time(); fg = render(); print("render", time.time() - t); d = depth(); d = np.where(d > 0, d, 200)
yy = np.linspace(0, 1, H)[:, None, None]; wc = np.float32([.035, .52, .72]) * (1 - yy) + np.float32([.002, .15, .34]) * yy; wc = np.broadcast_to(wc, (H, W, 3))
absorb = np.exp(-np.maximum(d - 5, 0)[..., None] * np.float32([.085, .012, .006])); a = (1 - np.exp(-np.maximum(d - 6.0, 0) / 15))[..., None]
im = (fg[..., :3] + (1 - fg[..., 3:4]) * wc) * absorb * (1 - a) + wc * a; im = im + rays(W, H, 5, 30, .42) * np.float32([.10, .22, .22])
np.save(TMP / "lagoon.npy", im.astype(np.float16)); save(grade(im, .92, bloom=.16, sat=1.14, contrast=1.06), sys.argv[1])
