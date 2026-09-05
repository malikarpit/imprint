"""IMPRINT-1 M1 visible marker implementation.

Source: MARKER-SPEC.md §4, MARKER-PLACEMENT.md §2.
Handles visible human-readable attribution in README, LICENSE, and documentation.
"""

from __future__ import annotations

import re
from typing import Optional

from .rules import MarkerInstance, MarkerLevel, MarkerStatus

_VISIBLE_SECTION_RE = re.compile(
    r"(?:##?\s*(?:Attribution|Authors?|Identity|IMPRINT|Provenance)[\s\S]*?)(?:##|\Z)",
    re.IGNORECASE,
)

_IMPRINT_VISIBLE_RE = re.compile(
    r"(?:Signed|Authored|Maintained|Verified)\s+with\s+IMPRINT(?:\s+\[(?P<id>[^\]]+)\]|\s*:\s*(?P<id2>IMPRINT-[A-Za-z0-9_-]+))?",
    re.IGNORECASE,
)


def extract_visible_markers(content: str, file_path: str) -> list[MarkerInstance]:
    """Extract M1 visible attribution markers from documentation or README files."""
    markers: list[MarkerInstance] = []

    for i, line in enumerate(content.splitlines(), start=1):
        for match in _IMPRINT_VISIBLE_RE.finditer(line):
            marker_id = match.group("id") or match.group("id2") or "M1-VISIBLE"
            markers.append(
                MarkerInstance(
                    marker_id=marker_id,
                    level=MarkerLevel.M1_VISIBLE,
                    content=match.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    status=MarkerStatus.PRESENT,
                )
            )

    return markers


def format_readme_attribution(
    identity_id: str,
    project_id: str,
    persona_name: Optional[str] = None,
) -> str:
    """Format standard human-readable attribution snippet for README.md."""
    author_str = f"{persona_name} " if persona_name else ""
    return (
        f"\n## Attribution\n\n"
        f"This project is authored by {author_str}and tracked with IMPRINT.\n"
        f"- **Identity:** `{identity_id}`\n"
        f"- **Project:** `{project_id}`\n"
    )
