"""IMPRINT-1 key record models, scopes, and lifecycle state transitions.

Source: KEY-MANAGEMENT.md §4, §15; CRYPTOGRAPHIC-SPEC.md §8.
Enforces key scopes, rotation history, and transition validation (e.g. revoked
keys cannot sign or be reactivated).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
import re
from typing import Optional, Sequence

from imprint.core.exceptions import ValidationError
from imprint.core.file_id import _ID_RE


class KeyLifecycleError(ValidationError):
    """Raised when key lifecycle transitions or invariants are violated."""


class KeyScope(StrEnum):
    """Key authorization scope per KEY-MANAGEMENT.md §4."""

    ROOT = "root"
    MASTER = "master"
    PROJECT = "project"
    RELEASE = "release"
    CI = "ci"
    VERIFICATION = "verification"


class KeyStatus(StrEnum):
    """Key activation status per KEY-MANAGEMENT.md §15."""

    ACTIVE = "active"
    RETIRED = "retired"
    REVOKED = "revoked"
    HISTORICAL = "historical"


@dataclass(frozen=True, slots=True)
class KeyRecord:
    """Non-secret public key metadata with scope and rotation linkage."""

    key_id: str
    algorithm: str
    scope: KeyScope
    public_key: bytes
    status: KeyStatus = KeyStatus.ACTIVE
    owner_id: Optional[str] = None
    predecessor_key_id: Optional[str] = None
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if not self.key_id.startswith("IMPRINT-K-") and not _ID_RE.match(self.key_id):
            raise KeyLifecycleError(f"Invalid IMPRINT key ID format: {self.key_id!r}")
        if self.algorithm.lower() == "ed25519" and len(self.public_key) != 32:
            raise KeyLifecycleError(f"Ed25519 public key must contain exactly 32 bytes, got {len(self.public_key)}")
        if self.predecessor_key_id and self.predecessor_key_id == self.key_id:
            raise KeyLifecycleError(f"A key cannot be its own predecessor: {self.key_id}")


class KeyStore:
    """Metadata repository managing key lifecycle states and rotation chains."""

    def __init__(self) -> None:
        self._records: dict[str, KeyRecord] = {}

    def register(self, record: KeyRecord) -> None:
        """Register a new key record."""
        if record.key_id in self._records:
            raise KeyLifecycleError(f"Key {record.key_id} is already registered.")
        self._records[record.key_id] = record

    def get(self, key_id: str) -> KeyRecord:
        """Retrieve key record by ID."""
        if key_id not in self._records:
            raise KeyLifecycleError(f"Key {key_id} not found in store.")
        return self._records[key_id]

    def has(self, key_id: str) -> bool:
        """Return True if key exists."""
        return key_id in self._records

    def list_keys(
        self,
        scope: Optional[KeyScope] = None,
        status: Optional[KeyStatus] = None,
    ) -> list[KeyRecord]:
        """List keys matching optional scope and status filters."""
        results: list[KeyRecord] = []
        for rec in self._records.values():
            if scope is not None and rec.scope != scope:
                continue
            if status is not None and rec.status != status:
                continue
            results.append(rec)
        return sorted(results, key=lambda r: r.key_id)

    def transition(self, key_id: str, new_status: KeyStatus, reason: Optional[str] = None) -> KeyRecord:
        """Transition key lifecycle state, strictly validating permitted transitions."""
        current = self.get(key_id)
        if current.status == new_status:
            return current

        # Permitted transitions per KEY-MANAGEMENT.md §15:
        # ACTIVE -> RETIRED, REVOKED
        # RETIRED -> HISTORICAL, REVOKED
        # HISTORICAL -> REVOKED
        # REVOKED keys are terminal and CANNOT transition to any other state!
        valid_transitions: dict[KeyStatus, set[KeyStatus]] = {
            KeyStatus.ACTIVE: {KeyStatus.RETIRED, KeyStatus.REVOKED},
            KeyStatus.RETIRED: {KeyStatus.HISTORICAL, KeyStatus.REVOKED},
            KeyStatus.HISTORICAL: {KeyStatus.REVOKED},
            KeyStatus.REVOKED: set(),
        }

        if new_status not in valid_transitions.get(current.status, set()):
            raise KeyLifecycleError(
                f"Invalid key lifecycle transition from {current.status.value} to {new_status.value}."
            )

        updated = KeyRecord(
            key_id=current.key_id,
            algorithm=current.algorithm,
            scope=current.scope,
            public_key=current.public_key,
            status=new_status,
            owner_id=current.owner_id,
            predecessor_key_id=current.predecessor_key_id,
            created_at=current.created_at,
        )
        self._records[key_id] = updated
        return updated

    def can_sign(self, key_id: str) -> bool:
        """Return True if key is authorized to sign (must be ACTIVE)."""
        if not self.has(key_id):
            return False
        return self.get(key_id).status == KeyStatus.ACTIVE
