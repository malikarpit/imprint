"""Tests for evidence aggregation rules and separation between technical facts and authorship claims."""

from __future__ import annotations

from imprint.verify.attribution import (
    AttributionConclusion,
    EvidenceClass,
    EvidenceIndependence,
    EvidenceRecord,
    EvidenceReliability,
    EvidenceStatus,
    EvidenceStrength,
    evaluate_attribution,
)


def test_cryptographic_proof_stands_on_its_own() -> None:
    # A confirmed cryptographic proof and matching integrity
    p_rec = EvidenceRecord(
        evidence_class=EvidenceClass.P,
        status=EvidenceStatus.CONFIRMED,
        strength=EvidenceStrength.VERY_STRONG,
        reliability=EvidenceReliability.VERY_HIGH,
        source="manifest_signature",
    )
    i_rec = EvidenceRecord(
        evidence_class=EvidenceClass.I,
        status=EvidenceStatus.CONFIRMED,
        strength=EvidenceStrength.VERY_STRONG,
        reliability=EvidenceReliability.VERY_HIGH,
        source="artifact_digest",
    )

    conclusion = evaluate_attribution([p_rec, i_rec])
    assert conclusion.evidence_level == "cryptographic_proof"
    assert conclusion.confidence == "high"
    assert conclusion.proof_count == 1
    assert not conclusion.conflicts


def test_markers_and_fingerprints_never_upgrade_to_cryptographic_proof() -> None:
    # 10 strong markers + 1.0 fingerprint similarity WITHOUT cryptographic proof
    records: list[EvidenceRecord] = [
        EvidenceRecord(
            evidence_class=EvidenceClass.M,
            status=EvidenceStatus.OBSERVED,
            strength=EvidenceStrength.VERY_STRONG,
            source=f"marker_{idx}",
        )
        for idx in range(10)
    ]
    records.append(
        EvidenceRecord(
            evidence_class=EvidenceClass.F,
            status=EvidenceStatus.OBSERVED,
            strength=EvidenceStrength.VERY_STRONG,
            details={"similarity": 1.0},
        )
    )

    conclusion = evaluate_attribution(records)
    # Must NOT become cryptographic_proof
    assert conclusion.evidence_level != "cryptographic_proof"
    assert conclusion.evidence_level in ("strong_evidence", "moderate_evidence")
    assert conclusion.proof_count == 0


def test_failed_signature_is_never_rescued_by_similarity() -> None:
    # Conflicting signature combined with high fingerprint similarity
    p_conflicting = EvidenceRecord(
        evidence_class=EvidenceClass.P,
        status=EvidenceStatus.CONFLICTING,
        source="signature_mismatch",
    )
    fp_high = EvidenceRecord(
        evidence_class=EvidenceClass.F,
        status=EvidenceStatus.OBSERVED,
        strength=EvidenceStrength.VERY_STRONG,
        details={"similarity": 0.99},
    )

    conclusion = evaluate_attribution([p_conflicting, fp_high])
    assert conclusion.evidence_level != "cryptographic_proof"
    assert any("Conflicting evidence" in c for c in conclusion.conflicts)


def test_low_coverage_caps_confidence() -> None:
    p_rec = EvidenceRecord(
        evidence_class=EvidenceClass.P,
        status=EvidenceStatus.CONFIRMED,
        coverage=0.15,  # low coverage
        source="partial_manifest_signature",
    )
    i_rec = EvidenceRecord(
        evidence_class=EvidenceClass.I,
        status=EvidenceStatus.CONFIRMED,
        coverage=0.15,
        source="artifact_digest",
    )

    conclusion = evaluate_attribution([p_rec, i_rec])
    # High confidence is capped to medium due to low coverage
    assert conclusion.confidence == "medium"
    assert any("capped confidence" in lim for lim in conclusion.limitations)


def test_evidence_record_serializes_objective_facts() -> None:
    rec = EvidenceRecord(
        evidence_class=EvidenceClass.F,
        evidence_type="structural_similarity",
        source="ast_comparator",
        status=EvidenceStatus.OBSERVED,
        strength=EvidenceStrength.STRONG,
        reliability=EvidenceReliability.HIGH,
        coverage=0.88,
        independence=EvidenceIndependence.INDEPENDENT,
        details={"similarity": 0.91, "ast_nodes": 450},
    )
    d = rec.to_dict()
    assert d["class"] == "F"
    assert d["type"] == "structural_similarity"
    assert d["coverage"] == 0.88
    assert d["details"]["similarity"] == 0.91
    assert "owner" not in d  # Objective fact, no subjective identity claim
