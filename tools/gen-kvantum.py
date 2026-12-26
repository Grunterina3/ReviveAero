#!/usr/bin/env python3
"""Generate the ReviveAero Kvantum themes (Qt 5 and Qt 6 apps).

  ReviveAero      glossy controls, translucent blurred menus, animated hover
  ReviveAeroLite  same look, opaque menus/tooltips, no blur, no animations
                  (selected by `reviveaero-effects off`)

Elements missing from the SVG fall back to Kvantum's built-in default, so the
generator focuses on what gives the look: buttons, fields, progress, sliders,
checks, scrollbars, menus, tabs, headers, item views, toolbars.

usage: gen-kvantum.py OUTDIR   (writes OUTDIR/ReviveAero and OUTDIR/ReviveAeroLite)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from aerolib import Atlas, glass_frame, write_svg, SIDES, TOKENS

OUT = pathlib.Path(sys.argv[1])
INK = TOKENS["color"]["ink"]["900"]
VERSION = "0.2.0"


def kv_ids(el, state):
    return {s: (f"{el}-{state}" if s == "center" else f"{el}-{state}-{s}") for s in SIDES}


def gloss(top, mid, low, bot, a=1.0):
    return [(0, top, a), (0.48, mid, a), (0.52, low, a), (1, bot, a)]


def soft(top, bot, a=1.0):
    return [(0, top, a), (1, bot, a)]


def frame(at, el, state, rims, body, B=4, r=4, cw=24, ch=24):
    glass_frame(at, kv_ids(el, state), B=B, r=r, rims=rims, body=body,
                top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]), cw=cw, ch=ch)


BUTTON = {
    "normal":   ([("#5E86A3", 0.85), ("#FFFFFF", 0.95)], gloss("#FFFFFF", "#EAF8FF", "#CDEEFC", "#E6F7FF")),
    "focused":  ([("#1F8FCB", 1.0), ("#FFFFFF", 0.95)], gloss("#F4FDFF", "#C9F1FF", "#8FE0FB", "#C4F3FF")),
    "pressed":  ([("#08649A", 1.0), ("#5FB8E6", 0.7)], gloss("#E2F5FD", "#C0E8FA", "#93D5F4", "#BDEBFC")),
    "toggled":  ([("#08649A", 1.0), ("#FFFFFF", 0.65)], gloss("#D5F2FD", "#ABE2F9", "#74CBF2", "#A6E5FB")),
    "disabled": ([("#A9BFCC", 0.8), ("#FFFFFF", 0.7)], soft("#F6F9FB", "#E8EFF3")),
}


def add_buttons(at, el, transparent_normal=False):
    for st, (rims, body) in BUTTON.items():
        if transparent_normal and st in ("normal", "disabled"):
            rims = [(c, 0.0) for c, _ in rims]
            body = [(o, c, 0.0) for o, c, _ in body]
        frame(at, el, st, rims, body)


def round_check(at, eid, kind, state, checked):
    """Checkbox / radio indicator, 16x16, as an interior-only element."""
    x, y = at.reserve(16, 16, 4)
    S = 16
    hot = state in ("focused", "pressed")
    if checked:
        g = at.grad(gloss("#C4F3FF", "#3CC6F5", "#0A90D0", "#52D4FA") if state != "disabled"
                    else soft("#E3EDF2", "#CFDDE5"))
        edge = "#08649A" if state != "disabled" else "#9DB3C4"
    else:
        g = at.grad(gloss("#FFFFFF", "#F2FAFE", "#DDF0FA", "#EDF8FD") if not hot
                    else gloss("#FFFFFF", "#D6F5FF", "#A8E8FC", "#D6F5FF"))
        edge = "#1F8FCB" if hot else ("#5E86A3" if state != "disabled" else "#B8C8D3")
    parts = []
    if kind == "radio":
        parts.append(f'<circle cx="{x+8}" cy="{y+8}" r="7.5" fill="{g}" stroke="{edge}"/>')
        parts.append(f'<ellipse cx="{x+8}" cy="{y+5}" rx="5" ry="2.6" fill="#FFFFFF" fill-opacity="0.55"/>')
        if checked:
            parts.append(f'<circle cx="{x+8}" cy="{y+8}" r="3.2" fill="#FFFFFF" stroke="#04396B" stroke-opacity="0.35" stroke-width="0.6"/>')
    else:
        parts.append(f'<rect x="{x+0.5}" y="{y+0.5}" width="15" height="15" rx="3.5" fill="{g}" stroke="{edge}"/>')
        parts.append(f'<rect x="{x+1.5}" y="{y+1.5}" width="13" height="6" rx="2.5" fill="#FFFFFF" fill-opacity="0.5"/>')
        if checked == "tristate":
            parts.append(f'<rect x="{x+4}" y="{y+7}" width="8" height="2.4" rx="1" fill="#FFFFFF"/>')
        elif checked:
            parts.append(f'<path d="M{x+3.8} {y+8.2} L{x+6.8} {y+11.2} L{x+12.4} {y+4.6}" fill="none" stroke="#04396B" '
                         f'stroke-opacity="0.35" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
                         f'<path d="M{x+3.8} {y+8.2} L{x+6.8} {y+11.2} L{x+12.4} {y+4.6}" fill="none" stroke="#FFFFFF" '
                         f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    at.add(f'<g id="{eid}"><rect x="{x}" y="{y}" width="16" height="16" fill="none"/>{"".join(parts)}</g>')


def knob(at, eid, state):
    x, y = at.reserve(18, 18, 4)
    hot = state in ("focused", "pressed")
    g = at.grad(gloss("#FFFFFF", "#E6F7FF", "#A8E4FA", "#DDF5FF") if not hot else
                gloss("#FFFFFF", "#B9EEFF", "#52D4FA", "#A8ECFF"))
    if state == "disabled":
        g = at.grad(soft("#F6F9FB", "#E1E9EE"))
    edge = "#1F8FCB" if hot else "#5E86A3"
    at.add(f'<g id="{eid}"><rect x="{x}" y="{y}" width="18" height="18" fill="none"/>'
           f'<circle cx="{x+9}" cy="{y+9}" r="8.4" fill="{g}" stroke="{edge}"/>'
           f'<ellipse cx="{x+9}" cy="{y+5.6}" rx="5.6" ry="3" fill="#FFFFFF" fill-opacity="0.7"/></g>')


def arrow(at, eid, direction, color):
    x, y = at.reserve(10, 10, 2)
    pts = {"down": "1,3 9,3 5,8", "up": "1,7 9,7 5,2", "left": "7,1 7,9 2,5", "right": "3,1 3,9 8,5"}[direction]
    pts = " ".join(f"{x+float(a)},{y+float(b)}" for a, b in (pp.split(",") for pp in pts.split()))
    at.add(f'<g id="{eid}"><rect x="{x}" y="{y}" width="10" height="10" fill="none"/>'
           f'<polygon points="{pts}" fill="{color}"/></g>')


def build(lite):
    at = Atlas()
    menu_a = 1.0 if lite else 0.93
    add_buttons(at, "button")
    add_buttons(at, "combo")
    add_buttons(at, "tbutton", transparent_normal=True)
    # line edits: inset white fields
    frame(at, "lineedit", "normal", [("#7F9DB3", 0.9), ("#E3EEF4", 1)], soft("#FFFFFF", "#FFFFFF"), B=3, r=3)
    frame(at, "lineedit", "focused", [("#1FBDF0", 1), ("#C4F3FF", 1)], soft("#FFFFFF", "#FFFFFF"), B=3, r=3)
    frame(at, "lineedit", "disabled", [("#B8C8D3", 0.9), ("#F2F6F8", 1)], soft("#F6F9FB", "#F6F9FB"), B=3, r=3)
    # progress groove + aqua bar
    frame(at, "progress", "normal", [("#7F9DB3", 0.85), ("#FFFFFF", 0.8)], soft("#D8ECF6", "#F2FAFE"), B=4, r=4)
    frame(at, "progress-pattern", "normal", [("#08649A", 0.9), ("#C4F3FF", 0.75)],
          gloss("#A6EEFF", "#1FBDF0", "#0681BC", "#2FC7F7"), B=3, r=3)
    frame(at, "progress-pattern", "disabled", [("#9DB3C4", 0.8), ("#FFFFFF", 0.5)], soft("#D3E0E7", "#C2D3DC"), B=3, r=3)
    # slider groove (empty / filled) and knob
    frame(at, "slider", "normal", [("#7F9DB3", 0.85), ("#FFFFFF", 0.6)], soft("#D3E8F3", "#EDF7FC"), B=3, r=3)
    frame(at, "slider", "toggled", [("#08649A", 0.9), ("#C4F3FF", 0.6)], gloss("#8FE6FF", "#1FBDF0", "#0A9FDB", "#3CC6F5"), B=3, r=3)
    frame(at, "slider", "disabled", [("#B8C8D3", 0.8), ("#FFFFFF", 0.5)], soft("#EEF3F6", "#EEF3F6"), B=3, r=3)
    for st in ("normal", "focused", "pressed", "disabled"):
        knob(at, f"slidercursor-{st}", st)
    # check boxes and radio buttons
    for kind in ("checkbox", "radio"):
        for st in ("normal", "focused", "pressed", "disabled"):
            round_check(at, f"{kind}-{st}", kind, st, False)
            round_check(at, f"{kind}-checked-{st}", kind, st, True)
            if kind == "checkbox":
                round_check(at, f"checkbox-tristate-{st}", kind, st, "tristate")
    # scroll bars: aqua glass pill (gloss runs across the width)
    for st, (a, b, c, d) in {"normal": ("#FFFFFF", "#E3F1F9", "#BFDDEE", "#DCEFF8"),
                             "focused": ("#F2FDFF", "#BDEBFC", "#6CCBF2", "#A9E7FC"),
                             "pressed": ("#86D6F6", "#3DBDEB", "#0A90D0", "#45C2EE")}.items():
        body = [(0, a, 1), (0.48, b, 1), (0.52, c, 1), (1, d, 1)]
        glass_frame(at, kv_ids("scrollbarslider", st), B=4, r=4,
                    rims=[("#7FA6BF" if st == "normal" else "#1F7FB8", 0.95), ("#FFFFFF", 0.7)], body=[(o, col, al) for o, col, al in body],
                    top_fill=(a, 1), bottom_fill=(d, 1))
    # horizontal gloss for scrollbars: Kvantum rotates the vertical element
    frame(at, "scrollbargroove", "normal", [("#C9DCE6", 0.9), ("#FFFFFF", 0.0)], soft("#EAF4F9", "#F6FBFD"), B=3, r=3)
    # menus and menu items
    frame(at, "menu", "normal", [("#6E8FA6", 0.9), ("#FFFFFF", 0.95)],
          soft("#FBFEFF", "#EAF6FC", menu_a), B=5, r=5)
    frame(at, "menuitem", "focused", [("#1F8FCB", 0.9), ("#FFFFFF", 0.6)],
          gloss("#D8F7FF", "#8FE0FB", "#52C9F2", "#8FE0FB"), B=3, r=3)
    frame(at, "menubaritem", "focused", [("#1F8FCB", 0.8), ("#FFFFFF", 0.7)],
          gloss("#F0FCFF", "#C4F0FF", "#8FE0FB", "#C4F3FF"), B=3, r=3)
    frame(at, "menubaritem", "toggled", [("#08649A", 0.9), ("#FFFFFF", 0.5)],
          gloss("#BDF0FF", "#52D4FA", "#0A9FDB", "#3CC6F5"), B=3, r=3)
    frame(at, "menubar", "normal", [("#FFFFFF", 0.0)], gloss("#FAFEFF", "#EAF7FD", "#DCF0FA", "#E6F5FC"), B=1, r=0)
    # tabs
    frame(at, "tab", "normal", [("#8FAABD", 0.8), ("#FFFFFF", 0.7)], soft("#EAF5FB", "#D7EBF5"), B=4, r=4)
    frame(at, "tab", "focused", [("#1F8FCB", 0.9), ("#FFFFFF", 0.9)], gloss("#FFFFFF", "#DFF6FF", "#B5E9FC", "#D6F3FF"), B=4, r=4)
    frame(at, "tab", "toggled", [("#5E86A3", 0.9), ("#FFFFFF", 1)], soft("#FFFFFF", "#FFFFFF"), B=4, r=4)
    frame(at, "tabframe", "normal", [("#7F9DB3", 0.8), ("#FFFFFF", 1)], soft("#FFFFFF", "#FBFEFF"), B=4, r=4)
    # header sections
    frame(at, "header", "normal", [("#B3C8D6", 0.9), ("#FFFFFF", 0.9)], gloss("#FFFFFF", "#F2FAFE", "#E1F2FB", "#ECF8FD"), B=2, r=0)
    frame(at, "header", "focused", [("#7FC6E8", 0.9), ("#FFFFFF", 0.9)], gloss("#FFFFFF", "#DDF5FF", "#B9EAFC", "#D6F3FF"), B=2, r=0)
    frame(at, "header", "pressed", [("#4BA9DA", 0.9), ("#FFFFFF", 0.6)], gloss("#C4EEFF", "#8FDCF8", "#5CC8F0", "#8FDCF8"), B=2, r=0)
    # item views
    frame(at, "itemview", "focused", [("#8FD3F0", 0.9), ("#FFFFFF", 0.8)], gloss("#F6FDFF", "#E3F7FE", "#CFF0FC", "#E0F6FE"), B=3, r=3)
    frame(at, "itemview", "toggled", [("#1F8FCB", 0.95), ("#FFFFFF", 0.6)], gloss("#F0FAFF", "#D3F1FD", "#AEE3FA", "#CFF2FE"), B=3, r=3)
    frame(at, "itemview", "pressed", [("#08649A", 0.95), ("#FFFFFF", 0.5)], gloss("#DDF3FD", "#B9E6FA", "#8FD3F3", "#B5E9FB"), B=3, r=3)
    # tooltip, generic frame, focus, window background
    frame(at, "tooltip", "normal", [("#4E7590", 0.85), ("#FFFFFF", 0.95)], soft("#FFFFFF", "#E2F5FD", menu_a), B=4, r=4)
    frame(at, "common", "normal", [("#9DB8CA", 0.9), ("#FFFFFF", 0.9)], soft("#FFFFFF", "#FFFFFF", 0.0), B=3, r=3)
    frame(at, "focus", "normal", [("#52D4FA", 0.9)], soft("#FFFFFF", "#FFFFFF", 0.0), B=1, r=0)
    x, y = at.reserve(40, 40)
    g = at.grad(soft("#F5FBFE", "#E4F2FA"))
    at.add(f'<rect id="window-normal" x="{x}" y="{y}" width="40" height="40" fill="{g}"/>')
    # arrows
    for d in ("up", "down", "left", "right"):
        for st, col in (("normal", "#2A4459"), ("focused", "#0B4C78"), ("pressed", "#FFFFFF"),
                        ("toggled", "#FFFFFF"), ("disabled", "#9DB3C4")):
            arrow(at, f"arrow-{d}-{st}", d, col)
    return at.svg()


def kvconfig(lite):
    name = "ReviveAeroLite" if lite else "ReviveAero"
    blur = "false" if lite else "true"
    anim = "false" if lite else "true"
    ink = INK
    return f"""[%General]
