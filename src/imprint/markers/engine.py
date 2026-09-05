"""IMPRINT-1 marker engine — injection, extraction, and validation.

Source: MARKER-SPEC.md §2 — malformed markers never cause crashes.
"""

from __future__ import annotations

import re
from typing import Optional, Sequence

from imprint.core.exceptions import ValidationError
from imprint.utils.logging import get_logger
from .rules import MarkerInstance, MarkerLevel, MarkerStatus

_log = get_logger("markers.engine")

# Regex to find IMPRINT marker comments in source files.
_MARKER_PATTERN = re.compile(
    r"(?:IMPRINT|imprint)[\s:_-]+(?:identity|project|artifact|marker)"
    r"[\s:=]+([A-Za-z0-9_-]+)",
    re.IGNORECASE,
)

# Regex for metadata markers (JSON/TOML/YAML fields).
_METADATA_PATTERN = re.compile(
    r'"?imprint[_-]?(?:id|identity|project)"?\s*[:=]\s*"?([^"\s,}]+)"?',
    re.IGNORECASE,
)


def extract_markers(
    content: str,
    file_path: str,
) -> list[MarkerInstance]:
    """Extract all recognisable IMPRINT markers from *content*.

    Safe failure: malformed markers are logged but never raise exceptions
    (MARKER-SPEC.md §2).
    """
    markers: list[MarkerInstance] = []

    for i, line in enumerate(content.splitlines(), start=1):
        for m in _MARKER_PATTERN.finditer(line):
            try:
                markers.append(MarkerInstance(
                    marker_id=m.group(1),
                    level=MarkerLevel.M3_STRUCTURAL,
                    content=m.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    column=m.start() + 1,
                    carrier="comment",
                ))
            except Exception:
                _log.debug("Skipping malformed marker at %s:%d", file_path, i)

        for m in _METADATA_PATTERN.finditer(line):
            try:
                markers.append(MarkerInstance(
                    marker_id=m.group(1),
                    level=MarkerLevel.M2_METADATA,
                    content=m.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    column=m.start() + 1,
                    carrier="metadata",
                ))
            except Exception:
                _log.debug("Skipping malformed metadata marker at %s:%d", file_path, i)

    # M1 Visible markers (documentation, readmes, text)
    try:
        from .visible import extract_visible_markers
        markers.extend(extract_visible_markers(content, file_path))
    except Exception:
        pass

    return markers


def inject_header_marker(
    content: str,
    identity_id: str,
    project_id: str,
    comment_prefix: str = "#",
) -> str:
    """Inject an M3 structural header marker at the top of a source file.

    If a marker already exists, no change is made.
    Preserves shebang (#!...) on line 1 if present.
    """
    marker_line = (
        f"{comment_prefix} IMPRINT-identity: {identity_id}  "
        f"IMPRINT-project: {project_id}"
    )
    # Check if already present.
    if identity_id in content and project_id in content:
        return content

    if content.startswith("#!"):
        parts = content.split("\n", 1)
        shebang = parts[0]
        rest = parts[1] if len(parts) > 1 else ""
        return f"{shebang}\n{marker_line}\n{rest}"
    return marker_line + "\n" + content


def validate_markers(
    markers: Sequence[MarkerInstance],
    expected_identity: Optional[str] = None,
    expected_project: Optional[str] = None,
) -> MarkerStatus:
    """Validate extracted markers against expected identity/project.

    Returns the aggregate marker status per VERIFICATION-SPEC.md §21.
    """
    if not markers:
        return MarkerStatus.ABSENT

    found_identity = False
    found_project = False
    has_conflict = False

    for m in markers:
        if expected_identity and expected_identity in m.content:
            found_identity = True
        if expected_project and expected_project in m.content:
            found_project = True
        # Check for conflicting markers (different identity).
        if expected_identity and m.marker_id and m.marker_id != expected_identity:
            if "identity" in m.content.lower():
                has_conflict = True

    if has_conflict:
        return MarkerStatus.CONFLICTING
    if found_identity and found_project:
        return MarkerStatus.PRESENT
    if found_identity or found_project:
        return MarkerStatus.PARTIAL
    return MarkerStatus.PRESENT  # Markers exist, just no expected refs to check.


def strip_markers(content: str) -> str:
    """Remove IMPRINT markers from *content* for canonicalization purposes."""
    lines = content.splitlines(keepends=True)
    stripped = []
    for line in lines:
        if not _MARKER_PATTERN.search(line):
            stripped.append(line)
    return "".join(stripped)
