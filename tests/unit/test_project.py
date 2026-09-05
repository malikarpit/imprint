"""Unit tests for Project identity model."""

import pytest
from imprint.core.file_id import generate_id
from imprint.core.project import ContributorRecord, ContributorRole, ProjectIdentity, ProjectStatus


def test_project_creation_and_rename():
    proj_id = generate_id("P")
    owner_id = generate_id("M1")

    proj = ProjectIdentity(
        project_id=proj_id,
        owner_identity_id=owner_id,
        current_name="Original Name",
    )

    assert proj.project_id == proj_id
    assert proj.current_name == "Original Name"
    assert proj.status == ProjectStatus.ACTIVE
    assert len(proj.name_history) == 1

    # Rename preserves project_id
    proj.rename("New Project Name")
    assert proj.project_id == proj_id
    assert proj.current_name == "New Project Name"
    assert len(proj.name_history) == 2


def test_project_contributors():
    proj = ProjectIdentity(
        project_id=generate_id("P"),
        owner_identity_id=generate_id("M1"),
        current_name="Collab Project",
    )

    contrib_id = generate_id("M1")
    proj.add_contributor(ContributorRecord(identity_id=contrib_id, role=ContributorRole.MAINTAINER))
    assert len(proj.contributors) == 1
    assert proj.contributors[0].role == ContributorRole.MAINTAINER