author=ReviveAero contributors
comment={"Opaque, animation-free variant of ReviveAero for reduced effects" if lite else "Glossy Frutiger Aero widgets: glass menus, aqua progress bars"}
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=true
attach_active_tab=true
mirror_doc_tabs=true
group_toolbar_buttons=false
toolbar_item_spacing=2
toolbar_interior_spacing=3
spread_progressbar=true
composite=true
menu_shadow_depth=0
menu_separator_height=7
tooltip_shadow_depth=0
splitter_width=5
scroll_width=13
scroll_arrows=false
scroll_min_extent=40
slider_width=6
slider_handle_width=18
slider_handle_length=18
center_toolbar_handle=true
check_size=16
textless_progressbar=false
progressbar_thickness=14
menubar_mouse_tracking=true
toolbutton_style=0
click_behavior=0
translucent_windows=false
blurring=false
popup_blurring={blur}
vertical_spin_indicators=false
spin_button_width=18
fill_rubberband=false
merge_menubar_with_toolbar=false
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
combo_as_lineedit=false
animate_states={anim}
combo_menu=true
hide_combo_checkboxes=true
combo_focus_rect=false
groupbox_top_label=true
inline_spin_indicators=true
joined_inactive_tabs=false
layout_spacing=6
layout_margin=9
scrollbar_in_view=true
transient_scrollbar=false
transient_groove=false
submenu_overlap=0
tooltip_delay=-1
tree_branch_line=false
no_window_pattern=false
respect_DE=true
dialog_button_layout=2
drag_from_buttons=false
button_contents_shift=true

