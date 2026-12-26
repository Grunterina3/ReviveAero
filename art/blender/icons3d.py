"""ReviveAero 3D icons: modelled objects in a softbox studio, rendered to
transparent PNG masters. GPL-3.0-or-later (code), CC-BY-SA-4.0 (images).
usage: icons3d.py OUTDIR SIZE SAMPLES [name...]"""
import sys, pathlib, io, subprocess, importlib.util
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from kit import *
import cv2
from PIL import Image
sp = importlib.util.spec_from_file_location("gi", ROOT / "tools/gen-icons.py"); sys.path.insert(0, str(ROOT / "tools")); gi = importlib.util.module_from_spec(sp); sp.loader.exec_module(gi)
OUT, SIZE, SPP = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); ONLY = sys.argv[4:]; OUT.mkdir(parents=True, exist_ok=True)
MAST = ROOT / "art/masters"
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))


def studio(view="obj"):
    reset(SIZE, SIZE, SPP, bounces=14); s = bpy.context.scene; s.cycles.transmission_bounces = 12; s.cycles.adaptive_threshold = .015
    e = np.zeros((256, 512, 3), np.float32); v = np.linspace(1, -1, 256)[:, None]; e[:] = (np.float32([.50, .66, .82]) * (.55 + .45 * np.clip(v, 0, 1)) + np.float32([.50, .55, .58]) * np.clip(-v, 0, 1) * .8)[:, None, 0:3].reshape(256, 1, 3)
    e[24:86, 300:420] = (5.2, 5.4, 5.6); e[40:128, 120:165] = (2.6, 2.8, 3.0); e[4:26, :] = (2.6, 2.7, 2.8); world(e, -38, 52, sun=2.6, sun_size=.35, strength=.80)
    c = camera((0, 0, 0), 0, 0, 14); d = {"obj": (1.7, -8.6, 2.65), "front": (0, -9, .9), "flat": (.0, -9, 0)}[view]; c.location = d; c.rotation_euler = (Vector((0, 0, 0)) - Vector(d)).to_track_quat("-Z", "Y").to_euler(); return c


def floor(z=-1.0):
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, z)); bpy.context.object.is_shadow_catcher = True


def gloss(name, col, rough=.16, coat=1.0, sss=0.0, metal=0, emit=0):
    m = principled(name, col, rough, metal=metal, coat=coat, sss=sss, emit=(col, emit) if emit else None); return m


def box(w, d, h, loc=(0, 0, 0), mat=None, bev=.05, rot=(0, 0, 0), seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg
    o.rotation_euler = [math.radians(a) for a in rot]; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o


def cyl(r, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), r2=None, bev=.02, n=96):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=n, location=loc); o = bpy.context.object
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 4; b.limit_method = "ANGLE"
    o.rotation_euler = [math.radians(a) for a in rot]; bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); o.data.materials.append(mat); return o


def prism(pts, d, mat, loc=(0, 0, 0), bev=.03, rot=(0, 0, 0), y=0):
    """Extrude an outline given in x,z to thickness d."""
    n = len(pts); V = [(x, y - d / 2, z) for x, z in pts] + [(x, y + d / 2, z) for x, z in pts]; me = bpy.data.meshes.new("p"); me.from_pydata(V, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.update()
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 5; b.limit_method = "ANGLE"
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40)); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; me.materials.append(mat); return o


def rrect(w, h, r, n=10):
    P = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return P


def image_mat(im, name="img", rough=.35, emit=0.0, alpha=False, coat=0.0):
    p = TMP / f"tx-{name}-{abs(hash(name)) % 9999}.png"; im.save(p); m = Mat(name); t = m.t.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(p)); t.interpolation = "Cubic"; t.extension = "EXTEND"
    b = m.n("BsdfPrincipled", Roughness=rough); m.link(t.outputs[0], b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = coat
    if emit: m.link(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha: return m.surf(m.mix(m.n("BsdfTransparent"), b, t.outputs[1]))
    return m.surf(b)


def decal(w, h, loc, mat, rot=(90, 0, 0), parent=None):
    me = bpy.data.meshes.new("d"); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(mat)
    o = bpy.data.objects.new("d", me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = parent; return o


def glyph_img(name, color="#FFFFFF", size=512, glow=None):
    ic = gi.Icon(); gi.glyph(ic, name, 8, 8, 48, color=color, width=3.0, emboss=False, opacity=1); return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(size)], input=ic.svg().encode(), capture_output=True, check=True).stdout)).convert("RGBA")


def text_img(t, w=512, h=160, size=130, color=(255, 255, 255, 255)):
    from PIL import ImageDraw, ImageFont
    im = Image.new("RGBA", (w, h), color[:3] + (0,)); ImageDraw.Draw(im).text((w / 2, h / 2), t, font=ImageFont.truetype("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf", size), fill=color, anchor="mm"); return im


