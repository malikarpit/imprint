"""IMPRINT-1 structural fingerprint feature extractor.

Source: FINGERPRINT-SPEC.md §5.
Extracts L3 structural features: AST tree depth, branch density, cyclomatic complexity.
"""

from __future__ import annotations

import ast
from typing import Any

from imprint.fingerprint.model import (
    FeatureStability,
    FingerprintFamily,
    FingerprintFeature,
)


def extract_structural_features(content: str, language_id: str = "python") -> list[FingerprintFeature]:
    """Extract structural features from code."""
    features: list[FingerprintFeature] = []

    if language_id == "python":
        try:
            tree = ast.parse(content)
            # 1. AST Maximum Depth
            max_depth = _get_ast_depth(tree)
            features.append(
                FingerprintFeature(
                    id="ast_max_depth",
                    family=FingerprintFamily.STRUCTURAL,
                    value=max_depth,
                    stability=FeatureStability.STABLE,
                    reliability=0.8,
                    sample_size=1,
                )
            )

            # 2. Branch density (if, while, for, try, match per LOC)
            branch_count = 0
            stmt_count = 0
            for node in ast.walk(tree):
                if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.Try, ast.ExceptHandler)):
                    branch_count += 1
                if isinstance(node, ast.stmt):
                    stmt_count += 1

            branch_density = round(branch_count / max(stmt_count, 1), 3)
            features.append(
                FingerprintFeature(
                    id="branch_density",
                    family=FingerprintFamily.STRUCTURAL,
                    value=branch_density,
                    stability=FeatureStability.STABLE,
                    reliability=0.75,
                    sample_size=stmt_count,
                )
            )

            # 3. Cyclomatic complexity estimate
            cc = branch_count + 1
            features.append(
                FingerprintFeature(
                    id="cyclomatic_complexity",
                    family=FingerprintFamily.STRUCTURAL,
                    value=cc,
                    stability=FeatureStability.MODERATE,
                    reliability=0.7,
                    sample_size=1,
                )
            )
        except Exception:
            pass

    return features


def _get_ast_depth(node: ast.AST) -> int:
    """Recursively calculate max AST depth."""
    child_depths = [_get_ast_depth(child) for child in ast.iter_child_nodes(node)]
    return 1 + max(child_depths, default=0)
