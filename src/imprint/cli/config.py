"""IMPRINT-1 configuration CLI command implementation.

Source: CLI-SPEC.md §22.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from imprint.core.policy import load_policy


def run_config_show(profile_name: str = "standard") -> dict[str, Any]:
    """Show configuration and policy rules for a profile."""
    policy = load_policy(profile_name)
    return {
        "profile": policy.profile.value,
        "signing_required": policy.signing_required,
        "markers_enabled": [m.value for m in policy.markers_enabled],
        "fingerprint_enabled": policy.fingerprint_enabled,
        "visible_attribution": policy.visible_attribution,
        "lineage_tracking": policy.lineage_tracking,
        "verification_level": policy.verification_level,
        "confirmation_level": policy.confirmation_level,
    }