def sheen(w, h, loc, parent, r=.10, a=.62, curve=.20, rot=(90, 0, 0)):
    """The era's signature: a bright curved gloss over the upper half."""
    n = 512; m = max(8, int(n * h / w)); y, x = np.mgrid[0:m, 0:n].astype(np.float32); X, Y = (x + .5) / n, (y + .5) / m; cut = .56 - curve * np.sin(X * math.pi) + .10 * (X - .5); px = (X - .5) * w, (Y - .5) * h; q = np.maximum(np.abs(px[0]) - w / 2 + r, 0), np.maximum(np.abs(px[1]) - h / 2 + r, 0); mask = np.clip((r - np.hypot(*q)) / (w / n * 1.5), 0, 1)
    al = np.clip((cut - Y) * m / 1.5, 0, 1) * (a * (.35 + .65 * (1 - Y / np.maximum(cut, .1)))) * mask; im = Image.fromarray(np.dstack([np.full((m, n, 3), 255, np.uint8), (al * 255).astype(np.uint8)]), "RGBA"); p = TMP / f"sheen-{w:.2f}-{h:.2f}-{a}.png"; im.save(p)
    M = Mat("sheen"); t = M.t.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(p)); t.extension = "CLIP"; o = decal(w, h, loc, M.surf(M.mix(M.n("BsdfTransparent"), M.n("Emission", Color=(1, 1, 1, 1), Strength=1.0), t.outputs[1])), rot, parent); o.visible_shadow = False; return o


def finish(name, sat=1.12):
    fl = [o for o in bpy.data.objects if o.is_shadow_catcher]; a = render(); h = a.shape[0]
    for o in fl: o.hide_render = True
    c = bpy.context.scene.cycles; c.samples, c.use_denoising = 16, False; ob = render()[..., 3]      # the object alone, to tell it from its shadow
    y, x = np.mgrid[0:h, 0:h].astype(np.float32) / h * 2 - 1; edge = np.clip((1 - np.abs(x)) / .30, 0, 1) * np.clip((1 - np.abs(y)) / .12, 0, 1); edge = edge * edge * (3 - 2 * edge); sh = np.clip(a[..., 3] - .13, 0, 1) * .85 * edge; o_ = np.clip(ob, 0, 1); al = (o_ + (1 - o_) * sh)[..., None]; k = al / np.maximum(a[..., 3:4], 1e-3); a = np.concatenate([a[..., :3] * np.minimum(k, 1), al], -1)
    al = np.clip(a[..., 3:4], 0, 1); rgb = np.where(al > 1e-3, a[..., :3] / np.maximum(al, 1e-3), 0); g = grade(rgb, 1.08, bloom=0, sat=sat)
    Image.fromarray(np.dstack([g, (al[..., 0] * 255 + .5).astype(np.uint8)]), "RGBA").save(OUT / f"{name}.png"); print("icon", name, flush=True)


PAL = {"aqua": ("#2BB6F0", "#0A78C4"), "lime": ("#97DB1C", "#4E9A0A"), "amber": ("#FFC02A", "#E08A08"), "violet": ("#A57BF0", "#6A3CC8"), "rose": ("#FF7A98", "#D23C66"), "teal": ("#28CDB4", "#0A8C78"), "slate": ("#8FAABD", "#4E7590"), "red": ("#F0504A", "#B01A20")}
paper = lambda: gloss("paper", (.88, .90, .92), .5, .15)


