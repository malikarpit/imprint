"""IMPRINT-1 diagnostic and file disposition models.

Source: DIAGNOSTICS-SPEC.md §4–§7; PREFLIGHT-SPEC.md §3.
Enforces the zero-silent-omissions rule and explicit failure ownership taxonomy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, IntEnum, StrEnum
from typing import Any, Optional

from .reason_codes import ReasonCode


class FileDisposition(StrEnum):
    """Explicit disposition assigned to every discovered file in a project tree."""

    IMPRINTED = "imprinted"  # Fully language-aware, fingerprinted, markers, digest bound
    METADATA_ONLY = "metadata_only"  # Data/config/docs covered by digest/metadata format
    POLICY_EXCLUDED = "policy_excluded"  # Deliberately skipped by policy (.git, dist, .venv, etc.)
    UNSUPPORTED = "unsupported"  # Format or language not supported (e.g. unknown extension, binary)
    UNPROCESSABLE = "unprocessable"  # Understood format but failed processing (syntax error, encoding)
    AMBIGUOUS = "ambiguous"  # File type/language cannot be determined reliably


class DiagnosticOwner(StrEnum):
    """Identifies the root-cause owner for diagnostics and failures."""

    PROJECT = "project"  # Issue caused by project contents (syntax error, corrupt file)
    IMPRINT = "imprint"  # Potential IMPRINT bug (registered adapter crashed unexpectedly)
    COMPATIBILITY = "compatibility"  # Both sides valid, but version/syntax subset not yet supported
    POLICY = "policy"  # Normal deliberate exclusion configured by project policy


class CapabilityLevel(IntEnum):
    """Hierarchical capability tier achieved for a file."""

    LEVEL_0_UNRECOGNIZED = 0
    LEVEL_1_DISCOVERED = 1
    LEVEL_2_METADATA_COVERED = 2
    LEVEL_3_DIGEST_COVERED = 3
    LEVEL_4_LANGUAGE_AWARE = 4
    LEVEL_5_FULL_IMPRINT = 5


@dataclass
class FileDiagnosticRecord:
    """Diagnostic and capability record for an individual file."""

    path: str
    disposition: FileDisposition
    owner: DiagnosticOwner
    capability_level: CapabilityLevel
    language_id: Optional[str] = None
    adapter_id: Optional[str] = None
    file_type: str = "unknown"
    size_bytes: int = 0
    reason_code: Optional[ReasonCode] = None
    message: Optional[str] = None
    recommendation: Optional[str] = None
    details: dict[str, Any] = field(default_factory=dict)

    @property
    def effective_recommendation(self) -> str:
        if self.recommendation:
            return self.recommendation
        if self.reason_code == ReasonCode.BINARY_UNSUPPORTED:
            return "Binary file is tracked by raw digest; AST analysis is not applicable."
        elif self.reason_code == ReasonCode.UNSUPPORTED_EXTENSION:
            return "File format is tracked by raw digest; install a custom adapter if AST analysis is desired."
        elif self.disposition == FileDisposition.UNSUPPORTED:
            return f"Install an adapter for '{self.language_id or 'this language'}' or track via raw digest."
        elif self.reason_code == ReasonCode.PARSER_ERROR:
            return "Fix source syntax error in affected file."
        elif self.reason_code in (ReasonCode.PARSER_CRASH, ReasonCode.ADAPTER_CRASH):
            return "File an IMPRINT issue with logs for the adapter crash."
        elif self.disposition == FileDisposition.AMBIGUOUS:
            return "Add a recognized file extension or standard language header/shebang."
        elif self.disposition == FileDisposition.POLICY_EXCLUDED:
            return "Review exclusion patterns if this file should be imprinted."
        return "No action required."

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "disposition": self.disposition.value,
            "owner": self.owner.value,
            "capability_level": int(self.capability_level),
            "language_id": self.language_id,
            "adapter_id": self.adapter_id,
            "file_type": self.file_type,
            "size_bytes": self.size_bytes,
            "reason_code": self.reason_code.value if self.reason_code else None,
            "message": self.message,
            "recommendation": self.effective_recommendation,
            "details": self.details,
        }


@dataclass
class PreflightReport:
    """Comprehensive, non-mutating project preflight and capability report."""

    project_root: str
    project_name: str
    timestamp: str
    total_discovered: int
    eligible_count: int
    imprinted_count: int
    metadata_only_count: int
    excluded_count: int
    unsupported_count: int
    unprocessable_count: int
    ambiguous_count: int
    discovery_coverage: float
    eligible_coverage: float
    full_coverage: float
    language_breakdown: dict[str, dict[str, Any]]
    diagnostics: list[FileDiagnosticRecord]
    warnings: list[dict[str, str]]
    compatibility_status: str  # fully_compatible, partially_compatible, incompatible

    def to_dict(self) -> dict[str, Any]:
        return {
            "object_type": "imprint_preflight_report",
            "schema_version": "1",
            "project_root": self.project_root,
            "project_name": self.project_name,
            "timestamp": self.timestamp,
            "summary": {
                "total_discovered": self.total_discovered,
                "eligible_count": self.eligible_count,
                "imprinted_count": self.imprinted_count,
                "metadata_only_count": self.metadata_only_count,
                "excluded_count": self.excluded_count,
                "unsupported_count": self.unsupported_count,
                "unprocessable_count": self.unprocessable_count,
                "ambiguous_count": self.ambiguous_count,
            },
            "coverage": {
                "discovery_coverage": self.discovery_coverage,
                "eligible_coverage": self.eligible_coverage,
                "full_coverage": self.full_coverage,
            },
            "compatibility_status": self.compatibility_status,
            "language_breakdown": self.language_breakdown,
            "warnings": self.warnings,
            "diagnostics": [d.to_dict() for d in self.diagnostics],
        }

    def to_human_report(self) -> str:
        lines = [
            "IMPRINT PREFLIGHT & COMPATIBILITY REPORT",
            "═" * 48,
            f"Project:      {self.project_name}",
            f"Location:     {self.project_root}",
            f"Status:       {self.compatibility_status.upper()}",
            "",
            "DISCOVERY & COVERAGE",
            "─" * 48,
            f"Total files discovered:     {self.total_discovered}",
            f"Eligible for imprint:       {self.eligible_count}",
            f"Fully imprinted:            {self.imprinted_count}",
            f"Metadata-covered:           {self.metadata_only_count}",
            f"Policy excluded:            {self.excluded_count}",
            f"Unsupported:                {self.unsupported_count}",
            f"Unprocessable:              {self.unprocessable_count}",
            f"Ambiguous:                  {self.ambiguous_count}",
            "",
            f"Discovery Coverage:         {self.discovery_coverage:.1%}",
            f"Eligible Coverage:          {self.eligible_coverage:.1%}",
            f"Full Project Coverage:      {self.full_coverage:.1%}",
            "",
            "LANGUAGE BREAKDOWN",
            "─" * 48,
        ]
        if self.language_breakdown:
            for lang, stats in sorted(self.language_breakdown.items()):
                status_icon = "✓" if stats.get("supported", False) else "✗ (no adapter)"
                lines.append(f"  {lang:<14} {stats.get('count', 0):>3} files   {status_icon}")
        else:
            lines.append("  No recognized source languages found.")

        if self.warnings:
            lines.extend(["", "WARNINGS & DIAGNOSTICS", "─" * 48])
            for w in self.warnings[:15]:
                owner = w.get("owner", "info").upper()
                lines.append(f"  [{owner}] {w.get('path', '')}: {w.get('message', '')}")
            if len(self.warnings) > 15:
                lines.append(f"  ... and {len(self.warnings) - 15} more warnings (run with --json).")

        return "\n".join(lines)


@dataclass
class DoctorReport:
    """Holistic project health diagnosis with automated bug suspicion analysis."""

    preflight: PreflightReport
    imprint_bugs_suspected: int
    project_issues: int
    compatibility_issues: int
    policy_exclusions: int
    root_cause_analysis: list[str]
    recommendations: list[str]
    health_status: str  # HEALTHY, PROJECT_ACTION_REQUIRED, COMPATIBILITY_GAP, IMPRINT_BUG_SUSPECTED

    @property
    def compatibility_gaps(self) -> int:
        return self.compatibility_issues

    @property
    def unsupported_files(self) -> int:
        return self.preflight.unsupported_count

    def to_dict(self) -> dict[str, Any]:
        non_imprinted = [
            {
                "path": d.path,
                "disposition": d.disposition.value,
                "reason_code": d.reason_code.value,
                "owner": d.owner.value,
                "message": d.message,
                "recommendation": d.effective_recommendation,
            }
            for d in self.preflight.diagnostics
            if d.disposition != FileDisposition.IMPRINTED
        ]
        return {
            "object_type": "imprint_doctor_report",
            "schema_version": "1",
            "health_status": self.health_status,
            "triage": {
                "imprint_bugs_suspected": self.imprint_bugs_suspected,
                "project_issues": self.project_issues,
                "compatibility_issues": self.compatibility_issues,
                "policy_exclusions": self.policy_exclusions,
            },
            "root_cause_analysis": self.root_cause_analysis,
            "recommendations": self.recommendations,
            "non_imprinted_files": non_imprinted,
            "preflight": self.preflight.to_dict(),
        }

    def to_human_report(self) -> str:
        lines = [
            "IMPRINT PROJECT DOCTOR",
            "═" * 48,
            f"Project:        {self.preflight.project_name}",
            f"Health Status:  {self.health_status}",
            "",
            "TRIAGE SUMMARY",
            "─" * 48,
            f"Project Issues:              {self.project_issues}",
            f"Compatibility Gaps:          {self.compatibility_issues}",
            f"Unsupported Files:           {self.preflight.unsupported_count}",
            f"Policy Exclusions:           {self.policy_exclusions}",
            f"IMPRINT Bugs Suspected:      {self.imprint_bugs_suspected}",
            "",
            "COVERAGE",
            "─" * 48,
            f"Eligible Coverage:           {self.preflight.eligible_coverage:.1%}",
            f"Fully Imprinted:             {self.preflight.imprinted_count}/{self.preflight.eligible_count}",
            "",
        ]

        # Detailed itemized explanation for non-imprinted files (excluding routine metadata unless flagged)
        diagnosed_files = [
            d for d in self.preflight.diagnostics
            if d.disposition in (
                FileDisposition.UNPROCESSABLE,
                FileDisposition.UNSUPPORTED,
                FileDisposition.AMBIGUOUS,
                FileDisposition.POLICY_EXCLUDED,
            ) or d.owner in (DiagnosticOwner.IMPRINT, DiagnosticOwner.COMPATIBILITY)
        ]

        if diagnosed_files:
            lines.extend(["DIAGNOSED & NON-IMPRINTED FILES", "─" * 48])
            for d in diagnosed_files[:20]:
                lines.append(f"  • {d.path}")
                lines.append(f"    Disposition:    {d.disposition.value.upper()}")
                lines.append(f"    Reason Code:    {d.reason_code.value.upper()}")
                lines.append(f"    Owner:          {d.owner.value.upper()}")
                lines.append(f"    Message:        {d.message}")
                if d.effective_recommendation:
                    lines.append(f"    Recommendation: {d.effective_recommendation}")
                lines.append("")
            if len(diagnosed_files) > 20:
                lines.append(f"  ... and {len(diagnosed_files) - 20} additional diagnosed files (run with --json).")
                lines.append("")

        if self.root_cause_analysis:
            lines.extend(["DIAGNOSTIC ANALYSIS", "─" * 48])
            for item in self.root_cause_analysis:
                lines.append(f"• {item}")
            lines.append("")

        if self.recommendations:
            lines.extend(["RECOMMENDED ACTIONS", "─" * 48])
            for rec in self.recommendations:
                lines.append(f"→ {rec}")
            lines.append("")

        if self.imprint_bugs_suspected == 0:
            lines.append("Conclusion: IMPRINT engine is healthy and operating within specifications.")
        else:
            lines.append("Attention: Anomalous behavior observed in IMPRINT adapter. Check logs.")

        return "\n".join(lines)
