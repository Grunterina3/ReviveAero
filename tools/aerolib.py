"""Shared helpers for the ReviveAero theme generators.

Theme engines (KSvg for Plasma/Aurorae, Kvantum) render SVG elements by id with
QtSvg, which ignores filters and is unreliable with clip-path. So every piece
here is drawn from plain shapes and gradients, with no clipping or blur.

Core idea: a "glass frame" is a rounded rectangle split into the nine pieces
the engines expect (corners, edges, center). Rim lines are concentric 1px
layers; the body is a vertical gradient. Edge and center pieces use
objectBoundingBox gradients so they stay seamless when stretched.
"""
import json, pathlib, gzip

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text())
SIDES = ("topleft", "top", "topright", "left", "center", "right",
         "bottomleft", "bottom", "bottomright")


def rgba(c, a=1.0):
    """'#RRGGBB' -> (hex, opacity)."""
    return c, a


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(ra, rb))


class Atlas:
    """Collects gradients and elements and lays pieces out on a grid."""

    def __init__(self):
        self.defs = []
        self.body = []
        self._gid = 0
        self.cursor_y = 0
        self.width = 0

    def grad(self, stops, vertical=True, units="objectBoundingBox", coords=None):
        """stops: [(offset, color, opacity)]. Returns url(#id)."""
        self._gid += 1
        gid = f"g{self._gid}"
        if coords is None:
            coords = (0, 0, 0, 1) if vertical else (0, 0, 1, 0)
        x1, y1, x2, y2 = coords
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{gid}" gradientUnits="{units}" '
                         f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
        return f"url(#{gid})"

    def rgrad(self, stops, cx, cy, r, units="userSpaceOnUse"):
        self._gid += 1
        gid = f"g{self._gid}"
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<radialGradient id="{gid}" gradientUnits="{units}" cx="{cx}" cy="{cy}" '
                         f'r="{r}" fx="{cx}" fy="{cy}">{st}</radialGradient>')
        return f"url(#{gid})"

    def add(self, s):
        self.body.append(s)

    def reserve(self, w, h, gap=8):
        """Reserve a w*h block on a new row; returns its (x, y)."""
        y = self.cursor_y
        self.cursor_y += h + gap
        self.width = max(self.width, w)
        return 0, y

    def svg(self):
        h = max(self.cursor_y, 1)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.width}" height="{h}" '
                f'viewBox="0 0 {self.width} {h}"><defs>{"".join(self.defs)}</defs>'
                f'{"".join(self.body)}</svg>\n')


def fill_attr(f):
    """f is (color, opacity) or a url string."""
    if isinstance(f, tuple):
        return f'fill="{f[0]}" fill-opacity="{f[1]}"'
    return f'fill="{f}"'


def corner_path(x, y, B, r, inset, which):
    """Region of a BxB corner square at (x,y) that lies inside a rounded rect
    (radius r) inset by `inset`. which in topleft/topright/bottomleft/bottomright."""
    ri = max(r - inset, 0)
    i = inset
    if ri == 0:   # square corner: the corner square minus the inset on its outer sides
        x1 = x + (i if "left" in which else 0)
        x2 = x + B - (i if "right" in which else 0)
        y1 = y + (i if "top" in which else 0)
        y2 = y + B - (i if "bottom" in which else 0)
        return f"M{x1} {y1} L{x2} {y1} L{x2} {y2} L{x1} {y2} Z"
    if which == "topleft":
        # corner center at (x+r, y+r)
        return (f"M{x+i} {y+B} L{x+i} {y+r} A{ri} {ri} 0 0 1 {x+r} {y+i} "
                f"L{x+B} {y+i} L{x+B} {y+B} Z")
    if which == "topright":
        return (f"M{x} {y+i} L{x+B-r} {y+i} A{ri} {ri} 0 0 1 {x+B-i} {y+r} "
                f"L{x+B-i} {y+B} L{x} {y+B} Z")
    if which == "bottomleft":
        return (f"M{x+i} {y} L{x+B} {y} L{x+B} {y+B-i} L{x+r} {y+B-i} "
                f"A{ri} {ri} 0 0 1 {x+i} {y+B-r} Z")
    if which == "bottomright":
        return (f"M{x} {y} L{x+B-i} {y} L{x+B-i} {y+B-r} A{ri} {ri} 0 0 1 {x+B-r} {y+B-i} "
                f"L{x} {y+B-i} Z")
    raise ValueError(which)


