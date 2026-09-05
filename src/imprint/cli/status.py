"""IMPRINT-1 status command implementation.

Source: CLI-SPEC.md §16.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from imprint.verify.validator import verify_project


def run_status(project_root: Path) -> dict[str, Any]:
    """Get project status dashboard information."""
    imprint_dir = project_root / ".imprint"
    if not imprint_dir.exists():
        return {
            "status": "uninitialized",
            "project_root": str(project_root),
        }

    verification = verify_project(project_root)

    return {
        "status": "active",
        "project_root": str(project_root),
        "overall_state": verification.overall_state.value,
        "cryptographic_status": verification.cryptographic_status,
        "integrity_status": verification.integrity.status.value,
        "matching_files": verification.integrity.matching,
        "expected_files": verification.integrity.expected,
    }
