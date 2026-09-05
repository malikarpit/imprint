"""Integration test for Git integration."""

from pathlib import Path
import pytest

from imprint.integrations.git import GitIntegration


def test_git_integration_in_repo():
    git = GitIntegration()
    state = git.get_state()
    # If running inside a git repo (workspace), commit should be detected
    if state is not None:
        assert state.repository_root is not None
        assert isinstance(state.is_dirty, bool)
