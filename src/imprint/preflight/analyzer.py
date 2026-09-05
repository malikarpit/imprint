"""IMPRINT-1 preflight analyzer.

Source: PREFLIGHT-SPEC.md §3–§7, DIAGNOSTICS-SPEC.md §4.
Executes non-mutating project analysis and generates PreflightReport.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, Sequence

from imprint.diagnostics.classifier import FileClassifier
from imprint.diagnostics.models import (
    DiagnosticOwner,
    FileDiagnosticRecord,
    FileDisposition,
    PreflightReport,
)
from imprint.languages.registry import LanguageRegistry, get_registry
from imprint.utils.paths import default_exclusions


class PreflightAnalyzer:
    """Non-mutating project discovery and preflight analyzer."""

    def __init__(
        self,
        project_root: Path,
        exclusions: Optional[Sequence[str]] = None,
        registry: Optional[LanguageRegistry] = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.exclusions = list(exclusions) if exclusions is not None else list(default_exclusions())
        self.registry = registry or get_registry()
        self.classifier = FileClassifier(
            project_root=self.project_root,
            exclusions=self.exclusions,
            registry=self.registry,
        )

    def analyze(self, max_files: int = 100_000) -> PreflightReport:
        """Analyze project files and return a complete PreflightReport."""
        project_name = self.project_root.name or "project"
        timestamp = datetime.now(timezone.utc).isoformat()

        diagnostics: list[FileDiagnosticRecord] = []
        counts = {
            "total": 0,
            "eligible": 0,
            "imprinted": 0,
            "metadata_only": 0,
            "excluded": 0,
            "unsupported": 0,
            "unprocessable": 0,
            "ambiguous": 0,
        }
        lang_stats: dict[str, dict[str, Any]] = {}
        warnings: list[dict[str, str]] = []

        # Discover all filesystem entries (including symlinks and excluded dirs)
        # To avoid descending into huge excluded directories like .git or node_modules unnecessarily,
        # we check top-level path exclusion during walk.
        discovered_paths: list[Path] = []
        for root_dir, dirnames, filenames in os_walk_with_exclusions(self.project_root, self.exclusions):
            for fname in filenames:
                file_path = Path(root_dir) / fname
                discovered_paths.append(file_path)
                if len(discovered_paths) >= max_files:
                    break
            if len(discovered_paths) >= max_files:
                break

        # Also add any files explicitly excluded at top level (e.g. .git/...) if encountered
        for p in discovered_paths:
            record = self.classifier.classify(p)
            diagnostics.append(record)
            counts["total"] += 1

            disp = record.disposition
            if disp == FileDisposition.POLICY_EXCLUDED:
                counts["excluded"] += 1
            elif disp == FileDisposition.IMPRINTED:
                counts["imprinted"] += 1
                counts["eligible"] += 1
            elif disp == FileDisposition.METADATA_ONLY:
                counts["metadata_only"] += 1
            elif disp == FileDisposition.UNSUPPORTED:
                counts["unsupported"] += 1
            elif disp == FileDisposition.UNPROCESSABLE:
                counts["unprocessable"] += 1
                if record.language_id:
                    counts["eligible"] += 1
            elif disp == FileDisposition.AMBIGUOUS:
                counts["ambiguous"] += 1

            # Language breakdown
            if record.language_id:
                lang = record.language_id
                if lang not in lang_stats:
                    is_supported = self.registry.get_by_id(lang) is not None
                    lang_stats[lang] = {
                        "count": 0,
                        "supported": is_supported,
                        "files": [],
                    }
                lang_stats[lang]["count"] += 1
                if len(lang_stats[lang]["files"]) < 5:
                    lang_stats[lang]["files"].append(record.path)

            # Warnings for non-clean dispositions
            if disp in (FileDisposition.UNPROCESSABLE, FileDisposition.AMBIGUOUS) or (
                disp == FileDisposition.UNSUPPORTED and record.owner != DiagnosticOwner.POLICY
            ):
                warnings.append({
                    "path": record.path,
                    "owner": record.owner.value,
                    "reason": record.reason_code.value if record.reason_code else "UNKNOWN",
                    "message": record.message or "Warning during preflight scan.",
                })

        # Calculate coverage metrics
        total = counts["total"]
        eligible = counts["eligible"]
        imprinted = counts["imprinted"]
        meta = counts["metadata_only"]
        excluded = counts["excluded"]
        non_excluded = total - excluded

        discovery_cov = (imprinted + meta) / total if total > 0 else 1.0
        eligible_cov = imprinted / eligible if eligible > 0 else 1.0
        full_cov = (imprinted + meta) / non_excluded if non_excluded > 0 else 1.0

        # Compatibility status
        if counts["unprocessable"] > 0:
            status = "incompatible"
        elif counts["unsupported"] > 0:
            status = "partially_compatible"
        else:
            status = "fully_compatible"

        return PreflightReport(
            project_root=str(self.project_root),
            project_name=project_name,
            timestamp=timestamp,
            total_discovered=total,
            eligible_count=eligible,
            imprinted_count=imprinted,
            metadata_only_count=meta,
            excluded_count=excluded,
            unsupported_count=counts["unsupported"],
            unprocessable_count=counts["unprocessable"],
            ambiguous_count=counts["ambiguous"],
            discovery_coverage=discovery_cov,
            eligible_coverage=eligible_cov,
            full_coverage=full_cov,
            language_breakdown=lang_stats,
            diagnostics=diagnostics,
            warnings=warnings,
            compatibility_status=status,
        )


def os_walk_with_exclusions(root: Path, exclusions: Sequence[str]):
    """Walk filesystem while pruning deeply excluded directories, but yielding their presence."""
    import os
    for dirpath, dirnames, filenames in os.walk(str(root)):
        rel_dir = os.path.relpath(dirpath, str(root))
        if rel_dir == ".":
            rel_dir = ""
        else:
            rel_dir = rel_dir.replace("\\", "/") + "/"

        # Check if dir is excluded to avoid recursing deeply into giant folders
        pruned = []
        for d in list(dirnames):
            d_rel = (rel_dir + d + "/").lstrip("/")
            for pat in exclusions:
                clean = pat.rstrip("/")
                if d == clean or d_rel.startswith(pat) or pat.strip("/") == d:
                    pruned.append(d)
                    break
        for p in pruned:
            dirnames.remove(p)

        yield dirpath, dirnames, filenames
