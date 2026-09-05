"""IMPRINT-1 sign command implementation.

Source: CLI-SPEC.md §9–§10.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from imprint.core.file_id import generate_id
from imprint.crypto.canonicalization import canonicalize_json
from imprint.crypto.hashing import hash_bytes
from imprint.crypto.signing import (
    generate_signing_keypair,
    public_key_bytes,
    sign_object,
)
from imprint.utils.time import utc_now


def run_sign(
    project_root: Path,
    release: bool = False,
    dry_run: bool = False,
    private_key: Any = None,
) -> dict[str, Any]:
    """Execute the project signing flow."""
    imprint_dir = project_root / ".imprint"
    if not imprint_dir.exists():
        raise FileNotFoundError(f"No .imprint/ directory found at {project_root}")

    manifest_path = imprint_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"No manifest.json found in {imprint_dir}")

    manifest_bytes = manifest_path.read_bytes()
    manifest_data = json.loads(manifest_bytes)
    manifest_digest = hash_bytes(manifest_bytes)

    if dry_run:
        return {
            "status": "dry_run",
            "manifest_id": manifest_data.get("manifest_id"),
            "manifest_digest": manifest_digest,
            "release": release,
        }

    # Load or generate signing key
    key_id = generate_id("K")
    if private_key is None:
        priv_key, pub_key = generate_signing_keypair()
    else:
        priv_key = private_key
        pub_key = priv_key.public_key()

    project_id = manifest_data.get("project_id", generate_id("P"))
    manifest_id = manifest_data.get("manifest_id", "")

    # Record public key in identity.json
    identity_path = imprint_dir / "identity.json"
    pub_bytes = public_key_bytes(pub_key)
    if identity_path.exists():
        try:
            id_data = json.loads(identity_path.read_text(encoding="utf-8"))
        except Exception:
            id_data = {}
    else:
        id_data = {
            "object_type": "imprint_project_identity",
            "schema_version": "1",
            "project_id": project_id,
            "name": project_root.name,
            "created_at": utc_now().isoformat(),
        }

    keys_list = id_data.setdefault("keys", [])
    keys_list.append({
        "key_id": key_id,
        "algorithm": "ed25519",
        "public_key": pub_bytes.hex(),
        "status": "active",
    })
    identity_path.write_bytes(canonicalize_json(id_data))

    sig_obj = sign_object(
        priv_key,
        manifest_data,
        signer_identity_id=project_id,
        signer_key_id=key_id,
        object_type="manifest",
        object_id=manifest_id,
        operation="sign_manifest" if not release else "sign_release",
    )

    sig_dict = sig_obj.to_dict()
    sig_bytes = canonicalize_json(sig_dict)
    (imprint_dir / "signature.json").write_bytes(sig_bytes)

    return {
        "status": "signed",
        "signature_id": sig_obj.signature_id,
        "manifest_digest": sig_obj.content_digest,
        "is_release": release,
    }
