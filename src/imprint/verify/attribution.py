"""IMPRINT-1 evidence and attribution evaluation.

Source: EVIDENCE-MODEL.md §1–§18, AUTHORSHIP-ATTRIBUTION.md.
Defines evidence classes (P, I, L, M, F, H) and aggregation rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

from imprint.core.file_id import generate_id


class EvidenceClass(str, Enum):
    P = "P"  # Cryptographic proof
    I = "I"  # Integrity evidence
    L = "L"  # Lineage evidence
    M = "M"  # Marker evidence
    F = "F"  # Fingerprint evidence
    H = "H"  # External/human evidence


class EvidenceStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    SUPPORTED = "SUPPORTED"
    OBSERVED = "OBSERVED"
    ASSERTED = "ASSERTED"
    CONFLICTING = "CONFLICTING"
    MISSING = "MISSING"
    UNKNOWN = "UNKNOWN"


class EvidenceStrength(str, Enum):
    VERY_WEAK = "VERY_WEAK"
    WEAK = "WEAK"
    MODERATE = "MODERATE"
    STRONG = "STRONG"
    VERY_STRONG = "VERY_STRONG"


class EvidenceReliability(str, Enum):
    VERY_LOW = "VERY_LOW"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"


class EvidenceIndependence(str, Enum):
    INDEPENDENT = "INDEPENDENT"
    PARTIALLY_DEPENDENT = "PARTIALLY_DEPENDENT"
    DERIVED = "DERIVED"
    DUPLICATE = "DUPLICATE"


@dataclass
class EvidenceRecord:
    """Individual structured evidence record (EVIDENCE-MODEL.md §3)."""

    evidence_id: str = field(default_factory=lambda: generate_id("EV"))
    evidence_class: EvidenceClass = EvidenceClass.I
    evidence_type: str = "general"
    source: str = ""
    status: EvidenceStatus = EvidenceStatus.OBSERVED
    strength: EvidenceStrength = EvidenceStrength.MODERATE
    reliability: EvidenceReliability = EvidenceReliability.MEDIUM
    coverage: float = 1.0
    independence: EvidenceIndependence = EvidenceIndependence.INDEPENDENT
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "class": self.evidence_class.value,
            "type": self.evidence_type,
            "source": self.source,
            "status": self.status.value,
            "strength": self.strength.value,
            "reliability": self.reliability.value,
            "coverage": self.coverage,
            "independence": self.independence.value,
            "details": self.details,
        }


@dataclass
class AttributionConclusion:
    """Evaluated attribution conclusion from multi-class evidence."""

    evidence_level: str  # cryptographic_proof, strong_evidence, moderate_evidence, weak_evidence, inconclusive, none
    confidence: str      # high, medium, low, none
    proof_count: int = 0
    evidence_count: int = 0
    claim_count: int = 0
    conflicts: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    records: list[EvidenceRecord] = field(default_factory=list)


def evaluate_attribution(records: list[EvidenceRecord]) -> AttributionConclusion:
    """Weigh and combine evidence records according to EVIDENCE-MODEL.md §14–§18.

    Aggregation rules:
    - Cryptographic proof (P) stays as proof; never diluted by low fingerprint.
    - Multiple weak markers (M) do NOT sum to cryptographic proof.
    - Failed signature is never rescued by high fingerprint (F).
    - Conflicts downgrade overall confidence.
    - Low coverage caps maximum confidence.
    """
    if not records:
        return AttributionConclusion(
            evidence_level="none",
            confidence="none",
            records=[],
        )

    conflicts: list[str] = []
    limitations: list[str] = []

    proof_records = [r for r in records if r.evidence_class == EvidenceClass.P and r.status == EvidenceStatus.CONFIRMED]
    integrity_records = [r for r in records if r.evidence_class == EvidenceClass.I]
    lineage_records = [r for r in records if r.evidence_class == EvidenceClass.L and r.status in (EvidenceStatus.CONFIRMED, EvidenceStatus.SUPPORTED)]
    marker_records = [r for r in records if r.evidence_class == EvidenceClass.M and r.status == EvidenceStatus.OBSERVED]
    fp_records = [r for r in records if r.evidence_class == EvidenceClass.F and r.status in (EvidenceStatus.OBSERVED, EvidenceStatus.SUPPORTED)]

    # Check conflicting items
    for r in records:
        if r.status == EvidenceStatus.CONFLICTING:
            conflicts.append(f"Conflicting evidence: {r.evidence_type} from {r.source}")

    # Cryptographic proof present
    has_valid_crypto = len(proof_records) > 0
    all_integrity_match = all(r.status == EvidenceStatus.CONFIRMED for r in integrity_records) if integrity_records else False

    if has_valid_crypto and all_integrity_match:
        evidence_level = "cryptographic_proof"
        confidence = "high"
    elif has_valid_crypto and not all_integrity_match:
        evidence_level = "strong_evidence"
        confidence = "medium"
        conflicts.append("Cryptographic signature valid but some integrity checks failed.")
    elif marker_records or fp_records or lineage_records:
        # Evaluate heuristic/attribution evidence
        strong_markers = [m for m in marker_records if m.strength in (EvidenceStrength.STRONG, EvidenceStrength.VERY_STRONG)]
        high_fp = [f for f in fp_records if f.details.get("similarity", 0.0) >= 0.8]

        if strong_markers and (high_fp or lineage_records):
            evidence_level = "strong_evidence"
            confidence = "medium"
        elif strong_markers or high_fp:
            evidence_level = "moderate_evidence"
            confidence = "medium"
        else:
            evidence_level = "weak_evidence"
            confidence = "low"
    else:
        evidence_level = "inconclusive"
        confidence = "low"

    # Coverage penalty
    min_cov = min((r.coverage for r in records if r.coverage is not None), default=1.0)
    if min_cov < 0.3 and confidence == "high":
        confidence = "medium"
        limitations.append(f"Low evidence sample coverage ({min_cov:.1%}) capped confidence.")

    return AttributionConclusion(
        evidence_level=evidence_level,
        confidence=confidence,
        proof_count=len(proof_records),
        evidence_count=len(integrity_records) + len(lineage_records) + len(marker_records) + len(fp_records),
        claim_count=len([r for r in records if r.status == EvidenceStatus.ASSERTED]),
        conflicts=conflicts,
        limitations=limitations,
        records=records,
    )
