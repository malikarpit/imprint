"""IMPRINT-1 private registry — lifecycle event history.

Source: IDENTITY-LIFECYCLE.md §24 — append-only audit log (no secrets).
"""

from __future__ import annotations

import json
from typing import Any

from imprint.core.identity import IdentityLifecycleRecord
from imprint.vault.storage import VaultStorage


class HistoryRegistry:
    """Append-only lifecycle event log in IMPRINT-PRIVATE/registry/history/."""

    def __init__(self, vault: VaultStorage) -> None:
        self._vault = vault

    def append_event(self, event: IdentityLifecycleRecord) -> None:
        """Append an event to the audit log."""
        record = _event_to_dict(event)
        # Append to JSONL file for efficient append-only access.
        path = self._vault.root / "history" / "events.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")

    def read_events(self, subject_id: str | None = None) -> list[dict[str, Any]]:
        """Read lifecycle events, optionally filtered by subject_id."""
        path = self._vault.root / "history" / "events.jsonl"
        if not path.exists():
            return []
        events: list[dict[str, Any]] = []
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                record = json.loads(line)
                if subject_id and record.get("subject_id") != subject_id:
                    continue
                events.append(record)
        return events


def _event_to_dict(event: IdentityLifecycleRecord) -> dict[str, Any]:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type.value,
        "subject_id": event.subject_id,
        "recorded_at": event.recorded_at.isoformat(),
        "reason": event.reason,
        "old_key_id": event.old_key_id,
        "new_key_id": event.new_key_id,
        "successor_id": event.successor_id,
    }
