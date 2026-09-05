"""Integration test for private registry storage and retrieval."""

from pathlib import Path
import tempfile
import pytest

from imprint.core.file_id import generate_id
from imprint.core.project import ProjectIdentity
from imprint.registry.projects import ProjectRegistry
from imprint.vault.storage import VaultStorage


def test_registry_project_crud():
    with tempfile.TemporaryDirectory() as tmp_dir:
        vault = VaultStorage(vault_dir=Path(tmp_dir))
        reg = ProjectRegistry(vault)

        proj_id = generate_id("P")
        owner_id = generate_id("M1")
        proj = ProjectIdentity(
            project_id=proj_id,
            owner_identity_id=owner_id,
            current_name="Registry Test Project",
        )

        reg.save(proj)
        loaded = reg.load(proj_id)

        assert loaded["project_id"] == proj_id
        assert loaded["current_name"] == "Registry Test Project"
        assert len(reg.list_projects()) == 1
