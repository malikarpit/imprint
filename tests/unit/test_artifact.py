"""Unit tests for Artifact and lineage model."""

import pytest
from imprint.core.artifact import (
    ArtifactIdentity,
    ArtifactLineageEvent,
    ArtifactOrigin,
    ArtifactStatus,
    ArtifactVersion,
    LineageType,
)
from imprint.core.exceptions import InvariantViolation, ValidationError
from imprint.core.file_id import generate_id
from imprint.utils.time import utc_now


def test_artifact_versioning():
    art_id = generate_id("F")
    proj_id = generate_id("P")
    ver_id = generate_id("V")

    artifact = ArtifactIdentity(
        artifact_id=art_id,
        project_id=proj_id,
        origin=ArtifactOrigin.AUTHORED,
    )

    version = ArtifactVersion(
        version_id=ver_id,
        artifact_id=art_id,
        content_digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        path="src/app.py",
        recorded_at=utc_now(),
        size_bytes=100,
    )

    artifact.add_version(version)
    assert len(artifact.versions) == 1
    assert artifact.latest_version == version


def test_artifact_path_traversal_rejection():
    art_id = generate_id("F")
    ver_id = generate_id("V")

    with pytest.raises(ValidationError):
        ArtifactVersion(
            version_id=ver_id,
            artifact_id=art_id,
            content_digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            path="../escape.py",
            recorded_at=utc_now(),
        )


def test_artifact_self_referential_lineage_rejection():
    event_id = generate_id("L")
    art_id = generate_id("F")

    with pytest.raises(InvariantViolation):
        ArtifactLineageEvent(
            event_id=event_id,
            lineage_type=LineageType.DERIVED,
            source_artifact_id=art_id,
            target_artifact_id=art_id,  # Self-reference cycle guard
            recorded_at=utc_now(),
        )
