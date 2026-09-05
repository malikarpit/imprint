"""Tests for all CLI subcommands."""

import json
from pathlib import Path
from imprint.cli.main import main, EXIT_SUCCESS


def test_cli_version_info(capsys):
    assert main(["version-info"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "IMPRINT-1" in captured.out


def test_cli_key_commands(capsys):
    assert main(["key", "generate"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Generated key: IMPRINT-K-" in captured.out
    assert "Algorithm:   ed25519" in captured.out

    assert main(["key", "list"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Keys:" in captured.out


def test_cli_identity_and_status(tmp_path, capsys):
    assert main(["identity"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Identity operations" in captured.out

    # Status on uninitialized folder
    assert main(["--project", str(tmp_path), "status"]) != EXIT_SUCCESS


def test_cli_full_project_workflow(tmp_path, capsys):
    proj_dir = tmp_path / "my_project"
    proj_dir.mkdir()
    (proj_dir / "app.py").write_text("def hello():\n    return 42\n", encoding="utf-8")
    (proj_dir / "main.py").write_text("print('hello')\n", encoding="utf-8")

    # Init
    assert main(["--project", str(proj_dir), "init", "--name", "my-project"]) == EXIT_SUCCESS
    capsys.readouterr()

    # Status
    assert main(["--project", str(proj_dir), "status"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Project: my-project" in captured.out
    assert "Manifest: present" in captured.out

    # Scan
    assert main(["--project", str(proj_dir), "scan"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Scan:" in captured.out
    assert "Files:" in captured.out

    # Fingerprint create
    assert main(["--project", str(proj_dir), "fingerprint", "create"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Fingerprint: IMPRINT-FP-" in captured.out

    # Fingerprint compare
    assert main(["fingerprint", "compare", str(proj_dir / "app.py"), str(proj_dir / "main.py")]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Similarity:" in captured.out

    # Inspect
    manifest_path = proj_dir / ".imprint" / "manifest.json"
    assert main(["inspect", str(manifest_path)]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "--- manifest.json ---" in captured.out

    # Sign
    assert main(["--project", str(proj_dir), "sign"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "Signed: IMPRINT-S-" in captured.out

    # Verify
    assert main(["--project", str(proj_dir), "verify", "--json"]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["overall_state"] in ("fully_verified", "cryptographically_verified")


def test_cli_stamp_command(tmp_path, capsys):
    proj_dir = tmp_path / "stamp_project"
    proj_dir.mkdir()
    readme = proj_dir / "README.md"
    readme.write_text("# Stamp Project\n\nSome intro text.\n", encoding="utf-8")
    script = proj_dir / "tool.py"
    script.write_text("#!/usr/bin/env python\nprint('tool running')\n", encoding="utf-8")

    # Init project
    assert main(["--project", str(proj_dir), "init", "--name", "stamp-demo"]) == EXIT_SUCCESS
    capsys.readouterr()

    # Dry-run stamp
    assert main(["--project", str(proj_dir), "stamp", "--dry-run", str(script)]) == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "dry-run" in captured.out

    # Actual stamp on single file
    assert main(["--project", str(proj_dir), "stamp", str(script)]) == EXIT_SUCCESS
    content_script = script.read_text("utf-8")
    lines = content_script.splitlines()
    assert lines[0] == "#!/usr/bin/env python"
    assert "IMPRINT-identity:" in lines[1]
    assert "IMPRINT-project:" in lines[1]

    # Stamp visible on README
    assert main(["--project", str(proj_dir), "stamp", "--visible", str(proj_dir)]) == EXIT_SUCCESS
    content_readme = readme.read_text("utf-8")
    assert "[![IMPRINT]" in content_readme
    assert "## Attribution" in content_readme

    # Inspect verifies markers are recognized
    assert main(["inspect", str(readme)]) == EXIT_SUCCESS
    cap_readme = capsys.readouterr()
    assert "Markers Found:" in cap_readme.out
    assert "m1_visible" in cap_readme.out

    assert main(["inspect", str(script)]) == EXIT_SUCCESS
    cap_script = capsys.readouterr()
    assert "Markers Found:" in cap_script.out
    assert "m3_structural" in cap_script.out

    # Sign and verify recognizes markers: present
    assert main(["--project", str(proj_dir), "sign"]) == EXIT_SUCCESS
    capsys.readouterr()

    assert main(["--project", str(proj_dir), "verify", "--json"]) == EXIT_SUCCESS
    verify_out = capsys.readouterr()
    verify_data = json.loads(verify_out.out)
    assert verify_data["overall_state"] == "fully_verified"
    assert verify_data["markers"]["status"] == "present"

