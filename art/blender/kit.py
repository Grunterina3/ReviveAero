"""Shared Blender (bpy) scene kit for ReviveAero artwork: sky-lit camera,
grass, glass, water and compositing helpers. GPL-3.0-or-later.

Needs: pip install bpy opencv-python-headless numpy
The sky program (art/sky/sky.c) must be built; set SKY to its path.
"""
import bpy, math, os, pathlib, subprocess, tempfile
import numpy as np
from mathutils import Vector

SKY = os.environ.get("SKY", "/tmp/r/sky")
TMP = pathlib.Path(os.environ.get("ART_TMP", "/tmp/r"))


def read_pfm(p):
    with open(p, "rb") as f:
        f.readline(); w, h = map(int, f.readline().split()); f.readline()
        return np.frombuffer(f.read(), "<f4").reshape(h, w, 3)[::-1].copy()


def write_hdr(img, p):
    import cv2
    cv2.imwrite(str(p), img[..., ::-1].astype(np.float32))


def sky(mode, w, h, name, **kw):
    """Render (and cache) a sky plate; returns the pixels."""
    tag = f"{name}-{mode}-{w}-" + "-".join(f"{k}{v}" for k, v in sorted(kw.items()))
    import hashlib
    p = TMP / ("sky-" + hashlib.md5((tag + str(os.path.getmtime(SKY))).encode()).hexdigest()[:12] + ".pfm")
    if not p.exists():
        subprocess.run([SKY, mode, str(w), str(h), str(p)] + [f"{k}={v}" for k, v in kw.items()], check=True)
    return read_pfm(p)


def reset(w, h, samples=64, scale=1.0, transparent=True, bounces=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8
    c.transparent_max_bounces = 16; c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 6; c.film_exposure = 1
    s.render.film_transparent = transparent
    s.render.resolution_x, s.render.resolution_y = int(w * scale), int(h * scale)
    s.view_settings.view_transform = "Raw"
    s.render.image_settings.file_format = "OPEN_EXR"; s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.color_depth = "32"
    s.render.use_persistent_data = False
    return s


def world(env, sun_az, sun_el, sun=4.0, strength=1.0, sun_color=(1, 0.93, 0.82), sun_size=0.012):
    """Sky environment for light and reflections, plus a crisp sun lamp."""
    p = TMP / f"env{os.getpid()}.hdr"; write_hdr(np.minimum(env, 8), p)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld"); b = nt.nodes.new("ShaderNodeBackground"); t = nt.nodes.new("ShaderNodeTexEnvironment")
    m = nt.nodes.new("ShaderNodeMapping"); co = nt.nodes.new("ShaderNodeTexCoord")
    t.image = bpy.data.images.load(str(p)); t.image.colorspace_settings.name = "Non-Color"
    m.inputs["Rotation"].default_value[2] = math.radians(-90)      # equirect centre -> +Y after sky.c's convention
    nt.links.new(co.outputs["Generated"], m.inputs[0]); nt.links.new(m.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = strength
    if sun:
        l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.color = sun_color; l.angle = sun_size
        ob = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(ob)
        a, e = math.radians(sun_az), math.radians(sun_el)
        d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return w


def camera(loc, pitch, yaw=0, hfov=60, focus=None, fstop=4.0):
    """Looks along +Y at yaw 0, like sky.c."""
    c = bpy.data.cameras.new("cam"); c.angle = math.radians(hfov); c.clip_end = 5000
    ob = bpy.data.objects.new("cam", c); bpy.context.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90 + pitch), 0, math.radians(-yaw))
    if focus:
        c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


