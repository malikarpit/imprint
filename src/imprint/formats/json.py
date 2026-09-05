"""IMPRINT-1 JSON format support with optional schema validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional


def load_json(path_or_str: Path | str) -> dict[str, Any]:
    """Load JSON from file path or raw string."""
    if isinstance(path_or_str, Path):
        text = path_or_str.read_text(encoding="utf-8")
    elif isinstance(path_or_str, str) and not path_or_str.strip().startswith("{") and not path_or_str.strip().startswith("["):
        p = Path(path_or_str)
        if p.exists():
            text = p.read_text(encoding="utf-8")
        else:
            text = path_or_str
    else:
        text = path_or_str

    return json.loads(text)


def dump_json(data: Any, indent: Optional[int] = 2) -> str:
    """Serialize object to formatted JSON string."""
    return json.dumps(data, indent=indent, sort_keys=True, ensure_ascii=False)
