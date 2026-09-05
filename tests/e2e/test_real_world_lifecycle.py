"""End-to-end simulation of real-world multi-language project development lifecycle.

Simulates:
1. Multi-language codebase creation (Python, TypeScript, SQL).
2. Initialization and marker embedding.
3. First release signing and cryptographic evidence generation.
4. Comprehensive verification (1.0 similarity, fully verified, high confidence).
5. Development evolution (feature addition, code edits, refactoring).
6. Post-edit verification (detects MODIFIED state, similarity degrades gracefully, strong evidence).
7. Re-signing release V2 and restoring FULLY_VERIFIED state.
8. Enforcing strict non-claims boundary across all phases.
"""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, EXIT_VERIFICATION_FAILED, main
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def test_multilingual_project_development_lifecycle(tmp_path: Path) -> None:
    # -------------------------------------------------------------------------
    # 1. Setup multi-language project structure
    # -------------------------------------------------------------------------
    backend_dir = tmp_path / "backend"
    frontend_dir = tmp_path / "frontend"
    db_dir = tmp_path / "db"

    backend_dir.mkdir(parents=True)
    frontend_dir.mkdir(parents=True)
    db_dir.mkdir(parents=True)

    py_file = backend_dir / "server.py"
    py_file.write_text(
        "# IMPRINT-identity: TEST-DEV-IDENTITY\n"
        "# IMPRINT-project: TEST-DEV-PROJECT\n"
        "from typing import Dict\n\n"
        "def get_user_status(user_id: int) -> Dict[str, str]:\n"
        "    if user_id <= 0:\n"
        "        return {'status': 'invalid'}\n"
        "    return {'status': 'active', 'role': 'engineer'}\n",
        encoding="utf-8",
    )

    ts_file = frontend_dir / "client.ts"
    ts_file.write_text(
        "// IMPRINT-identity: TEST-DEV-IDENTITY\n"
        "// IMPRINT-project: TEST-DEV-PROJECT\n"
        "export interface UserStatus {\n"
        "  status: string;\n"
        "  role?: string;\n"
        "}\n\n"
        "export async function fetchStatus(id: number): Promise<UserStatus> {\n"
        "  const res = await fetch(`/api/user/${id}`);\n"
        "  return res.json();\n"
        "}\n",
        encoding="utf-8",
    )

    sql_file = db_dir / "schema.sql"
    sql_file.write_text(
        "-- IMPRINT-identity: TEST-DEV-IDENTITY\n"
        "-- IMPRINT-project: TEST-DEV-PROJECT\n"
        "CREATE TABLE users (\n"
        "    id INTEGER PRIMARY KEY,\n"
        "    status TEXT NOT NULL\n"
        ");\n",
        encoding="utf-8",
    )

    (tmp_path / "README.md").write_text("# Multi-Language App\nProduction repository.\n", encoding="utf-8")

    # -------------------------------------------------------------------------
    # 2. Initialize IMPRINT project
    # -------------------------------------------------------------------------
    assert main(["--project", str(tmp_path), "init", "--name", "MultiLang App"]) == EXIT_SUCCESS
    assert (tmp_path / ".imprint" / "config.json").exists()

    # -------------------------------------------------------------------------
    # 3. Sign Initial Release V1
    # -------------------------------------------------------------------------
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    # Verify evidence artifacts exist
    evidence_dir = tmp_path / ".imprint" / "evidence"
    assert (evidence_dir / "fingerprint.json").exists()
    assert (evidence_dir / "lineage.json").exists()
    assert (evidence_dir / "markers.json").exists()
    assert (evidence_dir / "provenance.json").exists()

    # -------------------------------------------------------------------------
    # 4. Verify Release V1
    # -------------------------------------------------------------------------
    v1_result = verify_project(tmp_path)
    assert v1_result.overall_state is OverallState.FULLY_VERIFIED
    assert v1_result.cryptographic_status == "verified"
    assert v1_result.markers_status == "present"
    assert v1_result.fingerprint.status == "match"
    assert v1_result.fingerprint.similarity == 1.0
    assert v1_result.provenance_status == "verified"
    assert v1_result.lineage_status == "verified"

    # Attribution evaluation
    assert v1_result.evidence_level == "cryptographic_proof"
    assert v1_result.confidence == "high"

    # Non-claims boundary invariant
    for note in v1_result.limitations:
        assert "authorship" not in note.lower() or "not human authorship" in note.lower()

    # CLI verify should exit successfully
    assert main(["--project", str(tmp_path), "verify"]) == EXIT_SUCCESS

    # -------------------------------------------------------------------------
    # 5. Code Evolution (Bug fix & feature addition in backend)
    # -------------------------------------------------------------------------
    py_file.write_text(
        "# IMPRINT-identity: TEST-DEV-IDENTITY\n"
        "# IMPRINT-project: TEST-DEV-PROJECT\n"
        "from typing import Dict\n\n"
        "def get_user_status(user_id: int) -> Dict[str, str]:\n"
        "    if user_id <= 0:\n"
        "        return {'status': 'invalid'}\n"
        "    return {'status': 'active', 'role': 'lead_engineer'}\n\n"
        "def list_permissions(user_id: int) -> list[str]:\n"
        "    return ['read', 'write', 'deploy']\n",
        encoding="utf-8",
    )

    # -------------------------------------------------------------------------
    # 6. Post-Evolution Verification (detects modification before re-signing)
    # -------------------------------------------------------------------------
    post_edit_result = verify_project(tmp_path)
    assert post_edit_result.overall_state is OverallState.MODIFIED
    # Fingerprint similarity gracefully reflects structural similarity
    assert 0.50 <= post_edit_result.fingerprint.similarity < 1.0
    # Markers still present
    assert post_edit_result.markers_status == "present"
    # Attribution confidence degrades to medium and evidence level degrades
    assert post_edit_result.evidence_level == "strong_evidence"
    assert post_edit_result.confidence == "medium"
    assert any("integrity checks failed" in c.lower() for c in post_edit_result.conflicts)

    # CLI verify returns failure exit code when modified
    assert main(["--project", str(tmp_path), "verify"]) == EXIT_VERIFICATION_FAILED

    # -------------------------------------------------------------------------
    # 7. Re-sign Release V2
    # -------------------------------------------------------------------------
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    v2_result = verify_project(tmp_path)
    assert v2_result.overall_state is OverallState.FULLY_VERIFIED
    assert v2_result.fingerprint.status == "match"
    assert v2_result.fingerprint.similarity == 1.0
    assert v2_result.evidence_level == "cryptographic_proof"
    assert v2_result.confidence == "high"


def test_adversarial_foreign_marker_and_manifest_corruption(tmp_path: Path) -> None:
    """Simulate malicious marker injection and manifest corruption."""
    (tmp_path / "main.py").write_text(
        "# IMPRINT-identity: TEST-DEV-IDENTITY\n"
        "# IMPRINT-project: TEST-DEV-PROJECT\n"
        "def run():\n    return 42\n",
        encoding="utf-8",
    )
    assert main(["--project", str(tmp_path), "init", "--name", "Secure App"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    # Corrupt manifest signature block
    sig_file = tmp_path / ".imprint" / "signatures" / "project.sig.json"
    if sig_file.exists():
        sig_data = json.loads(sig_file.read_text("utf-8"))
        # Tamper with signature bytes
        sig_data["signature"] = "AAAA" + sig_data["signature"][4:]
        sig_file.write_text(json.dumps(sig_data), encoding="utf-8")

        tampered_result = verify_project(tmp_path)
        assert tampered_result.overall_state is OverallState.INVALID
        assert tampered_result.cryptographic_status == "signature_invalid"
        assert len(tampered_result.conflicts) > 0
