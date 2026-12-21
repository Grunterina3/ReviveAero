#!/usr/bin/env python3
"""Generate the ReviveAero logo SVG sources.

Outputs (design/logo/):
  reviveaero-emblem.svg    glass orb containing the liquid droplet + "A" (64px and up)
  reviveaero-droplet.svg   droplet + "A" alone (small sizes, favicons, 16-48px)
  reviveaero-symbolic.svg  single-colour silhouette for symbolic/monochrome use
  reviveaero-wordmark.svg  emblem + "ReviveAero" set in Open Sans (outlined later)

Everything here is drawn from primitives in this file: no third-party artwork.
License of the output: CC-BY-SA-4.0 (see LICENSES/).
"""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "design/logo")
OUT.mkdir(parents=True, exist_ok=True)

# Teardrop in a 512 box, tip up.
DROP = ("M256 28 C 284 90 432 210 432 326 C 432 424 353 494 256 494 "
        "C 159 494 80 424 80 326 C 80 210 228 90 256 28 Z")
# Custom "A": apex, two legs and a crossbar, drawn as round-capped strokes.
A_LEGS = "M180 424 L256 214 L332 424"
A_BAR = "M206 352 L306 352"


def droplet_defs(p):
    """Gradients/filters for the droplet. p = id prefix."""
    return f"""
    <radialGradient id="{p}body" cx="0.5" cy="0.70" r="0.62">
      <stop offset="0" stop-color="#E8FCFF"/>
      <stop offset="0.38" stop-color="#7FE0FF"/>
      <stop offset="0.72" stop-color="#1FA8E6"/>
      <stop offset="1" stop-color="#0A5E9E"/>
    </radialGradient>
    <linearGradient id="{p}rim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#063B6E" stop-opacity="0.15"/>
      <stop offset="1" stop-color="#063B6E" stop-opacity="0.65"/>
    </linearGradient>
    <radialGradient id="{p}caustic" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="0.6" stop-color="#E2FBA8" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{p}gloss" x1="0" y1="0" x2="0.35" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.85"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}streak" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="{p}letter" gradientUnits="userSpaceOnUse" x1="0" y1="214" x2="0" y2="424">
      <stop offset="0" stop-color="#FFFFFF"/>
      <stop offset="1" stop-color="#D6F6FF"/>
    </linearGradient>
    <clipPath id="{p}clip"><path d="{DROP}"/></clipPath>
    <filter id="{p}blur2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
    <filter id="{p}blur6" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="{p}blur14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
    """


def droplet_body(p):
    return f"""
    <path d="{DROP}" fill="url(#{p}body)"/>
    <g clip-path="url(#{p}clip)">
      <path d="{DROP}" fill="none" stroke="url(#{p}rim)" stroke-width="30" filter="url(#{p}blur6)"/>
      <ellipse cx="256" cy="440" rx="128" ry="46" fill="url(#{p}caustic)" filter="url(#{p}blur6)"/>
      <ellipse cx="226" cy="246" rx="118" ry="84" transform="rotate(-24 226 246)" fill="url(#{p}gloss)"/>
      <!-- refraction shadow of the letter, then a soft halo -->
      <g transform="translate(0 6)" opacity="0.18" filter="url(#{p}blur6)">
        <path d="{A_LEGS}" fill="none" stroke="#04396B" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="{A_BAR}" stroke="#04396B" stroke-width="34" stroke-linecap="round"/>
      </g>
      <g opacity="0.55" filter="url(#{p}blur14)">
        <path d="{A_LEGS}" fill="none" stroke="#E8FCFF" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
    </g>
    <path d="{A_LEGS}" fill="none" stroke="url(#{p}letter)" stroke-width="36" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="{A_BAR}" stroke="url(#{p}letter)" stroke-width="30" stroke-linecap="round"/>
    <!-- glass edge: light inner line, dark outer hairline -->
    <path d="{DROP}" fill="none" stroke="#FFFFFF" stroke-opacity="0.75" stroke-width="5"/>
    <path d="{DROP}" fill="none" stroke="#0B4C78" stroke-opacity="0.55" stroke-width="2"/>
    <!-- specular streak down the left shoulder and a sparkle -->
    <path d="M240 78 C 206 140 132 214 122 300 C 150 232 214 168 248 104 Z" fill="url(#{p}streak)" filter="url(#{p}blur2)"/>
    <circle cx="150" cy="352" r="9" fill="#FFFFFF" fill-opacity="0.9"/>
    """


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'  <title>{title}</title>\n{body}\n</svg>\n')


