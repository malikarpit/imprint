"""IMPRINT-1 marker class definitions and rules.

Source: MARKER-SPEC.md §3–§9.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class MarkerLevel(str, Enum):
    """Marker class taxonomy from MARKER-SPEC.md §3–§9."""

    M1_VISIBLE = "m1_visible"           # Human-readable attribution
    M2_METADATA = "m2_metadata"         # Machine-readable metadata locations
    M3_STRUCTURAL = "m3_structural"     # AST-safe code-level markers
    M4_DISTRIBUTED = "m4_distributed"   # Redundancy across files
    M5_CRYPTO_REF = "m5_crypto_ref"     # Signed manifest digest references


class MarkerStatus(str, Enum):
    """Verification status per VERIFICATION-SPEC.md §21."""

    PRESENT = "present"
    PARTIAL = "partial"
    ABSENT = "absent"
    MALFORMED = "malformed"
    CONFLICTING = "conflicting"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class MarkerRule:
    """A single marker placement rule for a given language/file type."""

    level: MarkerLevel
    description: str
    file_patterns: tuple[str, ...] = ()
    location: str = ""              # e.g. "header_comment", "metadata_field"
    required_by_profile: tuple[str, ...] = ()  # profiles where this is required
    survivability: str = "moderate"  # very_fragile, fragile, moderate, stable, very_stable


@dataclass(frozen=True, slots=True)
class MarkerInstance:
    """A detected or placed marker in an artifact."""

    marker_id: str
    level: MarkerLevel
    content: str
    file_path: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    column: Optional[int] = None
    carrier: str = "comment"
    status: MarkerStatus = MarkerStatus.PRESENT
    identity_ref: Optional[str] = None
    project_ref: Optional[str] = None


# ---------------------------------------------------------------------------
# Default marker rules — MARKER-SPEC.md §3–§9.
# ---------------------------------------------------------------------------

DEFAULT_RULES: list[MarkerRule] = [
    # M1 — Visible attribution
    MarkerRule(
        level=MarkerLevel.M1_VISIBLE,
        description="README attribution section",
        file_patterns=("README.md", "README.rst", "README.txt", "README"),
        location="attribution_section",
        required_by_profile=("standard", "maximum"),
        survivability="fragile",
    ),
    MarkerRule(
        level=MarkerLevel.M1_VISIBLE,
        description="License file header",
        file_patterns=("LICENSE", "LICENSE.md", "LICENSE.txt"),
        location="header",
        required_by_profile=("standard", "maximum"),
        survivability="fragile",
    ),

    # M2 — Metadata markers
    MarkerRule(
        level=MarkerLevel.M2_METADATA,
        description="pyproject.toml author metadata",
        file_patterns=("pyproject.toml",),
        location="project.authors",
        required_by_profile=("standard", "maximum"),
        survivability="moderate",
    ),
    MarkerRule(
        level=MarkerLevel.M2_METADATA,
        description="package.json author field",
        file_patterns=("package.json",),
        location="author",
        required_by_profile=("standard", "maximum"),
        survivability="moderate",
    ),
    MarkerRule(
        level=MarkerLevel.M2_METADATA,
        description="HTML meta tag",
        file_patterns=("*.html",),
        location="meta_tag",
        required_by_profile=("standard", "maximum"),
        survivability="moderate",
    ),

    # M3 — Structural markers
    MarkerRule(
        level=MarkerLevel.M3_STRUCTURAL,
        description="Source file header comment",
        file_patterns=("*.py", "*.js", "*.ts", "*.c", "*.cpp", "*.h", "*.css"),
        location="header_comment",
        required_by_profile=("standard", "maximum"),
        survivability="moderate",
    ),
    MarkerRule(
        level=MarkerLevel.M3_STRUCTURAL,
        description="Module docstring attribution",
        file_patterns=("*.py",),
        location="module_docstring",
        required_by_profile=("maximum",),
        survivability="moderate",
    ),

    # M4 — Distributed markers
    MarkerRule(
        level=MarkerLevel.M4_DISTRIBUTED,
        description="IMPRINT identity file",
        file_patterns=(".imprint/identity.json",),
        location="identity_file",
        required_by_profile=("standard", "maximum"),
        survivability="stable",
    ),

    # M5 — Cryptographic reference
    MarkerRule(
        level=MarkerLevel.M5_CRYPTO_REF,
        description="Signed manifest reference",
        file_patterns=(".imprint/manifest.json",),
        location="manifest_signature",
        required_by_profile=("standard", "maximum"),
        survivability="very_stable",
    ),
]
