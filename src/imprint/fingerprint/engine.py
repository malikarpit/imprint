"""IMPRINT-1 project-level fingerprint engine.

Source: FINGERPRINT-SPEC.md §9, FINGERPRINT-MODEL.md.
Aggregates file-level fingerprints into project fingerprints, compares projects,
and computes multi-dimensional similarity breakdowns.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from imprint.core.file_id import generate_id
from imprint.verify.scanner import scan_project
from .extractor import extract_file_fingerprint
from .model import (
    FingerprintFamily,
    FingerprintFeature,
    FingerprintObject,
    FingerprintQuality,
    FingerprintScope,
)
from .scoring import compare_fingerprints as score_fingerprints


def extract_project_fingerprint(project_root: Path) -> FingerprintObject:
    """Generate an aggregated project-level fingerprint from all discoverable source files."""
    files = scan_project(project_root)
    all_features: list[FingerprintFeature] = []
    sample_count = 0

    for rel_path in files:
        file_path = project_root / rel_path
        rel_posix = rel_path.as_posix()
        if rel_posix.startswith(".imprint"):
            continue
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            fp = extract_file_fingerprint(content, rel_posix)
            all_features.extend(fp.features)
            sample_count += 1
        except Exception:
            continue

    coverage = min(1.0, sample_count / max(len(files), 1))

    return FingerprintObject(
        fingerprint_id=generate_id("FP"),
        generation=1,
        feature_set_id="imprint-features-1",
        feature_set_version="1.0",
        scope=FingerprintScope.PROJECT,
        sample_count=sample_count,
        quality=FingerprintQuality(coverage=coverage, parser_confidence=0.9),
        features=all_features,
    )


def compare_project_fingerprints(
    fp_a: FingerprintObject,
    fp_b: FingerprintObject,
) -> dict[str, Any]:
    """Compare two project fingerprints and return a breakdown per family."""
    score_result = score_fingerprints(fp_a, fp_b)
    return {
        "overall_similarity": score_result.overall_similarity,
        "structural_similarity": score_result.per_family.get("structural", 0.0),
        "stylistic_similarity": score_result.per_family.get("stylistic", 0.0),
        "lexical_similarity": score_result.per_family.get("lexical", 0.0),
        "semantic_similarity": score_result.per_family.get("semantic", 0.0),
        "confidence": score_result.confidence,
        "sample_counts": {
            "a": fp_a.sample_count,
            "b": fp_b.sample_count,
        },
    }
