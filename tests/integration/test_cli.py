"""Integration test for CLI commands execution."""

from pathlib import Path
import tempfile
import pytest

from imprint.cli.main import main, EXIT_SUCCESS


def test_cli_version_info():
    res = main(["version-info"])
    assert res == EXIT_SUCCESS


def test_cli_e2e():
    with tempfile.TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        (root / "sample.py").write_text("print(123)", encoding="utf-8")

        assert main(["--project", str(root), "init", "--name", "CLITest"]) == EXIT_SUCCESS
        assert main(["--project", str(root), "scan"]) == EXIT_SUCCESS
        assert main(["--project", str(root), "sign"]) == EXIT_SUCCESS
        assert main(["--project", str(root), "verify", "--json"]) == EXIT_SUCCESS
