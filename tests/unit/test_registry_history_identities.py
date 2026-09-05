"""Unit tests for registry history audit log and identity storage."""

from __future__ import annotations

import pytest
from pathlib import Path

from imprint.core.exceptions import NotFoundError
from imprint.core.file_id import generate_id
from imprint.core.identity import (
    IdentityLifecycleRecord,
    IdentityStatus,
    LifecycleEventType,
    MasterIdentity,
    RootIdentity,
)
from imprint.registry.history import HistoryRegistry
from imprint.registry.identities import IdentityRegistry
from imprint.utils.time import utc_now
from imprint.vault.storage import VaultStorage


@pytest.fixture
def temp_vault(tmp_path: Path) -> VaultStorage:
    return VaultStorage(tmp_path / "vault")


def test_history_registry_append_and_read(temp_vault: VaultStorage) -> None:
    history = HistoryRegistry(temp_vault)

    # Reading empty history returns empty list
    assert history.read_events() == []

    now = utc_now()
    event_1 = IdentityLifecycleRecord(
        event_id=generate_id("EV"),
        event_type=LifecycleEventType.IDENTITY_CREATED,
        subject_id=generate_id("M1"),
        recorded_at=now,
        reason="initial creation",
    )
    subj_a = generate_id("M1")
    event_2 = IdentityLifecycleRecord(
        event_id=generate_id("EV"),
        event_type=LifecycleEventType.KEY_ROTATED,
        subject_id=subj_a,
        recorded_at=now,
        old_key_id=generate_id("K"),
        new_key_id=generate_id("K"),
        reason="routine rotation",
    )
    event_3 = IdentityLifecycleRecord(
        event_id=generate_id("EV"),
        event_type=LifecycleEventType.IDENTITY_CREATED,
        subject_id=subj_a,
        recorded_at=now,
        reason="secondary identity",
    )

    history.append_event(event_1)
    history.append_event(event_2)
    history.append_event(event_3)

    all_events = history.read_events()
    assert len(all_events) == 3

    # Filtered by subject_id
    filtered = history.read_events(subj_a)
    assert len(filtered) == 2


def test_identity_registry_root_crud(temp_vault: VaultStorage) -> None:
    identities = IdentityRegistry(temp_vault)

    root_id = generate_id("R")
    master_id = generate_id("M1")
    root = RootIdentity(
        root_id=root_id,
        current_master_id=master_id,
        created_at=utc_now(),
        status=IdentityStatus.ACTIVE,
    )
    identities.save_root(root)

    loaded = identities.load_root(root_id)
    assert loaded["root_id"] == root_id
    assert loaded["current_master_id"] == master_id

    roots = identities.list_roots()
    assert any(root_id in r for r in roots)

    with pytest.raises(NotFoundError):
        identities.load_root(generate_id("R"))


def test_identity_registry_master_crud(temp_vault: VaultStorage) -> None:
    identities = IdentityRegistry(temp_vault)

    root_id = generate_id("R")
    master_id = generate_id("M1")
    master = MasterIdentity(
        master_id=master_id,
        root_id=root_id,
        generation=1,
        status=IdentityStatus.ACTIVE,
        created_at=utc_now(),
    )
    identities.save_master(master)

    loaded = identities.load_master(master_id)
    assert loaded["master_id"] == master_id
    assert loaded["generation"] == 1

    masters = identities.list_masters()
    assert any(master_id in m for m in masters)

    with pytest.raises(NotFoundError):
        identities.load_master(generate_id("M1"))
