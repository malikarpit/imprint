"""IMPRINT-1 semantic fingerprint feature extractor.

Source: FINGERPRINT-SPEC.md §7.
Extracts L5 semantic features: exception handling styles, type annotation usage, idiom preferences.
"""

from __future__ import annotations

import ast
from typing import Any

from imprint.fingerprint.model import (
    FeatureStability,
    FingerprintFamily,
    FingerprintFeature,
)


def extract_semantic_features(content: str, language_id: str = "python") -> list[FingerprintFeature]:
    """Extract semantic features from source code."""
    features: list[FingerprintFeature] = []

    if language_id == "python":
        try:
            tree = ast.parse(content)
            # 1. Type annotations usage ratio
            func_count = 0
            annotated_func_count = 0
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    func_count += 1
                    if node.returns or any(arg.annotation for arg in node.args.args):
                        annotated_func_count += 1

            type_annotation_ratio = round(annotated_func_count / max(func_count, 1), 3)
            features.append(
                FingerprintFeature(
                    id="type_annotation_ratio",
                    family=FingerprintFamily.SEMANTIC,
                    value=type_annotation_ratio,
                    stability=FeatureStability.STABLE,
                    reliability=0.8,
                    sample_size=func_count,
                )
            )

            # 2. Exception handling style (bare except vs specific except)
            try_count = 0
            specific_except_count = 0
            for node in ast.walk(tree):
                if isinstance(node, ast.ExceptHandler):
                    try_count += 1
                    if node.type is not None:
                        specific_except_count += 1

            if try_count > 0:
                features.append(
                    FingerprintFeature(
                        id="exception_specificity",
                        family=FingerprintFamily.SEMANTIC,
                        value=round(specific_except_count / try_count, 3),
                        stability=FeatureStability.STABLE,
                        reliability=0.75,
                        sample_size=try_count,
                    )
                )
        except Exception:
            pass

    return features
