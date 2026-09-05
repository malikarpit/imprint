"""Adversarial tests for path traversal, symlink boundary escapes, and sandbox violations."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState
from imprint.verify.scanner import scan_project


def _init_and_sign(tmp_path: Path) -> None:
    (tmp_path / "valid.py").write_text("x = 1\n", encoding="utf-8")
    assert main(["--project", str(tmp_path), "init"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_manifest_artifact_traversal_escapes_project_root(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    outside_file = tmp_path.parent / "sensitive.txt"
    outside_file.write_text("secret_data\n", encoding="utf-8")

    manifest_path = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8"))
    manifest["artifacts"].append({
        "artifact_id": "IMPRINT-F-evil",
        "version_id": "IMPRINT-V-evil",
        "path": "../../sensitive.txt",
        "artifact_type": "source",
        "digest": {"algorithm": "sha256", "value": "dummy"},
    })
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    # Tampered manifest with traversal must not verify as fully verified
    assert result.overall_state in (OverallState.INVALID, OverallState.MODIFIED)
    assert any("escapes project root" in c or "not bind" in c or "Signature" in c for c in result.conflicts + result.limitations)


def test_scanner_rejects_symlinks_by_default(tmp_path: Path) -> None:
    outside_file = tmp_path.parent / "outside_target.py"
    outside_file.write_text("val = 100\n", encoding="utf-8")

    symlink_path = tmp_path / "symlink.py"
    try:
        symlink_path.symlink_to(outside_file)
    except OSError:
        # If OS environment restricts symlinks, skip symlink creation
        return

    scanned = scan_project(tmp_path)
    # Default scanner must reject symlinks
    assert symlink_path.name not in [p.name for p in scanned]


def test_evidence_nested_directory_traversal_rejected(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    manifest_path = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8"))
    manifest["lineage_refs"] = ["evidence/../../secret.json"]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert any("escapes .imprint" in c for c in result.conflicts)
