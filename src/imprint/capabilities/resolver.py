"""IMPRINT-1 capability resolver and query engine.

Source: CAPABILITIES-SPEC.md §3–§4.
Provides query helpers for CLI and diagnostics reporting.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from imprint.version import IMPLEMENTATION_VERSION
from .matrix import (
    SUPPORTED_FORMATS,
    TIER_1_LANGUAGES,
    LanguageSupportEntry,
)


def get_language_support(query: str) -> Optional[LanguageSupportEntry]:
    """Lookup language support by language ID (e.g. 'python') or extension (e.g. '.py')."""
    q = query.lower().strip()
    if q in TIER_1_LANGUAGES:
        return TIER_1_LANGUAGES[q]

    ext = q if q.startswith(".") else f".{q}"
    for entry in TIER_1_LANGUAGES.values():
        if ext in entry.file_extensions:
            return entry
    return None


def get_all_capabilities() -> dict[str, Any]:
    """Return dictionary representation of all engine capabilities."""
    return {
        "engine_version": IMPLEMENTATION_VERSION,
        "spec_version": "IMPRINT-1",
        "tier_1_languages": {
            k: v.to_dict() for k, v in sorted(TIER_1_LANGUAGES.items())
        },
        "supported_metadata_formats": dict(sorted(SUPPORTED_FORMATS.items())),
        "feature_flags": {
            "ast_analysis": True,
            "comment_markers": True,
            "cryptographic_signatures": True,
            "provenance_lineage": True,
            "fingerprint_extraction": True,
            "preflight_diagnostics": True,
            "validation_lab": True,
        },
    }


def format_capabilities_table() -> str:
    """Format human-readable capabilities report."""
    lines = [
        f"IMPRINT CAPABILITIES & SUPPORT MATRIX (v{IMPLEMENTATION_VERSION})",
        "═" * 72,
        f"{'Language':<12} {'Extensions':<22} {'AST':<6} {'Markers':<9} {'Fingerprint':<12}",
        "─" * 72,
    ]
    for lang_id, entry in sorted(TIER_1_LANGUAGES.items()):
        exts = ", ".join(entry.file_extensions[:3])
        if len(entry.file_extensions) > 3:
            exts += ", ..."
        ast = "✓" if entry.ast_supported else "✗"
        markers = "✓" if entry.markers_supported else "✗"
        fp = "✓" if entry.fingerprint_supported else "✗"
        lines.append(f"{entry.display_name:<12} {exts:<22} {ast:<6} {markers:<9} {fp:<12}")

    lines.extend([
        "",
        "METADATA & CONFIGURATION FORMATS (DIGEST-BOUND)",
        "─" * 72,
    ])
    for fmt, desc in sorted(SUPPORTED_FORMATS.items()):
        lines.append(f"  .{fmt:<8} {desc}")

    lines.extend([
        "",
        "CORE ENGINE FEATURES",
        "─" * 72,
        "  • Ed25519 Cryptographic Signing & Public Key Endorsement",
        "  • Multi-Tier Marker Injection & Preservation (M1–M5)",
        "  • Structural & Lexical Fingerprinting (0.0 to 1.0 similarity)",
        "  • Zero Silent Omissions Diagnostics & Preflight Classification",
        "  • Triage & Health Diagnostics via 'imprint doctor'",
    ])

    return "\n".join(lines)
