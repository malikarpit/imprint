"""IMPRINT-1 verification report model.

Source: verification-result.schema.json, VERIFICATION-SPEC.md §47.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class OverallState(str, Enum):
    FULLY_VERIFIED = "fully_verified"
    CRYPTOGRAPHICALLY_VERIFIED = "cryptographically_verified"
    PARTIALLY_VERIFIED = "partially_verified"
    EVIDENCE_PRESENT = "evidence_present"
    MODIFIED = "modified"
    INVALID = "invalid"
    INCONCLUSIVE = "inconclusive"
    UNSUPPORTED = "unsupported"


class IntegrityStatus(str, Enum):
    MATCH = "match"
    MISMATCH = "mismatch"
    MISSING = "missing"
    EXTRA = "extra"
    UNSUPPORTED = "unsupported"
    SKIPPED_BY_POLICY = "skipped_by_policy"


class VerificationScope(str, Enum):
    FILE = "file"
    ARTIFACT = "artifact"
    PROJECT = "project"
    RELEASE = "release"
    BUILD = "build"
    MANIFEST = "manifest"
    IDENTITY = "identity"
    EVIDENCE_PACKAGE = "evidence_package"


@dataclass
class IntegritySummary:
    status: IntegrityStatus = IntegrityStatus.MATCH
    expected: int = 0
    checked: int = 0
    matching: int = 0
    modified: int = 0
    missing: int = 0
    extra: int = 0


@dataclass
class FingerprintSummary:
    status: str = "not_available"
    similarity: float = 0.0
    coverage: float = 0.0


@dataclass
class VerificationResult:
    """Multi-dimensional verification result matching verification-result.schema.json."""

    result_id: str
    scope: VerificationScope
    overall_state: OverallState
    project_id: Optional[str] = None
    cryptographic_status: str = "not_checked"
    integrity: IntegritySummary = field(default_factory=IntegritySummary)
    provenance_status: str = "not_checked"
    lineage_status: str = "not_checked"
    markers_status: str = "not_checked"
    fingerprint: FingerprintSummary = field(default_factory=FingerprintSummary)
    evidence_level: str = "none"
    confidence: str = "low"
    conflicts: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    coverage: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        res = {
            "object_type": "imprint_verification_result",
            "schema_version": "1",
            "result_id": self.result_id,
            "scope": self.scope.value,
            "overall_state": self.overall_state.value,
            "project_id": self.project_id,
            "verification": {
                "overall_state": self.overall_state.value,
                "cryptographic_status": self.cryptographic_status,
                "integrity_status": self.integrity.status.value,
                "matching_files": self.integrity.matching,
                "expected_files": self.integrity.expected,
                "evidence_level": self.evidence_level,
                "confidence": self.confidence,
            },
            "cryptographic": {"status": self.cryptographic_status},
            "integrity": {
                "status": self.integrity.status.value,
                "expected": self.integrity.expected,
                "checked": self.integrity.checked,
                "matching": self.integrity.matching,
                "modified": self.integrity.modified,
                "missing": self.integrity.missing,
                "extra": self.integrity.extra,
            },
            "provenance": {"status": self.provenance_status},
            "lineage": {"status": self.lineage_status},
            "markers": {"status": self.markers_status},
            "fingerprint": {
                "status": self.fingerprint.status,
                "similarity": self.fingerprint.similarity,
                "coverage": self.fingerprint.coverage,
            },
            "attribution": {
                "evidence_level": self.evidence_level,
                "confidence": self.confidence,
            },
            "conflicts": self.conflicts,
            "limitations": self.limitations,
        }
        if self.coverage is not None:
            res["coverage"] = self.coverage
        return res

    def to_human_report(self) -> str:
        """Human-readable report per VERIFICATION-SPEC.md §47."""
        lines = [
            f"Verification Result: {self.result_id}",
            f"  Scope:          {self.scope.value}",
            f"  Overall:        {self.overall_state.value.upper()}",
            f"  Cryptographic:  {self.cryptographic_status}",
            f"  Integrity:      {self.integrity.status.value} "
            f"({self.integrity.matching}/{self.integrity.expected} matching)",
            f"  Provenance:     {self.provenance_status}",
            f"  Lineage:        {self.lineage_status}",
            f"  Markers:        {self.markers_status}",
            f"  Fingerprint:    {self.fingerprint.status} "
            f"(similarity={self.fingerprint.similarity:.2f})",
            f"  Evidence Level: {self.evidence_level}",
            f"  Confidence:     {self.confidence}",
        ]
        if self.coverage:
            cov = self.coverage
            lines.append(
                f"  Coverage:       {cov.get('full_coverage', 0.0):.1%} "
                f"({cov.get('imprinted_count', 0)} imprinted, {cov.get('metadata_only_count', 0)} metadata)"
            )
        if self.conflicts:
            lines.append(f"  Conflicts:      {', '.join(self.conflicts)}")
        if self.limitations:
            lines.append(f"  Limitations:    {', '.join(self.limitations)}")
        return "\n".join(lines)
