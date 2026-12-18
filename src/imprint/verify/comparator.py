"""IMPRINT-1 artifact comparator.

Source: VERIFICATION-SPEC.md §9, §41.
Pipeline: discover file → resolve logical artifact → apply representation rules
→ compute digest → compare manifest.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from imprint.crypto.hashing import hash_file
from .report import IntegrityStatus, IntegritySummary


@dataclass
class ArtifactComparison:
    """Comparison result for an individual artifact."""

    path: str
    status: IntegrityStatus
    expected_digest: Optional[str] = None
    actual_digest: Optional[str] = None
    artifact_id: Optional[str] = None
    version_id: Optional[str] = None
    error: Optional[str] = None


def compare_artifacts(
    project_root: Path,
    manifest_artifacts: list[dict[str, Any]],
    scanned_files: Optional[list[Path]] = None,
) -> tuple[list[ArtifactComparison], IntegritySummary]:
    """Compare on-disk files against manifest artifact bindings.

    Returns individual comparison results and an aggregated IntegritySummary.
    """
    from .scanner import scan_project

    if scanned_files is None:
        scanned_paths = scan_project(project_root)
    else:
        scanned_paths = scanned_files

    # Map manifest artifacts by path
    manifest_by_path: dict[str, dict[str, Any]] = {}
    for art in manifest_artifacts:
        p = art.get("path", "")
        # Normalize relative path
        norm_p = Path(p).as_posix()
        manifest_by_path[norm_p] = art

    # Scanned relative paths
    on_disk_set = {p.as_posix(): p for p in scanned_paths}

    comparisons: list[ArtifactComparison] = []
    matching = 0
    modified = 0
    missing = 0
    extra = 0

    # 1. Check all expected artifacts from manifest
    for rel_path_str, art in manifest_by_path.items():
        artifact_id = art.get("artifact_id")
        version_id = art.get("version_id")
        digest_info = art.get("digest", {})
        expected_digest = digest_info.get("value") if isinstance(digest_info, dict) else art.get("content_digest")

        disk_path = project_root / rel_path_str
        if not disk_path.exists() or not disk_path.is_file():
            comparisons.append(
                ArtifactComparison(
                    path=rel_path_str,
                    status=IntegrityStatus.MISSING,
                    expected_digest=expected_digest,
                    artifact_id=artifact_id,
                    version_id=version_id,
                )
            )
            missing += 1
            continue

        try:
            actual_digest = hash_file(disk_path)
        except Exception as exc:
            comparisons.append(
                ArtifactComparison(
                    path=rel_path_str,
                    status=IntegrityStatus.UNSUPPORTED,
                    expected_digest=expected_digest,
                    artifact_id=artifact_id,
                    version_id=version_id,
                    error=str(exc),
                )
            )
            modified += 1
            continue

        if actual_digest == expected_digest:
            comparisons.append(
                ArtifactComparison(
                    path=rel_path_str,
                    status=IntegrityStatus.MATCH,
                    expected_digest=expected_digest,
                    actual_digest=actual_digest,
                    artifact_id=artifact_id,
                    version_id=version_id,
                )
            )
            matching += 1
        else:
            comparisons.append(
                ArtifactComparison(
                    path=rel_path_str,
                    status=IntegrityStatus.MISMATCH,
                    expected_digest=expected_digest,
                    actual_digest=actual_digest,
                    artifact_id=artifact_id,
                    version_id=version_id,
                )
            )
            modified += 1

    # 2. Check for extra unmanifested files
    for rel_path_str in on_disk_set:
        if rel_path_str not in manifest_by_path and not rel_path_str.startswith(".imprint"):
            disk_path = project_root / rel_path_str
            try:
                actual_digest = hash_file(disk_path)
            except Exception:
                actual_digest = None
            comparisons.append(
                ArtifactComparison(
                    path=rel_path_str,
                    status=IntegrityStatus.EXTRA,
                    actual_digest=actual_digest,
                )
            )
            extra += 1

    expected_total = len(manifest_by_path)
    checked_total = matching + modified

    if modified > 0 or missing > 0:
        overall_status = IntegrityStatus.MISMATCH
    elif extra > 0:
        overall_status = IntegrityStatus.EXTRA
    else:
        overall_status = IntegrityStatus.MATCH

    summary = IntegritySummary(
        status=overall_status,
        expected=expected_total,
        checked=checked_total,
        matching=matching,
        modified=modified,
        missing=missing,
        extra=extra,
    )

    return comparisons, summary
