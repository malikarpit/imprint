"""Adversarial tests for manifest structure, tampering, and key mismatch."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.crypto.signing import generate_signing_keypair
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _init_and_sign(tmp_path: Path) -> None:
    (tmp_path / "index.py").write_text("print('hello world')\n", encoding="utf-8")
    assert main(["--project", str(tmp_path), "init"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_malformed_manifest_syntax(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    manifest_path = tmp_path / ".imprint" / "manifest.json"
    manifest_path.write_text("{not a valid json syntax", encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert any("Cannot parse manifest" in lim for lim in result.limitations)


def test_manifest_metadata_tampering_breaks_signature(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    manifest_path = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8"))
    # Tamper with metadata after signing
    manifest["metadata"]["adversary_injected"] = "malicious_payload"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.cryptographic_status in ("signature_invalid", "content_mismatch")


def test_wrong_public_key_rejection(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    _, wrong_pub = generate_signing_keypair()

    # Pass resolver that always returns an unrelated public key
    result = verify_project(tmp_path, resolve_public_key=lambda id_id, k_id="": wrong_pub)
    assert result.overall_state is OverallState.INVALID
    assert result.cryptographic_status in ("signature_invalid", "key_not_trusted")


def test_signature_file_missing_results_in_partially_verified(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    sig_path = tmp_path / ".imprint" / "signature.json"
    sig_path.unlink()

    result = verify_project(tmp_path)
    # File integrity still matches, but crypto proof is missing
    assert result.overall_state is OverallState.PARTIALLY_VERIFIED
    assert result.cryptographic_status == "not_available"
    assert any("No signature.json found" in lim for lim in result.limitations)


def test_corrupted_signature_json(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    sig_path = tmp_path / ".imprint" / "signature.json"
    sig_path.write_text("{{corrupted signature", encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.INVALID
    assert result.cryptographic_status == "malformed_object"
