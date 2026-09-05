"""Unit tests for IMPRINT-1 capabilities and support matrix."""

import pytest
from imprint.capabilities import (
    TIER_1_LANGUAGES,
    format_capabilities_table,
    get_all_capabilities,
    get_language_support,
)


def test_tier1_languages_completeness():
    expected_langs = {"python", "c", "cpp", "javascript", "typescript", "html", "css", "sql"}
    assert set(TIER_1_LANGUAGES.keys()) == expected_langs


def test_get_language_support_by_id_and_ext():
    py = get_language_support("python")
    assert py is not None
    assert py.display_name == "Python"
    assert ".py" in py.file_extensions
    assert py.ast_supported is True
    assert py.fingerprint_supported is True

    ts = get_language_support(".ts")
    assert ts is not None
    assert ts.language_id == "typescript"

    c = get_language_support(".h")
    assert c is not None
    assert c.language_id == "c"

    none_res = get_language_support(".unknown123")
    assert none_res is None


from imprint.version import IMPLEMENTATION_VERSION


def test_get_all_capabilities_payload():
    caps = get_all_capabilities()
    assert caps["engine_version"] == IMPLEMENTATION_VERSION
    assert "python" in caps["tier_1_languages"]
    assert "json" in caps["supported_metadata_formats"]
    assert caps["feature_flags"]["preflight_diagnostics"] is True


def test_format_capabilities_table():
    table = format_capabilities_table()
    assert "IMPRINT CAPABILITIES & SUPPORT MATRIX" in table
    assert "Python" in table
    assert "TypeScript" in table
    assert "METADATA & CONFIGURATION FORMATS" in table
