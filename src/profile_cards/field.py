"""Contribution field: the full 53-week commit history, static.

Same plate geometry as every profile section (880 canvas, frame x=28
width=824 rx=18, transparent outside). No animation of any kind: no
moving character, no travelling dot — one fixed dot per day, sized and
lit by that day's real contribution count.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

from .signal import THEMES

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()
W, H, X0, X1 = 880, 252, 44.0, 836.0


def render_field(data: dict, theme: str) -> str:
    c = THEMES[theme]
    weeks = data["weeks"][-53:]
    step = (X1 - X0) / max(len(weeks) - 1, 1)
    top, bottom = 72.0, 196.0
    day_peak = max(
        (int(day["contributionCount"]) for week in weeks
         for day in week["contributionDays"]),
        default=1,
    ) or 1
    dots = []
    for wi, week in enumerate(weeks):
        x = X0 + wi * step
        for di, day in enumerate(week["contributionDays"][:7]):
            count = int(day["contributionCount"])
            y = top + di * ((bottom - top) / 6)
            if count == 0:
                dots.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" '
                    f'fill="{c["faint"]}" opacity="0.6"/>'
                )
            else:
                strength = math.log1p(count) / math.log1p(day_peak)
                r = 2.0 + strength * 3.4
                opacity = 0.4 + strength * 0.6
                dots.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" '
                    f'fill="{c["accent"]}" opacity="{opacity:.2f}"/>'
                )
    label = (
        "font-family:Archivo,Arial,sans-serif;font-size:12.5px;font-weight:600;"
        f"letter-spacing:1.8px;fill:{c['muted']}"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution field: {int(data['contributions']):,} contributions over {len(weeks)} weeks">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
  <clipPath id="frame-clip"><rect x="28" y="14" width="824" height="{H - 28}" rx="18"/></clipPath>
</defs>
<rect x="28" y="14" width="824" height="{H - 28}" rx="18" fill="{c['bg']}" stroke="{c['frame']}" stroke-width="1.2"/>
<g clip-path="url(#frame-clip)">
{''.join(f'<line x1="{gx}" y1="14" x2="{gx}" y2="{H - 14}" stroke="{c["grid"]}" stroke-width="1"/>' for gx in range(28, 853, 55))}
{''.join(f'<line x1="28" y1="{gy}" x2="852" y2="{gy}" stroke="{c["grid"]}" stroke-width="1"/>' for gy in range(14, H - 13, 55))}
</g>
<text x="{X0}" y="40" style="{label}">CONTRIBUTION FIELD · {len(weeks)} WEEKS</text>
<text x="{X1}" y="40" text-anchor="end" style="{label}">{int(data['contributions']):,} CONTRIBUTIONS</text>
{''.join(dots)}
<text x="{X0}" y="{H - 24}" style="{label}">ONE DOT PER DAY · SIZE IS THE DAY'S COUNT</text>
<text x="{X1}" y="{H - 24}" text-anchor="end" style="{label}">LIVE FROM GITHUB API</text>
</svg>"""
