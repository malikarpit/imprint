"""Unit tests for Manifest creation and artifact bindings."""

import pytest
from imprint.core.exceptions import DuplicateIdentifierError, ValidationError
from imprint.core.file_id import generate_id
from imprint.core.manifest import ArtifactBinding, Manifest, ManifestType


def test_manifest_creation():
    manifest_id = generate_id("MF")
    project_id = generate_id("P")
    art_id = generate_id("F")
    ver_id = generate_id("V")

    binding = ArtifactBinding(
        artifact_id=art_id,
        version_id=ver_id,
        path="src/main.py",
        digest_algorithm="sha256",
        content_digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
    )

    manifest = Manifest(
        manifest_id=manifest_id,
        manifest_type=ManifestType.PROJECT,
        project_id=project_id,
        artifacts=[binding],
    )

    assert manifest.manifest_id == manifest_id
    assert manifest.protocol == "IMPRINT-1"
    assert len(manifest.artifacts) == 1


def test_duplicate_artifact_binding_rejection():
    manifest_id = generate_id("MF")
    project_id = generate_id("P")
    art_id = generate_id("F")
    ver_id = generate_id("V")

    binding = ArtifactBinding(
        artifact_id=art_id,
        version_id=ver_id,
        path="src/main.py",
        content_digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
    )

    with pytest.raises(DuplicateIdentifierError):
        Manifest(
            manifest_id=manifest_id,
            manifest_type=ManifestType.PROJECT,
            project_id=project_id,
            artifacts=[binding, binding],  # Duplicate binding
        )
