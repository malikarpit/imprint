"""Unit tests for SHA-256 cryptographic hashing."""

import json
from pathlib import Path
import pytest
from imprint.crypto.hashing import hash_bytes, hash_file, verify_digest


def test_crypto_test_vectors():
    vec_path = Path(__file__).parent.parent / "vectors" / "crypto_vectors.json"
    if vec_path.exists():
        data = json.loads(vec_path.read_text())
        for item in data.get("sha256", []):
            inp = item["input"].encode("utf-8")
            expected = item["expected_hex"]
            assert hash_bytes(inp) == expected


def test_verify_digest():
    sample = b"hello imprint"
    digest = hash_bytes(sample)
    assert verify_digest(digest, digest)
    assert not verify_digest(digest, "0" * 64)
