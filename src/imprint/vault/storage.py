"""IMPRINT-1 vault storage.

Manages the ``IMPRINT-PRIVATE/vault/`` directory with secure file permissions.

Source: KEY-MANAGEMENT.md §10, §16; CLI-SPEC.md §35 (atomic writes).
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Optional

from imprint.core.exceptions import VaultError
from imprint.utils.platform import (
    ensure_private_directory,
    set_private_file_permissions,
)


class VaultStorage:
    """Manages persistent storage of vault objects in IMPRINT-PRIVATE.

    All files are created with 0600 permissions.  Writes use atomic
    rename (write-to-temp → os.rename) per CLI-SPEC.md §35.
    """

    def __init__(self, vault_root: Optional[Path] = None, vault_dir: Optional[Path] = None) -> None:
        root = vault_root or vault_dir
        if root is None:
            root = Path("IMPRINT-PRIVATE/vault")
        self._root = Path(root)
        ensure_private_directory(self._root)

    @property
    def root(self) -> Path:
        return self._root

    def _subdir(self, name: str) -> Path:
        """Ensure a subdirectory exists and return its path."""
        return ensure_private_directory(self._root / name)

    # -- Raw byte storage --------------------------------------------------

    def write_bytes(self, relative: str, data: bytes) -> Path:
        """Atomically write *data* to *relative* inside the vault."""
        target = self._root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=target.parent)
        try:
            os.write(fd, data)
            os.close(fd)
            os.rename(tmp, target)
        except Exception as exc:
            os.close(fd) if not os.get_inheritable(fd) else None
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise VaultError(f"Failed to write {relative}: {exc}") from exc
        set_private_file_permissions(target)
        return target

    def read_bytes(self, relative: str) -> bytes:
        """Read bytes from a vault file."""
        target = self._root / relative
        if not target.exists():
            raise VaultError(f"Vault file not found: {relative}")
        return target.read_bytes()

    # -- JSON object storage -----------------------------------------------

    def write_json(self, relative: str, obj: Any) -> Path:
        """Atomically write a JSON-serializable object."""
        data = json.dumps(obj, indent=2, sort_keys=True).encode("utf-8")
        return self.write_bytes(relative, data)

    def read_json(self, relative: str) -> Any:
        """Read and parse a JSON file."""
        data = self.read_bytes(relative)
        try:
            return json.loads(data)
        except json.JSONDecodeError as exc:
            raise VaultError(f"Invalid JSON in {relative}: {exc}") from exc

    # -- Existence and deletion --------------------------------------------

    def exists(self, relative: str) -> bool:
        return (self._root / relative).exists()

    def delete(self, relative: str) -> None:
        """Delete a vault file.  No error if absent."""
        target = self._root / relative
        target.unlink(missing_ok=True)

    def list_files(self, subdir: str = "") -> list[str]:
        """List files in a vault subdirectory."""
        d = self._root / subdir
        if not d.is_dir():
            return []
        return [f.name for f in d.iterdir() if f.is_file()]
