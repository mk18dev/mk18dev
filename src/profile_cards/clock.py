"""Activity clock section: live commit hours in Tehran time, same plate scale.

Shares the profile-wide geometry: 880 canvas, 44 inner margin, riveted frame
inset. The 24 radial bars are real commit-author hours across the public
repositories, converted to Asia/Tehran; nothing is hardcoded.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

from .signal import THEMES

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()
W, H, X0, X1 = 880, 288, 44.0, 836.0
CX, CY, R0 = 252.0, 157.0, 34.0


def _descriptor(peak_hour: int) -> str:
    if peak_hour < 6:
        return "NIGHT BUILDER SIGNAL"
    if peak_hour < 12:
        return "MORNING BUILDER SIGNAL"
    if peak_hour < 18:
        return "DAYLIGHT BUILDER SIGNAL"
    return "EVENING BUILDER SIGNAL"


def render_clock(data: dict, theme: str) -> str:
    c = THEMES[theme]
    hours = [int(v) for v in data.get("commit_hours", [0] * 24)][:24]
    hours += [0] * (24 - len(hours))
    total = sum(hours)
    peak = max(hours) or 1
    peak_hour = hours.index(peak) if total else 0

    bars = []
    for hour, value in enumerate(hours):
        angle = -math.pi / 2 + 2 * math.pi * hour / 24
        length = 7 + 58 * value / peak
        opacity = 0.22 + 0.78 * value / peak
        stroke = c["accent"] if value == peak and total else c["accent2"]
        bars.append(
            f'<line x1="{CX + R0 * math.cos(angle):.1f}" y1="{CY + R0 * math.sin(angle):.1f}" '
            f'x2="{CX + (R0 + length) * math.cos(angle):.1f}" '
            f'y2="{CY + (R0 + length) * math.sin(angle):.1f}" '
            f'stroke="{stroke}" stroke-width="5.5" stroke-linecap="round" '
            f'opacity="{opacity:.2f}"/>'
        )
    ticks = []
    for hour in (0, 6, 12, 18):
        angle = -math.pi / 2 + 2 * math.pi * hour / 24
        ticks.append(
            f'<text x="{CX + 106 * math.cos(angle):.1f}" '
            f'y="{CY + 106 * math.sin(angle) + 4:.1f}" text-anchor="middle" '
            f'style="font-family:Archivo,Arial,sans-serif;font-size:11px;'
            f'font-weight:600;letter-spacing:1px;fill:{c["muted"]}">{hour:02d}</text>'
        )
    label = (
        "font-family:Archivo,Arial,sans-serif;font-size:11px;font-weight:600;"
        f"letter-spacing:1.8px;fill:{c['muted']}"
    )
    headline = (
        "font-family:Archivo,Arial,sans-serif;font-size:21px;font-weight:700;"
        f"letter-spacing:1.6px;fill:{c['ink']}"
    )
    grid = "".join(
        f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{c["grid"]}" stroke-width="1"/>'
        for gx in range(0, 881, 55)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Activity clock: peak commit hour {peak_hour:02d}:00 Asia/Tehran across {total:,} commits">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
</defs>
<rect width="{W}" height="{H}" fill="{c['bg']}"/>
{grid}
<rect x="28" y="14" width="824" height="{H - 28}" rx="18" fill="none" stroke="{c['frame']}" stroke-width="1.4"/>
<text x="{X0}" y="40" style="{label}">ACTIVITY CLOCK</text>
<text x="{X1}" y="40" text-anchor="end" style="{label}">ASIA/TEHRAN</text>
<circle cx="{CX}" cy="{CY}" r="{R0 - 8}" fill="none" stroke="{c['faint']}" stroke-width="1"/>
{''.join(bars)}
{''.join(ticks)}
<line x1="430" y1="104" x2="430" y2="212" stroke="{c['faint']}" stroke-width="1"/>
<text x="462" y="130" style="{headline}">PEAK AT {peak_hour:02d}:00</text>
<text x="462" y="162" style="{label}">{total:,} COMMITS ACROSS PUBLIC REPOS</text>
<text x="462" y="190" style="{label}">{_descriptor(peak_hour)}</text>
</svg>"""
