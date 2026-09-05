"""IMPRINT-1 marker placement strategy.

Source: MARKER-PLACEMENT.md §2–§4 — tier-based placement.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Optional, Sequence

from imprint.core.policy import MarkerClass, PolicyConfig
from .rules import DEFAULT_RULES, MarkerLevel, MarkerRule


def _level_to_class(level: MarkerLevel) -> MarkerClass:
    """Map a MarkerLevel enum to the policy MarkerClass."""
    mapping = {
        MarkerLevel.M1_VISIBLE: MarkerClass.M1_VISIBLE,
        MarkerLevel.M2_METADATA: MarkerClass.M2_METADATA,
        MarkerLevel.M3_STRUCTURAL: MarkerClass.M3_STRUCTURAL,
        MarkerLevel.M4_DISTRIBUTED: MarkerClass.M4_DISTRIBUTED,
        MarkerLevel.M5_CRYPTO_REF: MarkerClass.M5_CRYPTO_REF,
    }
    return mapping[level]


def select_rules(
    file_path: str,
    policy: PolicyConfig,
    rules: Sequence[MarkerRule] = DEFAULT_RULES,
) -> list[MarkerRule]:
    """Return the marker rules applicable to *file_path* given *policy*.

    Rules are filtered by:
    1. File pattern match.
    2. Marker class enabled in policy.
    """
    applicable: list[MarkerRule] = []
    filename = Path(file_path).name

    for rule in rules:
        # Check if marker class is enabled.
        cls = _level_to_class(rule.level)
        if cls not in policy.markers_enabled:
            continue

        # Check file pattern match.
        if rule.file_patterns:
            matched = any(
                fnmatch.fnmatch(filename, pattern) or fnmatch.fnmatch(file_path, pattern)
                for pattern in rule.file_patterns
            )
            if not matched:
                continue

        applicable.append(rule)

    return applicable


def plan_placement(
    project_files: Sequence[str],
    policy: PolicyConfig,
) -> dict[str, list[MarkerRule]]:
    """Plan marker placement across all project files.

    Returns a mapping of file_path → applicable rules.
    Only files with at least one applicable rule are included.
    """
    plan: dict[str, list[MarkerRule]] = {}
    for fp in project_files:
        rules = select_rules(fp, policy)
        if rules:
            plan[fp] = rules
    return plan
