"""Unit tests for IMPRINT identity model and validation."""

import json
from pathlib import Path
import pytest

from imprint.core.exceptions import ValidationError
from imprint.core.file_id import generate_id, validate_id
from imprint.core.identity import (
    IdentityStatus,
    MasterIdentity,
    RootIdentity,
    Visibility,
)


def test_generate_and_validate_id():
    for prefix in ["R", "M1", "P", "F", "V", "K", "S", "MF", "FP", "L", "VR", "EV"]:
        new_id = generate_id(prefix)
        assert new_id.startswith(f"IMPRINT-{prefix}-")
        validate_id(new_id, prefix)


def test_invalid_ids():
    with pytest.raises(ValidationError):
        validate_id("invalid-id", "P")
    with pytest.raises(ValidationError):
        validate_id("IMPRINT-P-short", "P")
    with pytest.raises(ValidationError):
        validate_id("IMPRINT-R-0123456789", "P")  # Wrong prefix


def test_identity_vectors():
    vec_path = Path(__file__).parent.parent / "vectors" / "identity_vectors.json"
    if vec_path.exists():
        data = json.loads(vec_path.read_text())
        for valid_id in data.get("valid_ids", []):
            prefix = valid_id.split("-")[1]
            validate_id(valid_id, prefix)
        for invalid_id in data.get("invalid_ids", []):
            with pytest.raises(ValidationError):
                validate_id(invalid_id)


def test_root_and_master_identity():
    root_id = generate_id("R")
    master_id = generate_id("M1")

    root = RootIdentity(root_id=root_id, current_master_id=master_id)
    assert root.root_id == root_id
    assert root.current_master_id == master_id

    master = MasterIdentity(master_id=master_id, root_id=root_id, generation=1)
    assert master.status == IdentityStatus.ACTIVE
    assert master.generation == 1
