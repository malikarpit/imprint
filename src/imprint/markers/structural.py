"""IMPRINT-1 M3 structural marker implementation.

Source: MARKER-SPEC.md §6, MARKER-PLACEMENT.md §4.
Handles AST-safe code-level markers (doc comments, function annotations, header directives).
"""

from __future__ import annotations

import re
from typing import Optional

from .rules import MarkerInstance, MarkerLevel, MarkerStatus

_STRUCTURAL_ANNOTATION_RE = re.compile(
    r"@imprint\((?:id=)?['\"](?P<id>[^'\"]+)['\"](?:,\s*project=['\"](?P<proj>[^'\"]+)['\"])?\)",
    re.IGNORECASE,
)


def extract_structural_markers(content: str, file_path: str) -> list[MarkerInstance]:
    """Extract M3 structural markers such as annotations or code constructs."""
    markers: list[MarkerInstance] = []

    for i, line in enumerate(content.splitlines(), start=1):
        for match in _STRUCTURAL_ANNOTATION_RE.finditer(line):
            marker_id = match.group("id")
            markers.append(
                MarkerInstance(
                    marker_id=marker_id,
                    level=MarkerLevel.M3_STRUCTURAL,
                    content=match.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    status=MarkerStatus.PRESENT,
                    identity_ref=marker_id,
                    project_ref=match.group("proj"),
                )
            )

    return markers
