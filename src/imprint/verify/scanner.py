"""IMPRINT-1 project scanner.

Recursively discovers artifacts, markers, fingerprints, and IMPRINT metadata.

Source: MANIFEST-SPEC.md §10–§11, VERIFICATION-SPEC.md §38, §41.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Optional, Sequence

from imprint.core.exceptions import ValidationError
from imprint.utils.paths import default_exclusions, reject_symlinks


# Resource limits per VERIFICATION-SPEC.md §38.
MAX_FILE_COUNT = 100_000
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB.
MAX_TOTAL_SIZE = 2 * 1024 * 1024 * 1024  # 2 GB.


def scan_project(
    root: Path,
    exclusions: Optional[Sequence[str]] = None,
    follow_symlinks: bool = False,
    max_files: int = MAX_FILE_COUNT,
) -> list[Path]:
    """Recursively scan *root* for project files, respecting exclusions.

    Returns sorted list of file paths relative to root.
    """
    if exclusions is None:
        exclusions = default_exclusions()

    files: list[Path] = []
    total_size = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue

        # Symlink policy (default REJECT per VERIFICATION-SPEC.md §41).
        if not follow_symlinks and path.is_symlink():
            continue

        # Check exclusions using canonical POSIX separators across platforms.
        rel = path.relative_to(root)
        rel_str = rel.as_posix()
        if _is_excluded(rel_str, exclusions):
            continue

        # Resource limits.
        try:
            size = path.stat().st_size
        except OSError:
            continue

        if size > MAX_FILE_SIZE:
            continue

        total_size += size
        if total_size > MAX_TOTAL_SIZE:
            break

        files.append(rel)

        if len(files) >= max_files:
            break

    return files


def _is_excluded(rel_path: str, exclusions: Sequence[str]) -> bool:
    """Check if *rel_path* matches any exclusion pattern."""
    parts = rel_path.split("/")
    for pattern in exclusions:
        # Check if any path component matches directory patterns.
        clean = pattern.rstrip("/")
        if clean in parts:
            return True
        # Glob match on full path.
        if fnmatch.fnmatch(rel_path, pattern):
            return True
        # Glob match on basename.
        if fnmatch.fnmatch(parts[-1], pattern):
            return True
    return False


def discover_imprint_dir(root: Path) -> Optional[Path]:
    """Find the .imprint/ directory inside a project."""
    imprint_dir = root / ".imprint"
    return imprint_dir if imprint_dir.is_dir() else None
