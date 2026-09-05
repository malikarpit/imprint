"""End-to-end tests for lineage evidence and DAG verification."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _init_and_sign_project(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def compute():\n    return 42\n", encoding="utf-8")
    assert main(["--project", str(tmp_path), "init", "--name", "Lineage Test Project"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_lineage_verified_on_clean_project(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    lineage_file = tmp_path / ".imprint" / "evidence" / "lineage.json"
    assert lineage_file.exists()

    data = json.loads(lineage_file.read_text("utf-8"))
    assert data["object_type"] == "imprint_lineage_graph"
    assert data["project_id"].startswith("IMPRINT-P-")
    assert data["edges"] == []

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.lineage_status == "verified"


def test_lineage_with_valid_edges_verifies(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    lineage_file = tmp_path / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_file.read_text("utf-8"))
    data["edges"] = [
        {"source_id": "IMPRINT-V-001", "target_id": "IMPRINT-V-002", "relation": "derived_from"},
        {"source_id": "IMPRINT-V-002", "target_id": "IMPRINT-V-003", "relation": "derived_from"},
        {"source_id": "IMPRINT-V-003", "target_id": "IMPRINT-V-004", "relation": "created_from"},
    ]
    lineage_file.write_text(json.dumps(data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.lineage_status == "verified"


def test_lineage_cycle_detection_fails_verification(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    lineage_file = tmp_path / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_file.read_text("utf-8"))
    # Cycle: V1 -> V2 -> V3 -> V1
    data["edges"] = [
        {"source_id": "IMPRINT-V-001", "target_id": "IMPRINT-V-002", "relation": "derived_from"},
        {"source_id": "IMPRINT-V-002", "target_id": "IMPRINT-V-003", "relation": "derived_from"},
        {"source_id": "IMPRINT-V-003", "target_id": "IMPRINT-V-001", "relation": "derived_from"},
    ]
    lineage_file.write_text(json.dumps(data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.lineage_status == "conflicting"
    assert any("lineage graph contains a cycle" in c for c in result.conflicts)


def test_lineage_self_loop_detected(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    lineage_file = tmp_path / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_file.read_text("utf-8"))
    data["edges"] = [
        {"source_id": "IMPRINT-V-001", "target_id": "IMPRINT-V-001", "relation": "derived_from"},
    ]
    lineage_file.write_text(json.dumps(data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.lineage_status == "conflicting"
    assert any("contains a cycle" in c or "self-loop" in c for c in result.conflicts)


def test_lineage_foreign_project_id_fails(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    lineage_file = tmp_path / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_file.read_text("utf-8"))
    data["project_id"] = "IMPRINT-P-adversary"
    lineage_file.write_text(json.dumps(data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.lineage_status == "conflicting"
    assert any("does not match manifest" in c for c in result.conflicts)


def test_lineage_absent_references_reports_not_available(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    manifest_file = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_file.read_text("utf-8"))
    manifest["lineage_refs"] = []
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.lineage_status == "not_available"