# --- droplet only -----------------------------------------------------------
droplet = svg(512, 512, f"<defs>{droplet_defs('d')}</defs>{droplet_body('d')}",
              "ReviveAero droplet")
(OUT / "reviveaero-droplet.svg").write_text(droplet)

# --- emblem: glass orb holding the droplet ----------------------------------
emblem_defs = droplet_defs("e") + """
    <radialGradient id="orb" cx="0.5" cy="0.80" r="0.86">
      <stop offset="0" stop-color="#C9FAFF"/>
      <stop offset="0.30" stop-color="#47CCF5"/>
      <stop offset="0.66" stop-color="#0B74C8"/>
      <stop offset="1" stop-color="#06305E"/>
    </radialGradient>
    <radialGradient id="orbglow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#F3FFD6" stop-opacity="0.9"/>
      <stop offset="0.5" stop-color="#8FE6FF" stop-opacity="0.45"/>
      <stop offset="1" stop-color="#8FE6FF" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="orbgloss" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.9"/>
      <stop offset="0.55" stop-color="#FFFFFF" stop-opacity="0.28"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="bezel" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="0.5" stop-color="#9DDCF5" stop-opacity="0.7"/>
      <stop offset="1" stop-color="#E8FCFF" stop-opacity="0.95"/>
    </linearGradient>
    <radialGradient id="shadow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#06305E" stop-opacity="0.45"/>
      <stop offset="1" stop-color="#06305E" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="orbclip"><circle cx="256" cy="250" r="222"/></clipPath>
"""
emblem_body = f"""
    <ellipse cx="256" cy="490" rx="190" ry="18" fill="url(#shadow)"/>
    <circle cx="256" cy="250" r="232" fill="url(#bezel)"/>
    <circle cx="256" cy="250" r="232" fill="none" stroke="#0B4C78" stroke-opacity="0.6" stroke-width="2"/>
    <circle cx="256" cy="250" r="222" fill="url(#orb)"/>
    <g clip-path="url(#orbclip)">
      <ellipse cx="256" cy="430" rx="190" ry="90" fill="url(#orbglow)" filter="url(#eblur14)"/>
      <g transform="translate(256 282) scale(0.62) translate(-256 -262)">
        {droplet_body('e')}
      </g>
      <ellipse cx="256" cy="132" rx="170" ry="100" fill="url(#orbgloss)"/>
    </g>
    <circle cx="256" cy="250" r="222" fill="none" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="3"/>
"""
(OUT / "reviveaero-emblem.svg").write_text(
    svg(512, 512, f"<defs>{emblem_defs}</defs>{emblem_body}", "ReviveAero emblem"))

# --- symbolic (single colour, for symbolic icon slots and the GRUB menu) ----
symbolic = f"""
  <defs><mask id="m"><rect width="512" height="512" fill="#fff"/>
    <path d="{A_LEGS}" fill="none" stroke="#000" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="{A_BAR}" stroke="#000" stroke-width="34" stroke-linecap="round"/></mask></defs>
  <path d="{DROP}" fill="#0A9FDB" mask="url(#m)"/>
"""
(OUT / "reviveaero-symbolic.svg").write_text(svg(512, 512, symbolic, "ReviveAero symbolic"))

# --- wordmark ---------------------------------------------------------------
wm = f"""
  <defs>{emblem_defs}
    <linearGradient id="wmtext" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0B4C78"/><stop offset="1" stop-color="#0A9FDB"/>
    </linearGradient>
  </defs>
  <g transform="scale(0.5)">{emblem_body}</g>
  <text x="280" y="168" font-family="Open Sans" font-weight="300" font-size="112"
        fill="url(#wmtext)" letter-spacing="-1">Revive<tspan font-weight="600">Aero</tspan></text>
"""
(OUT / "reviveaero-wordmark.svg").write_text(svg(1000, 256, wm, "ReviveAero wordmark"))
print("wrote", *sorted(p.name for p in OUT.glob("*.svg")))
