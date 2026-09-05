"""Adversarial and security tests per SECURITY-TESTING.md."""

import pytest
from imprint.core.artifact import ArtifactLineageEvent, LineageType
from imprint.core.exceptions import InvariantViolation, ValidationError
from imprint.core.file_id import generate_id
from imprint.utils.paths import normalize_relative_path
from imprint.utils.time import utc_now


def test_path_traversal_rejection():
    dangerous_paths = [
        "../etc/passwd",
        "../../secret",
        "foo/../../bar",
        "/etc/shadow",
        "~/.ssh/id_rsa",
    ]
    for p in dangerous_paths:
        with pytest.raises(ValidationError):
            normalize_relative_path(p)


def test_lineage_cycle_guard():
    art_id = generate_id("F")
    with pytest.raises(InvariantViolation):
        ArtifactLineageEvent(
            event_id=generate_id("L"),
            lineage_type=LineageType.DERIVED,
            source_artifact_id=art_id,
            target_artifact_id=art_id,
            recorded_at=utc_now(),
        )
