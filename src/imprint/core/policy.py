"""IMPRINT-1 policy-domain models.

Source: PROFILE-SPEC.md §1–§9, policy.schema.json, policies/*.yaml.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Mapping, Optional

from .exceptions import PolicyError, ValidationError


# ---------------------------------------------------------------------------
# Profile names — IMPRINT-1-SPEC.md §23.
# ---------------------------------------------------------------------------

class ProfileName(str, Enum):
    MINIMAL = "minimal"
    STEALTH = "stealth"
    STANDARD = "standard"
    MAXIMUM = "maximum"
    CUSTOM = "custom"


# ---------------------------------------------------------------------------
# Confirmation levels — CLI-SPEC.md §25.
# ---------------------------------------------------------------------------

class ConfirmationLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ---------------------------------------------------------------------------
# Verification level — VERIFICATION-SPEC.md §34.
# ---------------------------------------------------------------------------

class VerificationLevel(str, Enum):
    UNKNOWN = "level_0"
    IDENTIFIED = "level_1"
    EVIDENCE_PRESENT = "level_2"
    CRYPTOGRAPHICALLY_VERIFIED = "level_3"
    PROVENANCE_VERIFIED = "level_4"


# ---------------------------------------------------------------------------
# Marker classes enabled — MARKER-SPEC.md §3–§9.
# ---------------------------------------------------------------------------

class MarkerClass(str, Enum):
    M1_VISIBLE = "m1_visible"
    M2_METADATA = "m2_metadata"
    M3_STRUCTURAL = "m3_structural"
    M4_DISTRIBUTED = "m4_distributed"
    M5_CRYPTO_REF = "m5_crypto_ref"


# ---------------------------------------------------------------------------
# Policy configuration.
# ---------------------------------------------------------------------------

@dataclass
class PolicyConfig:
    """Resolved project policy.

    Controls which IMPRINT features are enabled for a given project
    without overriding non-overridable security invariants
    (PROFILE-SPEC.md §2).
    """

    profile: ProfileName = ProfileName.STANDARD
    signing_required: bool = True
    markers_enabled: list[MarkerClass] = field(default_factory=lambda: [
        MarkerClass.M1_VISIBLE,
        MarkerClass.M2_METADATA,
        MarkerClass.M3_STRUCTURAL,
        MarkerClass.M4_DISTRIBUTED,
        MarkerClass.M5_CRYPTO_REF,
    ])
    fingerprint_enabled: bool = True
    visible_attribution: str = "professional"
    lineage_tracking: bool = True
    verification_level: VerificationLevel = VerificationLevel.CRYPTOGRAPHICALLY_VERIFIED
    confirmation_level: ConfirmationLevel = ConfirmationLevel.MEDIUM
    exclusion_patterns: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Profile defaults — PROFILE-SPEC.md §5–§8.
# ---------------------------------------------------------------------------

_PROFILE_DEFAULTS: dict[ProfileName, dict[str, Any]] = {
    ProfileName.MINIMAL: {
        "signing_required": False,
        "markers_enabled": [MarkerClass.M1_VISIBLE, MarkerClass.M2_METADATA],
        "fingerprint_enabled": True,
        "visible_attribution": "optional",
        "lineage_tracking": False,
        "verification_level": VerificationLevel.IDENTIFIED,
        "confirmation_level": ConfirmationLevel.LOW,
    },
    ProfileName.STEALTH: {
        "signing_required": True,
        "markers_enabled": [
            MarkerClass.M2_METADATA,
            MarkerClass.M3_STRUCTURAL,
            MarkerClass.M4_DISTRIBUTED,
            MarkerClass.M5_CRYPTO_REF,
        ],
        "fingerprint_enabled": True,
        "visible_attribution": "subtle",
        "lineage_tracking": True,
        "verification_level": VerificationLevel.CRYPTOGRAPHICALLY_VERIFIED,
        "confirmation_level": ConfirmationLevel.MEDIUM,
    },
    ProfileName.STANDARD: {
        "signing_required": True,
        "markers_enabled": [
            MarkerClass.M1_VISIBLE,
            MarkerClass.M2_METADATA,
            MarkerClass.M3_STRUCTURAL,
            MarkerClass.M4_DISTRIBUTED,
            MarkerClass.M5_CRYPTO_REF,
        ],
        "fingerprint_enabled": True,
        "visible_attribution": "professional",
        "lineage_tracking": True,
        "verification_level": VerificationLevel.CRYPTOGRAPHICALLY_VERIFIED,
        "confirmation_level": ConfirmationLevel.MEDIUM,
    },
    ProfileName.MAXIMUM: {
        "signing_required": True,
        "markers_enabled": [
            MarkerClass.M1_VISIBLE,
            MarkerClass.M2_METADATA,
            MarkerClass.M3_STRUCTURAL,
            MarkerClass.M4_DISTRIBUTED,
            MarkerClass.M5_CRYPTO_REF,
        ],
        "fingerprint_enabled": True,
        "visible_attribution": "full",
        "lineage_tracking": True,
        "verification_level": VerificationLevel.PROVENANCE_VERIFIED,
        "confirmation_level": ConfirmationLevel.HIGH,
    },
}


def load_profile_defaults(profile: ProfileName) -> PolicyConfig:
    """Return a :class:`PolicyConfig` populated with profile defaults.

    Source: PROFILE-SPEC.md §4 — default is STANDARD.
    """
    defaults = _PROFILE_DEFAULTS.get(profile, {})
    return PolicyConfig(profile=profile, **defaults)


def resolve_policy(
    project_policy: Optional[PolicyConfig],
    global_policy: Optional[PolicyConfig] = None,
) -> PolicyConfig:
    """Merge policies following the hierarchy (PROFILE-SPEC.md §3):

    protocol rules → global invariants → profile defaults → project policy.
    Lower layers narrow but cannot weaken non-overridable invariants.
    """
    if project_policy is not None:
        return project_policy
    if global_policy is not None:
        return global_policy
    return load_profile_defaults(ProfileName.STANDARD)
