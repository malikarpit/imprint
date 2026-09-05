"""Adversarial checks for manifest-declared evidence references."""

from __future__ import annotations

import json

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _initialise_project(tmp_path):
    (tmp_path / "app.py").write_text("def value():\n    return 1\n", encoding="utf-8")
    assert main(["--project", str(tmp_path), "init"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_evidence_reference_cannot_escape_imprint_directory(tmp_path):
    _initialise_project(tmp_path)
    manifest_path = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8"))
    manifest["provenance_refs"] = ["../../outside.json"]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)

    assert result.overall_state is OverallState.INVALID
    assert result.provenance_status == "conflicting"
    assert any("escapes .imprint" in conflict for conflict in result.conflicts)


def test_lineage_cycle_is_conflicting_evidence(tmp_path):
    _initialise_project(tmp_path)
    manifest = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    lineage_path = tmp_path / ".imprint" / "evidence" / "lineage.json"
    lineage = json.loads(lineage_path.read_text("utf-8"))
    lineage["edges"] = [
        {"source_id": "A", "target_id": "B", "relation": "derived_from"},
        {"source_id": "B", "target_id": "A", "relation": "derived_from"},
    ]
    lineage_path.write_text(json.dumps(lineage), encoding="utf-8")

    result = verify_project(tmp_path)

    assert result.overall_state is OverallState.INVALID
    assert result.lineage_status == "conflicting"
    assert any("contains a cycle" in conflict for conflict in result.conflicts)
