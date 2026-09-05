"""End-to-end tests for marker evidence lifecycle and degradation."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _create_multi_language_project(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text(
        "# IMPRINT-identity: IMPRINT-ID-PY01\n"
        "# IMPRINT-project: IMPRINT-P-MULTI01\n"
        "def main():\n    print('python')\n",
        encoding="utf-8",
    )
    (tmp_path / "helper.c").write_text(
        "// IMPRINT-identity: IMPRINT-ID-C01\n"
        "int help(void) { return 1; }\n",
        encoding="utf-8",
    )
    (tmp_path / "index.html").write_text(
        "<!-- IMPRINT-identity: IMPRINT-ID-HTML01 -->\n"
        "<html><body>App</body></html>\n",
        encoding="utf-8",
    )
    assert main(["--project", str(tmp_path), "init", "--name", "Multi Marker Project"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_markers_multi_language_detection(tmp_path: Path) -> None:
    _create_multi_language_project(tmp_path)

    evidence_file = tmp_path / ".imprint" / "evidence" / "markers.json"
    assert evidence_file.exists()
    data = json.loads(evidence_file.read_text("utf-8"))
    assert len(data["markers"]) >= 3

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.markers_status == "present"


def test_marker_partial_removal_degrades_to_partial(tmp_path: Path) -> None:
    _create_multi_language_project(tmp_path)

    # Strip marker from index.html only
    (tmp_path / "index.html").write_text("<html><body>App</body></html>\n", encoding="utf-8")

    result = verify_project(tmp_path)
    # File content modification triggers MODIFIED
    assert result.overall_state is OverallState.MODIFIED
    assert result.cryptographic_status == "verified"
    assert result.markers_status == "partial"


def test_marker_full_stripping_degrades_to_absent(tmp_path: Path) -> None:
    _create_multi_language_project(tmp_path)

    # Strip markers from all 3 files
    (tmp_path / "main.py").write_text("def main():\n    print('python')\n", encoding="utf-8")
    (tmp_path / "helper.c").write_text("int help(void) { return 1; }\n", encoding="utf-8")
    (tmp_path / "index.html").write_text("<html><body>App</body></html>\n", encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.MODIFIED
    assert result.cryptographic_status == "verified"
    assert result.markers_status == "absent"


def test_marker_copy_attack_does_not_grant_authorship(tmp_path: Path) -> None:
    project_a = tmp_path / "project_a"
    project_b = tmp_path / "project_b"
    project_a.mkdir()
    project_b.mkdir()

    _create_multi_language_project(project_a)
    result_a = verify_project(project_a)
    assert result_a.overall_state is OverallState.FULLY_VERIFIED

    # Attacker copies Project A's marked code into Project B
    (project_b / "copied.py").write_text(
        "# IMPRINT-identity: IMPRINT-ID-PY01\n"
        "# IMPRINT-project: IMPRINT-P-MULTI01\n"
        "def main():\n    print('python')\n",
        encoding="utf-8",
    )
    assert main(["--project", str(project_b), "init", "--name", "Project B"]) == EXIT_SUCCESS
    assert main(["--project", str(project_b), "sign", "--non-interactive"]) == EXIT_SUCCESS

    result_b = verify_project(project_b)
    assert result_b.overall_state is OverallState.FULLY_VERIFIED
    # Project B's verified manifest is bound to Project B's ID, NOT Project A's ID
    assert result_b.project_id != result_a.project_id


def test_markers_absent_references_reports_not_available(tmp_path: Path) -> None:
    _create_multi_language_project(tmp_path)
    manifest_file = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_file.read_text("utf-8"))
    manifest["marker_refs"] = []
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.markers_status == "not_available"
