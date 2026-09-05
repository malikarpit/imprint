"""Unit tests for marker extraction, injection, stripping, and validation."""

import pytest
from imprint.markers.engine import (
    extract_markers,
    inject_header_marker,
    strip_markers,
    validate_markers,
)
from imprint.markers.rules import MarkerStatus


def test_marker_injection_and_extraction():
    content = "def calculate(a, b):\n    return a + b\n"
    identity_id = "IMPRINT-P-testproject12345"
    project_id = "IMPRINT-P-testproject12345"

    injected = inject_header_marker(content, identity_id, project_id, comment_prefix="#")
    assert identity_id in injected

    markers = extract_markers(injected, "test.py")
    assert len(markers) > 0

    status = validate_markers(markers, expected_identity=identity_id, expected_project=project_id)
    assert status == MarkerStatus.PRESENT


def test_marker_stripping():
    content = "# IMPRINT-identity: IMPRINT-P-test1234  IMPRINT-project: IMPRINT-P-test1234\nprint('hello')\n"
    stripped = strip_markers(content)
    assert "IMPRINT-identity" not in stripped
    assert "print('hello')" in stripped
