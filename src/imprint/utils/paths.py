"""IMPRINT-1 path utilities.

Safe path handling for project-relative paths.  Rejects traversal attacks,
absolute paths, and optionally symlinks per CANONICALIZATION.md §13 and
VERIFICATION-SPEC.md §39–§41.
"""

from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
from typing import Sequence

from imprint.core.exceptions import ValidationError


def validate_project_relative_path(path: str) -> str:
    """Validate that *path* is safe and project-relative.

    Rules (CANONICALIZATION.md §13):
    - Must not be empty.
    - Must not be absolute.
    - Must not contain ``..`` components.
    - Uses POSIX ``/`` separator internally.
    - Must not start with ``/``.
    """
    if not path or not path.strip():
        raise ValidationError("Path must not be empty.")

    # Normalise to POSIX separators for internal representation.
    normalised = path.replace("\\", "/")

    if normalised.startswith(("/", "~")) or (len(normalised) >= 2 and normalised[1] == ":"):
        raise ValidationError(f"Path must be project-relative, got absolute: {path!r}")

    parts = PurePosixPath(normalised).parts
    if ".." in parts or any(p.startswith("..") for p in parts):
        raise ValidationError(f"Path must not contain '..' traversal: {path!r}")

    return normalised


normalize_relative_path = validate_project_relative_path


def safe_join(root: Path, relative: str) -> Path:
    """Join *root* with a validated relative path and ensure result stays inside *root*."""
    validated = validate_project_relative_path(relative)
    joined = (root / validated).resolve()
    try:
        joined.relative_to(root.resolve())
    except ValueError:
        raise ValidationError(
            f"Resolved path escapes project root: {relative!r}"
        )
    return joined


def reject_symlinks(path: Path) -> None:
    """Reject symlinks per default VERIFICATION-SPEC.md §41 policy (REJECT)."""
    if path.is_symlink():
        raise ValidationError(f"Symlinks are rejected by default policy: {path}")


def default_exclusions() -> Sequence[str]:
    """Return default exclusion patterns for manifest/scan (MANIFEST-SPEC.md §10–§11)."""
    return (
        ".imprint/",
        "build/",
        "dist/",
        "node_modules/",
        ".venv/",
        ".git/",
        "__pycache__/",
        "*.pyc",
        ".env",
        ".DS_Store",
    )


def normalise_posix(path: str) -> str:
    """Normalise a path to POSIX separators without validation."""
    return path.replace("\\", "/")
