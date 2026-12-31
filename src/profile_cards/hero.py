"""Render the Metal Badge Editorial profile hero from live GitHub data.

Style 01: brushed plate, riveted rounded frame, the real mk18dev logo
on the exact centre axis, Paladins wordmark outlines, Archivo labels.
Every profile section shares the 880 canvas, 44 inner margin, 440 axis.
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

_ASSETS = Path(__file__).resolve().parents[2] / "assets"
_FONT_B64 = base64.b64encode(
    (Path(__file__).with_name("archivo-subset.woff2")).read_bytes()
).decode()
_LOGO_B64 = base64.b64encode((_ASSETS / "logo.webp").read_bytes()).decode()
_WORDMARK = re.search(
    r'<g transform="translate\(440 72\)"><path d="([^"]+)"',
    (_ASSETS / "wordmark-dark.svg").read_text(encoding="utf-8"),
).group(1)

THEMES = {
    "dark": {
        "bg1": "#05080a", "bg2": "#0a0f12", "brush": "#11181c",
        "frame": "#33555c", "screw": "#7fa8ad", "ink": "#eef4f2",
        "muted": "#93a5a8", "accent": "#23d4d4", "pill_fill": "#07181b",
        "pill_border": "#1d4a50", "word1": "#f4f8f7", "word2": "#23d4d4",
        "shadow": "#03181b",
    },
    "light": {
        "bg1": "#f7f5ef", "bg2": "#ece9df", "brush": "#e2ded2",
        "frame": "#7d9aa0", "screw": "#5d7d84", "ink": "#142126",
        "muted": "#5d6d70", "accent": "#0e7c7b", "pill_fill": "#ffffff",
        "pill_border": "#9db8bc", "word1": "#142126", "word2": "#0e7c7b",
        "shadow": "#cfd8d2",
    },
}
DOMAINS = [
    "PYTHON", "AI AGENTS", "RAG", "PERSIAN NLP",
    "COMPUTER VISION", "ML SYSTEMS", "DATA PIPELINES", "AGENT INFRASTRUCTURE",
    "LLM SYSTEMS", "OPEN SOURCE", "AUTOMATION", "MLOPS",
]
W, H, CX, MARGIN = 880, 742, 440, 44


def _plate(c):
    brush = "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{c["brush"]}" stroke-width="1"/>'
        for x in range(0, W + 1, 6)
    )
    screws = "".join(
        f'<g><circle cx="{x}" cy="{y}" r="11" fill="none" stroke="{c["screw"]}" '
        f'stroke-width="1.6"/><line x1="{x - 6}" y1="{y}" x2="{x + 6}" y2="{y}" '
        f'stroke="{c["screw"]}" stroke-width="2"/></g>'
        for x, y in ((64, 50), (816, 50), (64, H - 50), (816, H - 50))
    )
    return (
        brush
        + f'<rect x="28" y="14" width="824" height="{H - 28}" rx="18" fill="none" '
          f'stroke="{c["frame"]}" stroke-width="1.4"/>'
        + screws
    )


def _icon(label, c):
    a = c["accent"]
    stroke = f'fill="none" stroke="{a}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    icons = {
        "PYTHON": f'<path d="M-4 -11 h7 a5 5 0 0 1 5 5 v5 h-12 z M4 11 h-7 a5 5 0 0 1 -5 -5 v-5 h12 z" {stroke}/><circle cx="1" cy="-7" r="1.4" fill="{a}"/><circle cx="-1" cy="7" r="1.4" fill="{a}"/>',
        "AI AGENTS": f'<circle cx="0" cy="-8" r="3.4" {stroke}/><circle cx="-10" cy="7" r="3.4" {stroke}/><circle cx="10" cy="7" r="3.4" {stroke}/><path d="M-2 -5 L-8 4 M2 -5 L8 4 M-6.5 7 H6.5" {stroke}/>',
        "RAG": f'<path d="M-10 -11 h13 l5 5 v17 h-18 z M3 -11 v5 h5" {stroke}/><circle cx="3" cy="5" r="5" {stroke}/><path d="M7 9 L12 13" {stroke}/>',
        "PERSIAN NLP": f'<path d="M-12 3 C-6 -9 4 -10 10 -4 C4 1 -3 2 -8 7 C-3 8 5 7 12 3" {stroke}/><circle cx="-5" cy="11" r="1.5" fill="{a}"/><circle cx="0" cy="12.5" r="1.5" fill="{a}"/><circle cx="5" cy="11" r="1.5" fill="{a}"/>',
        "COMPUTER VISION": f'<path d="M-14 0 C-8 -8 8 -8 14 0 C8 8 -8 8 -14 0 Z" {stroke}/><circle cx="0" cy="0" r="4.6" {stroke}/><circle cx="0" cy="0" r="1.6" fill="{a}"/>',
        "ML SYSTEMS": f'<circle cx="0" cy="0" r="3.2" {stroke}/><path d="M0 -12 V-6 M0 6 V12 M-12 0 H-6 M6 0 H12 M-8.5 -8.5 L-4.2 -4.2 M4.2 4.2 L8.5 8.5 M8.5 -8.5 L4.2 -4.2 M-4.2 4.2 L-8.5 8.5" {stroke}/>',
        "DATA PIPELINES": f'<path d="M-13 -9 H13 L4 1 V11 L-4 7 V1 Z" {stroke}/><path d="M-8 -4 H8" {stroke}/>',
        "LLM SYSTEMS": f'<rect x="-10" y="-10" width="20" height="20" rx="4" {stroke}/><path d="M-5 -15 V-10 M0 -15 V-10 M5 -15 V-10 M-5 10 V15 M0 10 V15 M5 10 V15 M-15 -5 H-10 M-15 0 H-10 M-15 5 H-10 M10 -5 H15 M10 0 H15 M10 5 H15" {stroke}/><circle cx="0" cy="0" r="3" fill="{a}"/>',
        "OPEN SOURCE": f'<circle cx="-8" cy="-9" r="3.6" {stroke}/><circle cx="-8" cy="9" r="3.6" {stroke}/><circle cx="9" cy="9" r="3.6" {stroke}/><path d="M-8 -5.4 V5.4 M-8 0 C-8 6 2 3 5.8 6.4" {stroke}/>',
        "AUTOMATION": f'<path d="M10.5 -6.5 A12 12 0 1 0 12 3" {stroke}/><path d="M13 -12 L10.5 -6.5 L5 -8" {stroke}/><circle cx="0" cy="0" r="2.6" fill="{a}"/>',
        "MLOPS": f'<path d="M-13 0 C-13 -7 -4 -7 0 0 C4 7 13 7 13 0 C13 -7 4 -7 0 0 C-4 7 -13 7 -13 0 Z" {stroke}/>',
        "AGENT INFRASTRUCTURE": f'<rect x="-13" y="-12" width="26" height="9" rx="2.5" {stroke}/><rect x="-13" y="3" width="26" height="9" rx="2.5" {stroke}/><circle cx="-8" cy="-7.5" r="1.6" fill="{a}"/><circle cx="-8" cy="7.5" r="1.6" fill="{a}"/><path d="M-3 -7.5 H8 M-3 7.5 H8" {stroke}/>',
    }
    return icons[label]


def _pills(c):
    """Twelve domain boxes, three rows of four, sticker-grade framing.

    The grid spans the shared inner width (44..836) with a uniform 14px
    gap, exactly like the three link stickers at the foot of the profile.
    Icon over label, both on the exact centre axis of the box
    (text-anchor="middle"), so even AGENT INFRASTRUCTURE sits dead centre.
    """
    gap, box_h = 14, 64
    box_w = (W - 2 * MARGIN - 3 * gap) / 4
    parts = []
    for index, label in enumerate(DOMAINS):
        row, col = divmod(index, 4)
        x = MARGIN + col * (box_w + gap)
        y = 406 + row * (box_h + gap)
        centre = x + box_w / 2
        parts.append(
            f'<g><rect x="{x:.1f}" y="{y}" width="{box_w:.1f}" height="{box_h}" rx="26" '
            f'fill="{c["pill_fill"]}" stroke="{c["pill_border"]}" stroke-width="1.2"/>'
            f'<g transform="translate({centre:.1f} {y + 22})">{_icon(label, c)}</g>'
            f'<text x="{centre:.1f}" y="{y + 52}" text-anchor="middle" '
            f'style="font-family:Archivo,Arial,sans-serif;font-size:11.5px;'
            f'font-weight:700;letter-spacing:1px;fill:{c["accent"]}">{label}</text></g>'
        )
    return "".join(parts)


def render_hero(data, theme):
    c = THEMES[theme]
    numbers = (
        f"{int(data['contributions']):,} CONTRIBUTIONS   ·   "
        f"{int(data['public_repositories'])} REPOSITORIES   ·   "
        f"{int(data['stars'])} STARS   ·   {int(data['followers'])} FOLLOWERS"
    )
    label = (
        "font-family:Archivo,Arial,sans-serif;font-weight:600;"
        f"letter-spacing:3.4px;fill:{c['muted']}"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="mk18dev — evidence-first AI, Persian NLP, open source">
<defs>
  <style>@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{_FONT_B64}) format("woff2");font-weight:400 700}}</style>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{c['bg1']}"/>
    <stop offset="1" stop-color="{c['bg2']}"/>
  </linearGradient>
  <linearGradient id="word" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{c['word1']}"/>
    <stop offset="0.78" stop-color="{c['word1']}"/>
    <stop offset="1" stop-color="{c['word2']}"/>
  </linearGradient>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{c['accent']}" stop-opacity="0.14"/>
    <stop offset="1" stop-color="{c['accent']}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{_plate(c)}
<circle cx="{CX}" cy="166" r="158" fill="url(#halo)"/>
<image x="{CX - 96}" y="70" width="192" height="192" href="data:image/webp;base64,{_LOGO_B64}"/>
<g transform="translate({CX + 3} 340) scale(1.16)"><path d="{_WORDMARK}" fill="{c['shadow']}"/></g>
<g transform="translate({CX} 337) scale(1.16)"><path d="{_WORDMARK}" fill="url(#word)"/></g>
<text x="{CX}" y="386" text-anchor="middle" style="{label};font-size:13.5px">EVIDENCE-FIRST AI · PERSIAN NLP · OPEN SOURCE</text>
{_pills(c)}
<line x1="{MARGIN}" y1="650" x2="{W - MARGIN}" y2="650" stroke="{c['frame']}" stroke-width="1" opacity="0.55"/>
<text x="{CX}" y="688" text-anchor="middle" style="font-family:Archivo,Arial,sans-serif;font-size:15px;font-weight:600;letter-spacing:2px;fill:{c['ink']}">{numbers}</text>
</svg>"""
