"""IMPRINT-1 inspect command implementation.

Source: CLI-SPEC.md §15.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def run_inspect(target_path: Path) -> dict[str, Any]:
    """Inspect IMPRINT metadata safely in read-only mode."""
    imprint_dir = target_path / ".imprint" if target_path.is_dir() else None
    if not imprint_dir or not imprint_dir.exists():
        return {
            "status": "not_imprint_project",
            "path": str(target_path),
        }

    manifest_data = None
    manifest_file = imprint_dir / "manifest.json"
    if manifest_file.exists():
        try:
            manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
        except Exception:
            pass

    identity_data = None
    identity_file = imprint_dir / "identity.json"
    if identity_file.exists():
        try:
            identity_data = json.loads(identity_file.read_text(encoding="utf-8"))
        except Exception:
            pass

    has_signature = (imprint_dir / "signature.json").exists()

    return {
        "status": "inspected",
        "path": str(target_path),
        "manifest": manifest_data,
        "identity": identity_data,
        "has_signature": has_signature,
    }
