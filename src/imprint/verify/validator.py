"""IMPRINT-1 full verification validator.

Source: VERIFICATION-SPEC.md §2 — 10-stage pipeline.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from imprint.core.exceptions import VerificationError
from imprint.core.file_id import generate_id
from imprint.crypto.hashing import hash_file, verify_digest
from imprint.crypto.verification import (
    CryptoVerificationResult,
    CryptoVerificationStatus,
    verify_signature_object,
)
from .report import (
    FingerprintSummary,
    IntegrityStatus,
    IntegritySummary,
    OverallState,
    VerificationResult,
    VerificationScope,
)
from .scanner import scan_project, discover_imprint_dir


def _read_evidence(imprint_dir: Path, reference: str) -> dict[str, Any]:
    """Load a manifest-relative evidence object without permitting traversal."""
    candidate = (imprint_dir / reference).resolve()
    root = imprint_dir.resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"Evidence reference escapes .imprint: {reference}")
    return json.loads(candidate.read_text("utf-8"))


def _fingerprint_from_dict(data: dict[str, Any]):
    """Rehydrate the public fingerprint representation for comparison."""
    from imprint.fingerprint.model import (
        FeatureStability, FingerprintFamily, FingerprintFeature,
        FingerprintObject, FingerprintQuality, FingerprintScope,
    )

    source = data.get("source", {})
    feature_set = data.get("feature_set", {})
    quality_data = data.get("quality", {})
    return FingerprintObject(
        fingerprint_id=data["fingerprint_id"],
        generation=int(data["generation"]),
        feature_set_id=feature_set["id"],
        feature_set_version=feature_set["version"],
        scope=FingerprintScope(source["scope"]),
        sample_count=int(source["sample_count"]),
        language=source.get("language"),
        quality=FingerprintQuality(
            coverage=float(quality_data.get("coverage", 0.0)),
            parser_confidence=float(quality_data.get("parser_confidence", 0.0)),
        ),
        features=[FingerprintFeature(
            id=item["id"], family=FingerprintFamily(item["family"]),
            value=item.get("value"), stability=FeatureStability(item["stability"]),
            reliability=float(item["reliability"]), sample_size=int(item.get("sample_size", 0)),
        ) for item in data.get("features", [])],
    )


def _evaluate_evidence(
    project_root: Path, imprint_dir: Path, manifest_data: dict[str, Any], limitations: list[str],
) -> tuple[str, str, str, FingerprintSummary, list[str]]:
    """Evaluate declared evidence without turning it into an authorship claim."""
    conflicts: list[str] = []
    project_id = manifest_data.get("project_id")
    manifest_id = manifest_data.get("manifest_id")
    provenance_status = "not_available"
    lineage_status = "not_available"
    markers_status = "not_available"
    fingerprint = FingerprintSummary()

    provenance_refs = manifest_data.get("provenance_refs", [])
    if provenance_refs:
        try:
            provenance = _read_evidence(imprint_dir, provenance_refs[0])
            if provenance.get("project_id") == project_id and provenance.get("manifest_id") == manifest_id:
                provenance_status = "verified"
            else:
                provenance_status = "conflicting"
                conflicts.append("Provenance evidence does not bind this project and manifest.")
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            provenance_status = "conflicting"
            conflicts.append(f"Provenance evidence cannot be validated: {exc}")

    lineage_refs = manifest_data.get("lineage_refs", [])
    if lineage_refs:
        try:
            from imprint.registry.lineage import LineageEdge, LineageError, LineageGraph, LineageRelation
            lineage = _read_evidence(imprint_dir, lineage_refs[0])
            graph = LineageGraph()
            if lineage.get("project_id") != project_id:
                raise ValueError("lineage project_id does not match manifest")
            for edge in lineage.get("edges", []):
                graph.add(LineageEdge(
                    source_id=edge["source_id"], target_id=edge["target_id"],
                    relation=LineageRelation(edge["relation"]), note=edge.get("note"),
                ))
            if graph.detect_cycle():
                raise ValueError("lineage graph contains a cycle")
            lineage_status = "verified"
        except (OSError, ValueError, KeyError, json.JSONDecodeError, LineageError) as exc:
            lineage_status = "conflicting"
            conflicts.append(f"Lineage evidence cannot be validated: {exc}")

    marker_refs = manifest_data.get("marker_refs", [])
    if marker_refs:
        try:
            from imprint.markers import extract_markers
            stored = _read_evidence(imprint_dir, marker_refs[0]).get("markers", [])
            expected = {(m.get("file_path"), m.get("marker_id"), m.get("content")) for m in stored}
            actual = set()
            for rel_path in scan_project(project_root):
                rel_posix = rel_path.as_posix()
                if rel_posix.startswith(".imprint"):
                    continue
                try:
                    content = (project_root / rel_path).read_text("utf-8", errors="replace")
                    actual.update((m.file_path, m.marker_id, m.content) for m in extract_markers(content, rel_posix))
                except OSError:
                    continue
            if not expected:
                markers_status = "not_available"
            elif expected <= actual:
                markers_status = "present"
            elif expected & actual:
                markers_status = "partial"
            else:
                markers_status = "absent"
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            markers_status = "malformed"
            conflicts.append(f"Marker evidence cannot be validated: {exc}")

    fingerprint_refs = manifest_data.get("fingerprint_refs", [])
    if fingerprint_refs:
        try:
            from imprint.fingerprint.engine import extract_project_fingerprint
            from imprint.fingerprint.scoring import compare_fingerprints
            stored = _fingerprint_from_dict(_read_evidence(imprint_dir, fingerprint_refs[0]))
            current = extract_project_fingerprint(project_root)
            comparison = compare_fingerprints(stored, current)
            fingerprint = FingerprintSummary(
                status=("match" if comparison.overall_similarity >= 0.999 else
                        "partial_match" if comparison.overall_similarity >= 0.5 else "low_similarity"),
                similarity=comparison.overall_similarity,
                coverage=comparison.coverage,
            )
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            fingerprint = FingerprintSummary(status="unavailable")
            limitations.append(f"Fingerprint evidence cannot be evaluated: {exc}")

    return provenance_status, lineage_status, markers_status, fingerprint, conflicts


def verify_project(
    project_root: Path,
    resolve_public_key: Any = None,
) -> VerificationResult:
    """Full project verification pipeline (VERIFICATION-SPEC.md §2).

    Stages: parse → validate → resolve identity → validate context →
    verify crypto → verify content bindings → evaluate markers/fingerprints →
    evaluate lineage → produce evidence → produce conclusion.
    """
    result_id = generate_id("VR")
    limitations: list[str] = []
    conflicts: list[str] = []

    # Stage 1: Locate .imprint/ directory.
    imprint_dir = discover_imprint_dir(project_root)
    if imprint_dir is None:
        return VerificationResult(
            result_id=result_id,
            scope=VerificationScope.PROJECT,
            overall_state=OverallState.UNSUPPORTED,
            limitations=["No .imprint/ directory found."],
        )

    # Stage 2: Load manifest.
    manifest_path = imprint_dir / "manifest.json"
    if not manifest_path.exists():
        return VerificationResult(
            result_id=result_id,
            scope=VerificationScope.PROJECT,
            overall_state=OverallState.EVIDENCE_PRESENT,
            cryptographic_status="not_available",
            limitations=["No manifest.json found."],
        )

    try:
        manifest_data = json.loads(manifest_path.read_text("utf-8"))
    except Exception as exc:
        return VerificationResult(
            result_id=result_id,
            scope=VerificationScope.PROJECT,
            overall_state=OverallState.INVALID,
            limitations=[f"Cannot parse manifest: {exc}"],
        )

    project_id = manifest_data.get("project_id")

    # Stage 3: Load and verify signature.
    signature_path = imprint_dir / "signature.json"
    crypto_status = "not_available"
    if signature_path.exists():
        try:
            sig_data = json.loads(signature_path.read_text("utf-8"))
            if resolve_public_key is None:
                def _auto_resolve_key(identity_id: str, key_id: str = ""):
                    # Check identity.json
                    id_path = imprint_dir / "identity.json"
                    if id_path.exists():
                        try:
                            id_data = json.loads(id_path.read_text("utf-8"))
                            for k in id_data.get("keys", []):
                                if not key_id or k.get("key_id") == key_id:
                                    from imprint.crypto.signing import load_public_key
                                    return load_public_key(bytes.fromhex(k["public_key"]))
                        except Exception:
                            pass
                    # Check public_key.json
                    pub_path = imprint_dir / "public_key.json"
                    if pub_path.exists():
                        try:
                            pub_data = json.loads(pub_path.read_text("utf-8"))
                            if not key_id or pub_data.get("key_id") == key_id:
                                from imprint.crypto.signing import load_public_key
                                return load_public_key(bytes.fromhex(pub_data["public_key_hex"]))
                        except Exception:
                            pass
                    return None
                resolve_public_key = _auto_resolve_key

            crypto_result = verify_signature_object(
                sig_data, manifest_data, resolve_public_key
            )
            crypto_status = crypto_result.status.value
        except Exception as exc:
            crypto_status = "malformed_object"
            limitations.append(f"Signature verification error: {exc}")
    else:
        limitations.append("No signature.json found.")

    # Stage 4: Verify content bindings (integrity check).
    artifacts = manifest_data.get("artifacts", [])
    integrity = IntegritySummary(
        expected=len(artifacts),
    )

    scanned_files = {p.as_posix() for p in scan_project(project_root)}

    for binding in artifacts:
        path = binding.get("path", "")
        digest_info = binding.get("digest", {})
        expected_digest = digest_info.get("value", "")

        try:
            resolved_file = (project_root / path).resolve()
            root_resolved = project_root.resolve()
            if resolved_file != root_resolved and root_resolved not in resolved_file.parents:
                conflicts.append(f"Artifact path escapes project root: {path}")
                integrity.missing += 1
                continue
        except (ValueError, OSError):
            conflicts.append(f"Invalid artifact path: {path}")
            integrity.missing += 1
            continue

        file_path = resolved_file
        if not file_path.exists():
            integrity.missing += 1
            continue

        integrity.checked += 1
        actual_digest = hash_file(file_path)

        if verify_digest(expected_digest, actual_digest):
            integrity.matching += 1
        else:
            integrity.modified += 1

    # Count extra files.
    manifest_paths = {b.get("path", "") for b in artifacts}
    for scanned in scanned_files:
        if scanned not in manifest_paths and not scanned.startswith(".imprint"):
            integrity.extra += 1

    # Determine integrity status.
    if integrity.modified > 0 or integrity.missing > 0:
        integrity.status = IntegrityStatus.MISMATCH
    elif integrity.extra > 0:
        integrity.status = IntegrityStatus.EXTRA
    elif integrity.matching == integrity.expected and integrity.expected > 0:
        integrity.status = IntegrityStatus.MATCH
    elif integrity.expected == 0:
        integrity.status = IntegrityStatus.UNSUPPORTED

    # Stages 5–8: validate independently declared attribution evidence.
    provenance_status, lineage_status, markers_status, fingerprint, evidence_conflicts = _evaluate_evidence(
        project_root, imprint_dir, manifest_data, limitations
    )
    conflicts.extend(evidence_conflicts)

    # Stage 9: Determine overall state. Integrity mismatch always wins over a
    # valid signature because it describes the current covered bytes.
    if integrity.status in (IntegrityStatus.MISMATCH, IntegrityStatus.EXTRA):
        overall = OverallState.MODIFIED
    elif conflicts or (crypto_status != "verified" and crypto_status != "not_available"):
        overall = OverallState.INVALID
    elif crypto_status == "verified" and integrity.status == IntegrityStatus.MATCH:
        overall = OverallState.FULLY_VERIFIED
    elif crypto_status == "verified":
        overall = OverallState.CRYPTOGRAPHICALLY_VERIFIED
    elif integrity.status == IntegrityStatus.MATCH:
        overall = OverallState.PARTIALLY_VERIFIED
    else:
        overall = OverallState.INCONCLUSIVE

    # Stage 10: Synthesize multi-class evidence and evaluate attribution.
    from imprint.verify.attribution import (
        EvidenceClass,
        EvidenceRecord,
        EvidenceReliability,
        EvidenceStatus,
        EvidenceStrength,
        evaluate_attribution,
    )

    evidence_records: list[EvidenceRecord] = []
    if crypto_status == "verified":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.P,
                evidence_type="manifest_signature",
                source="signature.json",
                status=EvidenceStatus.CONFIRMED,
                strength=EvidenceStrength.VERY_STRONG,
                reliability=EvidenceReliability.VERY_HIGH,
            )
        )
    elif crypto_status != "not_available":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.P,
                evidence_type="manifest_signature",
                source="signature.json",
                status=EvidenceStatus.CONFLICTING,
            )
        )

    if integrity.status == IntegrityStatus.MATCH:
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.I,
                evidence_type="artifact_digest",
                source="manifest.json",
                status=EvidenceStatus.CONFIRMED,
                strength=EvidenceStrength.VERY_STRONG,
                reliability=EvidenceReliability.VERY_HIGH,
                coverage=1.0,
            )
        )
    elif integrity.status in (IntegrityStatus.MISMATCH, IntegrityStatus.EXTRA):
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.I,
                evidence_type="artifact_digest",
                source="manifest.json",
                status=EvidenceStatus.CONFLICTING,
                coverage=(integrity.matching / integrity.expected) if integrity.expected > 0 else 0.0,
            )
        )

    if provenance_status == "verified":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.L,
                evidence_type="provenance_assertion",
                source="provenance.json",
                status=EvidenceStatus.CONFIRMED,
                strength=EvidenceStrength.STRONG,
                reliability=EvidenceReliability.HIGH,
            )
        )
    elif provenance_status == "conflicting":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.L,
                evidence_type="provenance_assertion",
                source="provenance.json",
                status=EvidenceStatus.CONFLICTING,
            )
        )

    if lineage_status == "verified":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.L,
                evidence_type="lineage_graph",
                source="lineage.json",
                status=EvidenceStatus.CONFIRMED,
                strength=EvidenceStrength.STRONG,
                reliability=EvidenceReliability.HIGH,
            )
        )
    elif lineage_status == "conflicting":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.L,
                evidence_type="lineage_graph",
                source="lineage.json",
                status=EvidenceStatus.CONFLICTING,
            )
        )

    if markers_status == "present":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.M,
                evidence_type="source_marker",
                source="code_files",
                status=EvidenceStatus.OBSERVED,
                strength=EvidenceStrength.STRONG,
                reliability=EvidenceReliability.MEDIUM,
            )
        )
    elif markers_status == "partial":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.M,
                evidence_type="source_marker",
                source="code_files",
                status=EvidenceStatus.OBSERVED,
                strength=EvidenceStrength.MODERATE,
                reliability=EvidenceReliability.LOW,
            )
        )
    elif markers_status == "malformed":
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.M,
                evidence_type="source_marker",
                source="code_files",
                status=EvidenceStatus.CONFLICTING,
            )
        )

    if fingerprint.status in ("match", "partial_match", "low_similarity"):
        fp_strength = (
            EvidenceStrength.VERY_STRONG
            if fingerprint.similarity >= 0.9
            else EvidenceStrength.STRONG
            if fingerprint.similarity >= 0.75
            else EvidenceStrength.MODERATE
        )
        evidence_records.append(
            EvidenceRecord(
                evidence_class=EvidenceClass.F,
                evidence_type="project_fingerprint",
                source="fingerprint.json",
                status=EvidenceStatus.OBSERVED,
                strength=fp_strength,
                reliability=EvidenceReliability.HIGH,
                coverage=fingerprint.coverage,
                details={"similarity": fingerprint.similarity},
            )
        )

    attribution_conclusion = evaluate_attribution(evidence_records)
    for c in attribution_conclusion.conflicts:
        if c not in conflicts:
            conflicts.append(c)
    for l in attribution_conclusion.limitations:
        if l not in limitations:
            limitations.append(l)

    cov_summary = None
    try:
        from imprint.preflight import PreflightAnalyzer
        analyzer = PreflightAnalyzer(project_root)
        prep = analyzer.analyze(max_files=5_000)
        cov_status = (
            "full"
            if prep.eligible_coverage >= 1.0 and prep.discovery_coverage >= 1.0
            else ("partial" if prep.eligible_coverage >= 1.0 else "degraded")
        )
        cov_summary = {
            "status": cov_status,
            "discovery": round(prep.discovery_coverage, 4),
            "eligible": round(prep.eligible_coverage, 4),
            "full": round(prep.full_coverage, 4),
            "total_files": prep.total_discovered,
            "imprinted_files": prep.imprinted_count,
            "metadata_files": prep.metadata_only_count,
            "unsupported_files": prep.unsupported_count,
            "unprocessable_files": prep.unprocessable_count,
            "ambiguous_files": prep.ambiguous_count,
            "policy_excluded_files": prep.excluded_count,
            # Legacy backwards compatibility keys
            "total_discovered": prep.total_discovered,
            "eligible_count": prep.eligible_count,
            "imprinted_count": prep.imprinted_count,
            "metadata_only_count": prep.metadata_only_count,
            "excluded_count": prep.excluded_count,
            "eligible_coverage": round(prep.eligible_coverage, 4),
            "full_coverage": round(prep.full_coverage, 4),
        }
    except Exception:
        cov_summary = None

    return VerificationResult(
        result_id=result_id,
        scope=VerificationScope.PROJECT,
        overall_state=overall,
        project_id=project_id,
        cryptographic_status=crypto_status,
        integrity=integrity,
        provenance_status=provenance_status,
        lineage_status=lineage_status,
        markers_status=markers_status,
        fingerprint=fingerprint,
        evidence_level=attribution_conclusion.evidence_level,
        confidence=attribution_conclusion.confidence,
        conflicts=conflicts,
        limitations=limitations,
        coverage=cov_summary,
    )
