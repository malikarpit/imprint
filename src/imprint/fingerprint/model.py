"""IMPRINT-1 fingerprint data model.

Source: fingerprint.schema.json, FINGERPRINT-SPEC.md, FINGERPRINT-MODEL.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class FingerprintFamily(str, Enum):
    """Feature family taxonomy per FINGERPRINT-MODEL.md."""

    LEXICAL = "lexical"
    STYLISTIC = "stylistic"
    STRUCTURAL = "structural"
    ARCHITECTURAL = "architectural"
    SEMANTIC = "semantic"
    BEHAVIORAL = "behavioral"


class FeatureStability(str, Enum):
    VERY_FRAGILE = "very_fragile"
    FRAGILE = "fragile"
    MODERATE = "moderate"
    STABLE = "stable"
    VERY_STABLE = "very_stable"


class FingerprintScope(str, Enum):
    FILE = "file"
    MODULE = "module"
    PROJECT = "project"
    CORPUS = "corpus"


@dataclass(frozen=True)
class FingerprintFeature:
    """A single extracted feature per fingerprint.schema.json."""

    id: str
    family: FingerprintFamily
    value: Any
    stability: FeatureStability
    reliability: float  # 0.0 to 1.0
    sample_size: int = 0

    def __post_init__(self) -> None:
        if not 0.0 <= self.reliability <= 1.0:
            raise ValueError(f"reliability must be 0–1, got {self.reliability}")


@dataclass(frozen=True)
class FingerprintQuality:
    """Quality metadata per fingerprint.schema.json."""

    coverage: float = 0.0
    parser_confidence: float = 0.0

    def __post_init__(self) -> None:
        if not 0.0 <= self.coverage <= 1.0:
            raise ValueError(f"coverage must be 0–1, got {self.coverage}")


@dataclass
class FingerprintObject:
    """Machine-readable fingerprint matching fingerprint.schema.json."""

    fingerprint_id: str
    generation: int
    feature_set_id: str
    feature_set_version: str
    scope: FingerprintScope
    sample_count: int
    language: Optional[str] = None
    quality: Optional[FingerprintQuality] = None
    features: list[FingerprintFeature] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "object_type": "imprint_fingerprint",
            "schema_version": "1",
            "fingerprint_id": self.fingerprint_id,
            "generation": self.generation,
            "feature_set": {
                "id": self.feature_set_id,
                "version": self.feature_set_version,
            },
            "source": {
                "scope": self.scope.value,
                "sample_count": self.sample_count,
            },
        }
        if self.language:
            d["source"]["language"] = self.language
        if self.quality:
            d["quality"] = {
                "coverage": self.quality.coverage,
                "parser_confidence": self.quality.parser_confidence,
            }
        if self.features:
            d["features"] = [
                {
                    "id": f.id,
                    "family": f.family.value,
                    "value": f.value,
                    "stability": f.stability.value,
                    "reliability": f.reliability,
                    "sample_size": f.sample_size,
                }
                for f in self.features
            ]
        return d
