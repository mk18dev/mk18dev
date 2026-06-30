"""Reject broken generated SVG before a workflow can publish it."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

MIN_BYTES = 700
ERROR_MARKERS = ("something went wrong", "internal server error", "rate limit", "<!doctype html")


def problems(payload: bytes) -> list[str]:
    found: list[str] = []
    if len(payload) < MIN_BYTES:
        found.append(f"too small: {len(payload)} bytes")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as error:
        return found + [f"invalid xml: {error}"]
    if not root.tag.endswith("svg"):
        found.append("root element is not svg")
    if "viewBox" not in root.attrib:
        found.append("missing viewBox")
    text = payload.decode("utf-8", "replace").lower()
    found.extend(f"error marker: {marker}" for marker in ERROR_MARKERS if marker in text)
    return found


def validate_files(paths: list[Path]) -> dict[str, int]:
    sizes: dict[str, int] = {}
    for path in paths:
        payload = path.read_bytes()
        found = problems(payload)
        if found:
            raise ValueError(f"{path}: {', '.join(found)}")
        sizes[path.name] = len(payload)
    return sizes