def mesh(name, verts, faces, mat=None, smooth=True, attrs=None, uvs=None):
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, np.float32); faces = np.asarray(faces, np.int32)
    k = faces.shape[1]
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.update(calc_edges=True)
    for n, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1:
            me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", a)
        else:
            me.attributes.new(n, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a.ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def grid(nx, ny, fn, name="grid", mat=None):
    """Surface from fn(u, v) -> x, y, z arrays with u, v in 0..1."""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    x, y, z = fn(u, v)
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
    return mesh(name, V, np.stack([i, i + 1, i + nx + 1, i + nx], 1), mat)


class Mat:
    """Tiny node-material helper."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.t = self.m.node_tree; self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def n(self, kind, **inp):
        nd = self.t.nodes.new("ShaderNode" + kind)
        for k, v in inp.items():
            k = k.replace("_", " ")
            if hasattr(v, "outputs"):
                v = v.outputs[0]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, nd.inputs[k])
            else:
                nd.inputs[k].default_value = v
        return nd

    def link(self, a, b):
        self.t.links.new(a.outputs[0] if hasattr(a, "outputs") else a, b)

    def surf(self, nd):
        self.link(nd, self.out.inputs["Surface"]); return self.m

    def ramp(self, fac, stops):
        r = self.t.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = (*c, 1)
        self.link(fac, r.inputs[0]); return r

    def attr(self, name):
        a = self.t.nodes.new("ShaderNodeAttribute"); a.attribute_name = name; return a

    def mix(self, a, b, f):
        nd = self.t.nodes.new("ShaderNodeMixShader")
        if hasattr(f, "outputs") or isinstance(f, bpy.types.NodeSocket): self.link(f, nd.inputs[0])
        else: nd.inputs[0].default_value = f
        self.link(a, nd.inputs[1]); self.link(b, nd.inputs[2]); return nd


def principled(name, color, rough=0.3, metal=0.0, coat=0.0, trans=0.0, ior=1.45, sss=0.0, emit=None, spec=0.5):
    m = Mat(name); p = m.n("BsdfPrincipled")
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.03
    p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = ior
    p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Specular IOR Level"].default_value = spec
    if emit: p.inputs["Emission Color"].default_value = (*emit[0], 1); p.inputs["Emission Strength"].default_value = emit[1]
    return m.surf(p)


def bubble_mat(film=0.5):
    """Soap bubble: clear, bright rim, faint rainbow film."""
    m = Mat("bubble")
    lw = m.n("LayerWeight", Blend=0.18); geo = m.n("NewGeometry")
    noise = m.n("TexNoise", Scale=1.6, Detail=2.0, Vector=m.n("TexCoord").outputs["Normal"])
    hue = m.n("CombineColor"); hue.mode = "HSV"
    m.link(noise, hue.inputs[0]); hue.inputs[1].default_value = film; hue.inputs[2].default_value = 1
    gl = m.n("BsdfGlossy", Color=hue, Roughness=0.0); tr = m.n("BsdfTransparent")
    f = m.n("Math", Value=lw.outputs["Fresnel"]); f.operation = "MULTIPLY_ADD"; f.inputs[1].default_value = 1.9; f.inputs[2].default_value = 0.075
    bf = m.n("Math", Value=geo.outputs["Backfacing"]); bf.operation = "MULTIPLY_ADD"; bf.inputs[1].default_value = -1; bf.inputs[2].default_value = 1
    ff = m.n("Math", Value=f); ff.operation = "MULTIPLY"; m.link(bf, ff.inputs[1])   # only the outside reflects
    return m.surf(m.mix(tr, gl, ff))


def daisy(rng, stem=0.26):
    """A small daisy: white petals, yellow centre, thin stem."""
    white = principled("petal", (0.86, 0.88, 0.84), 0.55, sss=0.0); yel = principled("disc", (0.85, 0.50, 0.02), 0.6); gr = principled("stem", (0.05, 0.20, 0.01), 0.5)
    V, F, M = [], [], []
    def quad(p, m):
        b = len(V); V.extend(p); F.append((b, b + 1, b + 2, b + 3)); M.append(m)
    n = 15; tilt = rng.uniform(0.1, 0.5); ta = rng.uniform(0, 6.28)
    def P(x, y, z):   # tilt the head
        c, s = math.cos(tilt), math.sin(tilt); ca, sa = math.cos(ta), math.sin(ta)
        u, v = x * ca + y * sa, -x * sa + y * ca; u, z = u * c + z * s, -u * s + z * c
        return (u * ca - v * sa, u * sa + v * ca, z + stem)
    for i in range(n):
        a = i / n * 6.2832; w = 0.20
        for r0, r1, w0, w1, z0, z1 in ((0.010, 0.026, w * .6, w, 0.002, 0.005), (0.026, 0.040, w, w * .55, 0.005, 0.003)):
            quad([P(r0 * math.cos(a - w0), r0 * math.sin(a - w0), z0), P(r1 * math.cos(a - w1), r1 * math.sin(a - w1), z1),
                  P(r1 * math.cos(a + w1), r1 * math.sin(a + w1), z1), P(r0 * math.cos(a + w0), r0 * math.sin(a + w0), z0)], 0)
    for i in range(10):
        a, b = i / 10 * 6.2832, (i + 1) / 10 * 6.2832
        quad([P(0, 0, 0.011), P(0.007 * math.cos(a), 0.007 * math.sin(a), 0.010), P(0.007 * math.cos(b), 0.007 * math.sin(b), 0.010), P(0, 0, 0.011)], 1)
        quad([P(0.007 * math.cos(a), 0.007 * math.sin(a), 0.010), P(0.013 * math.cos(a), 0.013 * math.sin(a), 0.003), P(0.013 * math.cos(b), 0.013 * math.sin(b), 0.003), P(0.007 * math.cos(b), 0.007 * math.sin(b), 0.010)], 1)
    quad([(-.002, 0, 0), (.002, 0, 0), (.002, 0, stem), (-.002, 0, stem)], 2); quad([(0, -.002, 0), (0, .002, 0), (0, .002, stem), (0, -.002, stem)], 2)
    o = mesh("daisy", V, F, white); o.data.materials.append(yel); o.data.materials.append(gr)
    o.data.polygons.foreach_set("material_index", np.array(M, np.int32)); return o


def sphere(loc, r, mat, seg=96, name="s"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o


def scatter(name, pts, rot, scl, sources, pick=None):
    """Instance source objects on points (geometry nodes)."""
    col = bpy.data.collections.new(name + "-src")
    for i, o in enumerate(sources):
        for c in list(o.users_collection): c.objects.unlink(o)
        o.name = f"{name}-{i:02d}"; col.objects.link(o)
    n = len(pts); pick = np.random.randint(0, len(sources), n) if pick is None else pick
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
    s = np.asarray(scl, np.float32); s = np.repeat(s[:, None], 3, 1) if s.ndim == 1 else s
    me.attributes.new("scl", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", s.ravel())
    me.attributes.new("pick", "INT", "POINT").data.foreach_set("value", np.asarray(pick, np.int32))
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    m2p, ins, ci = N("GeometryNodeMeshToPoints"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = col; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    def at(nm, ty):
        a = N("GeometryNodeInputNamedAttribute"); a.data_type = ty; a.inputs["Name"].default_value = nm; return a.outputs[0]
    L = g.links.new
    L(gi.outputs[0], m2p.inputs["Mesh"]); L(m2p.outputs[0], ins.inputs["Points"]); L(ci.outputs[0], ins.inputs["Instance"])
    ins.inputs["Pick Instance"].default_value = True
    L(at("pick", "INT"), ins.inputs["Instance Index"]); L(at("scl", "FLOAT_VECTOR"), ins.inputs["Scale"])
    e2r = N("FunctionNodeEulerToRotation"); L(at("rot", "FLOAT_VECTOR"), e2r.inputs[0]); L(e2r.outputs[0], ins.inputs["Rotation"])
    L(ins.outputs[0], go.inputs[0])
    md = ob.modifiers.new("gn", "NODES"); md.node_group = g
    return ob


def grass_mat(dark=(0.055, 0.19, 0.006), light=(0.40, 0.74, 0.045)):
    m = Mat("grass"); t = m.attr("t"); oi = m.n("ObjectInfo")
    col = m.ramp(t, [(0.0, dark), (0.55, tuple((a + b) / 2 for a, b in zip(dark, light))), (1.0, light)])
    hsv = m.n("HueSaturation", Color=col); r = m.n("MapRange", Value=oi.outputs["Random"])
    r.inputs["To Min"].default_value = 0.72; r.inputs["To Max"].default_value = 1.22; m.link(r, hsv.inputs["Value"])
    h = m.n("MapRange", Value=oi.outputs["Random"]); h.inputs["To Min"].default_value = 0.485; h.inputs["To Max"].default_value = 0.512; m.link(h, hsv.inputs["Hue"])
    d = m.n("BsdfPrincipled", Base_Color=hsv, Roughness=0.38); d.inputs["Specular IOR Level"].default_value = 0.45
    tr = m.n("BsdfTranslucent", Color=hsv)
    return m.surf(m.mix(d, tr, 0.42))


def tuft(blades, spread, h, w, mat, rng, lean=0.35):
    """A clump of curved, tapered grass blades (origin at the ground)."""
    S = 5; V, F, T = [], [], []
    for _ in range(blades):
        a, r = rng.uniform(0, 2 * math.pi), spread * math.sqrt(rng.uniform())
        bx, by = r * math.cos(a), r * math.sin(a); yaw = rng.uniform(0, 2 * math.pi); ln = h * rng.uniform(0.55, 1.15)
        ld = rng.uniform(0, 2 * math.pi); lk = lean * rng.uniform(0.3, 1.5); ww = w * rng.uniform(0.7, 1.3); b0 = len(V)
        for i in range(S + 1):
            t = i / S; off = lk * ln * t * t; z = ln * (t - 0.25 * lk * t * t)
            cx, cy = bx + math.cos(ld) * off, by + math.sin(ld) * off; hw = ww * (1 - t ** 1.7) * 0.5 + 1e-4
            V += [(cx - math.cos(yaw) * hw, cy - math.sin(yaw) * hw, z), (cx + math.cos(yaw) * hw, cy + math.sin(yaw) * hw, z)]; T += [t, t]
        F += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(S)]
    return mesh("tuft", V, F, mat, attrs={"t": T})


def fbm2(x, y, seed=0, octaves=5, freq=1.0):
    """Smooth value-noise fbm on arrays."""
    out = 0; amp = 1
    for o in range(octaves):
        X, Y = x * freq + seed * 13.7 + o * 31.1, y * freq - seed * 7.3 + o * 17.9
        xi, yi = np.floor(X).astype(np.int64), np.floor(Y).astype(np.int64); fx, fy = X - xi, Y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        def h(a, b):
            n = (a * 374761393 + b * 668265263) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
            return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF * 2 - 1
        out = out + amp * ((h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx) * (1 - fy) + (h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx) * fy)
        amp *= 0.5; freq *= 2
    return out


def render():
    """Render and return premultiplied linear RGBA (top row first)."""
    p = str(TMP / f"out{os.getpid()}.exr")
    s = bpy.context.scene; s.render.filepath = p; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"; i.alpha_mode = "CHANNEL_PACKED"
    w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); os.remove(p)
    return a.reshape(h, w, 4)[::-1].copy()


def depth():
    """Distance from the camera per pixel (0 where empty), cheap extra pass."""
    m = Mat("depth"); cd = m.t.nodes.new("ShaderNodeCameraData"); e = m.n("Emission"); m.t.links.new(cd.outputs["View Distance"], e.inputs["Strength"])
    m.surf(e); s = bpy.context.scene; c = s.cycles; vl = bpy.context.view_layer
    old = c.samples, c.use_denoising, s.render.film_transparent, c.max_bounces
    vl.material_override = m.m; c.samples, c.use_denoising, s.render.film_transparent, c.max_bounces = 8, False, True, 0
    d = render(); vl.material_override = None
    c.samples, c.use_denoising, s.render.film_transparent, c.max_bounces = old
    return np.where(d[..., 3] > 0.02, d[..., 0] / np.maximum(d[..., 3], 1e-3), 0)


def haze(fg, dist, color, length, start=0, maxi=0.95):
    """Aerial perspective on premultiplied RGBA."""
    a = np.minimum(1 - np.exp(-np.maximum(dist - start, 0) / length), maxi)[..., None]
    out = fg.copy(); out[..., :3] = fg[..., :3] * (1 - a) + np.float32(color) * a * fg[..., 3:4]
    return out


def leaf_ball(rng, n=420, r=1.0, leaf=0.16, mat=None, squash=0.85):
    """Foliage: small leaf quads spread through a lumpy ball."""
    V, F, T = [], [], []
    lumps = [(rng.normal(size=3), rng.uniform(.45, .75)) for _ in range(7)]
    for _ in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d); c, k = lumps[rng.integers(7)]
        c = c / np.linalg.norm(c) * 0.5; p = (c + d * k * rng.uniform(.75, 1.0)) * r; p[2] *= squash
        a = rng.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, d + rng.normal(size=3) * .6); b /= np.linalg.norm(b) + 1e-6
        l = leaf * r * rng.uniform(.6, 1.2); i = len(V)
        V += [p - a * l, p - b * l * .45, p + a * l, p + b * l * .45]; F.append((i, i + 1, i + 2, i + 3)); t = 0.25 + 0.6 * (p[2] / r * .5 + .5) + rng.uniform(-.12, .12); T += [t] * 4
    return mesh("leaves", V, F, mat, smooth=False, attrs={"t": T})


def water_mat(color=(0.01, 0.10, 0.14), scale=0.35, strength=0.25, rough=0.02, stretch=(1, 1, 1)):
    m = Mat("water"); co = m.n("TexCoord"); mp = m.n("Mapping", Vector=co.outputs["Object"]); mp.inputs["Scale"].default_value = stretch
    a = m.n("TexNoise", Vector=mp, Scale=scale, Detail=6.0, Roughness=0.55, Distortion=0.4); b = m.n("Bump", Strength=strength, Distance=1.0); m.t.links.new(a.outputs[0], b.inputs["Height"])
    p = m.n("BsdfPrincipled", Roughness=rough); p.inputs["Base Color"].default_value = (*color, 1); p.inputs["IOR"].default_value = 1.33
    m.t.links.new(b.outputs[0], p.inputs["Normal"]); return m.surf(p)


def over(fg, bg):
    return fg[..., :3] + bg * (1 - fg[..., 3:4])


def grade(img, exposure=1.0, bloom=0.10, sat=1.08, vignette=0.0, contrast=1.0, size=None):
    """Camera-style finish: bloom, filmic shoulder, saturation, sRGB. Returns uint8 RGB."""
    import cv2
    x = np.maximum(img.astype(np.float32) * exposure, 0)
    if size and (x.shape[1], x.shape[0]) != tuple(size):
        x = cv2.resize(x, tuple(size), interpolation=cv2.INTER_LANCZOS4 if size[0] > x.shape[1] else cv2.INTER_AREA)
        x = np.maximum(x, 0)
    h, w = x.shape[:2]
    if bloom:
        q = cv2.resize(np.clip(x - 0.85, 0, 6), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        g = sum(cv2.GaussianBlur(q, (0, 0), w / 4 * s) * k for s, k in ((0.004, 0.45), (0.016, 0.35), (0.06, 0.35)))
        x = x + bloom * cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    lum = (x * np.float32([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
    x = np.maximum(lum + (x - lum) * sat, 0)
    k = 0.72; x = np.where(x < k, x, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k))))
    s = np.where(x < 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - 0.055)
    if contrast != 1: s = 0.5 + (s - 0.5) * contrast + 0.10 * (contrast - 1)
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2
        s = s * (1 - vignette * r ** 1.5)[..., None]
    s = s + (np.random.default_rng(1).random(s.shape[:2], np.float32)[..., None] - 0.5) / 255 * 1.6
    return (np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)


def save(img8, p, q=94):
    from PIL import Image
    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img8).save(p, quality=q, subsampling=0); print("saved", p, img8.shape, flush=True)
