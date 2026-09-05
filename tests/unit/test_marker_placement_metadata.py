"""Unit tests for marker placement planning and metadata marker extraction."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.core.policy import MarkerClass, PolicyConfig, ProfileName, load_profile_defaults
from imprint.markers.metadata import extract_metadata_markers
from imprint.markers.placement import _level_to_class, plan_placement, select_rules
from imprint.markers.rules import MarkerLevel, MarkerRule


def test_level_to_class_mapping() -> None:
    assert _level_to_class(MarkerLevel.M1_VISIBLE) == MarkerClass.M1_VISIBLE
    assert _level_to_class(MarkerLevel.M2_METADATA) == MarkerClass.M2_METADATA
    assert _level_to_class(MarkerLevel.M3_STRUCTURAL) == MarkerClass.M3_STRUCTURAL
    assert _level_to_class(MarkerLevel.M4_DISTRIBUTED) == MarkerClass.M4_DISTRIBUTED
    assert _level_to_class(MarkerLevel.M5_CRYPTO_REF) == MarkerClass.M5_CRYPTO_REF


def test_select_rules_with_policy_filtering() -> None:
    # Minimal policy enables only visible M1
    minimal_policy = load_profile_defaults(ProfileName.MINIMAL)
    rules = select_rules("README.md", minimal_policy)
    assert all(_level_to_class(r.level) in minimal_policy.markers_enabled for r in rules)

    # Maximum policy enables all classes
    max_policy = load_profile_defaults(ProfileName.MAXIMUM)
    rules_py = select_rules("app.py", max_policy)
    assert len(rules_py) > 0


def test_plan_placement_across_project_files() -> None:
    policy = load_profile_defaults(ProfileName.STANDARD)
    files = ["README.md", "src/app.py", "LICENSE", "unknown.xyz"]
    plan = plan_placement(files, policy)
    assert isinstance(plan, dict)
    assert "README.md" in plan or "src/app.py" in plan


def test_extract_metadata_markers_html() -> None:
    html_content = (
        '<!DOCTYPE html>\n'
        '<html>\n'
        '<head>\n'
        '  <meta name="imprint-identity" content="IMPRINT-M1-ABC123">\n'
        '  <meta name="imprint-project" content="IMPRINT-P-PROJ456">\n'
        '</head>\n'
        '</html>\n'
    )
    markers = extract_metadata_markers(html_content, "index.html")
    assert len(markers) == 2
    assert markers[0].marker_id == "IMPRINT-M1-ABC123"
    assert markers[1].marker_id == "IMPRINT-P-PROJ456"
    assert markers[0].level == MarkerLevel.M2_METADATA


def test_extract_metadata_markers_package_json() -> None:
    pkg_json = json.dumps({
        "name": "my-pkg",
        "version": "1.0.0",
        "imprint": {"identity": "IMPRINT-M1-PKG", "project": "IMPRINT-P-PKG"},
    })
    markers = extract_metadata_markers(pkg_json, "package.json")
    assert len(markers) == 1
    assert "IMPRINT-M1-PKG" in markers[0].content

    # String imprint value
    pkg_json_str = json.dumps({"imprintIdentity": "IMPRINT-M1-SIMPLE"})
    markers_simple = extract_metadata_markers(pkg_json_str, "package.json")
    assert len(markers_simple) == 1
    assert markers_simple[0].marker_id == "IMPRINT-M1-SIMPLE"


def test_extract_metadata_markers_malformed_json_handled() -> None:
    # Malformed JSON should not crash
    markers = extract_metadata_markers("{malformed json", "package.json")
    assert markers == []
