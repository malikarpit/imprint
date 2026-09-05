"""IMPRINT-1 Git integration.

Source: GIT-INTEGRATION.md, Docs/CLI & Integration/src/imprint/integrations/git.py.
All Git output is treated as untrusted text.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from imprint.core.exceptions import ProjectError


@dataclass(frozen=True)
class GitState:
    """Snapshot of Git repository state."""

    repository_root: Path
    commit: Optional[str]
    branch: Optional[str]
    is_dirty: bool
    untracked_count: int
    staged_count: int


class GitIntegration:
    """Safe subprocess wrapper for Git operations."""

    _TIMEOUT = 10  # seconds.

    def __init__(self, working_dir: Optional[Path] = None) -> None:
        self._cwd = working_dir or Path.cwd()

    def _run(self, *args: str) -> str:
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=self._cwd,
                capture_output=True,
                text=True,
                timeout=self._TIMEOUT,
            )
            if result.returncode != 0:
                raise ProjectError(f"Git command failed (exit {result.returncode}): {result.stderr.strip()}")
            return result.stdout.strip()
        except FileNotFoundError:
            raise ProjectError("Git is not installed or not in PATH.")
        except subprocess.TimeoutExpired:
            raise ProjectError("Git command timed out.")
        except ProjectError:
            raise
        except Exception as exc:
            raise ProjectError(f"Git error: {exc}") from exc

    def is_repo(self) -> bool:
        """Check if the working directory is inside a Git repo."""
        try:
            self._run("rev-parse", "--is-inside-work-tree")
            return True
        except ProjectError:
            return False

    def get_state(self) -> GitState:
        """Capture current Git state."""
        root = Path(self._run("rev-parse", "--show-toplevel"))

        try:
            commit = self._run("rev-parse", "HEAD")
        except ProjectError:
            commit = None

        try:
            branch = self._run("rev-parse", "--abbrev-ref", "HEAD")
        except ProjectError:
            branch = None

        try:
            status = self._run("status", "--porcelain")
        except ProjectError:
            status = ""

        lines = [l for l in status.splitlines() if l.strip()]
        is_dirty = len(lines) > 0
        untracked = sum(1 for l in lines if l.startswith("??"))
        staged = sum(1 for l in lines if l[0] in ("A", "M", "D", "R"))

        return GitState(
            repository_root=root,
            commit=commit,
            branch=branch,
            is_dirty=is_dirty,
            untracked_count=untracked,
            staged_count=staged,
        )
