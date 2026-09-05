"""IMPRINT-1 fingerprint command implementation.

Source: CLI-SPEC.md §13–§14.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from imprint.fingerprint.engine import (
    compare_project_fingerprints,
    extract_project_fingerprint,
)


def run_fingerprint_create(target_path: Path) -> dict[str, Any]:
    """Create fingerprint for target project."""
    fp = extract_project_fingerprint(target_path)
    return fp.to_dict()


def run_fingerprint_compare(path_a: Path, path_b: Path) -> dict[str, Any]:
    """Compare fingerprints between two paths."""
    fp_a = extract_project_fingerprint(path_a)
    fp_b = extract_project_fingerprint(path_b)
    return compare_project_fingerprints(fp_a, fp_b)
