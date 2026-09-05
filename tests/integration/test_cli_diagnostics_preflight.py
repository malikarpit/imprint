"""Integration tests for CLI preflight, doctor, capabilities, and inspect commands."""

import json
from pathlib import Path
from imprint.cli.main import (
    EXIT_INCOMPLETE,
    EXIT_SUCCESS,
    EXIT_VERIFICATION_FAILED,
    main,
)


def test_cli_capabilities(capsys):
    ret = main(["capabilities"])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "IMPRINT CAPABILITIES" in captured.out
    assert "Python" in captured.out


def test_cli_capabilities_json(capsys):
    ret = main(["capabilities", "--json"])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "tier_1_languages" in data
    assert "python" in data["tier_1_languages"]


def test_cli_capabilities_query(capsys):
    ret = main(["capabilities", "python", "--json"])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["language_id"] == "python"
    assert data["tier"] == 1


def test_cli_preflight_and_strict(tmp_path, capsys):
    proj = tmp_path / "cli_preflight_proj"
    proj.mkdir()
    (proj / "main.py").write_text("def run(): return 42\n", encoding="utf-8")
    (proj / "README.md").write_text("# Project\n", encoding="utf-8")

    # Clean preflight
    ret = main(["preflight", str(proj)])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "IMPRINT PREFLIGHT & COMPATIBILITY REPORT" in captured.out
    assert "FULLY_COMPATIBLE" in captured.out

    # Clean preflight with --json
    ret = main(["preflight", str(proj), "--json"])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["compatibility_status"] == "fully_compatible"
    assert data["summary"]["imprinted_count"] == 1

    # Inject syntax error
    bad_file = proj / "broken.py"
    bad_file.write_text("def broken(\n", encoding="utf-8")

    # Preflight non-strict returns 0
    ret = main(["preflight", str(proj)])
    assert ret == EXIT_SUCCESS

    # Preflight with --strict returns EXIT_INCOMPLETE (4)
    ret_strict = main(["preflight", str(proj), "--strict"])
    assert ret_strict == EXIT_INCOMPLETE


def test_cli_doctor(tmp_path, capsys):
    proj = tmp_path / "cli_doc_proj"
    proj.mkdir()
    (proj / "app.py").write_text("print('hello')\n", encoding="utf-8")

    # Clean project -> HEALTHY -> EXIT_SUCCESS
    ret = main(["doctor", str(proj)])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "HEALTH Status:  HEALTHY" in captured.out or "HEALTHY" in captured.out

    # Add broken file -> PROJECT_ACTION_REQUIRED -> EXIT_VERIFICATION_FAILED (1)
    (proj / "bad.py").write_text("def syntax_error(\n", encoding="utf-8")
    ret_bad = main(["doctor", str(proj), "--json"])
    assert ret_bad == EXIT_VERIFICATION_FAILED
    captured_bad = capsys.readouterr()
    data = json.loads(captured_bad.out)
    assert data["health_status"] == "PROJECT_ACTION_REQUIRED"
    assert data["triage"]["project_issues"] >= 1


def test_cli_inspect_single_file(tmp_path, capsys):
    proj = tmp_path / "inspect_proj"
    proj.mkdir()
    code_file = proj / "calc.py"
    code_file.write_text("def add(x, y): return x + y\n", encoding="utf-8")

    # Inspect human
    ret = main(["inspect", str(code_file)])
    assert ret == EXIT_SUCCESS
    captured = capsys.readouterr()
    assert "FILE INSPECTION: calc.py" in captured.out
    assert "Disposition:      imprinted" in captured.out
    assert "Level 5" in captured.out

    # Inspect JSON
    ret_json = main(["inspect", str(code_file), "--json"])
    assert ret_json == EXIT_SUCCESS
    captured_json = capsys.readouterr()
    data = json.loads(captured_json.out)
    assert data["disposition"] == "imprinted"
    assert data["capability_level"] == 5
    assert data["language_id"] == "python"
