"""IMPRINT-1 fingerprint feature extractor.

6-layer extraction per FINGERPRINT-SPEC.md §3–§8.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Optional

from imprint.core.file_id import generate_id
from imprint.languages.base import FingerprintFeatureRaw
from imprint.languages.registry import get_registry
from .model import (
    FeatureStability,
    FingerprintFamily,
    FingerprintFeature,
    FingerprintObject,
    FingerprintQuality,
    FingerprintScope,
)


def _convert_raw(raw: FingerprintFeatureRaw) -> FingerprintFeature:
    """Convert a language-adapter raw feature to the fingerprint model."""
    family_map = {
        "lexical": FingerprintFamily.LEXICAL,
        "stylistic": FingerprintFamily.STYLISTIC,
        "structural": FingerprintFamily.STRUCTURAL,
        "architectural": FingerprintFamily.ARCHITECTURAL,
        "semantic": FingerprintFamily.SEMANTIC,
        "behavioral": FingerprintFamily.BEHAVIORAL,
    }
    family = family_map.get(raw.family, FingerprintFamily.LEXICAL)

    return FingerprintFeature(
        id=raw.feature_id,
        family=family,
        value=raw.value,
        stability=FeatureStability.MODERATE,
        reliability=0.5,
        sample_size=raw.sample_size,
    )


def extract_file_fingerprint(
    content: str,
    file_path: str,
    language_id: Optional[str] = None,
) -> FingerprintObject:
    """Extract a fingerprint from a single file.

    Uses the language adapter if available, plus generic features.
    """
    registry = get_registry()
    adapter = registry.get_by_file(file_path) if not language_id else registry.get_by_id(language_id)

    features: list[FingerprintFeature] = []
    parser_confidence = 0.5

    # Language-specific features.
    if adapter:
        raw_features = adapter.extract_fingerprint_features(content)
        features.extend(_convert_raw(r) for r in raw_features)
        parser_confidence = 0.8
        lang = adapter.language_id
    else:
        lang = language_id or "unknown"

    # Generic features for all files.
    lines = content.splitlines()
    if lines:
        # L1 Lexical: token/word frequency.
        words = re.findall(r"\b\w+\b", content)
        word_freq = Counter(words)
        top_tokens = dict(word_freq.most_common(20))
        features.append(FingerprintFeature(
            id="top_tokens", family=FingerprintFamily.LEXICAL,
            value=top_tokens, stability=FeatureStability.FRAGILE,
            reliability=0.3, sample_size=len(words),
        ))

        # L2 Stylistic: line length stats.
        lengths = [len(line) for line in lines]
        max_len = max(lengths) if lengths else 0
        features.append(FingerprintFeature(
            id="max_line_length", family=FingerprintFamily.STYLISTIC,
            value=max_len, stability=FeatureStability.MODERATE,
            reliability=0.5, sample_size=len(lines),
        ))

        # L3 Structural: total lines and non-empty lines.
        non_empty = sum(1 for l in lines if l.strip())
        features.append(FingerprintFeature(
            id="total_lines", family=FingerprintFamily.STRUCTURAL,
            value=len(lines), stability=FeatureStability.VERY_FRAGILE,
            reliability=0.2, sample_size=1,
        ))
        features.append(FingerprintFeature(
            id="non_empty_line_ratio", family=FingerprintFamily.STRUCTURAL,
            value=round(non_empty / len(lines), 4),
            stability=FeatureStability.MODERATE,
            reliability=0.5, sample_size=len(lines),
        ))

    coverage = min(1.0, len(features) / 10.0) if features else 0.0

    return FingerprintObject(
        fingerprint_id=generate_id("FP"),
        generation=1,
        feature_set_id="imprint-fp-basic",
        feature_set_version="1.0",
        scope=FingerprintScope.FILE,
        sample_count=1,
        language=lang,
        quality=FingerprintQuality(
            coverage=round(coverage, 4),
            parser_confidence=parser_confidence,
        ),
        features=features,
    )


def extract_project_fingerprint(
    file_fingerprints: list[FingerprintObject],
) -> FingerprintObject:
    """Aggregate file-level fingerprints into a project-level fingerprint."""
    all_features: list[FingerprintFeature] = []
    for fp in file_fingerprints:
        all_features.extend(fp.features)

    coverage = (
        sum(fp.quality.coverage for fp in file_fingerprints if fp.quality)
        / len(file_fingerprints)
    ) if file_fingerprints else 0.0

    return FingerprintObject(
        fingerprint_id=generate_id("FP"),
        generation=1,
        feature_set_id="imprint-fp-basic",
        feature_set_version="1.0",
        scope=FingerprintScope.PROJECT,
        sample_count=len(file_fingerprints),
        quality=FingerprintQuality(
            coverage=round(coverage, 4),
            parser_confidence=0.7,
        ),
        features=all_features,
    )
