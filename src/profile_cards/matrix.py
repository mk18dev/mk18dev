"""Language x repo matrix: live byte share of each language in each repo.

Shares the profile-wide geometry: 880 canvas, 44 inner margin, riveted frame
inset. Rows are the public repositories (the profile repo itself excluded),
columns the top languages overall; every cell is the real share from the
GitHub languages API, regenerated on the same six-hour workflow.
"""
from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from .signal import LANGUAGE_COLORS, THEMES

_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()
W, H, X0, X1 = 880, 288, 44.0, 836.0
MAX_ROWS, MAX_COLS = 6, 6


def _ranked(data: dict) -> tuple[list[str], list[str]]:
    repo_languages = data.get("repo_languages", {})
    totals: dict[str, int] = {}
    for per_repo in repo_languages.values():
        for name, size in per_repo.items():
            totals[name] = totals.get(name, 0) + int(size)
    columns = [name for name, _ in sorted(totals.items(), key=lambda kv: -kv[1])][:MAX_COLS]
    rows = sorted(
        repo_languages,
        key=lambda repo: -sum(int(v) for v in repo_languages[repo].values()),
    )[:MAX_ROWS]
    return rows, columns


def render_matrix(data: dict, theme: str) -> str:
    c = THEMES[theme]
    repo_languages = data.get("repo_languages", {})
    rows, columns = _ranked(data)
    label = (
        "font-family:Archivo,Arial,sans-serif;font-size:11px;font-weight:600;"
        f"letter-spacing:1.8px;fill:{c['muted']}"
    )
    small = (
        "font-family:Archivo,Arial,sans-serif;font-size:10.5px;font-weight:600;"
        f"letter-spacing:1.2px;fill:{c['muted']}"
    )
    repo_label = (
        "font-family:Archivo,Arial,sans-serif;font-size:12px;font-weight:600;"
        f"letter-spacing:0.4px;fill:{c['ink']}"
    )
    grid = "".join(
        f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{c["grid"]}" stroke-width="1"/>'
        for gx in range(0, 881, 55)
    )
    matrix_x = 238.0
    col_w = (X1 - matrix_x) / max(len(columns), 1)
    header_y, first_row_y, row_step, cell_h = 80.0, 94.0, 29.0, 22.0
    parts = []
    for j, name in enumerate(columns):
        cx = matrix_x + col_w * (j + 0.5)
        parts.append(
            f'<text x="{cx:.1f}" y="{header_y}" text-anchor="middle" '
            f'style="{small}">{escape(name.upper())}</text>'
        )
    for i, repo in enumerate(rows):
        y = first_row_y + i * row_step
        per_repo = repo_languages[repo]
        total = sum(int(v) for v in per_repo.values()) or 1
        parts.append(
            f'<text x="{matrix_x - 18:.1f}" y="{y + cell_h / 2 + 4:.1f}" '
            f'text-anchor="end" style="{repo_label}">{escape(repo)}</text>'
        )
        for j, name in enumerate(columns):
            share = int(per_repo.get(name, 0)) / total * 100
            x = matrix_x + col_w * j + 3
            width = col_w - 6
            if share <= 0:
                parts.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{cell_h}" '
                    f'rx="4" fill="{c["faint"]}" opacity="0.35"/>'
                )
                continue
            opacity = 0.25 + 0.75 * min(share / 60, 1)
            parts.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{cell_h}" '
                f'rx="4" fill="{LANGUAGE_COLORS.get(name, c["accent"])}" '
                f'opacity="{opacity:.2f}"/>'
            )
            if share >= 7:
                parts.append(
                    f'<text x="{x + width / 2:.1f}" y="{y + cell_h / 2 + 4:.1f}" '
                    f'text-anchor="middle" style="font-family:Archivo,Arial,sans-serif;'
                    f'font-size:11px;font-weight:700;fill:#ffffff">{share:.0f}%</text>'
                )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Language by repository matrix across {len(rows)} public repositories">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
</defs>
<rect width="{W}" height="{H}" fill="{c['bg']}"/>
{grid}
<rect x="28" y="14" width="824" height="{H - 28}" rx="18" fill="none" stroke="{c['frame']}" stroke-width="1.4"/>
<text x="{X0}" y="40" style="{label}">LANGUAGE × REPO</text>
<text x="{X1}" y="40" text-anchor="end" style="{label}">BYTES SHARE</text>
{''.join(parts)}
</svg>"""
