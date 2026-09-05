"""End-to-end evidence-pipeline tests for the public CLI."""

from __future__ import annotations

import json

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _create_signed_project(tmp_path):
    (tmp_path / "app.py").write_text(
        "# IMPRINT-identity: TEST-IDENTITY\n"
        "# IMPRINT-project: TEST-PROJECT\n"
        "def add(left, right):\n    return left + right\n",
        encoding="utf-8",
    )
    assert main(["--project", str(tmp_path), "init", "--name", "Evidence Project"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_full_pipeline_persists_and_verifies_evidence(tmp_path):
    _create_signed_project(tmp_path)

    evidence_dir = tmp_path / ".imprint" / "evidence"
    assert {path.name for path in evidence_dir.iterdir()} == {
        "fingerprint.json", "lineage.json", "markers.json", "provenance.json"
    }
    result = verify_project(tmp_path)

    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.provenance_status == "verified"
    assert result.lineage_status == "verified"
    assert result.markers_status == "present"
    assert result.fingerprint.status == "match"
    assert result.fingerprint.similarity == 1.0


def test_marker_stripping_degrades_marker_evidence_and_preserves_tamper_detection(tmp_path):
    _create_signed_project(tmp_path)
    (tmp_path / "app.py").write_text("def add(left, right):\n    return left + right\n", encoding="utf-8")

    result = verify_project(tmp_path)

    assert result.overall_state is OverallState.MODIFIED
    assert result.cryptographic_status == "verified"
    assert result.markers_status == "absent"
    assert result.fingerprint.status in {"partial_match", "low_similarity"}


def test_conflicting_lineage_evidence_is_reported_without_becoming_authorship_claim(tmp_path):
    _create_signed_project(tmp_path)
    lineage_path = tmp_path / ".imprint" / "evidence" / "lineage.json"
    lineage = json.loads(lineage_path.read_text("utf-8"))
    lineage["project_id"] = "IMPRINT-P-other"
    lineage_path.write_text(json.dumps(lineage), encoding="utf-8")

    result = verify_project(tmp_path)

    assert result.lineage_status == "conflicting"
    assert result.overall_state is OverallState.INVALID
    assert "Lineage evidence cannot be validated" in result.conflicts[0]
