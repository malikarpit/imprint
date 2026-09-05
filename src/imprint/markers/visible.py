"""IMPRINT-1 M1 visible marker implementation.

Source: MARKER-SPEC.md §4, MARKER-PLACEMENT.md §2.
Handles visible human-readable attribution in README, LICENSE, and documentation.
"""

from __future__ import annotations

import re
from typing import Optional

from .rules import MarkerInstance, MarkerLevel, MarkerStatus

_VISIBLE_SECTION_RE = re.compile(
    r"(?m)^##?\s*(?:Attribution|Authors?|Identity|IMPRINT|Provenance)\b[\s\S]*?(?=^##?|\Z)",
    re.IGNORECASE,
)

_IMPRINT_VISIBLE_RE = re.compile(
    r"(?:Signed|Authored|Maintained|Verified|Tracked)\s+with\s+IMPRINT(?:\s+\[(?P<id>[^\]]+)\]|\s*:\s*(?P<id2>IMPRINT-[A-Za-z0-9_-]+))?",
    re.IGNORECASE,
)

_IMPRINT_BADGE_RE = re.compile(
    r"\[!\[(?P<alt>[^\]]*IMPRINT[^\]]*)\]\((?P<badge_url>[^\)]+)\)\]\((?P<link_url>[^\)]+)\)",
    re.IGNORECASE,
)

_IMPRINT_KV_RE = re.compile(
    r"-\s*\*\*(?:Identity|Project|Marker|Artifact):\*\*\s*[`\"]?([A-Za-z0-9_-]+)[`\"]?",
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
                    carrier="visible_text",
                )
            )

        for match in _IMPRINT_BADGE_RE.finditer(line):
            markers.append(
                MarkerInstance(
                    marker_id="M1-BADGE",
                    level=MarkerLevel.M1_VISIBLE,
                    content=match.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    status=MarkerStatus.PRESENT,
                    carrier="badge",
                )
            )

        for match in _IMPRINT_KV_RE.finditer(line):
            marker_id = match.group(1)
            markers.append(
                MarkerInstance(
                    marker_id=marker_id,
                    level=MarkerLevel.M1_VISIBLE,
                    content=match.group(0),
                    file_path=file_path,
                    line_start=i,
                    line_end=i,
                    status=MarkerStatus.PRESENT,
                    carrier="metadata_list",
                )
            )

    return markers


def format_readme_badge(project_id: str) -> str:
    """Format standard markdown badge for README.md."""
    return f"[![IMPRINT](https://img.shields.io/badge/IMPRINT-signed-blue.svg)](#attribution)"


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


def inject_readme_attribution(
    content: str,
    identity_id: str,
    project_id: str,
    persona_name: Optional[str] = None,
) -> str:
    """Inject or update badge and attribution block into README markdown content."""
    if identity_id in content and project_id in content:
        return content

    badge = format_readme_badge(project_id)
    snippet = format_readme_attribution(identity_id, project_id, persona_name)

    # Check if badge is already present
    if not _IMPRINT_BADGE_RE.search(content):
        lines = content.splitlines()
        badge_inserted = False
        new_lines = []
        for line in lines:
            if not badge_inserted and ("[![" in line or "badge" in line.lower()):
                new_lines.append(f"{line} {badge}")
                badge_inserted = True
            else:
                new_lines.append(line)
        if not badge_inserted:
            if new_lines and new_lines[0].startswith("#"):
                new_lines.insert(1, f"\n{badge}\n")
            else:
                new_lines.insert(0, f"{badge}\n")
        content = "\n".join(new_lines)

    # Check if an Attribution section already exists
    if _VISIBLE_SECTION_RE.search(content):
        content = _VISIBLE_SECTION_RE.sub(snippet.lstrip() + "\n", content)
    else:
        content = content.rstrip() + "\n" + snippet

    return content

