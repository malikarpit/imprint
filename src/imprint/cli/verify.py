"""IMPRINT-1 verify command implementation.

Source: CLI-SPEC.md §11.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from imprint.verify.report import VerificationResult
from imprint.verify.validator import verify_project


def run_verify(
    target_path: Path,
    resolve_public_key: Any = None,
) -> VerificationResult:
    """Execute the verification pipeline on target path."""
    return verify_project(target_path, resolve_public_key=resolve_public_key)
