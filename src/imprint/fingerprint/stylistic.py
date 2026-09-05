"""IMPRINT-1 stylistic fingerprint feature extractor.

Source: FINGERPRINT-SPEC.md §4.
Extracts L2 stylistic features: indent style/width, line lengths, blank lines, naming styles.
"""

from __future__ import annotations

import re
from typing import Any

from imprint.fingerprint.model import (
    FeatureStability,
    FingerprintFamily,
    FingerprintFeature,
)

_SNAKE_RE = re.compile(r"^[a-z]+(_[a-z0-9]+)+$")
_CAMEL_RE = re.compile(r"^[a-z]+([A-Z][a-z0-9]+)+$")
_PASCAL_RE = re.compile(r"^[A-Z][a-z0-9]+([A-Z][a-z0-9]+)*$")


def extract_stylistic_features(content: str) -> list[FingerprintFeature]:
    """Extract stylistic features from code content."""
    features: list[FingerprintFeature] = []
    lines = content.splitlines()
    if not lines:
        return features

    # 1. Indentation detection
    space_indents: list[int] = []
    tab_indents = 0
    for line in lines:
        if line.startswith("\t"):
            tab_indents += 1
        elif line.startswith(" ") and line.strip():
            spaces = len(line) - len(line.lstrip(" "))
            if spaces > 0:
                space_indents.append(spaces)

    indent_style = "tabs" if tab_indents > len(space_indents) else "spaces"
    avg_indent = round(sum(space_indents) / len(space_indents), 1) if space_indents else 4.0

    features.append(
        FingerprintFeature(
            id="indent_style",
            family=FingerprintFamily.STYLISTIC,
            value={"style": indent_style, "avg_spaces": avg_indent},
            stability=FeatureStability.MODERATE,
            reliability=0.85,
            sample_size=len(lines),
        )
    )

    # 2. Line length statistics
    lengths = [len(line) for line in lines if line.strip()]
    avg_len = round(sum(lengths) / len(lengths), 1) if lengths else 0.0
    max_len = max(lengths, default=0)
    features.append(
        FingerprintFeature(
            id="line_length_stats",
            family=FingerprintFamily.STYLISTIC,
            value={"avg_length": avg_len, "max_length": max_len},
            stability=FeatureStability.MODERATE,
            reliability=0.7,
            sample_size=len(lengths),
        )
    )

    # 3. Blank line ratio
    blank_lines = sum(1 for line in lines if not line.strip())
    blank_ratio = round(blank_lines / len(lines), 3) if lines else 0.0
    features.append(
        FingerprintFeature(
            id="blank_line_ratio",
            family=FingerprintFamily.STYLISTIC,
            value=blank_ratio,
            stability=FeatureStability.MODERATE,
            reliability=0.7,
            sample_size=len(lines),
        )
    )

    return features