def glass_frame(atlas, ids, *, B, r, rims, body, top_fill, bottom_fill,
                cw=24, ch=24, mask_ids=None, gap=8):
    """Draw a nine-piece frame.

    ids:  dict side -> element id (missing sides are skipped).
    rims: list of (color, opacity) from outermost inward, each 1px.
    body: list of gradient stops for the vertical body (edges + center).
    top_fill / bottom_fill: (color, opacity) used in top/bottom border pieces,
          normally the first/last body stop.
    mask_ids: optional dict side -> id for an opaque blur mask of the same shape.
    """
    W, H = 2 * B + cw, 2 * B + ch
    blocks = [ids] + ([mask_ids] if mask_ids else [])
    for bi, idmap in enumerate(blocks):
        is_mask = bi == 1
        x0, y0 = atlas.reserve(W, H, gap)
        pos = {"topleft": (x0, y0, B, B), "top": (x0 + B, y0, cw, B), "topright": (x0 + B + cw, y0, B, B),
               "left": (x0, y0 + B, B, ch), "center": (x0 + B, y0 + B, cw, ch), "right": (x0 + B + cw, y0 + B, B, ch),
               "bottomleft": (x0, y0 + B + ch, B, B), "bottom": (x0 + B, y0 + B + ch, cw, B),
               "bottomright": (x0 + B + cw, y0 + B + ch, B, B)}
        layers = [(c, a) for c, a in rims]
        body_url = atlas.grad(body)
        for side, eid in idmap.items():
            x, y, w, h = pos[side]
            parts = []
            if is_mask:
                if side in ("topleft", "topright", "bottomleft", "bottomright"):
                    parts.append(f'<path d="{corner_path(x, y, B, r, 0, side)}" fill="#000"/>')
                else:
                    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000"/>')
            elif side in ("topleft", "topright", "bottomleft", "bottomright"):
                fillc = top_fill if side.startswith("top") else bottom_fill
                for i, lay in enumerate(layers):
                    parts.append(f'<path d="{corner_path(x, y, B, r, i, side)}" {fill_attr(lay)}/>')
                parts.append(f'<path d="{corner_path(x, y, B, r, len(layers), side)}" {fill_attr(fillc)}/>')
            elif side in ("top", "bottom"):
                n = len(layers)
                fillc = top_fill if side == "top" else bottom_fill
                for i, lay in enumerate(layers):
                    yy = y + i if side == "top" else y + h - 1 - i
                    parts.append(f'<rect x="{x}" y="{yy}" width="{w}" height="1" {fill_attr(lay)}/>')
                fy = y + n if side == "top" else y
                parts.append(f'<rect x="{x}" y="{fy}" width="{w}" height="{B - n}" {fill_attr(fillc)}/>')
            elif side in ("left", "right"):
                n = len(layers)
                fx = x + n if side == "left" else x
                parts.append(f'<rect x="{fx}" y="{y}" width="{B - n}" height="{h}" fill="{body_url}"/>')
                for i, lay in enumerate(layers):
                    xx = x + i if side == "left" else x + w - 1 - i
                    parts.append(f'<rect x="{xx}" y="{y}" width="1" height="{h}" {fill_attr(lay)}/>')
            else:  # center
                parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{body_url}"/>')
            atlas.add(f'<g id="{eid}">{"".join(parts)}</g>')


def shadow_frame(atlas, ids, *, S, color="#06305E", strength=0.45, radius_in=0, gap=8, glow=None):
    """Soft drop shadow as nine pieces (corners radial, edges linear).
    glow: optional (color, opacity) blended in for the aqua window glow."""
    W = 2 * S + 8
    x0, y0 = atlas.reserve(W, W, gap)
    def stops(a):
        st = [(0, color, a), (0.45, color, a * 0.35), (1, color, 0)]
        if glow:
            st = [(0, glow[0], glow[1]), (0.35, color, a * 0.45), (1, color, 0)]
        return st
    for side in ("top", "bottom", "left", "right"):      # without these Plasma draws the shadow inside the edge
        hint(atlas, f"shadow-hint-{side}-margin", S, S)
    a = strength
    pos = {"topleft": (x0, y0, S, S), "top": (x0 + S, y0, 8, S), "topright": (x0 + S + 8, y0, S, S),
           "left": (x0, y0 + S, S, 8), "right": (x0 + S + 8, y0 + S, S, 8),
           "bottomleft": (x0, y0 + S + 8, S, S), "bottom": (x0 + S, y0 + S + 8, 8, S),
           "bottomright": (x0 + S + 8, y0 + S + 8, S, S)}
    for side, eid in ids.items():
        x, y, w, h = pos[side]
        if side in ("top", "bottom", "left", "right"):
            coords = {"top": (0, 1, 0, 0), "bottom": (0, 0, 0, 1), "left": (1, 0, 0, 0), "right": (0, 0, 1, 0)}[side]
            g = atlas.grad(stops(a), units="objectBoundingBox", coords=coords)
            atlas.add(f'<rect id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{g}"/>')
        else:
            cx = x + (S if "left" in side else 0)
            cy = y + (S if "top" in side else 0)
            g = atlas.rgrad(stops(a), cx, cy, S)
            atlas.add(f'<rect id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{g}"/>')


STREAKS = pathlib.Path(__file__).resolve().parent.parent / "design" / "textures" / "glass-streaks.png"


