"""IMPRINT-1 CI integration and environment detection.

Source: CLI-SPEC.md §26 (Non-interactive mode in CI), SECURITY-MODEL.md.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class CIEnvironment:
    """Detected CI system information."""

    is_ci: bool
    platform_name: str
    commit_sha: Optional[str] = None
    branch_name: Optional[str] = None
    build_id: Optional[str] = None
    actor: Optional[str] = None


def detect_ci() -> CIEnvironment:
    """Detect whether current execution is running inside a CI environment."""
    env = os.environ

    # GitHub Actions
    if env.get("GITHUB_ACTIONS") == "true":
        return CIEnvironment(
            is_ci=True,
            platform_name="github_actions",
            commit_sha=env.get("GITHUB_SHA"),
            branch_name=env.get("GITHUB_REF_NAME"),
            build_id=env.get("GITHUB_RUN_ID"),
            actor=env.get("GITHUB_ACTOR"),
        )

    # GitLab CI
    if env.get("GITLAB_CI") == "true":
        return CIEnvironment(
            is_ci=True,
            platform_name="gitlab_ci",
            commit_sha=env.get("CI_COMMIT_SHA"),
            branch_name=env.get("CI_COMMIT_REF_NAME"),
            build_id=env.get("CI_JOB_ID"),
            actor=env.get("GITLAB_USER_LOGIN"),
        )

    # Generic CI detection
    if env.get("CI") == "true" or env.get("CONTINUOUS_INTEGRATION") == "true":
        return CIEnvironment(
            is_ci=True,
            platform_name="generic_ci",
            commit_sha=env.get("GIT_COMMIT"),
            branch_name=env.get("GIT_BRANCH"),
            build_id=env.get("BUILD_NUMBER"),
        )

    return CIEnvironment(
        is_ci=False,
        platform_name="local",
    )
