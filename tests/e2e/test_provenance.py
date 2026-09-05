"""End-to-end tests for provenance evidence verification."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _init_and_sign_project(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text("def run():\n    return True\n", encoding="utf-8")
    assert main(["--project", str(tmp_path), "init", "--name", "Provenance Test Project"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_provenance_verified_on_clean_project(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    prov_file = tmp_path / ".imprint" / "evidence" / "provenance.json"
    assert prov_file.exists()

    prov_data = json.loads(prov_file.read_text("utf-8"))
    assert prov_data["object_type"] == "imprint_provenance_assertion"
    assert prov_data["project_id"].startswith("IMPRINT-P-")
    assert prov_data["manifest_id"].startswith("IMPRINT-MF-")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.provenance_status == "verified"
    assert not result.conflicts


def test_provenance_mismatched_manifest_id_fails(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    prov_file = tmp_path / ".imprint" / "evidence" / "provenance.json"
    prov_data = json.loads(prov_file.read_text("utf-8"))
    prov_data["manifest_id"] = "IMPRINT-MF-spoofed999"
    prov_file.write_text(json.dumps(prov_data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.provenance_status == "conflicting"
    assert any("Provenance evidence does not bind this project and manifest" in c for c in result.conflicts)


def test_provenance_mismatched_project_id_fails(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    prov_file = tmp_path / ".imprint" / "evidence" / "provenance.json"
    prov_data = json.loads(prov_file.read_text("utf-8"))
    prov_data["project_id"] = "IMPRINT-P-foreignProject"
    prov_file.write_text(json.dumps(prov_data), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.provenance_status == "conflicting"
    assert any("Provenance evidence does not bind this project and manifest" in c for c in result.conflicts)


def test_provenance_corrupted_json_fails_gracefully(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    prov_file = tmp_path / ".imprint" / "evidence" / "provenance.json"
    prov_file.write_text("{{corrupted json", encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.provenance_status == "conflicting"
    assert any("Provenance evidence cannot be validated" in c for c in result.conflicts)


def test_provenance_absent_references_reports_not_available(tmp_path: Path) -> None:
    _init_and_sign_project(tmp_path)
    manifest_file = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_file.read_text("utf-8"))
    manifest["provenance_refs"] = []
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.provenance_status == "not_available"
