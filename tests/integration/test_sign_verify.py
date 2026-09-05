"""Integration test for end-to-end signing and verification flow."""

from pathlib import Path
import tempfile
import pytest

from imprint.cli.init import run_init
from imprint.cli.sign import run_sign
from imprint.cli.verify import run_verify
from imprint.verify.report import OverallState


def test_init_sign_verify_roundtrip():
    with tempfile.TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        (root / "app.py").write_text("print('test app')", encoding="utf-8")

        # 1. Init
        init_res = run_init(root, name="Roundtrip Project")
        assert init_res["status"] == "initialized"

        # 2. Sign
        sign_res = run_sign(root)
        assert sign_res["status"] == "signed"

        # 3. Verify
        vr = run_verify(root)
        assert vr.integrity.matching >= 1
        assert vr.overall_state in (OverallState.FULLY_VERIFIED, OverallState.CRYPTOGRAPHICALLY_VERIFIED)

        # 4. Tamper file and re-verify
        (root / "app.py").write_text("print('tampered')", encoding="utf-8")
        vr_tampered = run_verify(root)
        assert vr_tampered.integrity.modified >= 1
        assert vr_tampered.overall_state == OverallState.MODIFIED
