"""Tests for scanner and validator modules."""

import json
from pathlib import Path
from imprint.verify.scanner import scan_project, discover_imprint_dir
from imprint.verify.validator import verify_project
from imprint.core.project import ProjectIdentity
from imprint.core.manifest import Manifest, ManifestType, ArtifactBinding
from imprint.core.file_id import generate_id
from imprint.crypto.hashing import hash_file
from imprint.crypto.signing import generate_signing_keypair, sign_object, public_key_bytes
from imprint.verify.report import OverallState


def test_scan_project_and_discover(tmp_path):
    proj_dir = tmp_path / "scan_val_proj"
    proj_dir.mkdir()
    (proj_dir / "lib.py").write_text("def add(a, b): return a + b\n")
    (proj_dir / "test.py").write_text("assert True\n")

    files = scan_project(proj_dir)
    assert len(files) == 2

    # discover_imprint_dir before init
    assert discover_imprint_dir(proj_dir) is None

    # create .imprint directory
    imprint_dir = proj_dir / ".imprint"
    imprint_dir.mkdir()
    assert discover_imprint_dir(proj_dir) == imprint_dir


def test_verify_project_roundtrip(tmp_path):
    proj_dir = tmp_path / "val_proj"
    proj_dir.mkdir()
    app_file = proj_dir / "app.py"
    app_file.write_text("print(123)\n", encoding="utf-8")

    owner_id = generate_id("R")
    proj_id = generate_id("P")
    art_id = generate_id("F")
    ver_id = generate_id("V")
    manifest_id = generate_id("MF")

    priv_key, pub_key = generate_signing_keypair()
    pub_bytes = public_key_bytes(pub_key)

    digest_val = hash_file(app_file)
    binding = ArtifactBinding(
        artifact_id=art_id,
        version_id=ver_id,
        path="app.py",
        digest_algorithm="sha256",
        content_digest=digest_val,
    )

    manifest = Manifest(
        manifest_id=manifest_id,
        manifest_type=ManifestType.PROJECT,
        project_id=proj_id,
        artifacts=[binding],
    )

    imprint_dir = proj_dir / ".imprint"
    imprint_dir.mkdir()
    manifest_path = imprint_dir / "manifest.json"
    manifest_dict = manifest.to_dict()
    manifest_path.write_text(json.dumps(manifest_dict), encoding="utf-8")

    sig = sign_object(
        priv_key,
        manifest_dict,
        signer_identity_id=owner_id,
        signer_key_id="IMPRINT-K-1234567890",
        object_type="manifest",
        object_id=manifest_id,
    )
    sig_path = imprint_dir / "signature.json"
    sig_path.write_text(json.dumps(sig.to_dict()), encoding="utf-8")

    # Also write public_key.json into .imprint for automatic resolution
    pub_path = imprint_dir / "public_key.json"
    pub_path.write_text(json.dumps({
        "key_id": "IMPRINT-K-1234567890",
        "public_key_hex": pub_bytes.hex()
    }), encoding="utf-8")

    # Test verify_project
    res = verify_project(proj_dir)
    assert res.overall_state == OverallState.FULLY_VERIFIED
    assert res.integrity.matching == 1
