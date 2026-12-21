#!/usr/bin/env python3
"""Build the ReviveAero Firefox static theme (.xpi = zip).

usage: build-theme.py OUT.xpi
A glossy aqua tab strip, white toolbars and aqua accents. Unsigned: see
README.firefox for how it is offered to users.
"""
import io, json, sys, zipfile
from PIL import Image, ImageDraw

W, H = 3000, 80
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
stops = [(0.0, (234, 248, 255)), (0.48, (190, 232, 250)), (0.52, (142, 214, 245)), (1.0, (181, 230, 250))]
for y in range(H):
    t = y / (H - 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if a <= t <= b:
            f = (t - a) / (b - a) if b > a else 0
            d.line([(0, y), (W, y)], fill=tuple(int(x + (z - x) * f) for x, z in zip(ca, cb)))
            break
buf = io.BytesIO(); img.save(buf, "PNG")

manifest = {
    "manifest_version": 2,
    "name": "ReviveAero",
    "version": "0.4.0",
    "description": "Glossy aqua glass theme matching the ReviveAero desktop.",
    "browser_specific_settings": {"gecko": {"id": "theme@reviveaero.invalid"}},
    "theme": {
        "images": {"theme_frame": "frame.png"},
        "colors": {
            "frame": "#BFE8FA", "frame_inactive": "#E1EEF5", "tab_background_text": "#0B2A44",
            "tab_selected": "#FFFFFF", "tab_line": "#1FBDF0", "tab_loading": "#1FBDF0",
            "toolbar": "#F4FBFF", "toolbar_text": "#0E2233", "toolbar_field": "#FFFFFF",
            "toolbar_field_text": "#0E2233", "toolbar_field_border": "#7F9DB3",
            "toolbar_field_focus": "#FFFFFF", "toolbar_field_border_focus": "#1FBDF0",
            "toolbar_bottom_separator": "#B3C8D6", "popup": "#FBFEFF", "popup_text": "#0E2233",
            "popup_highlight": "#52C9F2", "popup_highlight_text": "#03294A", "button_background_hover": "#C9F1FF",
            "button_background_active": "#8FE0FB", "icons": "#0B4C78", "icons_attention": "#1FBDF0",
            "ntp_background": "#EEF7FC", "ntp_text": "#0E2233", "sidebar": "#F2FAFE", "sidebar_text": "#0E2233",
            "sidebar_highlight": "#52C9F2", "sidebar_highlight_text": "#03294A",
        },
    },
}
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("manifest.json", json.dumps(manifest, indent=2))
    z.writestr("frame.png", buf.getvalue())
print("firefox theme ->", sys.argv[1])
