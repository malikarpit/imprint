"""IMPRINT-1 scan command implementation.

Source: CLI-SPEC.md §12.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from imprint.markers.engine import extract_markers
from imprint.verify.scanner import scan_project


def run_scan(target_path: Path, deep: bool = False) -> dict[str, Any]:
    """Scan target path for IMPRINT evidence without modifying state."""
    files = scan_project(target_path)
    total_markers = 0
    scanned_files = 0

    marker_findings: list[dict[str, Any]] = []

    for rel_path in files:
        file_path = target_path / rel_path
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            rel_posix = rel_path.as_posix()
            markers = extract_markers(content, rel_posix)
            if markers:
                total_markers += len(markers)
                marker_findings.append({
                    "path": rel_posix,
                    "marker_count": len(markers),
                    "markers": [m.content for m in markers],
                })
            scanned_files += 1
        except Exception:
            continue

    has_imprint_dir = (target_path / ".imprint").exists()

    return {
        "status": "scanned",
        "has_imprint_dir": has_imprint_dir,
        "scanned_files": scanned_files,
        "total_markers": total_markers,
        "marker_findings": marker_findings,
    }
