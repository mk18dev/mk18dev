from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_is_minimal_and_original():
    for forbidden in ("img.shields.io", "readme-typing-svg", "github-readme-stats",
                      "ORCID", "article-finder", "SL-AstraCore", "trendpilot",
                      "stats-output", "snake-output", "languages-", "stats-"):
        assert forbidden not in README
    assert not any("\u0600" <= char <= "\u06ff" for char in README)
    assert README.count("#gh-dark-mode-only") == 12
    assert README.count("#gh-light-mode-only") == 12
    assert "prefers-color-scheme" not in README


def test_signal_is_embedded_dark_and_light():
    for path in ("signal-output/hero-dark.svg", "signal-output/hero-light.svg",
                 "signal-output/signal-dark.svg", "signal-output/signal-light.svg",
                 "signal-output/pacman-dark.svg", "signal-output/pacman-light.svg",
                 "signal-output/clock-dark.svg", "signal-output/clock-light.svg",
                 "signal-output/matrix-dark.svg", "signal-output/matrix-light.svg"):
        assert f"https://raw.githubusercontent.com/mk18dev/mk18dev/{path}" in README


def test_local_assets_exist_and_wordmark_is_outlined():
    expected = {"logo.webp", "wordmark-dark.svg",
                "footer-dark.svg", "footer-light.svg",
                "sticker-cv-dark.svg", "sticker-cv-light.svg",
                "sticker-pypi-dark.svg", "sticker-pypi-light.svg",
                "sticker-coffee-dark.svg", "sticker-coffee-light.svg"}
    assert {p.name for p in (ROOT / "assets").iterdir()} == expected
    assert (ROOT / "assets/logo.webp").stat().st_size > 50_000
    for path in (ROOT / "assets").glob("*.svg"):
        root = ET.parse(path).getroot()
        assert root.tag.endswith("svg")
        if not path.name.startswith("wordmark"):
            assert f"assets/{path.name}" in README
        text = path.read_text(encoding="utf-8")
        # Paladins wordmark and Archivo tagline are outlines, not live text,
        # so GitHub renders them exactly without the fonts installed.
        assert "<path" in text and "<text" not in text


def test_link_stickers_are_custom_and_linked():
    for url in ("https://mk18dev.cv", "https://pypi.org/user/mk18dev/",
                "https://buymeacoffee.com/mk18dev"):
        assert url in README


def test_sticker_theme_fragment_is_on_the_link():
    # GitHub hides themed images via CSS on the wrapping link href ending in
    # the fragment; a fragment only on the img src inside an external link is
    # ignored and both themes render (six stickers instead of three).
    for url in ("https://mk18dev.cv", "https://pypi.org/user/mk18dev/",
                "https://buymeacoffee.com/mk18dev"):
        assert f'<a href="{url}#gh-dark-mode-only">' in README
        assert f'<a href="{url}#gh-light-mode-only">' in README
