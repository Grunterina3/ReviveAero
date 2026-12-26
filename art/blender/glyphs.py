"""White glyphs stamped on folders and pages by icons3d.py."""
class Icon:
    """64x64 SVG builder with per-icon gradient ids."""

    def __init__(self):
        self.defs, self.body, self.n = [], [], 0

    def _id(self):
        self.n += 1
        return f"g{self.n}"

    def lin(self, stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox"):
        i = self._id()
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="{units}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
        return f"url(#{i})"

    def rad(self, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None):
        i = self._id()
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}" fx="{fx if fx is not None else cx}" '
                         f'fy="{fy if fy is not None else cy}">{st}</radialGradient>')
        return f"url(#{i})"

    def add(self, s):
        self.body.append(s)
        return self

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


GLYPHS = {
    "home": [("M3 12 L12 4 L21 12 M6 10 V20 H10 V14 H14 V20 H18 V10", "stroke")],
    "doc": [("M6 5 H18 M6 9.5 H18 M6 14 H18 M6 18.5 H14", "stroke")],
    "down": [("M12 3 V15 M6.5 10 L12 15.5 L17.5 10 M5 20 H19", "stroke")],
    "music": [("M9 18 V5 L19 3 V16", "stroke"), ("M9 18 m-3.2 0 a3.2 2.6 0 1 0 6.4 0 a3.2 2.6 0 1 0 -6.4 0 Z "
                                                   "M19 16 m-3.2 0 a3.2 2.6 0 1 0 6.4 0 a3.2 2.6 0 1 0 -6.4 0 Z", "fill")],
    "picture": [("M3 5 H21 V19 H3 Z", "stroke"), ("M4 18 L10 11 L14 15 L16.5 12.5 L20 18 Z M16 8 m-2 0 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0", "fill")],
    "film": [("M4 4 H20 V20 H4 Z M8 4 V20 M16 4 V20 M4 9 H8 M4 15 H8 M16 9 H20 M16 15 H20", "stroke")],
    "desktop": [("M3 4 H21 V16 H3 Z M9 20 H15 M12 16 V20", "stroke")],
    "globe": [("M12 3 a9 9 0 1 0 0.01 0 Z M3 12 H21 M12 3 C7 8 7 16 12 21 M12 3 C17 8 17 16 12 21", "stroke")],
    "gear": [("M12 8 a4 4 0 1 0 0.01 0 Z M12 2 V5 M12 19 V22 M2 12 H5 M19 12 H22 M4.9 4.9 L7 7 M17 17 L19.1 19.1 "
              "M4.9 19.1 L7 17 M17 7 L19.1 4.9", "stroke")],
    "magnifier": [("M10 3 a7 7 0 1 0 0.01 0 Z M15 15 L21 21", "stroke")],
    "star": [("M12 2.5 L14.8 8.6 L21.4 9.3 L16.4 13.7 L17.9 20.2 L12 16.8 L6.1 20.2 L7.6 13.7 L2.6 9.3 L9.2 8.6 Z", "fill")],
    "play": [("M8 5 L19 12 L8 19 Z", "fill")],
    "zip": [("M12 2 V22 M10 4 H14 M10 8 H14 M10 12 H14", "stroke"), ("M9.5 15 H14.5 V20 H9.5 Z", "fill")],
    "code": [("M8 6 L3 12 L8 18 M16 6 L21 12 L16 18 M14 4 L10 20", "stroke")],
    "question": [("M8.5 8.5 C8.5 4 15.5 4 15.5 8.5 C15.5 11.5 12 11.5 12 15", "stroke"), ("M12 19.5 m-1.6 0 a1.6 1.6 0 1 0 3.2 0 a1.6 1.6 0 1 0 -3.2 0", "fill")],
    "cloud": [("M7 18 H17.5 a4 4 0 0 0 0 -8 a6 6 0 0 0 -11.3 1.6 A3.3 3.3 0 0 0 7 18 Z", "fill")],
    "share": [("M6 12 a2.6 2.6 0 1 0 0.01 0 M18 5 a2.6 2.6 0 1 0 0.01 0 M18 19 a2.6 2.6 0 1 0 0.01 0 M8.3 11 L15.7 6.2 M8.3 13 L15.7 17.8", "stroke")],
    "template": [("M5 4 H19 V20 H5 Z M5 9 H19 M10 9 V20", "stroke")],
    "gamepad": [("M6 8 H18 a4 4 0 0 1 4 4 V14 a3 3 0 0 1 -5.2 2 L15 14 H9 L7.2 16 A3 3 0 0 1 2 14 V12 a4 4 0 0 1 4 -4 Z", "stroke"),
                ("M7 11 V14 M5.5 12.5 H8.5", "stroke")],
}


def glyph(ic, name, x, y, size, color="#FFFFFF", width=2.2, emboss=True, opacity=0.95):
    s = size / 24.0
    parts = []
    for d, mode in GLYPHS[name]:
        if mode == "fill":
            parts.append((d, f'fill="{{c}}" fill-opacity="{{o}}" stroke="none"'))
        else:
            parts.append((d, f'fill="none" stroke="{{c}}" stroke-opacity="{{o}}" stroke-width="{width / s:.2f}" '
                             f'stroke-linecap="round" stroke-linejoin="round"'))
    if emboss:   # dark offset copy below gives an engraved look
        ic.add(f'<g transform="translate({x} {y + 0.9}) scale({s})">' +
               "".join(f'<path d="{d}" {a.format(c="#04396B", o=0.35)}/>' for d, a in parts) + "</g>")
    ic.add(f'<g transform="translate({x} {y}) scale({s})">' +
           "".join(f'<path d="{d}" {a.format(c=color, o=opacity)}/>' for d, a in parts) + "</g>")


