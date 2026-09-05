"""Unit tests for GitIntegration edge cases and repository state capture."""

from __future__ import annotations

import subprocess
from pathlib import Path

from imprint.integrations.git import GitIntegration, GitState


def test_git_integration_current_repo() -> None:
    git = GitIntegration()
    assert git.is_repo() is True
    state = git.get_state()
    assert isinstance(state, GitState)
    assert state.repository_root.exists()
    assert state.commit is not None
    assert len(state.commit) == 40  # full sha
    assert state.branch is not None


def test_git_integration_non_repo(tmp_path: Path) -> None:
    non_git_dir = tmp_path / "not_git"
    non_git_dir.mkdir()
    git = GitIntegration(non_git_dir)
    assert git.is_repo() is False


def test_git_state_dirty_and_staged_tracking(tmp_path: Path) -> None:
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    subprocess.run(["git", "init"], cwd=repo_dir, capture_output=True, check=True)
    subprocess.run(["git", "config", "user.name", "Tester"], cwd=repo_dir, capture_output=True, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir, capture_output=True, check=True)

    git = GitIntegration(repo_dir)
    assert git.is_repo() is True

    # Untracked file
    untracked_file = repo_dir / "untracked.txt"
    untracked_file.write_text("untracked", encoding="utf-8")
    state_1 = git.get_state()
    assert state_1.is_dirty is True
    assert state_1.untracked_count == 1
    assert state_1.staged_count == 0

    # Staged file
    subprocess.run(["git", "add", "untracked.txt"], cwd=repo_dir, capture_output=True, check=True)
    state_2 = git.get_state()
    assert state_2.is_dirty is True
    assert state_2.staged_count == 1
    assert state_2.untracked_count == 0

    # Committed file
    subprocess.run(["git", "commit", "-m", "initial"], cwd=repo_dir, capture_output=True, check=True)
    state_3 = git.get_state()
    assert state_3.is_dirty is False
    assert state_3.commit is not None
    assert len(state_3.commit) == 40
