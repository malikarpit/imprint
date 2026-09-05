"""Adversarial tests for multi-vector conflicting evidence attacks."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.fingerprint.engine import extract_project_fingerprint
from imprint.fingerprint.scoring import compare_fingerprints
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _init_and_sign(path: Path, name: str) -> None:
    assert main(["--project", str(path), "init", "--name", name]) == EXIT_SUCCESS
    assert main(["--project", str(path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_attack_valid_fingerprint_cannot_claim_foreign_identity(tmp_path: Path) -> None:
    """Attack 1: Attacker copies authentic code and gets 1.0 similarity, but cannot claim victim identity."""
    victim_dir = tmp_path / "victim"
    attacker_dir = tmp_path / "attacker"
    victim_dir.mkdir()
    attacker_dir.mkdir()

    source_code = (
        "def proprietary_algorithm(matrix):\n"
        "    return [[cell * 2 for cell in row] for row in matrix]\n"
    )
    (victim_dir / "algo.py").write_text(source_code, encoding="utf-8")
    _init_and_sign(victim_dir, "Victim Project")

    # Attacker copies the exact code
    (attacker_dir / "algo.py").write_text(source_code, encoding="utf-8")
    _init_and_sign(attacker_dir, "Attacker Project")

    # Compare fingerprints: technical similarity is 1.0
    fp_victim = extract_project_fingerprint(victim_dir)
    fp_attacker = extract_project_fingerprint(attacker_dir)
    comp = compare_fingerprints(fp_victim, fp_attacker)
    assert comp.overall_similarity >= 0.99

    # But verifier for attacker cannot verify as victim
    result_attacker = verify_project(attacker_dir)
    result_victim = verify_project(victim_dir)

    assert result_attacker.overall_state is OverallState.FULLY_VERIFIED
    assert result_victim.overall_state is OverallState.FULLY_VERIFIED
    # Cryptographic project IDs remain strictly isolated
    assert result_attacker.project_id != result_victim.project_id


def test_attack_copied_marker_with_high_similarity_cannot_forge_signature(tmp_path: Path) -> None:
    """Attack 2: Copied marker + identical code + invalid/foreign signature cannot achieve cryptographic proof."""
    victim_dir = tmp_path / "victim"
    attacker_dir = tmp_path / "attacker"
    victim_dir.mkdir()
    attacker_dir.mkdir()

    victim_code = (
        "# IMPRINT-identity: IMPRINT-M1-VICTIM\n"
        "# IMPRINT-project: IMPRINT-P-VICTIM\n"
        "def execute():\n    return 'sensitive'\n"
    )
    (victim_dir / "app.py").write_text(victim_code, encoding="utf-8")
    _init_and_sign(victim_dir, "Victim Project")

    # Attacker copies markers and code
    (attacker_dir / "app.py").write_text(victim_code, encoding="utf-8")
    _init_and_sign(attacker_dir, "Attacker Project")

    # Attacker attempts to inject victim's signature into attacker's directory
    victim_sig = (victim_dir / ".imprint" / "signature.json").read_text("utf-8")
    (attacker_dir / ".imprint" / "signature.json").write_text(victim_sig, encoding="utf-8")

    result = verify_project(attacker_dir)
    # The signature does not verify attacker's manifest bytes
    assert result.overall_state is OverallState.INVALID
    assert result.cryptographic_status in ("content_mismatch", "signature_invalid", "signer_unknown")
    assert result.evidence_level != "cryptographic_proof"


def test_attack_lineage_mismatch_with_valid_content(tmp_path: Path) -> None:
    """Attack 3: Valid content integrity but manipulated foreign lineage graph fails verification."""
    proj_dir = tmp_path / "proj"
    proj_dir.mkdir()

    (proj_dir / "app.py").write_text("val = 42\n", encoding="utf-8")
    _init_and_sign(proj_dir, "Lineage Test")

    # Attacker tampers with lineage.json to reference a foreign project
    lineage_path = proj_dir / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_path.read_text("utf-8"))
    data["project_id"] = "IMPRINT-P-spoofed999"
    lineage_path.write_text(json.dumps(data), encoding="utf-8")

    result = verify_project(proj_dir)
    assert result.overall_state is OverallState.INVALID
    assert result.lineage_status == "conflicting"
    assert any("does not match manifest" in c for c in result.conflicts)


def test_attack_tampered_content_cannot_claim_cryptographic_proof(tmp_path: Path) -> None:
    """Attack 4: Altering an authentic file degrades evidence and forces overall MODIFIED state."""
    proj_dir = tmp_path / "proj"
    proj_dir.mkdir()

    (proj_dir / "main.py").write_text("def work(): return 1\n", encoding="utf-8")
    _init_and_sign(proj_dir, "Tamper Test")

    # Modify the source file after signing
    (proj_dir / "main.py").write_text("def work(): return 9999\n", encoding="utf-8")

    result = verify_project(proj_dir)
    assert result.overall_state is OverallState.MODIFIED
    # Cryptographic proof status is lost due to content modification
    assert result.evidence_level != "cryptographic_proof"
    assert result.confidence != "high"
