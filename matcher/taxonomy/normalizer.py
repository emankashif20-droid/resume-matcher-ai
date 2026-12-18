"""Normalize free-text skill mentions using the project taxonomy."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"
_BOUNDARY_CHARS = r"A-Za-z0-9_+#."


def _load_taxonomy(path: Path = _TAXONOMY_PATH) -> dict[str, list[str]]:
    with path.open(encoding="utf-8") as file:
        data: dict[str, list[str]] = json.load(file)
    return data


def extract_skills(text: str) -> dict[str, list[str]]:
    """Return sorted canonical skill names and the raw aliases found in text.

    Alias matching is case-insensitive and uses conservative token boundaries.
    The raw alias list preserves the spelling/case found in the input; repeated
    mentions are retained so callers can inspect the original text evidence.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        return {"canonical_skills": [], "matched_aliases": []}

    taxonomy = _load_taxonomy()
    matches: list[tuple[int, int, str, str]] = []

    # Prefer longer aliases at the same starting position (e.g. "node.js"
    # before shorter alternatives). All matches are still collected.
    aliases: list[tuple[str, str]] = []
    for canonical, values in taxonomy.items():
        for alias in values:
            aliases.append((canonical, alias))
    aliases.sort(key=lambda item: len(item[1]), reverse=True)

    for canonical, alias in aliases:
        pattern = (
            rf"(?<![{_BOUNDARY_CHARS}])"
            rf"{re.escape(alias)}"
            rf"(?![{_BOUNDARY_CHARS}])"
        )
        for found in re.finditer(pattern, text, flags=re.IGNORECASE):
            matches.append((found.start(), found.end(), canonical, found.group(0)))

    # Deduplicate overlapping aliases for the same text span, preferring the
    # longest alias. Do not discard repeated mentions at different positions.
    matches.sort(key=lambda item: (item[0], -(item[1] - item[0]), item[2]))
    selected: list[tuple[int, int, str, str]] = []
    for match in matches:
        start, end, canonical, raw = match
        if any(start < prev_end and end > prev_start
               for prev_start, prev_end, _, _ in selected):
            continue
        selected.append(match)

    canonical_skills = sorted({canonical for _, _, canonical, _ in selected})
    matched_aliases = [raw for _, _, _, raw in sorted(selected, key=lambda item: item[0])]
    return {
        "canonical_skills": canonical_skills,
        "matched_aliases": matched_aliases,
    }
