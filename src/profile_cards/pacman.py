"""Render an original Pacman contribution field from live GitHub data.

The real contribution calendar becomes a field of pellets; a small
engraved Pacman travels a serpentine path through the busiest rows.
Archivo (subset, OFL) is embedded for the micro-label.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

from .signal import THEMES

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()

# pellet shades by intensity, dark then light
_SHADES = {
    "dark": ["#1b2428", "#0e4d4a", "#0e7c7b", "#17b3a6", "#23d4d4"],
    "light": ["#e3e9e7", "#bfe3de", "#7fc9c0", "#2a9d8f", "#0e7c7b"],
}


def render_pacman(data: dict, theme: str) -> str:
    c = THEMES[theme]
    shades = _SHADES[theme]
    weeks = data["weeks"][-53:]
    x0, y0 = 44.0, 58.0
    step_x = (836.0 - x0) / max(len(weeks) - 1, 1)
    step_y = 17.0

    day_peak = max(
        (int(day["contributionCount"]) for week in weeks for day in week["contributionDays"]),
        default=1,
    ) or 1

    pellets = []
    for wi, week in enumerate(weeks):
        x = x0 + wi * step_x
        for di, day in enumerate(week["contributionDays"][:7]):
            count = int(day["contributionCount"])
            y = y0 + di * step_y
            if count == 0:
                pellets.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.9" fill="{shades[0]}"/>'
                )
            else:
                level = min(4, 1 + int(math.log1p(count) / math.log1p(day_peak) * 3.99))
                r = 2.8 + level * 0.6
                pellets.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{shades[level]}"/>'
                )

    # serpentine route through every row, left to right then back
    route = []
    for di in range(7):
        y = y0 + di * step_y
        xs = [x0 + wi * step_x for wi in range(len(weeks))]
        if di % 2:
            xs.reverse()
        route.extend((x, y) for x in xs)
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in route[::4])

    label = (
        f"font-family:Archivo,Arial,sans-serif;font-size:11px;font-weight:600;"
        f"letter-spacing:1.8px;fill:{c['muted']}"
    )
    height = y0 + 6 * step_y + 36
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height:.0f}" role="img" aria-label="Pacman contribution field">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
  <filter id="pac-glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="2.6" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="880" height="{height:.0f}" fill="{c['bg']}"/>
<rect x="28" y="14" width="824" height="{height - 28:.0f}" rx="18" fill="none" stroke="{c['frame']}" stroke-width="1.4"/>
{''.join(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{height:.0f}" stroke="{c["grid"]}" stroke-width="1"/>' for gx in range(0, 881, 55))}
<text x="{x0}" y="40" style="{label}">CONTRIBUTION FIELD · 53 WEEKS</text>
<text x="836" y="40" text-anchor="end" style="{label}">{int(data['contributions']):,} PELLETS</text>
{''.join(pellets)}
<g filter="url(#pac-glow)">
  <path fill="{c['accent']}" d="M0 0 L9.5 -6.4 A11.5 11.5 0 1 0 9.5 6.4 Z">
    <animate attributeName="d" dur="0.42s" repeatCount="indefinite"
      values="M0 0 L9.5 -6.4 A11.5 11.5 0 1 0 9.5 6.4 Z;M0 0 L11 -1.8 A11.5 11.5 0 1 0 11 1.8 Z;M0 0 L9.5 -6.4 A11.5 11.5 0 1 0 9.5 6.4 Z"/>
    <animateMotion begin="-21s" dur="36s" repeatCount="indefinite" rotate="auto" path="{path}"/>
  </path>
  <circle r="1.7" fill="{c['ink']}">
    <animateMotion begin="-21s" dur="36s" repeatCount="indefinite" rotate="auto" path="{path}"/>
  </circle>
</g>
<line x1="{x0}" y1="{height - 16:.0f}" x2="836" y2="{height - 16:.0f}" stroke="{c['faint']}" stroke-width="1"/>
</svg>"""
