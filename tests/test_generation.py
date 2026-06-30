from profile_cards.cli import generate
from profile_cards.hero import render_hero
from profile_cards.matrix import render_matrix
from profile_cards.clock import render_clock
from profile_cards.field import render_field
from profile_cards.signal import render_signal, top_languages
from profile_cards.validate import problems

DATA = {
    "contributions": 5917, "public_repositories": 7, "stars": 5, "followers": 3,
    "languages": {"Python": 580, "TypeScript": 190, "JavaScript": 130, "CSS": 70, "HTML": 30},
    "weeks": [{"contributionDays": [{"date": "2026-01-01", "contributionCount": n} for n in (0, 1, 6, 16, 41, 3, 0)]} for _ in range(53)],
    "commit_hours": [3, 5, 9, 14, 42, 20, 8, 4, 2, 1, 1, 2, 3, 4, 5, 6, 7, 9, 12, 15, 18, 11, 7, 4],
    "repo_languages": {
        "alpha": {"Python": 730, "JavaScript": 220, "CSS": 50},
        "beta": {"Python": 380, "TypeScript": 360, "JavaScript": 110, "CSS": 140},
    },
}


def test_signal_renders_both_themes_without_cards():
    for theme in ("dark", "light"):
        svg = render_signal(DATA, theme)
        assert "5,917" in svg
        assert "PYTHON" in svg
        assert "animateMotion" not in svg  # no jumping element
        assert "@font-face" in svg  # embedded Archivo subset
        assert '<rect x="28" y="14" width="824"' in svg  # shared section frame
        assert problems(svg.encode()) == []
    assert top_languages(DATA)[0][0] == "Python"


def test_generate_writes_validated_outputs(tmp_path):
    assert sorted(generate("signal", tmp_path / "signal", DATA)) == [
        "clock-dark.svg", "clock-light.svg", "field-dark.svg", "field-light.svg",
        "hero-dark.svg", "hero-light.svg",
        "matrix-dark.svg", "matrix-light.svg",
        "signal-dark.svg", "signal-light.svg",
    ]


def test_broken_svg_is_rejected():
    assert problems(b"<html>Something went wrong</html>")



def test_hero_is_metal_badge_with_live_counts():
    for theme in ("dark", "light"):
        svg = render_hero(DATA, theme)
        assert "5,917 CONTRIBUTIONS" in svg
        assert "7 REPOSITORIES" in svg and "5 STARS" in svg
        assert "PERSIAN NLP" in svg and "data:image/webp;base64," in svg
        for label in ("PYTHON", "AI AGENTS", "RAG", "COMPUTER VISION",
                      "ML SYSTEMS", "DATA PIPELINES", "LLM SYSTEMS",
                      "OPEN SOURCE", "AUTOMATION", "MLOPS", "AGENT INFRASTRUCTURE"):
            assert label in svg
        assert ">TYPESCRIPT<" not in svg and "TELEGRAM" not in svg
        assert svg.count('rx="26"') == 12  # three rows of four domain boxes
        assert problems(svg.encode()) == []


def test_clock_renders_both_themes_on_shared_scale():
    for theme in ("dark", "light"):
        svg = render_clock(DATA, theme)
        assert "ACTIVITY CLOCK" in svg and "ASIA/TEHRAN" in svg
        assert "PEAK AT 04:00" in svg  # live peak of the fixture hours
        assert f"{sum(DATA['commit_hours']):,} COMMITS" in svg
        assert 'viewBox="0 0 880 312"' in svg
        assert problems(svg.encode()) == []


def test_matrix_renders_both_themes_on_shared_scale():
    for theme in ("dark", "light"):
        svg = render_matrix(DATA, theme)
        assert "LANGUAGE × REPO" in svg and "alpha" in svg and "beta" in svg
        assert "73%" in svg  # live byte share of the fixture
        assert "2 REPOS · 4 LANGUAGES" in svg  # nothing truncated
        assert 'viewBox="0 0 880 246"' in svg  # height grows with rows
        assert problems(svg.encode()) == []


def test_all_sections_share_one_geometry():
    # Every section carries the same frame (x=28, width=824, rx=18) with
    # a transparent outside: no full-canvas background rect and no blue
    # divider line anywhere.
    for render in (render_hero, render_signal, render_field, render_clock, render_matrix):
        for theme in ("dark", "light"):
            svg = render(DATA, theme)
            assert 'viewBox="0 0 880 ' in svg
            assert '<rect x="28" y="14" width="824"' in svg
            assert 'rx="18"' in svg
            assert 'data-divider' not in svg
            assert '<rect width="880"' not in svg


def test_signal_language_share_is_of_all_bytes_with_percent():
    svg = render_signal(DATA, "dark")
    assert "PYTHON 58.0%" in svg  # 580 of 1000 total bytes, not of top five
    assert "PUBLIC REPOSITORIES" not in svg  # hero already carries the counts




def test_clock_shows_top_three_hours():
    svg = render_clock(DATA, "dark")
    assert "04:00" in svg and "05:00" in svg and "20:00" in svg


def test_field_is_static_history_without_animation():
    for theme in ("dark", "light"):
        svg = render_field(DATA, theme)
        assert "CONTRIBUTION FIELD" in svg and "53 WEEKS" in svg
        assert "5,917" in svg
        for forbidden in ("animate", "pacman", "Pacman"):
            assert forbidden not in svg
        assert svg.count("<circle") == 53 * 7  # one fixed dot per day
        assert problems(svg.encode()) == []
