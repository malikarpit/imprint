"""Integration test for project initialization flow."""

from pathlib import Path
import tempfile
import pytest

from imprint.cli.init import run_init
from imprint.verify.scanner import discover_imprint_dir


def test_project_init_flow():
    with tempfile.TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        (root / "main.py").write_text("print('hello')", encoding="utf-8")
        (root / "README.md").write_text("# Test Project", encoding="utf-8")

        res = run_init(root, name="Test Project")
        assert res["status"] == "initialized"
        assert res["artifact_count"] >= 2

        imprint_dir = discover_imprint_dir(root)
        assert imprint_dir is not None
        assert (imprint_dir / "manifest.json").exists()
        assert (imprint_dir / "identity.json").exists()
