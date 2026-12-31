"""Generate and validate the profile contribution signal."""
from __future__ import annotations

import argparse
from pathlib import Path

from .github import profile_data
from .hero import render_hero
from .matrix import render_matrix
from .pacman import render_pacman
from .clock import render_clock
from .signal import render_signal
from .validate import validate_files


def generate(kind: str, destination: Path, data: dict | None = None) -> dict[str, int]:
    if kind != "signal":
        raise ValueError(f"unknown kind: {kind}")
    data = data or profile_data()
    destination.mkdir(parents=True, exist_ok=True)
    paths = []
    for theme in ("dark", "light"):
        for name, render in (("hero", render_hero), ("signal", render_signal), ("pacman", render_pacman), ("clock", render_clock), ("matrix", render_matrix)):
            path = destination / f"{name}-{theme}.svg"
            path.write_text(render(data, theme), encoding="utf-8")
            paths.append(path)
    return validate_files(paths)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="profile_cards")
    parser.add_argument("kind", choices=("signal",))
    parser.add_argument("--out", default="out", type=Path)
    args = parser.parse_args(argv)
    for name, size in sorted(generate(args.kind, args.out).items()):
        print(f"ok: {args.out / name} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
