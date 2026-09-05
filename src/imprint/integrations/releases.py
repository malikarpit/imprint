"""IMPRINT-1 release artifact packaging and signing."""

from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path
from typing import Optional

from imprint.crypto.hashing import hash_file


def compute_release_bundle_digest(archive_path: Path) -> str:
    """Compute SHA-256 digest of release archive bundle (tar.gz or zip)."""
    return hash_file(archive_path)
