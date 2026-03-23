"""Shared data loading utilities for geopolitical modules."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple


def default_data_file() -> Path:
    """Return the default location of the ``nations.json`` definitions file."""

    return Path(__file__).resolve().parent.parent.parent / "nations.json"


def read_json_objects(path: Path) -> Iterable[Dict]:
    """Yield JSON objects from a text file containing interleaved prose.

    The ``nations.json`` source mixes markdown copy with JSON objects. This
    loader scans for the next JSON object boundary and decodes it with the
    standard ``json`` decoder, skipping over any surrounding prose.
    """

    decoder = json.JSONDecoder()
    content = path.read_text(encoding="utf-8")
    length = len(content)
    index = 0

    while index < length:
        brace_index = content.find("{", index)
        bracket_index = content.find("[", index)
        candidates = [pos for pos in (brace_index, bracket_index) if pos != -1]
        if not candidates:
            break
        index = min(candidates)
        try:
            obj, end_index = decoder.raw_decode(content, index)
        except json.JSONDecodeError:
            index += 1
            continue
        if isinstance(obj, dict):
            yield obj
        index = end_index


def load_systems(path: Optional[Path] = None) -> Tuple[Dict[str, Dict], Path, Optional[str]]:
    """Load all geopolitical systems from ``nations.json``.

    Returns a tuple of (systems, resolved_path, error_message). When loading is
    successful ``error_message`` will be ``None``.
    """

    resolved_path = path or default_data_file()
    if not resolved_path.exists():
        return {}, resolved_path, f"Data file not found: {resolved_path}"

    systems: Dict[str, Dict] = {}
    try:
        for obj in read_json_objects(resolved_path):
            system_name = obj.get("system_name")
            if not system_name:
                continue
            systems[system_name] = obj
        return systems, resolved_path, None
    except Exception as exc:  # pragma: no cover - defensive
        return {}, resolved_path, f"Failed to load systems: {exc}"
