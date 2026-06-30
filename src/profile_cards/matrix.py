"""Language x repo matrix: live byte share of each language in each repo.

Shares the profile-wide geometry: 880 canvas, 44 inner margin, the shared
section frame (x=28, width=824, rx=18) and a transparent outside. Every
public repository and every language is shown; nothing is truncated. The
canvas height grows with the repository count so no row is ever clipped.
Rows are sorted by total bytes, columns by overall language bytes; every
cell is the real share from the GitHub languages API, regenerated on the
same six-hour workflow.
"""
from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from .signal import LANGUAGE_COLORS, THEMES

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()
W, X0, X1 = 880, 44.0, 836.0
MATRIX_X = 252.0
HEADER_Y = 142.0
FIRST_ROW_Y = 152.0
ROW_STEP, CELL_H = 30.0, 22.0
BOTTOM_PAD = 34.0


def _ranked(data: dict) -> tuple[list[str], list[str]]:
    repo_languages = data.get("repo_languages", {})
    totals: dict[str, int] = {}
    for per_repo in repo_languages.values():
        for name, size in per_repo.items():
            totals[name] = totals.get(name, 0) + int(size)
    columns = [name for name, _ in sorted(totals.items(), key=lambda kv: -kv[1])]
    rows = sorted(
        repo_languages,
        key=lambda repo: -sum(int(v) for v in repo_languages[repo].values()),
    )
    return rows, columns


def render_matrix(data: dict, theme: str) -> str:
    c = THEMES[theme]
    repo_languages = data.get("repo_languages", {})
    rows, columns = _ranked(data)
    height = FIRST_ROW_Y + max(len(rows), 1) * ROW_STEP + BOTTOM_PAD
    label = (
        "font-family:Archivo,Arial,sans-serif;font-size:12.5px;font-weight:600;"
        f"letter-spacing:1.8px;fill:{c['muted']}"
    )
    small = (
        "font-family:Archivo,Arial,sans-serif;font-size:13px;font-weight:600;"
        f"letter-spacing:1px;fill:{c['muted']}"
    )
    repo_label = (
        "font-family:Archivo,Arial,sans-serif;font-size:13px;font-weight:600;"
        f"letter-spacing:0.3px;fill:{c['ink']}"
    )
    grid = "".join(
        f'<line x1="{gx}" y1="14" x2="{gx}" y2="{height - 14:.0f}" '
        f'stroke="{c["grid"]}" stroke-width="1"/>'
        for gx in range(28, 853, 55)
    )
    col_w = (X1 - MATRIX_X) / max(len(columns), 1)
    parts = []
    for j, name in enumerate(columns):
        cx = MATRIX_X + col_w * (j + 0.5)
        parts.append(
            f'<text x="{cx + 3.5:.1f}" y="{HEADER_Y:.0f}" '
            f'transform="rotate(-90 {cx + 3.5:.1f} {HEADER_Y:.0f})" '
            f'style="{small}">{escape(name.upper())}</text>'
        )
    for i, repo in enumerate(rows):
        y = FIRST_ROW_Y + i * ROW_STEP
        per_repo = repo_languages[repo]
        total = sum(int(v) for v in per_repo.values()) or 1
        parts.append(
            f'<text x="{MATRIX_X - 16:.1f}" y="{y + CELL_H / 2 + 4:.1f}" '
            f'text-anchor="end" style="{repo_label}">{escape(repo)}</text>'
        )
        for j, name in enumerate(columns):
            share = int(per_repo.get(name, 0)) / total * 100
            x = MATRIX_X + col_w * j + 2.5
            width = col_w - 5
            if share <= 0:
                parts.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" '
                    f'height="{CELL_H}" rx="4" fill="{c["faint"]}" opacity="0.3"/>'
                )
                continue
            opacity = 0.3 + 0.7 * min(share / 60, 1)
            parts.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" '
                f'height="{CELL_H}" rx="4" '
                f'fill="{LANGUAGE_COLORS.get(name, c["accent"])}" '
                f'opacity="{opacity:.2f}"/>'
            )
            if share >= 1:
                # dark ink on light language colours, white on dark ones;
                # never round up to 100% while another language is present
                hex_color = LANGUAGE_COLORS.get(name, c["accent"]).lstrip("#")
                r_, g_, b_ = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
                luminance = (0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_) / 255
                ink = "#142126" if luminance > 0.55 else "#ffffff"
                shown = 100 if share >= 99.95 else min(round(share), 99)
                parts.append(
                    f'<text x="{x + width / 2:.1f}" y="{y + CELL_H / 2 + 3.5:.1f}" '
                    f'text-anchor="middle" style="font-family:Archivo,Arial,'
                    f'sans-serif;font-size:11px;font-weight:700;fill:{ink}">'
                    f"{shown}%</text>"
                )
            else:
                parts.append(
                    f'<circle cx="{x + width / 2:.1f}" cy="{y + CELL_H / 2:.1f}" '
                    f'r="2" fill="#ffffff" opacity="0.85"/>'
                )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height:.0f}" role="img" aria-label="Language by repository matrix across {len(rows)} public repositories and {len(columns)} languages">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
  <clipPath id="frame-clip"><rect x="28" y="14" width="824" height="{height - 28:.0f}" rx="18"/></clipPath>
</defs>
<rect x="28" y="14" width="824" height="{height - 28:.0f}" rx="18" fill="{c['bg']}" stroke="{c['frame']}" stroke-width="1.2"/>
<g clip-path="url(#frame-clip)">{grid}</g>
<text x="{X0}" y="40" style="{label}">LANGUAGE × REPO</text>
<text x="{X1}" y="40" text-anchor="end" style="{label}">{len(rows)} REPOS · {len(columns)} LANGUAGES</text>
{''.join(parts)}
</svg>"""
