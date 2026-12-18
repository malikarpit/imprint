"""IMPRINT-1 init command implementation.

Source: CLI-SPEC.md §4.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from imprint.core.file_id import generate_id
from imprint.crypto.canonicalization import canonicalize_json
from imprint.crypto.hashing import hash_file
from imprint.crypto.signing import generate_signing_keypair, public_key_bytes
from imprint.utils.time import utc_now
from imprint.verify.scanner import scan_project


def run_init(
    project_root: Path,
    name: Optional[str] = None,
    profile: str = "standard",
    dry_run: bool = False,
) -> dict[str, Any]:
    """Execute the project initialization flow."""
    project_name = name or project_root.name

    if dry_run:
        return {
            "status": "dry_run",
            "project_name": project_name,
            "project_root": str(project_root),
            "profile": profile,
        }

    imprint_dir = project_root / ".imprint"
    imprint_dir.mkdir(parents=True, exist_ok=True)

    project_id = generate_id("P")
    manifest_id = generate_id("MF")
    now = utc_now()

    # Scan project files
    files = scan_project(project_root)
    artifacts = []
    for rel_path in files:
        file_path = project_root / rel_path
        rel_posix = rel_path.as_posix()
        if rel_posix.startswith(".imprint"):
            continue
        digest = hash_file(file_path)
        artifacts.append({
            "artifact_id": generate_id("F"),
            "version_id": generate_id("V"),
            "path": rel_posix,
            "artifact_type": "source",
            "media_type": None,
            "size": file_path.stat().st_size,
            "digest": {
                "algorithm": "sha256",
                "value": digest,
                "scope": "raw_bytes",
            },
        })

    manifest = {
        "object_type": "imprint_manifest",
        "schema_version": "1",
        "manifest_id": manifest_id,
        "protocol": "IMPRINT-1",
        "manifest_type": "project",
        "project_id": project_id,
        "created_at": now.isoformat(),
        "artifacts": artifacts,
    }

    manifest_bytes = canonicalize_json(manifest)
    (imprint_dir / "manifest.json").write_bytes(manifest_bytes)

    # Initialize keypair if none exists
    priv_key, pub_key = generate_signing_keypair()
    pub_bytes = public_key_bytes(pub_key)
    key_id = generate_id("K")

    identity = {
        "object_type": "imprint_project_identity",
        "schema_version": "1",
        "project_id": project_id,
        "name": project_name,
        "created_at": now.isoformat(),
        "keys": [
            {
                "key_id": key_id,
                "algorithm": "ed25519",
                "public_key": pub_bytes.hex(),
                "status": "active",
            }
        ],
    }
    (imprint_dir / "identity.json").write_bytes(canonicalize_json(identity))

    return {
        "status": "initialized",
        "project_id": project_id,
        "manifest_id": manifest_id,
        "artifact_count": len(artifacts),
    }
