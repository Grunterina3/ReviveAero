"""Ocean Horizon: a bright tropical sea under trade-wind clouds."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP); rng = np.random.default_rng(5); AZ, EL, HF, PIT = 26, 30, 60, 2.5
SK = dict(cover=.40, scale=.62, seed=9, top=3100, sunaz=AZ, sunel=EL, alt=3, steps=170, sx=9, sy=4); world(sky("env", 2048, 1024, "ocean", **{**SK, "steps": 80, "disc": 0}), AZ, EL, sun=4.5, sun_size=.02); camera((0, 0, 3.0), PIT, 0, HF)
def waves(res, size, scale, wind, chop, t, seed):
    bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; md = o.modifiers.new("o", "OCEAN"); md.geometry_mode = "GENERATE"; md.resolution = md.viewport_resolution = res; md.spatial_size = size; md.wave_scale = scale; md.wind_velocity = wind; md.choppiness = chop; md.time = t; md.random_seed = seed; md.repeat_x = md.repeat_y = 1
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); co = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", co); bpy.data.objects.remove(o); return co.reshape(-1, 3)
co = waves(18, 60, .62, 7.5, 1.0, 2.0, 3); n = int(round(math.sqrt(len(co)))); co = co.reshape(n, n, 3); m1 = n - 1; Z = co[:m1, :m1, 2]; print("ocean", n, Z.std())
import cv2
def samp(x, y, s=1.0):
    u, v = (x / 60 / s % 1) * m1, (y / 60 / s % 1) * m1; a, b = np.floor(u).astype(int) % m1, np.floor(v).astype(int) % m1; f, g = u - np.floor(u), v - np.floor(v); A = lambda i, j: Z[j % m1, i % m1]
    return (A(a, b) * (1 - f) + A(a + 1, b) * f) * (1 - g) + (A(a, b + 1) * (1 - f) + A(a + 1, b + 1) * f) * g
def sea(u, v):
    y = 1.2 + 900 * v ** 3.6; x = (u - .5) * (7 + 1.45 * y); k = np.exp(-y / 420); return x, y, (samp(x, y) + .9 * samp(x * .8 + y * .6 + 11, y * .8 - x * .6, 2.7) + .25 * samp(y, x, .31)) * k
m = Mat("sea"); cd = m.t.nodes.new("ShaderNodeCameraData"); mr = m.n("MapRange", Value=cd.outputs["View Distance"]); mr.inputs["From Max"].default_value = 190; geo = m.n("NewGeometry"); hz_ = m.n("SeparateXYZ", Vector=geo.outputs["Position"])
col = m.ramp(mr, [(0, (.012, .42, .44)), (.25, (.006, .27, .40)), (1, (.004, .085, .26))]); up = m.n("MapRange", Value=hz_.outputs["Z"]); up.inputs["From Min"].default_value = -.2; up.inputs["From Max"].default_value = .75; up.inputs["To Min"].default_value = .55; up.inputs["To Max"].default_value = 1.7
sc = m.t.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; m.link(col, sc.inputs[0]); m.t.links.new(up.outputs[0], sc.inputs["Scale"]); nz = m.n("TexNoise", Vector=geo.outputs["Position"], Scale=3.2, Detail=5.0, Distortion=.6); bp = m.n("Bump", Strength=.10, Distance=.25); m.t.links.new(nz.outputs[0], bp.inputs["Height"])
p = m.n("BsdfPrincipled", Roughness=.045); m.link(sc, p.inputs["Base Color"]); m.t.links.new(bp.outputs[0], p.inputs["Normal"]); p.inputs["IOR"].default_value = 1.33; e = m.n("Emission", Strength=.20); m.link(sc, e.inputs[0]); ad = m.t.nodes.new("ShaderNodeAddShader"); m.link(p, ad.inputs[0]); m.link(e, ad.inputs[1])
grid(1300, 1500, sea, "sea", m.surf(ad)); bm = bubble_mat()
for x, y, z, r in [(-4.2, 10, 5.0, .80), (4.9, 12, 6.0, .50), (-6.6, 13, 3.4, .36), (2.6, 9, 3.6, .19), (-1.7, 10, 6.5, .22), (6.7, 13, 3.6, .24), (.9, 11, 4.9, .12)]: sphere((x, y, z), r, bm)
fg = render(); fg = haze(fg, depth(), (.55, .84, 1.02), 620, 60); im = over(fg, sky("cam", W, H, "ocean", hfov=HF, pitch=PIT, **SK)); np.save(TMP / "ocean.npy", im.astype(np.float16)); save(grade(im, .86, bloom=.16, sat=1.10), sys.argv[1])
