"""IMPRINT-1 private registry — identity records.

Source: REGISTRY-SPEC.md §5–§8.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from imprint.core.exceptions import DuplicateIdentifierError, NotFoundError, RegistryError
from imprint.core.identity import MasterIdentity, RootIdentity
from imprint.vault.storage import VaultStorage


class IdentityRegistry:
    """CRUD operations for root/master identity records in IMPRINT-PRIVATE/registry/."""

    def __init__(self, vault: VaultStorage) -> None:
        self._vault = vault

    # -- Root identity -----------------------------------------------------

    def save_root(self, root: RootIdentity) -> None:
        self._vault.write_json(
            f"identities/root/{root.root_id}.json",
            _root_to_dict(root),
        )

    def load_root(self, root_id: str) -> dict[str, Any]:
        try:
            return self._vault.read_json(f"identities/root/{root_id}.json")
        except Exception as exc:
            raise NotFoundError(f"Root identity {root_id!r} not found.") from exc

    def list_roots(self) -> list[str]:
        return self._vault.list_files("identities/root")

    # -- Master identity ---------------------------------------------------

    def save_master(self, master: MasterIdentity) -> None:
        self._vault.write_json(
            f"identities/master/{master.master_id}.json",
            _master_to_dict(master),
        )

    def load_master(self, master_id: str) -> dict[str, Any]:
        try:
            return self._vault.read_json(f"identities/master/{master_id}.json")
        except Exception as exc:
            raise NotFoundError(f"Master identity {master_id!r} not found.") from exc

    def list_masters(self) -> list[str]:
        return self._vault.list_files("identities/master")


def _root_to_dict(root: RootIdentity) -> dict[str, Any]:
    return {
        "root_id": root.root_id,
        "current_master_id": root.current_master_id,
        "created_at": root.created_at.isoformat(),
        "status": root.status.value,
        "recovery_reference": root.recovery_reference,
        "historical_master_ids": list(root.historical_master_ids),
    }


def _master_to_dict(master: MasterIdentity) -> dict[str, Any]:
    return {
        "master_id": master.master_id,
        "root_id": master.root_id,
        "generation": master.generation,
        "status": master.status.value,
        "created_at": master.created_at.isoformat(),
        "successor_id": master.successor_id,
        "predecessor_id": master.predecessor_id,
    }
