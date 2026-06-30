from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_is_minimal_and_original():
    for forbidden in ("img.shields.io", "readme-typing-svg", "github-readme-stats",
                      "ORCID", "article-finder", "SL-AstraCore", "trendpilot",
                      "stats-output", "snake-output", "pacman", "languages-", "stats-"):
        assert forbidden not in README
    assert not any("\u0600" <= char <= "\u06ff" for char in README)
    assert README.count("#gh-dark-mode-only") == 26
    assert README.count("#gh-light-mode-only") == 26
    assert "prefers-color-scheme" not in README


def test_signal_is_embedded_dark_and_light():
    for path in ("signal-output/hero-dark.svg", "signal-output/hero-light.svg",
                 "signal-output/signal-dark.svg", "signal-output/signal-light.svg",
                 "signal-output/field-dark.svg", "signal-output/field-light.svg",
                 "signal-output/clock-dark.svg", "signal-output/clock-light.svg",
                 "signal-output/matrix-dark.svg", "signal-output/matrix-light.svg"):
        assert f"https://raw.githubusercontent.com/mk18dev/mk18dev/{path}?v=" in README  # cache-busted


def test_local_assets_exist_and_wordmark_is_outlined():
    contacts = {"cv", "email", "coffee", "github", "pypi",
                "instagram", "telegram", "reddit", "linkedin"}
    expected = {"logo.webp", "wordmark-dark.svg",
                "footer-dark.svg", "footer-light.svg",
                "section-about.svg", "section-about-light.svg",
                "hero-framed.png", "hero-framed-light.png"}
    expected |= {f"badge-contact-{n}{s}.svg" for n in contacts
                 for s in ("", "-light")}
    assert {p.name for p in (ROOT / "assets").iterdir()} == expected
    assert (ROOT / "assets/logo.webp").stat().st_size > 50_000
    for path in (ROOT / "assets").glob("*.svg"):
        root = ET.parse(path).getroot()
        assert root.tag.endswith("svg")
        if not path.name.startswith("wordmark"):
            assert f"assets/{path.name}?v=" in README
        text = path.read_text(encoding="utf-8")
        # Paladins wordmark and Archivo tagline are outlines, not live text,
        # so GitHub renders them exactly without the fonts installed.
        if path.name.startswith(("wordmark", "footer")):
            assert "<path" in text and "<text" not in text


CONTACT_URLS = ("https://mk18dev.cv", "mailto:mk18.dev@gmail.com",
                "https://buymeacoffee.com/mk18dev", "https://github.com/mk18dev",
                "https://pypi.org/user/mk18dev/",
                "https://instagram.com/skimforge.ai", "https://t.me/skimforge",
                "https://www.reddit.com/u/mk18dev/",
                "https://www.linkedin.com/in/mk18dev/")


def test_about_me_replaces_the_three_stickers():
    assert "sticker-" not in README
    assert "section-about.svg" in README and "hero-framed.png" in README
    for url in CONTACT_URLS:
        assert url in README


def test_contact_theme_fragment_is_on_the_link():
    # GitHub hides themed images via CSS on the wrapping link href ending in
    # the fragment; a fragment only on the img src inside an external link is
    # ignored and both themes render.
    for url in CONTACT_URLS:
        assert f'<a href="{url}#gh-dark-mode-only">' in README
        assert f'<a href="{url}#gh-light-mode-only">' in README


def test_contact_tiles_share_palette_geometry():
    # About me rows sit inside the shared section frame (88% of the 880
    # canvas, centred) and the eight contact tiles render smaller than
    # before at 22% each; the tile artwork itself stays 220x64.
    import re
    for name in ("cv", "email", "coffee", "github", "pypi",
                 "instagram", "telegram", "reddit", "linkedin"):
        for suffix in ("", "-light"):
            text = (ROOT / "assets" / f"badge-contact-{name}{suffix}.svg").read_text(encoding="utf-8")
            box = re.search(r'viewBox="0 0 (\d+) (\d+)"', text)
            assert (box.group(1), box.group(2)) == (("880", "52") if name == "cv" else ("220", "64"))


def test_about_rows_inside_frame_and_tiles_smaller():
    assert README.count('width="88%"') == 2  # CV row, dark and light
    assert README.count('width="22%"') == 16  # eight tiles, dark and light
    assert 'width="25%"' not in README


def test_signal_axis_and_codeql():
    signal = (ROOT / "src/profile_cards/signal.py").read_text(encoding="utf-8")
    assert "CONTRIBUTIONS / WEEK" in signal and "tick_values" in signal
    codeql = (ROOT / ".github/workflows/codeql.yml").read_text(encoding="utf-8")
    assert "github/codeql-action/analyze" in codeql and "python" in codeql