def tinted(name, c0, c1, trans=.35, rough=.10):
    """Coloured translucent plastic-glass with a vertical gradient."""
    m = Mat(name); g = m.n("SeparateXYZ", Vector=m.n("TexCoord").outputs["Generated"]); col = m.ramp(g.outputs["Z"], [(0, c0), (.52, tuple(a * .60 + b * .40 for a, b in zip(c0, c1))), (1, c1)])
    p = m.n("BsdfPrincipled", Base_Color=col, Roughness=rough); p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .02; p.inputs["Subsurface Weight"].default_value = .25; p.inputs["Subsurface Radius"].default_value = (.2, .2, .2); p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = 1.35
    m.link(col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .10; return m.surf(p)


def folder(color="aqua", emblem=None, opened=False):
    studio(); floor(-.82); a, b = map(lin, PAL[color]); body = tinted("f", a, b, .0); front = tinted("ff", tuple(min(1, x * 1.18 + .03) for x in a), a, .12); W, H_ = 1.74, 1.26
    tab = [(-W / 2, -H_ / 2), (W / 2, -H_ / 2), (W / 2, H_ / 2 - .02), (W / 2 - .06, H_ / 2 + .02), (-.10, H_ / 2 + .02), (-.22, H_ / 2 + .20), (-W / 2 + .06, H_ / 2 + .20), (-W / 2, H_ / 2 + .14)]
    prism(tab, .10, body, (0, .16, -.16), .035); 
    for i, (dx, dz, r) in enumerate(((.05, .13, -1.5), (-.04, .19, 1.2), (.02, .07, 0))): box(W * .88, .012, H_ * .92, (dx, .08 - i * .055, -.11 + dz), paper(), .006, (0, r, 0))
    tl = -13 if not opened else -36; f = prism(rrect(W + .06, H_ * .90, .10), .085, front, (0, -.17 - (.20 if opened else .0), -.23 - (.06 if opened else 0)), .04, (tl, 0, 0))
    sheen(W + .02, H_ * .86, (0, -.0445, 0), f, .09, .50)
    if emblem: decal(.66, .66, (0, -.050, -.06), image_mat(glyph_img(emblem), "g" + emblem, .3, .75, True), parent=f)


def sheet_tex(kind, seed=1):
    from PIL import ImageDraw, ImageFont
    im = Image.new("RGB", (768, 1024), (250, 252, 254)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    if kind == "lines":
        for i in range(13): d.rounded_rectangle((90, 130 + i * 46, 90 + (560 if i % 4 != 3 else 330) * r.uniform(.86, 1), 146 + i * 46), 8, fill=(168, 192, 208) if i else (90, 150, 196))
    elif kind == "grid":
        for i in range(10): d.rectangle((90, 130 + i * 60, 678, 186 + i * 60), fill=(214, 238, 186) if i == 0 else (246, 250, 252), outline=(150, 184, 164), width=3)
        for x in (210, 330, 450, 570): d.line((x, 130, x, 726), fill=(150, 184, 164), width=3)
    elif kind == "slide":
        d.rounded_rectangle((90, 150, 678, 560), 14, fill=(255, 244, 218), outline=(226, 176, 90), width=4)
        for i, (h, c) in enumerate(((150, (242, 118, 90)), (230, (250, 176, 60)), (190, (110, 190, 60)), (300, (60, 160, 230)))): d.rounded_rectangle((150 + i * 125, 520 - h, 235 + i * 125, 520), 8, fill=c)
    elif kind == "photo": ph = Image.open(MAST / "hills.jpg").convert("RGB"); h = ph.height; ph = ph.crop((h // 3, h // 6, h // 3 + int(h * .8), h // 6 + int(h * .62))).resize((588, 456)); im.paste(ph, (90, 140)); d.rectangle((90, 140, 678, 596), outline=(170, 190, 205), width=4)
    return im


def page(color="aqua", label=None, emblem=None, body="lines"):
    studio(); floor(-.95); W, H_ = 1.36, 1.80; c = .36
    P = [(-W / 2, -H_ / 2), (W / 2, -H_ / 2), (W / 2, H_ / 2 - c), (W / 2 - c, H_ / 2), (-W / 2, H_ / 2)]; m = image_mat(sheet_tex(body), "sheet" + body, .42, 0, coat=.25)
    for i, (x, r) in enumerate(((.05, -2.2), (0, 0))): prism(P, .018, paper(), (x, .06 - i * .05, .0), .006, (0, r, 0))
    ma = Image.new("RGBA", (768, 1024)); t = sheet_tex(body).convert("RGBA"); from PIL import ImageDraw; mk = Image.new("L", (768, 1024), 0); ImageDraw.Draw(mk).polygon([(0, 0), (768 - int(768 * c / W), 0), (768, int(1024 * c / H_)), (768, 1024), (0, 1024)], fill=255); t.putalpha(mk); decal(W * .985, H_ * .985, (0, -.0015 - .0, 0), image_mat(t, "pg" + body + str(label) + str(emblem), .42, .06, True, .25))
    fold = mesh("fold", [(W / 2 - c, -.012, H_ / 2), (W / 2 - c + .02, -.13, H_ / 2 - c - .02), (W / 2, -.012, H_ / 2 - c)], [(0, 1, 2)], gloss("fold", (.80, .87, .93), .3, .6), smooth=False)
    a, b = map(lin, PAL[color]); bar = prism(rrect(W * 1.10, .46, .11), .13, tinted("bar", a, b, .0), (0, -.10, -.50), .045)
    sheen(W * 1.08, .43, (0, -.0675, 0), bar, .10, .55, .10)
    if label: decal(1.12, .35, (0, -.070, 0), image_mat(text_img(label), "l" + label, .3, .7, True), parent=bar)
    if emblem: decal(.44, .44, (0, -.070, 0), image_mat(glyph_img(emblem), "pe" + emblem, .3, .7, True), parent=bar)


def globe_img():
    """An invented swirl of continents in ocean blue and leaf green."""
    h, w = 768, 1536; lat, lon = np.meshgrid(np.linspace(math.pi / 2, -math.pi / 2, h), np.linspace(-math.pi, math.pi, w), indexing="ij"); x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
    n = .62 * (fbm2(x + 3, y, 17, 6, 1.7) + fbm2(y + 5, z, 23, 6, 1.7) + fbm2(z + 9, x, 31, 6, 1.7)); L = np.clip((n - .10) / .05, 0, 1)[..., None]; oc = np.float32([12, 104, 206]) + np.float32([20, 90, 40]) * np.clip(1 + n * 2.2, 0, 1)[..., None]; la = np.float32([74, 158, 24]) + np.float32([110, 70, 40]) * np.clip((fbm2(x, y, 9, 4, 5) + fbm2(y, z, 8, 4, 5)) * .5 + .3, 0, 1)[..., None]; ice = np.clip((np.abs(lat) - 1.20 - .10 * n) / .06, 0, 1)[..., None]; im = oc * (1 - L) + la * L; im = im * (1 - ice) + 244 * ice; return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


def globe():
    studio(); floor(-.92); m = Mat("earth"); t = m.t.nodes.new("ShaderNodeTexImage"); p = TMP / "earth.png"; globe_img().save(p); t.image = bpy.data.images.load(str(p)); m.link(m.n("TexCoord").outputs["UV"], t.inputs[0]); b = m.n("BsdfPrincipled", Base_Color=t.outputs[0], Roughness=.22); b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .02; lw = m.n("LayerWeight", Blend=.30); em = m.n("Emission", Color=(.25, .70, 1, 1), Strength=1.1); o = sphere((0, 0, 0), .86, m.surf(m.mix(b, em, lw.outputs["Facing"])), 128); o.rotation_euler = (.25, .35, 1.0)
    # thin cloud shell
    lat = None


def orb(letter=True):
    """The ReviveAero orb: a deep-aqua glass ball holding a water drop."""
    studio("flat"); s = bpy.context.scene
    m = Mat("orb"); geo = m.n("NewGeometry"); sx = m.n("SeparateXYZ", Vector=geo.outputs["Normal"]); f = m.n("Math", Value=sx.outputs["Z"]); f.operation = "MULTIPLY_ADD"; f.inputs[1].default_value = .5; f.inputs[2].default_value = .5
    col = m.ramp(f, [(0, (.10, .80, 1.0)), (.16, (.03, .56, .95)), (.42, (.006, .20, .58)), (.60, (.003, .085, .30)), (.80, (.008, .19, .52)), (1, (.05, .42, .85))]); p = m.n("BsdfPrincipled", Base_Color=col, Roughness=.10); p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = 0; m.link(col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .55; sphere((0, 0, 0), .90, m.surf(p), 160)
    n = 140; t = np.linspace(.0, 1, n); a = np.linspace(0, 6.2832, 97)[:-1]; R = .555 * np.sin(math.pi * t) * np.sin(math.pi * t / 2) ** 1.35 + .001; Z = .03 + .60 * np.cos(math.pi * t); V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a) * .42, np.full(96, z)], 1) for r, z in zip(R, Z)]); i = np.arange(96); F = np.concatenate([np.stack([k * 96 + i, k * 96 + (i + 1) % 96, (k + 1) * 96 + (i + 1) % 96, (k + 1) * 96 + i], 1) for k in range(n - 1)])
    d = Mat("drop"); g = d.n("SeparateXYZ", Vector=d.n("TexCoord").outputs["Generated"]); c2 = d.ramp(g.outputs["Z"], [(0, (.74, .98, 1.0)), (.30, (.28, .84, 1.0)), (.62, (.05, .50, .90)), (1, (.30, .80, 1.0))]); q = d.n("BsdfPrincipled", Base_Color=c2, Roughness=.06); q.inputs["Coat Weight"].default_value = 1; q.inputs["Coat Roughness"].default_value = 0; d.link(c2, q.inputs["Emission Color"]); q.inputs["Emission Strength"].default_value = .62; o = mesh("drop", V, F, d.surf(q)); o.location = (0, -.80, .0)
    if letter:
        w = principled("A", (1, 1, 1), .15, coat=1, emit=((.92, .99, 1), .75)); P = [(-.215, -.24), (-.125, -.24), (-.085, -.125), (.085, -.125), (.125, -.24), (.215, -.24), (.050, .235), (-.050, .235)]; A = prism(P, .10, w, (0, -1.02, -.215), .012); hole = [(-.058, -.045), (.058, -.045), (0, .125)]; h = prism(hole, .30, w, (0, -1.02, -.215), 0); b = A.modifiers.new("h", "BOOLEAN"); b.object = h; b.operation = "DIFFERENCE"; A.modifiers.move(1, 0); h.hide_render = True


