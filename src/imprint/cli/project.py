"""IMPRINT-1 project management CLI command implementation.

Source: CLI-SPEC.md §7.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def run_project_show(project_root: Path) -> dict[str, Any]:
    """Show project metadata."""
    identity_file = project_root / ".imprint" / "identity.json"
    if not identity_file.exists():
        return {"status": "not_found", "path": str(project_root)}

    try:
        return json.loads(identity_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
