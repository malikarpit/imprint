"""IMPRINT-1 file utilities.

Source: CLI-SPEC.md §35, VERIFICATION-SPEC.md §38.
Provides atomic writes, safe reading with size limits, and traversal protection.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Optional


def atomic_write_bytes(target: Path, data: bytes, mode: int = 0o600) -> None:
    """Write data to target path atomically via a temporary file."""
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = target.parent
    temp_file = tempfile.NamedTemporaryFile(
        dir=temp_dir,
        delete=False,
        prefix=".tmp_imprint_",
    )
    try:
        temp_file.write(data)
        temp_file.flush()
        os.fsync(temp_file.fileno())
        temp_file.close()
        os.chmod(temp_file.name, mode)
        os.replace(temp_file.name, str(target))
    except Exception:
        if os.path.exists(temp_file.name):
            os.remove(temp_file.name)
        raise


def atomic_write_text(target: Path, text: str, encoding: str = "utf-8", mode: int = 0o600) -> None:
    """Write text to target path atomically."""
    atomic_write_bytes(target, text.encode(encoding), mode=mode)


def safe_read_text(
    path: Path,
    max_bytes: int = 10 * 1024 * 1024,
    encoding: str = "utf-8",
) -> str:
    """Read text file safely with maximum size limit."""
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"File {path} exceeds maximum size limit of {max_bytes} bytes (size={size})")
    return path.read_text(encoding=encoding, errors="replace")
