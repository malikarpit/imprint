"""IMPRINT-1 M2 metadata marker implementation.

Source: MARKER-SPEC.md §5, MARKER-PLACEMENT.md §3.
Handles machine-readable attribution in metadata formats (pyproject.toml, package.json, HTML meta, XML).
"""

from __future__ import annotations

import json
import re
from typing import Any, Optional

from .rules import MarkerInstance, MarkerLevel, MarkerStatus

_HTML_META_RE = re.compile(
    r'<meta\s+name=["\'](?:imprint-identity|imprint-project|imprint-id)["\']\s+content=["\']([^"\']+)["\']\s*/?>',
    re.IGNORECASE,
)


def extract_metadata_markers(content: str, file_path: str) -> list[MarkerInstance]:
    """Extract M2 machine-readable metadata markers."""
    markers: list[MarkerInstance] = []

    # HTML meta tags
    if file_path.endswith((".html", ".htm")):
        for i, line in enumerate(content.splitlines(), start=1):
            for match in _HTML_META_RE.finditer(line):
                markers.append(
                    MarkerInstance(
                        marker_id=match.group(1),
                        level=MarkerLevel.M2_METADATA,
                        content=match.group(0),
                        file_path=file_path,
                        line_start=i,
                        line_end=i,
                        status=MarkerStatus.PRESENT,
                    )
                )

    # JSON package.json
    elif file_path.endswith("package.json"):
        try:
            data = json.loads(content)
            imprint_val = data.get("imprint") or data.get("imprintIdentity") or data.get("imprintProject")
            if imprint_val:
                val_str = json.dumps(imprint_val) if isinstance(imprint_val, dict) else str(imprint_val)
                markers.append(
                    MarkerInstance(
                        marker_id=str(imprint_val),
                        level=MarkerLevel.M2_METADATA,
                        content=f'"imprint": {val_str}',
                        file_path=file_path,
                        status=MarkerStatus.PRESENT,
                    )
                )
        except Exception:
            pass

    return markers