[GeneralColors]
window.color=#EEF7FC
base.color=#FFFFFF
alt.base.color=#F2FAFE
button.color=#EAF8FF
light.color=#FFFFFF
mid.light.color=#E2F3FC
dark.color=#7F9DB3
mid.color=#B3C8D6
highlight.color=#1FB0E8
inactive.highlight.color=#8FD3F0
text.color={ink}
window.text.color={ink}
button.text.color={ink}
disabled.text.color=#9DB3C4
tooltip.text.color={ink}
highlight.text.color=#FFFFFF
link.color=#08649A
link.visited.color=#6A4FB3
progress.indicator.text.color={ink}

[Hacks]
transparent_ktitle_label=true
transparent_dolphin_view=false
transparent_pcmanfm_sidepane=false
blur_translucent={blur}
transparent_menutitle=true
respect_darkness=true
force_size_grip=false
iconless_pushbutton=false
iconless_menu=false
disabled_icon_opacity=60
normal_default_pushbutton=false
single_top_toolbar=true
tint_on_mouseover=0
kcapacitybar_as_progressbar=true
middle_click_scroll=false

[PanelButtonCommand]
frame=true
frame.element=button
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
interior=true
interior.element=button
indicator.size=10
indicator.element=arrow
text.normal.color={ink}
text.focus.color={ink}
text.press.color=#03294A
text.toggle.color=#03294A
text.shadow=0
text.margin=1
text.iconspacing=4
text.margin.top=3
text.margin.bottom=3
text.margin.left=8
text.margin.right=8
min_width=+0.5font
min_height=+0.4font
frame.expansion=0

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
text.margin.left=4
text.margin.right=4

