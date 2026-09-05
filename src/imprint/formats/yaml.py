"""IMPRINT-1 YAML format support."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore


def load_yaml(path_or_str: Path | str) -> dict[str, Any]:
    """Load YAML from file path or raw string."""
    if yaml is None:
        raise ImportError("pyyaml is required for YAML format operations.")

    if isinstance(path_or_str, Path):
        text = path_or_str.read_text(encoding="utf-8")
    elif isinstance(path_or_str, str) and "\n" not in path_or_str and Path(path_or_str).exists():
        text = Path(path_or_str).read_text(encoding="utf-8")
    else:
        text = path_or_str

    result = yaml.safe_load(text)
    return result if isinstance(result, dict) else {}


def dump_yaml(data: Any) -> str:
    """Serialize object to YAML string."""
    if yaml is None:
        raise ImportError("pyyaml is required for YAML format operations.")
    return yaml.safe_dump(data, sort_keys=False)
