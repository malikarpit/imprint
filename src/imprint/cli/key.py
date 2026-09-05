"""IMPRINT-1 key management CLI command implementation.

Source: CLI-SPEC.md §17–§20, KEY-MANAGEMENT.md.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from imprint.core.file_id import generate_id
from imprint.crypto.signing import generate_signing_keypair, public_key_bytes


def run_key_generate() -> dict[str, Any]:
    """Generate a new Ed25519 signing keypair and return public info."""
    priv, pub = generate_signing_keypair()
    pub_bytes = public_key_bytes(pub)
    key_id = generate_id("K")

    return {
        "status": "generated",
        "key_id": key_id,
        "algorithm": "ed25519",
        "public_key_hex": pub_bytes.hex(),
    }


def run_key_list(project_root: Path) -> list[dict[str, Any]]:
    """List public keys associated with project."""
    identity_file = project_root / ".imprint" / "identity.json"
    if not identity_file.exists():
        return []

    try:
        data = json.loads(identity_file.read_text(encoding="utf-8"))
        return data.get("keys", [])
    except Exception:
        return []