[ToolbarButton]
inherits=PanelButtonTool

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color=#2A4459
text.bold=true

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior.element=radio

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior.element=checkbox

[Focus]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=focus
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[LineEdit]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin.left=4
text.margin.right=4

[ComboBox]
inherits=PanelButtonCommand
frame.element=combo
interior.element=combo
indicator.element=arrow

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down

[IndicatorArrow]
indicator.element=arrow
indicator.size=10

[IndicatorSpinBox]
inherits=LineEdit
indicator.element=arrow
indicator.size=9

[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
text.margin.left=10
text.margin.right=10
text.normal.color=#2A4459
text.focus.color={ink}
text.toggle.color={ink}
text.press.color={ink}

[TabFrame]
inherits=PanelButtonCommand
frame.element=tabframe
interior.element=tabframe
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4

[TreeExpander]
indicator.size=10
indicator.element=arrow

[HeaderSection]
inherits=PanelButtonCommand
frame.element=header
interior.element=header
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.margin.left=6
text.margin.right=6
text.normal.color=#2A4459
text.focus.color={ink}
text.press.color={ink}
text.toggle.color={ink}
indicator.element=arrow

[SizeGrip]
indicator.element=resize-grip

[Toolbar]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=menubar
frame.element=menubar
text.normal.color={ink}
indicator.element=toolbar

[MenuBar]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=menubar
frame.element=menubar

[MenuBarItem]
inherits=PanelButtonCommand
frame.element=menubaritem
interior.element=menubaritem
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin.left=8
text.margin.right=8
text.normal.color={ink}
text.focus.color={ink}
text.toggle.color=#03294A

[Menu]
inherits=PanelButtonCommand
frame.element=menu
interior.element=menu
frame.top=5
frame.bottom=5
frame.left=5
frame.right=5
text.normal.color={ink}

[MenuItem]
inherits=PanelButtonCommand
frame=true
frame.element=menuitem
interior.element=menuitem
indicator.element=arrow
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6
text.normal.color={ink}
text.focus.color=#03294A

[Slider]
inherits=PanelButtonCommand
frame.element=slider
interior.element=slider
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame.element=progress
interior.element=progress
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
text.margin=0
text.normal.color={ink}
text.focus.color={ink}
text.bold=false

[ProgressbarContents]
inherits=PanelButtonCommand
frame=true
frame.element=progress-pattern
interior.element=progress-pattern
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[ItemView]
inherits=PanelButtonCommand
frame.element=itemview
interior.element=itemview
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4
text.normal.color={ink}
text.focus.color={ink}
text.press.color=#03294A
text.toggle.color=#03294A

[Splitter]
indicator.size=36

[Scrollbar]
inherits=PanelButtonCommand
indicator.element=arrow
indicator.size=9

[ScrollbarSlider]
inherits=PanelButtonCommand
frame.element=scrollbarslider
interior.element=scrollbarslider
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4

[ScrollbarGroove]
inherits=PanelButtonCommand
frame.element=scrollbargroove
interior.element=scrollbargroove
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[GroupBox]
inherits=GenericFrame
text.bold=true
text.normal.color=#0B4C78

[TabBarFrame]
inherits=GenericFrame
frame=false
interior=false

[ToolTip]
inherits=PanelButtonCommand
frame.element=tooltip
interior.element=tooltip
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
text.normal.color={ink}
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6

[StatusBar]
inherits=GenericFrame
frame=false
interior=false

[Window]
interior=true
interior.element=window
frame=false

[Dialog]
inherits=Window
"""


if __name__ == "__main__":
    for lite in (False, True):
        name = "ReviveAeroLite" if lite else "ReviveAero"
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        write_svg(d / f"{name}.svg", build(lite))
        (d / f"{name}.kvconfig").write_text(kvconfig(lite))
    print("kvantum ->", OUT)
