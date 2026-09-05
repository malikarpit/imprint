"""IMPRINT-1 fingerprint scoring and comparison.

Source: FINGERPRINT-SPEC.md §2.7–§2.8, EVIDENCE-MODEL.md §9, §14.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .model import FingerprintFamily, FingerprintFeature, FingerprintObject


@dataclass(frozen=True)
class ComparisonResult:
    """Result of comparing two fingerprints."""

    overall_similarity: float  # 0.0 to 1.0
    per_family: dict[str, float]
    coverage: float
    sample_size: int
    limitations: list[str]

    @property
    def strength(self) -> str:
        """EVIDENCE-MODEL.md §8 — evidence strength label."""
        if self.overall_similarity >= 0.9:
            return "very_strong"
        if self.overall_similarity >= 0.75:
            return "strong"
        if self.overall_similarity >= 0.5:
            return "moderate"
        if self.overall_similarity >= 0.25:
            return "limited"
        return "weak"

    @property
    def confidence(self) -> str:
        """EVIDENCE-MODEL.md §19 — confidence level."""
        if self.coverage >= 0.7 and self.sample_size >= 5:
            return "high"
        if self.coverage >= 0.4:
            return "moderate"
        return "low"


def _numeric_value(v: Any) -> float | None:
    """Try to extract a numeric value from a feature."""
    if isinstance(v, (int, float)):
        return float(v)
    return None


def compare_features(
    features_a: list[FingerprintFeature],
    features_b: list[FingerprintFeature],
) -> ComparisonResult:
    """Compare two sets of fingerprint features.

    Uses per-family similarity with coverage capping (EVIDENCE-MODEL.md §9).
    """
    # Index features by family → id.
    idx_a: dict[str, dict[str, FingerprintFeature]] = {}
    for f in features_a:
        idx_a.setdefault(f.family.value, {})[f.id] = f
    idx_b: dict[str, dict[str, FingerprintFeature]] = {}
    for f in features_b:
        idx_b.setdefault(f.family.value, {})[f.id] = f

    # Compute per-family similarity.
    per_family: dict[str, float] = {}
    matched_count = 0
    total_count = 0
    limitations: list[str] = []

    all_families = set(idx_a.keys()) | set(idx_b.keys())
    for fam in sorted(all_families):
        fa = idx_a.get(fam, {})
        fb = idx_b.get(fam, {})
        common_ids = set(fa.keys()) & set(fb.keys())

        if not common_ids:
            per_family[fam] = 0.0
            limitations.append(f"No comparable features in family '{fam}'.")
            continue

        similarities: list[float] = []
        for fid in common_ids:
            va = _numeric_value(fa[fid].value)
            vb = _numeric_value(fb[fid].value)
            if va is not None and vb is not None:
                # Normalised absolute difference.
                max_val = max(abs(va), abs(vb), 1.0)
                sim = 1.0 - abs(va - vb) / max_val
                similarities.append(max(0.0, sim))
            elif fa[fid].value == fb[fid].value:
                similarities.append(1.0)
            else:
                similarities.append(0.0)

        if similarities:
            per_family[fam] = round(sum(similarities) / len(similarities), 4)
            matched_count += len(similarities)
        else:
            per_family[fam] = 0.0

        total_count += max(len(fa), len(fb))

    # Overall similarity — weighted average of per-family scores.
    if per_family:
        overall = sum(per_family.values()) / len(per_family)
    else:
        overall = 0.0

    # Coverage.
    coverage = matched_count / total_count if total_count > 0 else 0.0

    # Coverage capping (EVIDENCE-MODEL.md §9).
    if coverage < 0.3:
        overall = min(overall, 0.5)
        limitations.append("Low coverage caps attribution conclusions.")

    return ComparisonResult(
        overall_similarity=round(overall, 4),
        per_family=per_family,
        coverage=round(coverage, 4),
        sample_size=matched_count,
        limitations=limitations,
    )


def compare_fingerprints(fp_a: FingerprintObject, fp_b: FingerprintObject) -> ComparisonResult:
    """Compare two fingerprint objects."""
    return compare_features(fp_a.features, fp_b.features)
