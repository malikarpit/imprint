"""IMPRINT-1 stable machine-readable diagnostic reason codes.

Source: DIAGNOSTICS-SPEC.md §3; PREFLIGHT-SPEC.md §5.
Enables reliable, automated programmatic ingestion and triage across CI/CD.
"""

from __future__ import annotations

from enum import StrEnum


class ReasonCode(StrEnum):
    """Stable, machine-readable reason codes for file dispositions and diagnostic failures."""

    # Discovery / Extension issues
    UNSUPPORTED_EXTENSION = "UNSUPPORTED_EXTENSION"
    UNKNOWN_LANGUAGE = "UNKNOWN_LANGUAGE"
    NO_ADAPTER = "NO_ADAPTER"
    LANGUAGE_DETECTION_UNCERTAIN = "LANGUAGE_DETECTION_UNCERTAIN"

    # Processing & Parser issues
    PARSER_ERROR = "PARSER_ERROR"
    ENCODING_ERROR = "ENCODING_ERROR"
    MALFORMED_FORMAT = "MALFORMED_FORMAT"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    ZERO_BYTE_FILE = "ZERO_BYTE_FILE"

    # Format / Media classification
    BINARY_UNSUPPORTED = "BINARY_UNSUPPORTED"
    METADATA_ONLY_FORMAT = "METADATA_ONLY_FORMAT"

    # Security & Policy
    POLICY_EXCLUDED = "POLICY_EXCLUDED"
    SYMLINK_REJECTED = "SYMLINK_REJECTED"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    PATH_TRAVERSAL_REJECTED = "PATH_TRAVERSAL_REJECTED"

    # Versioning & Compatibility
    VERSION_INCOMPATIBLE = "VERSION_INCOMPATIBLE"
    SYNTAX_SUBSET_UNSUPPORTED = "SYNTAX_SUBSET_UNSUPPORTED"

    # Internal / Engine
    INTERNAL_ERROR = "INTERNAL_ERROR"
    ADAPTER_CRASH = "ADAPTER_CRASH"
    PARSER_CRASH = "PARSER_CRASH"
