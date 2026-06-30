"""Render one original contribution signal from live GitHub data.

No panels, no badges: the real contribution calendar becomes an engraved
field of points, the weekly totals become a single signal line, and the
language mix becomes one spectral thread. Archivo (subset, OFL) is embedded
so the micro-labels render exactly as drawn.
"""
from __future__ import annotations

import base64
import math
from html import escape
from pathlib import Path

THEMES = {
    "dark": {
        "bg": "#070b0e", "grid": "#142126", "frame": "#33555c",
        "ink": "#e8f0ee", "muted": "#7d8a8f", "faint": "#2a3438",
        "accent": "#23d4d4", "accent2": "#0e7c7b", "point": "#9fd8d2",
    },
    "light": {
        "bg": "#f4f2ea", "grid": "#ddd8ca", "frame": "#7d9aa0",
        "ink": "#17201f", "muted": "#667276", "faint": "#d4dcda",
        "accent": "#0e7c7b", "accent2": "#23a8a8", "point": "#3d7a76",
    },
}
LANGUAGE_COLORS = {
    "Python": "#3572a5", "TypeScript": "#3178c6", "JavaScript": "#c9a227",
    "CSS": "#663399", "HTML": "#e34c26", "Shell": "#5a9e3d",
    "Dockerfile": "#384d54", "Rust": "#b7410e", "Go": "#00add8",
    "PowerShell": "#5391fe", "PLpgSQL": "#336790", "Makefile": "#427819",
    "Batchfile": "#c1f12e",
}

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()


def top_languages(data: dict, limit: int = 5) -> list[tuple[str, float]]:
    ranked = sorted(data["languages"].items(), key=lambda item: -item[1])[:limit]
    # share of ALL language bytes, not only of the top five shown
    total = sum(data["languages"].values()) or 1
    return [(name, size / total * 100) for name, size in ranked]


