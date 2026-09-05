"""IMPRINT-1 project-domain models.

Source: IDENTITY-MODEL.md §9–§10, IMPRINT-1-SPEC.md §22.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Mapping, Optional, Sequence

from .exceptions import InvariantViolation, ProjectError, ValidationError
from .identity import _validate_id, ContributorRole


# ---------------------------------------------------------------------------
# Project status — PROJECT section in IDENTITY-MODEL.md §9.
# ---------------------------------------------------------------------------

class ProjectStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    RETIRED = "retired"


# ---------------------------------------------------------------------------
# Immutable name record — IDENTITY-MODEL.md §9 (project name ≠ project identity).
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ProjectNameRecord:
    """A timestamped name entry for audit/history.

    Changing the project name does not change the project ID.
    """

    name: str
    observed_at: datetime

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValidationError("Project name must not be empty.")
        if self.observed_at.tzinfo is None:
            raise ValidationError("observed_at must be timezone-aware.")


# ---------------------------------------------------------------------------
# Contributor entry.
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class Contributor:
    """Associates an identity with a project role."""

    identity_id: str
    role: ContributorRole
    display_name: Optional[str] = None


ContributorRecord = Contributor


# ---------------------------------------------------------------------------
# Project identity — IDENTITY-MODEL.md §9.
# ---------------------------------------------------------------------------

@dataclass
class ProjectIdentity:
    """Logical project identity — immutable ID, mutable name.

    project_id uses prefix ``IMPRINT-P-``.
    """

    project_id: str
    owner_identity_id: str
    current_name: str
    status: ProjectStatus = ProjectStatus.ACTIVE
    name_history: list[ProjectNameRecord] = field(default_factory=list)
    repository_refs: list[str] = field(default_factory=list)
    policy_id: Optional[str] = None
    contributors: list[Contributor] = field(default_factory=list)
    signer_ids: list[str] = field(default_factory=list)
    parent_project_id: Optional[str] = None
    fork_of_project_id: Optional[str] = None
    created_at: Optional[datetime] = None
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_id(self.project_id, "IMPRINT-P-")
        if not self.current_name or not self.current_name.strip():
            raise ValidationError("Project must have a non-empty name.")
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)
        if not self.name_history:
            self.name_history.append(ProjectNameRecord(name=self.current_name, observed_at=self.created_at))

    # -- mutations ----------------------------------------------------------

    def rename(self, new_name: str, at: Optional[datetime] = None) -> None:
        """Rename the project.  The project_id remains unchanged.

        Source: IDENTITY-MODEL.md §9 — "may later become … without changing
        the project ID".
        """
        if not new_name or not new_name.strip():
            raise ProjectError("New project name must not be empty.")
        if at is None:
            at = datetime.now(timezone.utc)
        if at.tzinfo is None:
            raise ValidationError("Rename timestamp must be timezone-aware.")
        self.name_history.append(ProjectNameRecord(name=new_name, observed_at=at))
        self.current_name = new_name

    def add_contributor(self, contributor: Contributor) -> None:
        """Add a contributor ensuring no duplicate identity+role pairs."""
        for existing in self.contributors:
            if existing.identity_id == contributor.identity_id and existing.role == contributor.role:
                raise InvariantViolation(
                    f"Contributor {contributor.identity_id!r} already has role {contributor.role.value!r}."
                )
        self.contributors.append(contributor)