def streak_png(size, strength):
    """The glass streak texture scaled to size x size, alpha scaled by strength,
    as PNG bytes. (The texture repeats every size/2 px across, size px down.)"""
    import io
    from PIL import Image
    im = Image.open(STREAKS).convert("RGBA").resize((size, size), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: round(v * strength))
    im.putalpha(a)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def streak_overlay(atlas, strength, size=512, eid="overlay"):
    """KSvg frame overlay: tiled streaks painted over the frame (clipped to it)."""
    import base64
    data = base64.b64encode(streak_png(size, strength)).decode()
    x, y = atlas.reserve(size, size, 8)
    atlas.add(f'<image id="{eid}" x="{x}" y="{y}" width="{size}" height="{size}" '
              f'xlink:href="data:image/png;base64,{data}"/>')
    hint(atlas, "hint-overlay-tile", 4, 4)


def glass_svg(W, H, r, body, rims, glow=None, under=None, cut=None, inner=None, corners=(1, 1, 1, 1)):
    """One pane of glass as a standalone SVG (librsvg, so blurs are allowed).
    body: gradient stops; rims: [(color, alpha)] outside in, 1px each;
    glow: (color, alpha, rx, ry) light welling up from the bottom edge;
    under: solid colour beneath (reduced effects); inner: (color, alpha) inner glow."""
    def shape(i):
        rr = [max(0, r - i) if c else 0 for c in corners]; x0, y0, x1, y1 = i, i, W - i, H - i
        return (f"M{x0+rr[0]} {y0}H{x1-rr[1]}A{rr[1]} {rr[1]} 0 0 1 {x1} {y0+rr[1]}V{y1-rr[2]}A{rr[2]} {rr[2]} 0 0 1 {x1-rr[2]} {y1}"
                f"H{x0+rr[3]}A{rr[3]} {rr[3]} 0 0 1 {x0} {y1-rr[3]}V{y0+rr[0]}A{rr[0]} {rr[0]} 0 0 1 {x0+rr[0]} {y0}Z")
    n = len(rims); st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{min(a, 1):.3f}"/>' for o, c, a in body); out = []
    if under: out.append(f'<path d="{shape(0)}" fill="{under[0]}" fill-opacity="{under[1]}"/>')
    out.append(f'<path d="{shape(n)}" fill="url(#b)"/>')
    if glow: out.append(f'<g clip-path="url(#c)"><ellipse cx="{W/2}" cy="{H}" rx="{glow[2]}" ry="{glow[3]}" fill="url(#g)"/></g>')
    if inner: out.append(f'<g clip-path="url(#c)"><path d="{shape(n)}" fill="none" stroke="{inner[0]}" stroke-opacity="{inner[1]}" stroke-width="5" filter="url(#f)"/></g>')
    for i, (c, a) in enumerate(rims): out.append(f'<path fill-rule="evenodd" d="{shape(i)}{shape(i+1)}" fill="{c}" fill-opacity="{a}"/>')
    gd = f'<radialGradient id="g"><stop offset="0" stop-color="{glow[0]}" stop-opacity="{glow[1]}"/><stop offset="1" stop-color="{glow[0]}" stop-opacity="0"/></radialGradient>' if glow else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient>{gd}'
            f'<clipPath id="c"><path d="{shape(n)}"/></clipPath><filter id="f" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter></defs>{"".join(out)}</svg>')


def raster_frame(atlas, idmap, svg, B, W, H, scale=3, gap=8):
    """Rasterise a whole pane once and slice it into nine embedded pieces, so
    corners, edges and centre always meet exactly."""
    import base64, io, subprocess
    from PIL import Image
    full = Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-z", str(scale)], input=svg.encode(), capture_output=True, check=True).stdout)).convert("RGBA")
    x0, y0 = atlas.reserve(W, H, gap); cx, cy = [(0, B), (B, W - 2 * B), (W - B, B)], [(0, B), (B, H - 2 * B), (H - B, B)]
    names = [["topleft", "top", "topright"], ["left", "center", "right"], ["bottomleft", "bottom", "bottomright"]]
    for j, (py, ph) in enumerate(cy):
        for i, (px, pw) in enumerate(cx):
            if names[j][i] not in idmap: continue
            b = io.BytesIO(); full.crop((px * scale, py * scale, (px + pw) * scale, (py + ph) * scale)).save(b, "PNG")
            atlas.add(f'<image id="{idmap[names[j][i]]}" x="{x0+px}" y="{y0+py}" width="{pw}" height="{ph}" preserveAspectRatio="none" xlink:href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>')


def hint(atlas, eid, w, h):
    """Invisible sizing hint element (e.g. hint-top-margin)."""
    x, y = atlas.reserve(w, h, 2)
    atlas.add(f'<rect id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>')


def write_svg(path, text, gz=False):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if gz:
        with gzip.GzipFile(filename="", mode="wb", fileobj=open(path, "wb"), mtime=0) as f:
            f.write(text.encode())
    else:
        path.write_text(text)