def _smooth_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 2:
        return ""
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def render_signal(data: dict, theme: str) -> str:
    c = THEMES[theme]
    weeks = data["weeks"][-24:]
    x0, x1 = 84.0, 836.0
    field_top, field_bottom = 64.0, 214.0
    step = (x1 - x0) / max(len(weeks) - 1, 1)

    totals = [
        sum(int(day["contributionCount"]) for day in week["contributionDays"])
        for week in weeks
    ]
    peak = max(totals) or 1
    # log scale keeps quiet weeks visible next to release-week spikes
    norm = [math.log1p(t) / math.log1p(peak) for t in totals]
    line_points = [
        (x0 + i * step, field_bottom - 14 - n * (field_bottom - field_top - 34))
        for i, n in enumerate(norm)
    ]
    line = _smooth_path(line_points)
    area = f"{line} L{x1:.1f} {field_bottom:.1f} L{x0:.1f} {field_bottom:.1f} Z"

    points = []
    day_peak = max(
        (int(day["contributionCount"]) for week in weeks for day in week["contributionDays"]),
        default=1,
    ) or 1
    for wi, week in enumerate(weeks):
        x = x0 + wi * step
        for di, day in enumerate(week["contributionDays"][:7]):
            count = int(day["contributionCount"])
            y = field_top + 12 + di * ((field_bottom - field_top - 24) / 6)
            if count == 0:
                points.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.1" fill="{c["faint"]}" opacity="0.55"/>'
                )
            else:
                strength = math.log1p(count) / math.log1p(day_peak)
                r = 1.5 + strength * 2.1
                opacity = 0.35 + strength * 0.65
                points.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" '
                    f'fill="{c["point"]}" opacity="{opacity:.2f}"/>'
                )

    # numeric y-axis: tick labels are real weekly totals on the log scale
    tick_values = sorted({0, *(10 ** k for k in range(5) if 10 ** k < peak), peak})
    axis_parts = []
    for value in tick_values:
        frac = math.log1p(value) / math.log1p(peak)
        ty = field_bottom - 14 - frac * (field_bottom - field_top - 34)
        axis_parts.append(
            f'<line x1="{x0}" y1="{ty:.1f}" x2="{x1}" y2="{ty:.1f}" '
            f'stroke="{c["grid"]}" stroke-width="1"/>'
            f'<text x="{x0 - 10:.0f}" y="{ty + 4:.1f}" text-anchor="end" '
            f'style="font-family:Archivo,Arial,sans-serif;font-size:12px;'
            f'font-weight:600;fill:{c["muted"]}">{value:,}</text>'
        )
    axis = "".join(axis_parts)

    languages = top_languages(data)
    spectrum = []
    sx = x0
    for name, percent in languages:
        width = max((x1 - x0) * percent / 100 - 4, 6)
        spectrum.append(
            f'<rect x="{sx:.1f}" y="246" width="{width:.1f}" height="3" rx="1.5" '
            f'fill="{LANGUAGE_COLORS.get(name, c["accent"])}"/>'
        )
        sx += (x1 - x0) * percent / 100
    language_line = " · ".join(
        f"{name.upper()} {percent:.1f}%" for name, percent in languages
    )

    label = (
        f"font-family:Archivo,Arial,sans-serif;font-size:12.5px;font-weight:600;"
        f"letter-spacing:1.4px;fill:{c['muted']}"
    )
    small = (
        f"font-family:Archivo,Arial,sans-serif;font-size:12px;font-weight:600;"
        f"letter-spacing:1.2px;fill:{c['muted']}"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 344" role="img" aria-label="Contribution signal: {int(data['contributions']):,} contributions in the last year">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
  <linearGradient id="signal" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{c['accent2']}"/>
    <stop offset="0.55" stop-color="{c['accent']}"/>
    <stop offset="1" stop-color="{c['accent']}"/>
  </linearGradient>
  <linearGradient id="wash" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{c['accent']}" stop-opacity="0.16"/>
    <stop offset="1" stop-color="{c['accent']}" stop-opacity="0"/>
  </linearGradient>
  <filter id="glow" x="-5%" y="-40%" width="110%" height="180%">
    <feGaussianBlur stdDeviation="3.2" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
<clipPath id="frame-clip"><rect x="28" y="14" width="824" height="316" rx="18"/></clipPath>
</defs>
<rect x="28" y="14" width="824" height="316" rx="18" fill="{c['bg']}" stroke="{c['frame']}" stroke-width="1.2"/>
<g clip-path="url(#frame-clip)">
{''.join(f'<line x1="{gx}" y1="14" x2="{gx}" y2="330" stroke="{c["grid"]}" stroke-width="1"/>' for gx in range(28, 853, 55))}
{''.join(f'<line x1="28" y1="{gy}" x2="852" y2="{gy}" stroke="{c["grid"]}" stroke-width="1"/>' for gy in range(14, 331, 55))}
</g>
<text x="44" y="40" style="{label}">CONTRIBUTION SIGNAL · 24 WEEKS</text>
<text x="{x1}" y="40" text-anchor="end" style="{label}">{int(data['contributions']):,} / YEAR</text>
{axis}
{''.join(points)}
<path d="{area}" fill="url(#wash)"/>
<path d="{line}" fill="none" stroke="url(#signal)" stroke-width="2.4" stroke-linecap="round" filter="url(#glow)"/>
<line x1="{x0}" y1="{field_bottom}" x2="{x1}" y2="{field_bottom}" stroke="{c['faint']}" stroke-width="1"/>
{''.join(spectrum)}
<text x="440" y="272" text-anchor="middle" style="{small}">{escape(language_line)}</text>
<text x="44" y="298" style="{small}">CONTRIBUTIONS / WEEK · LOG SCALE</text>
<text x="{x1}" y="298" text-anchor="end" style="{small}">LIVE FROM GITHUB API · EVERY 6 HOURS</text>
</svg>"""