def orb_finish(name):
    """Crescent gloss, rim light and a soft outer shadow over the 3D orb."""
    a = render(); n = a.shape[0]; al = np.clip(a[..., 3:4], 0, 1); g = grade(np.where(al > 1e-3, a[..., :3] / np.maximum(al, 1e-3), 0), 1.0, bloom=0, sat=1.10).astype(np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); u = (xx + .5) / n * 2 - 1; v = (yy + .5) / n * 2 - 1; ys, xs = np.where(al[..., 0] > .5); R = (xs.max() - xs.min()) / n; cx, cy = (xs.max() + xs.min()) / n - 1, (ys.max() + ys.min()) / n - 1; X, Y = (u - cx) / R, (v - cy) / R; r = np.hypot(X, Y); aa = 2.0 / (n * R); st = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
    cap = np.clip((.90 - np.hypot(X / 1.0, (Y + .02) / 1.0)) / aa, 0, 1) * np.clip((np.hypot(X * .74, Y - 1.30) - 1.33) / aa, 0, 1); hl = cap * (.72 - .62 * st(-.92, -.02, Y)); g = g + (1 - g) * hl[..., None]
    low = np.exp(-((X / .62) ** 2 + ((Y - .80) / .22) ** 2)) * .75; g = g + (np.float32([.72, 1, 1]) - g) * (low * (r < 1))[..., None] * .8
    rim = np.exp(-((r - .955) / .020) ** 2) * (.30 + .70 * np.clip(Y + .2, 0, 1)); g = g + (1 - g) * rim[..., None] * .75; dark = np.exp(-((r - .995) / .018) ** 2); g = g * (1 - .55 * dark[..., None]); sh = np.exp(-(np.maximum(np.hypot(X, Y - .035) - .97, 0) / .055) ** 2) * .45 * (1 - al[..., 0]); A = al[..., 0] + sh; C = g * (al[..., 0] / np.maximum(A, 1e-4))[..., None] + np.float32([0, .06, .16]) * (sh / np.maximum(A, 1e-4))[..., None]
    Image.fromarray((np.clip(np.dstack([C, A]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(OUT / f"{name}.png"); print("icon", name, flush=True)


def screen_img(w=1024, h=640, src="hills"): return Image.open(MAST / f"{src}.jpg").convert("RGB").resize((w, h), Image.LANCZOS)


def computer():
    studio(); floor(-.92); bz = gloss("bz", (.012, .016, .022), .08); alu = gloss("alu", (.72, .77, .82), .22, .6, metal=.6)
    b = prism(rrect(1.92, 1.26, .09), .10, bz, (0, 0, .22), .03, (-4, 0, 0)); decal(1.76, 1.08, (0, -.0515, .01), image_mat(screen_img(), "scr", .06, 1.0, coat=1), parent=b); sheen(1.76, 1.08, (0, -.053, .01), b, .01, .42, .16); prism([(-.16, -.62), (.16, -.62), (.12, -.30), (-.12, -.30)], .10, alu, (0, .06, -.12), .02); cyl(.46, .05, (0, .02, -.88), alu, bev=.02)


def trash(full=False):
    studio(); floor(-.95); gm = Mat("binglass"); gl = gm.n("BsdfGlass", Color=(.55, .90, 1, 1), Roughness=.03, IOR=1.18); df = gm.n("BsdfPrincipled", Roughness=.12); df.inputs["Base Color"].default_value = (.16, .62, .92, 1); df.inputs["Coat Weight"].default_value = 1; mt = gm.surf(gm.mix(gl, df, .38)); n = 28
    for rr, zz in (): pass
    a = np.linspace(0, 6.2832, 169)[:-1]; rf = lambda t: .50 + .19 * t; R = [np.stack([(rf(t) + .013 * np.cos(a * n)) * np.cos(a), (rf(t) + .013 * np.cos(a * n)) * np.sin(a), np.full(168, -.92 + 1.52 * t)], 1) for t in np.linspace(0, 1, 24)]; i = np.arange(168); o = mesh("bin", np.concatenate(R), np.concatenate([np.stack([k * 168 + i, k * 168 + (i + 1) % 168, (k + 1) * 168 + (i + 1) % 168, (k + 1) * 168 + i], 1) for k in range(23)]), mt); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .03
    rim = tinted("rim", (.55, .88, 1.0), (.10, .52, .86), 0)
    for z, r, w in ((.61, .70, .055), (-.91, .50, .045)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=w, location=(0, 0, z), major_segments=120, minor_segments=24); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(rim)
    if full:
        r = np.random.default_rng(4); w = paper()
        for x, y, z, s_ in ((-.26, -.1, .60, .30), (.22, -.16, .64, .32), (.02, .2, .74, .32), (-.05, -.28, .48, .28), (.3, .2, .55, .28), (-.3, .2, .3, .3), (.1, -.1, .15, .32), (-.15, 0, -.3, .33), (.2, .1, -.4, .3)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=s_, location=(x, y, z)); q = bpy.context.object; me = q.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); u = co / s_; k = 1 - .30 * np.abs(fbm2(u[:, 0] * 2.2 + u[:, 2], u[:, 1] * 2.2 - u[:, 2] * 1.4, int(r.integers(99)), 3, 1.0)); me.vertices.foreach_set("co", (co * k[:, None]).ravel()); q.data.materials.append(w)


def gear_pts(n, r0, r1, w=.5, k=5):
    P = []
    for i in range(n):
        for f, r in ((-.5 * w - .10, r0), (-.5 * w + .04, r1), (.5 * w - .04, r1), (.5 * w + .10, r0)): a = (i + f) / n * 6.2832; P.append((r * math.sin(a), r * math.cos(a)))
        for q in range(1, k): a = (i + .5 * w + .10 + (1 - w - .20) * q / k) / n * 6.2832; P.append((r0 * math.sin(a), r0 * math.cos(a)))
    return P


def gear(n, r0, r1, mat, loc, d=.24, hub=None, rot=0):
    o = prism(gear_pts(n, r0, r1), d, mat, loc, .02, (0, rot, 0)); c = cyl(r0 * .46, 1, loc, mat, (90, 0, 0), bev=0); c.hide_render = True; b = o.modifiers.new("h", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; o.modifiers.move(len(o.modifiers) - 1, 0)
    if hub: cyl(r0 * .46, d * .7, loc, hub, (90, 0, 0), bev=.02); s = sphere((loc[0], loc[1] - d * .30, loc[2]), r0 * .40, hub, 64); s.scale = (1, .45, 1)


def settings():
    studio(); floor(-.94); ch = gloss("chrome", (.62, .70, .78), .13, 1, metal=.85); gear(12, .60, .80, ch, (-.16, 0, .12), .26, tinted("hub", lin("#2BB6F0"), lin("#0A78C4"), 0)); gear(9, .30, .43, tinted("g2", lin("#97DB1C"), lin("#4E9A0A"), 0), (.62, -.12, -.50), .20, ch, 14)


def editor():
    studio(); floor(-.95); pad = box(1.36, .20, 1.74, (-.10, .08, .0), gloss("pad", lin("#1E9FE0"), .15), .05, (-7, 0, 0)); decal(1.24, 1.58, (0, -.1035, -.03), image_mat(sheet_tex("lines", 5), "note", .5, .04), parent=pad)
    for i in range(9): bpy.ops.mesh.primitive_torus_add(major_radius=.075, minor_radius=.018, location=(-.58 + i * .12, -.02 + .11, .89), rotation=(0, math.pi / 2, 0)); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(gloss("ring", (.7, .75, .8), .12, metal=.9))
    pen(.42, -.32, -.16, 40)


def pen(x, y, z, ang, L=1.45):
    d = Vector((math.sin(math.radians(ang)), 0, math.cos(math.radians(ang)))); c = Vector((x, y, z)); r = .095
    def seg(a, b, r1, r2, m): bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=(b - a) * L, vertices=6 if r1 == r2 == r else 48, location=c + d * ((a + b) / 2 - .5) * L); o = bpy.context.object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); return o
    seg(.17, .84, r, r, gloss("yl", lin("#FFB81E"), .18)); seg(.0, .05, .0, .029, gloss("lead", (.03, .03, .04), .2)); seg(.05, .17, .029, r, gloss("wood", (.80, .55, .30), .5, .2)); seg(.84, .90, r * 1.04, r * 1.04, gloss("fer", (.72, .77, .82), .15, metal=.9)); seg(.90, 1.0, r, r * .92, gloss("era", lin("#F0708A"), .35))


def terminal():
    studio(); floor(-.80); b = prism(rrect(1.86, 1.40, .12), .14, gloss("t", (.10, .13, .17), .12), (0, 0, .0), .045, (-6, 0, 0)); from PIL import ImageDraw, ImageFont
    im = Image.new("RGB", (1024, 768), (4, 20, 36)); d = ImageDraw.Draw(im)
    for y in range(768): d.line((0, y, 1024, y), fill=(4 + y // 60, 22 + y // 14, 40 + y // 9))
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 190); d.text((70, 60), ">_", font=F, fill=(170, 245, 90)); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 58)
    for i, (t, c) in enumerate((("aero ~ $ ls", (120, 215, 255)), ("glass  sky  water", (225, 245, 255)))): d.text((78, 420 + i * 110), t, font=f2, fill=c)
    decal(1.66, 1.20, (0, -.071, 0), image_mat(im, "term", .06, 1.1, coat=1), parent=b); sheen(1.66, 1.20, (0, -.0725, 0), b, .02, .34, .14)


def camera_icon():
    studio(); floor(-.72); s = gloss("sil", (.68, .74, .80), .18, 1, metal=.55); k = gloss("blk", (.015, .018, .024), .14); box(1.80, .52, 1.10, (0, .1, -.12), s, .12); box(1.81, .53, .50, (0, .1, -.16), k, .05); box(.62, .40, .22, (.0, .1, .50), s, .07); cyl(.11, .10, (-.62, .1, .49), gloss("btn", lin("#F0504A"), .15)); box(.26, .03, .15, (.62, -.17, .26), gloss("fl", (.92, .96, 1), .05, emit=.4), .02)
    for r, y, m in ((.52, -.24, s), (.45, -.40, k), (.38, -.48, s)): cyl(r, .22, (0, y, -.14), m, (90, 0, 0), bev=.03)
    l = sphere((0, -.50, -.14), .33, gloss("lens", (.01, .05, .16), .02), 96); l.scale = (1, .45, 1); g = sphere((0, -.60, -.14), .17, tinted("ir", (.10, .55, .95), (.25, .10, .60), 0), 64); g.scale = (1, .35, 1)


def photos():
    studio(); floor(-.90); w = gloss("fr", (.93, .94, .95), .3, .6)
    for i, (src, x, y, r) in enumerate((("ocean", .16, .26, 9), ("city", .06, .10, 2), ("hills", -.10, -.08, -6))): b = box(1.62, .03, 1.30, (x, y, .02 + .03 * i), w, .015, (-6, r, 0)); decal(1.44, 1.02, (0, -.0165, .07), image_mat(screen_img(1024, 726, src), "ph" + src, .1, .35, coat=1), parent=b)


def archive():
    studio(); floor(-.86); a, b = map(lin, PAL["lime"]); m = tinted("bx", a, b, 0); box(1.40, 1.0, 1.06, (0, 0, -.26), m, .07); sheen(1.36, 1.0, (0, -.508, -.26), None, .06, .38); box(1.52, 1.12, .32, (0, 0, .40), tinted("lid", tuple(min(1, x * 1.25) for x in a), a, 0), .07); z = gloss("zip", (.75, .80, .84), .12, 1, metal=.9)
    for i in range(13): box(.17, .03, .055, (.03 * (-1) ** i, -.575 if i > 9 else -.515, -.72 + i * .105), z, .012)
    box(.15, .05, .24, (0, -.60, .28), z, .03)


def disc(small=False, badge=None):
    studio(); floor(-.95); m = Mat("cd"); co = m.n("TexCoord"); sx = m.n("SeparateXYZ", Vector=co.outputs["Object"]); at = m.n("Math"); at.operation = "ARCTAN2"; m.t.links.new(sx.outputs["Y"], at.inputs[0]); m.t.links.new(sx.outputs["X"], at.inputs[1]); mu = m.n("Math", Value=at); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = 2; mu.inputs[2].default_value = .4; si = m.n("Math", Value=mu); si.operation = "SINE"; mr = m.n("MapRange", Value=si); mr.inputs["From Min"].default_value = -1
    col = m.ramp(mr, [(0, (.62, .72, .80)), (.35, (.70, .78, .84)), (.55, (.35, .80, .95)), (.68, (.50, .95, .45)), (.80, (1, .85, .35)), (.90, (1, .45, .60)), (1, (.70, .50, 1))]); p = m.n("BsdfPrincipled", Base_Color=col, Roughness=.16, Metallic=.75); p.inputs["Coat Weight"].default_value = 1; cyl(.92, .03, (0, 0, 0), m.surf(p), (97, 0, 0), bev=.008, n=160); cyl(.30, .045, (0, -.005, 0), gloss("hub", (.80, .92, .97), .08), (97, 0, 0), bev=.01); cyl(.12, .07, (0, -.01, 0), gloss("ho", (.25, .38, .48), .3), (97, 0, 0), bev=0)
    if badge: s = sphere((.50, -.42, -.52), .40, tinted("bd", lin(PAL[badge[0]][0]), lin(PAL[badge[0]][1]), 0), 96); s.scale = (1, .5, 1); decal(.46, .46, (.50, -.635, -.52), image_mat(glyph_img(badge[1]), "bdg", .3, .8, True))


def help_():
    studio(); floor(-.94); m = Mat("ringm"); sx = m.n("SeparateXYZ", Vector=m.n("TexCoord").outputs["Object"]); at = m.n("Math"); at.operation = "ARCTAN2"; m.t.links.new(sx.outputs["Y"], at.inputs[0]); m.t.links.new(sx.outputs["X"], at.inputs[1]); mu = m.n("Math", Value=at); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 4; si = m.n("Math", Value=mu); si.operation = "SINE"; mt = m.n("Math", Value=si); mt.operation = "GREATER_THAN"; mt.inputs[1].default_value = .0; col = m.ramp(mt, [(0, (.92, .93, .95)), (1, lin("#E8302A"))]); p = m.n("BsdfPrincipled", Base_Color=col, Roughness=.12); p.inputs["Coat Weight"].default_value = 1; bpy.ops.mesh.primitive_torus_add(major_radius=.62, minor_radius=.29, major_segments=160, minor_segments=48, rotation=(math.radians(95), 0, 0)); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m.surf(p))


def store():
    studio(); floor(-.93); a, b = map(lin, PAL["lime"]); P = [(-.66, -.82), (.66, -.82), (.78, .42), (-.78, .42)]; bag = prism(P, .52, tinted("bag", a, b, .0), (0, 0, -.04), .06); cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .045; cu.bevel_resolution = 8
    for y in (-.20, .20): s = cu.splines.new("NURBS"); pts = [(-.34, y, .32), (-.34, y, .72), (-.22, y, .95), (.22, y, .95), (.34, y, .72), (.34, y, .32)]; s.points.add(5); s.use_endpoint_u = True; s.order_u = 4; [setattr(q, "co", (*c, 1)) for q, c in zip(s.points, pts)]
    o = bpy.data.objects.new("h", cu); bpy.context.collection.objects.link(o); cu.materials.append(gloss("hn", (.92, .95, .96), .12)); decal(.92, .92, (0, -.2615, -.18), image_mat(glyph_img("down"), "sd", .3, .8, True), parent=bag); sheen(1.30, 1.12, (0, -.263, -.16), bag, .08, .42)


def drive(kind="hdd"):
    studio(); floor(-.50 if kind == "hdd" else -.92); s = gloss("hd", (.74, .79, .84), .16, 1, metal=.45)
    if kind == "hdd": box(1.84, 1.24, .52, (0, 0, -.22), s, .11); box(1.72, .02, .20, (0, -.625, -.24), gloss("sl", (.02, .03, .05), .08), .02); cyl(.055, .03, (.70, -.64, -.24), gloss("led", (.10, .80, 1), .1, emit=4), (90, 0, 0)); d = cyl(.44, .012, (0, 0, .045), gloss("pl", lin("#2BB6F0"), .1), bev=.004)
    else: a, b = map(lin, PAL["aqua"]); q = prism(rrect(.74, 1.16, .17), .28, tinted("ub", a, b, .15), (0, 0, -.30), .06, (0, 14, 0)); q2 = box(.46, .17, .52, (0, 0, .78), gloss("mt", (.72, .77, .82), .15, metal=.9), .015); q2.parent = q; decal(.44, .44, (0, -.143, -.05), image_mat(glyph_img("down"), "ud", .3, .7, True), parent=q); [setattr(box(.10, .02, .12, (sg * .11, -.09, .84), gloss("hl", (.03, .04, .05), .4), .01), "parent", q) for sg in (-1, 1)]


def viewer(color="red"): page(color, None, "magnifier", "lines")


def calc():
    studio(); floor(-.95); b = prism(rrect(1.30, 1.78, .15), .22, gloss("cb", (.055, .09, .14), .14), (0, 0, 0), .05, (-8, 0, 0)); decal(1.06, .36, (0, -.1115, .58), image_mat(text_img("2010", 1024, 340, 280, (12, 60, 50, 255)).convert("RGBA").resize((512, 170)), "lcdt", .2, .0, True), parent=b); sc = prism(rrect(1.08, .40, .05), .02, gloss("lcd", (.45, .78, .62), .08, emit=.25), (0, -.105, .58), .008); sc.parent = b
    for r in range(4):
        for c in range(4): k = "slate" if c < 3 else "amber"; k = "aqua" if (r, c) == (3, 3) else k; q = prism(rrect(.22, .20, .05), .09, tinted("k", lin(PAL[k][0]), lin(PAL[k][1]), 0), (-.41 + c * .273, -.14, .20 - r * .285), .025); q.parent = b


def monitor():
    computer(); from PIL import ImageDraw
    im = Image.new("RGB", (1024, 640), (3, 24, 40)); d = ImageDraw.Draw(im); [d.line((0, y, 1024, y), fill=(14, 66, 92), width=2) for y in range(0, 640, 64)]; [d.line((x, 0, x, 640), fill=(14, 66, 92), width=2) for x in range(0, 1024, 64)]; r = np.random.default_rng(3)
    for c, o_ in (((150, 235, 40), 300), ((60, 205, 255), 430)): v = np.cumsum(r.normal(0, 26, 65)); v = o_ - (v - v.mean()) * .8; pts = [(i * 16, float(np.clip(y, 60, 600))) for i, y in enumerate(v)]; d.polygon(pts + [(1024, 640), (0, 640)], fill=tuple(int(x * .28) for x in c)); d.line(pts, fill=c, width=11, joint="curve")
    b = [o for o in bpy.data.objects if o.name.startswith("d")][0]; b.data.materials[0] = image_mat(im, "mon", .06, 1.2, coat=1)


def wallet():
    studio(); floor(-1.0); a, b = map(lin, PAL["amber"]); g = gloss("gold", (1, .62, .12), .14, metal=.9); bpy.ops.mesh.primitive_torus_add(major_radius=.36, minor_radius=.10, major_segments=96, minor_segments=24, location=(-.52, 0, .42), rotation=(math.radians(95), 0, 0)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(g)
    d = Vector((.72, 0, -.62)).normalized(); s = Vector((-.26, 0, .20)); e = s + d * 1.35; bpy.ops.mesh.primitive_cylinder_add(radius=.095, depth=1.35, location=(s + e) / 2, vertices=48); o = bpy.context.object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); bpy.ops.object.shade_auto_smooth(); o.data.materials.append(g)
    for t in (.78, .98): c = s + d * 1.35 * t + Vector((-.62, 0, -.72)) * .17; q = box(.15, .15, .34, c, g, .02, (0, math.degrees(math.atan2(d.x, d.z)) + 90, 0))


def music_note():
    studio(); floor(-.95); m = tinted("nt", lin(PAL["violet"][0]), lin(PAL["violet"][1]), 0)
    for x in (-.48, .42): s = sphere((x, 0, -.62 + (.10 if x > 0 else 0)), .30, m, 64); s.scale = (1.1, .62, .82); s.rotation_euler = (0, -.35, 0); cyl(.055, 1.25, (x + .25, 0, .06 + (.10 if x > 0 else 0)), m, bev=.01)
    prism([(-.285, .50), (.725, .60), (.725, .92), (-.285, .82)], .13, m, (0, 0, 0), .03)


def play_btn():
    studio(); floor(-.92); s = sphere((0, 0, 0), .88, tinted("pb", lin(PAL["rose"][0]), lin(PAL["rose"][1]), 0), 128); s.scale = (1, .42, 1); decal(1.1, 1.1, (.04, -.375, 0), image_mat(glyph_img("play"), "pl", .3, .8, True)); sheen(1.42, 1.42, (0, -.385, .08), None, .70, .55)


ICONS = {"folder": lambda: folder(), "folder-open": lambda: folder(opened=True), "trash": trash, "trash-full": lambda: trash(True), "computer": computer, "globe": globe, "settings": settings, "editor": editor, "terminal": terminal, "camera": camera_icon, "photos": photos, "archive": archive, "optical": disc,
         "installer": lambda: disc(badge=("lime", "down")), "help": help_, "store": store, "hdd": drive, "usb": lambda: drive("usb"), "calc": calc, "monitor": monitor, "key": wallet, "music": music_note, "play": play_btn, "orb": orb}
for n, c, e in (("home", "aqua", "home"), ("desktop", "teal", "desktop"), ("documents", "aqua", "doc"), ("download", "lime", "down"), ("music", "violet", "music"), ("pictures", "amber", "picture"), ("videos", "rose", "film"), ("templates", "aqua", "template"), ("publicshare", "teal", "share"), ("network", "aqua", "globe"), ("cloud", "aqua", "cloud"), ("favorites", "amber", "star"), ("games", "lime", "gamepad"), ("development", "violet", "code"), ("search", "aqua", "magnifier")): ICONS["folder-" + n] = lambda c=c, e=e: folder(c, e)
for n, a in {"text": ("slate", "TXT", None, "lines"), "html": ("aqua", None, "globe", "lines"), "script": ("violet", None, "code", "lines"), "exe": ("slate", None, "gear", "lines"), "pdf": ("red", "PDF", None, "lines"), "image": ("amber", None, "picture", "photo"), "audio": ("violet", None, "music", "lines"), "video": ("rose", None, "play", "photo"),
             "doc": ("aqua", "DOC", None, "lines"), "sheet": ("lime", "XLS", None, "grid"), "slides": ("amber", "PPT", None, "slide"), "odt": ("aqua", "ODT", None, "lines"), "ods": ("lime", "ODS", None, "grid"), "odp": ("amber", "ODP", None, "slide"), "unknown": ("slate", None, "question", "lines"), "viewer": ("red", None, "magnifier", "lines")}.items(): ICONS["page-" + n] = lambda a=a: page(*a)
for name in ONLY or ICONS:
    ICONS[name](); (orb_finish if name == "orb" else finish)(name)
