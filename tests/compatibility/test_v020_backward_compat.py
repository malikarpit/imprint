"""Backwards compatibility test verifying IMPRINT v0.2.0 signed fixtures (Step 11).

Ensures the current IMPRINT release seamlessly verifies releases, manifests,
signatures, and evidence created by IMPRINT 0.2.0 without schema migration errors.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import IntegrityStatus, OverallState


@pytest.fixture
def v020_fixture_path() -> Path:
    fixture_dir = Path(__file__).parent.parent.parent / "fixtures" / "v0.2.0"
    assert fixture_dir.exists(), f"Fixture directory not found at {fixture_dir}"
    return fixture_dir


def test_v020_fixture_verification(v020_fixture_path: Path):
    """Verify v0.2.0 signed fixture achieves FULLY_VERIFIED across all evidence classes."""
    res = verify_project(v020_fixture_path)

    assert res.overall_state is OverallState.FULLY_VERIFIED
    assert res.cryptographic_status == "verified"
    assert res.integrity.status is IntegrityStatus.MATCH
    assert res.integrity.matching == 2
    assert res.integrity.modified == 0
    assert res.integrity.missing == 0
    assert res.integrity.extra == 0
    assert res.provenance_status == "verified"
    assert res.lineage_status == "verified"
    assert res.markers_status == "present"
    assert res.fingerprint.status == "match"
    assert res.fingerprint.similarity >= 0.99
    assert len(res.conflicts) == 0


def test_v020_manifest_schema_and_generator(v020_fixture_path: Path):
    """Verify 0.2.0 manifest schema version and generator compatibility."""
    manifest_path = v020_fixture_path / ".imprint" / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert data["object_type"] == "imprint_manifest"
    assert data["schema_version"] == "1"
    assert data["protocol"] == "IMPRINT-1"
    assert "0.2.0" in data["generator"]
    assert len(data["artifacts"]) == 2


def test_v020_cli_verify_json_output(v020_fixture_path: Path, capsys):
    """Verify CLI verification on 0.2.0 produces valid decoupled JSON structure."""
    ret = main(["--project", str(v020_fixture_path), "verify", "--json"])
    assert ret == EXIT_SUCCESS

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert payload["verification"]["overall_state"] == "fully_verified"
    assert payload["verification"]["cryptographic_status"] == "verified"
    assert payload["coverage"]["eligible"] == 1.0
    assert payload["coverage"]["imprinted_files"] == 1
    assert payload["coverage"]["metadata_files"] == 1
