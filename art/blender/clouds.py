"""Above the Clouds: hot-air balloons drifting over a sunlit cloud sea."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); reset(W, H, SPP); rng = np.random.default_rng(5); AZ, EL, HF, PIT = -62, 24, 58, 1.0
SK = dict(cover=.66, scale=1.25, seed=4, base=1500, top=3300, sea=1, sunaz=AZ, sunel=EL, alt=4300, steps=230, cirrus=.5, haze=1.0, warm=.35); world(sky("env", 1536, 768, "clouds", **{**SK, "steps": 110, "disc": 0}), AZ, EL, sun=5.0, sun_color=(1, .90, .74)); camera((0, 0, 0), PIT, 0, HF)
def balloon(x, y, z, r, cols, pat):
    n, k = 240, 90; V, C = [], []; a = np.linspace(0, 6.2832, n, endpoint=False); pf = lambda t: (math.sin(math.pi * min(1, t * 1.18) ** 1.0 * .5) if t < .42 else 1 - ((t - .42) / .58) ** 2.1 * .84, )
    for i in range(k):
        t = i / (k - 1); zz = r * (1.02 * math.cos(t * 2.45) if t < .75 else 1.02 * math.cos(.75 * 2.45) - (t - .75) * 2.05 * 1.35); rr = r * (math.sin(t * 2.45) if t < .75 else math.sin(.75 * 2.45) * (1 - (t - .75) / .25 * .80)); gores = 1 + .022 * np.abs(np.cos(a * 12)); V.append(np.stack([x + rr * gores * np.cos(a), y + rr * gores * np.sin(a), np.full(n, z + zz)], 1)); g = np.floor(a / 6.2832 * 24).astype(int); C.append(np.float32([cols[pat(q, t) % len(cols)] for q in range(24)])[g % 24])
    m = Mat("silk"); at = m.t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"; p = m.n("BsdfPrincipled", Base_Color=at.outputs["Color"], Roughness=.32); p.inputs["Coat Weight"].default_value = .45; mt = m.surf(m.mix(p, m.n("BsdfTranslucent", Color=at.outputs["Color"]), .30)); i = np.arange(n)
    F = np.concatenate([np.stack([q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i], 1) for q in range(k - 1)]); mesh("env", np.concatenate(V), F, mt, attrs={"col": np.concatenate(C)}); wk = principled("wicker", (.30, .14, .04), .7); zb = V[-1][0, 2] - r * .62
    bpy.ops.mesh.primitive_cube_add(size=r * .24, location=(x, y, zb)); bpy.context.object.data.materials.append(wk)
    for q in range(8): v = V[-1][q * n // 8]; b = Vector((x + (v[0] - x) * .62, y + (v[1] - y) * .62, zb + r * .1)); a_ = Vector(v); bpy.ops.mesh.primitive_cylinder_add(radius=r * .006, depth=(b - a_).length, location=(a_ + b) / 2, vertices=6); o = bpy.context.object; o.rotation_euler = (b - a_).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(wk)
AQ, SK_, LI, WH, OR, YE = (.01, .42, .72), (.02, .20, .75), (.30, .72, .02), (.92, .94, .95), (1.0, .28, .01), (1.0, .66, .02)
balloon(-9, 34, 4.2, 5.0, [AQ, WH, SK_, WH], lambda q, t: q); balloon(8.5, 48, 1.2, 4.6, [LI, WH, YE], lambda q, t: q + int(t * 9)); balloon(15.5, 62, 11, 4.4, [OR, YE, WH], lambda q, t: int(t * 8 + .5 * (q % 2))); balloon(-24, 88, 1.5, 4.6, [SK_, AQ, WH], lambda q, t: q + int(t * 6)); balloon(1.5, 120, 10.5, 4.6, [LI, AQ, WH], lambda q, t: int(t * 7)); balloon(34, 130, 2.5, 4.6, [YE, OR, WH, OR], lambda q, t: q)
fg = render(); fg = haze(fg, depth(), (.62, .84, 1.0), 420, 25); im = over(fg, sky("cam", W, H, "clouds", hfov=HF, pitch=PIT, **SK)); np.save(TMP / "clouds.npy", im.astype(np.float16)); save(grade(im, .80, bloom=.18, sat=1.10), sys.argv[1])
