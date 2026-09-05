"""IMPRINT-1 private registry — project records.

Source: REGISTRY-SPEC.md §9.
"""

from __future__ import annotations

from typing import Any, Optional

from imprint.core.exceptions import NotFoundError
from imprint.core.project import ProjectIdentity
from imprint.vault.storage import VaultStorage


class ProjectRegistry:
    """CRUD for project records in IMPRINT-PRIVATE/registry/."""

    def __init__(self, vault: VaultStorage) -> None:
        self._vault = vault

    def save(self, project: ProjectIdentity) -> None:
        self._vault.write_json(
            f"projects/{project.project_id}.json",
            _project_to_dict(project),
        )

    def load(self, project_id: str) -> dict[str, Any]:
        try:
            return self._vault.read_json(f"projects/{project_id}.json")
        except Exception as exc:
            raise NotFoundError(f"Project {project_id!r} not found.") from exc

    def list_projects(self) -> list[str]:
        return self._vault.list_files("projects")


def _project_to_dict(proj: ProjectIdentity) -> dict[str, Any]:
    return {
        "project_id": proj.project_id,
        "owner_identity_id": proj.owner_identity_id,
        "current_name": proj.current_name,
        "status": proj.status.value,
        "repository_refs": proj.repository_refs,
        "policy_id": proj.policy_id,
        "name_history": [
            {"name": nr.name, "observed_at": nr.observed_at.isoformat()}
            for nr in proj.name_history
        ],
        "contributors": [
            {"identity_id": c.identity_id, "role": c.role.value}
            for c in proj.contributors
        ],
    }
