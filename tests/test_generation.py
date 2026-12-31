from profile_cards.cli import generate
from profile_cards.hero import render_hero
from profile_cards.matrix import render_matrix
from profile_cards.pacman import render_pacman
from profile_cards.clock import render_clock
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
        assert "animateMotion" in svg
        assert "@font-face" in svg  # embedded Archivo subset
        assert "<rect x=\"1\"" not in svg  # no panel/card frame
        assert problems(svg.encode()) == []
    assert top_languages(DATA)[0][0] == "Python"


def test_generate_writes_validated_outputs(tmp_path):
    assert sorted(generate("signal", tmp_path / "signal", DATA)) == [
        "clock-dark.svg", "clock-light.svg", "hero-dark.svg", "hero-light.svg",
        "matrix-dark.svg", "matrix-light.svg", "pacman-dark.svg", "pacman-light.svg",
        "signal-dark.svg", "signal-light.svg",
    ]


def test_broken_svg_is_rejected():
    assert problems(b"<html>Something went wrong</html>")


def test_pacman_renders_both_themes():
    for theme in ("dark", "light"):
        svg = render_pacman(DATA, theme)
        assert "CONTRIBUTION FIELD" in svg
        assert "animateMotion" in svg
        assert problems(svg.encode()) == []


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
        assert 'viewBox="0 0 880 288"' in svg
        assert problems(svg.encode()) == []


def test_matrix_renders_both_themes_on_shared_scale():
    for theme in ("dark", "light"):
        svg = render_matrix(DATA, theme)
        assert "LANGUAGE × REPO" in svg and "alpha" in svg and "beta" in svg
        assert "73%" in svg  # live byte share of the fixture
        assert 'viewBox="0 0 880 288"' in svg
        assert problems(svg.encode()) == []


def test_all_sections_share_one_geometry():
    frame = '<rect x="28" y="14" width="824"'
    for render in (render_hero, render_signal, render_pacman, render_clock, render_matrix):
        for theme in ("dark", "light"):
            svg = render(DATA, theme)
            assert 'viewBox="0 0 880 ' in svg and frame in svg and 'rx="18"' in svg
