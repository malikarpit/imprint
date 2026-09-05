"""IMPRINT-1 TOML format support."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any


def load_toml(path_or_str: Path | str) -> dict[str, Any]:
    """Load TOML from file path or raw string using standard tomllib."""
    if isinstance(path_or_str, Path):
        text = path_or_str.read_text(encoding="utf-8")
    elif isinstance(path_or_str, str) and "\n" not in path_or_str and Path(path_or_str).exists():
        text = Path(path_or_str).read_text(encoding="utf-8")
    else:
        text = path_or_str

    return tomllib.loads(text)
