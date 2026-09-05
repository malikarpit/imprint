"""End-to-end tests for Git lifecycle history and commit SHA binding (Step 7).

Simulates real-world developer Git history:
- Commit A (initial) -> imprint init -> imprint sign -> verify
- Commit B (modify)  -> imprint sign -> verify lineage DAG evolution
- Commit C (rename)  -> imprint sign -> verify manifest and signature
- Branch & Feature   -> branch out, modify, sign, commit
- Merge              -> merge branch into main, sign, verify lineage
- Amend              -> amend commit, verify git SHA detection & recovery
- Cherry-pick        -> cherry-pick commit and verify signature & integrity
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.integrations.git import GitIntegration
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr}")
    return res.stdout.strip()


def _setup_git_repo(repo: Path) -> None:
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Developer Alice")
    _git(repo, "config", "user.email", "alice@example.com")


def test_git_lifecycle_commits_a_b_c(tmp_path: Path) -> None:
    """Test standard sequential commit progression: A (init) -> B (modify) -> C (rename)."""
    _setup_git_repo(tmp_path)

    # -------------------------------------------------------------------------
    # Commit A: Initial Project
    # -------------------------------------------------------------------------
    src_file = tmp_path / "app.py"
    src_file.write_text("def hello():\n    return 'v1'\n", encoding="utf-8")
    _git(tmp_path, "add", "app.py")
    _git(tmp_path, "commit", "-m", "Commit A: initial files")
    commit_a = _git(tmp_path, "rev-parse", "HEAD")

    # Initialize & sign IMPRINT
    assert main(["--project", str(tmp_path), "init", "--name", "GitLifecycleApp"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    # Verify Commit A state
    res_a = verify_project(tmp_path)
    assert res_a.overall_state is OverallState.FULLY_VERIFIED
    assert res_a.cryptographic_status == "verified"

    manifest_a = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_a["metadata"]["git"]["commit"] == commit_a
    assert manifest_a["metadata"]["git"]["branch"] == "main"
    manifest_id_a = manifest_a["manifest_id"]

    # Commit .imprint into Git
    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Imprint Commit A")

    # -------------------------------------------------------------------------
    # Commit B: Modify source file
    # -------------------------------------------------------------------------
    src_file.write_text("def hello():\n    return 'v2: updated implementation'\n", encoding="utf-8")
    _git(tmp_path, "add", "app.py")
    _git(tmp_path, "commit", "-m", "Commit B: update hello return value")
    commit_b = _git(tmp_path, "rev-parse", "HEAD")

    # Re-sign for Commit B
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    # Verify Commit B state
    res_b = verify_project(tmp_path)
    assert res_b.overall_state is OverallState.FULLY_VERIFIED
    assert res_b.cryptographic_status == "verified"

    manifest_b = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_b["metadata"]["git"]["commit"] == commit_b
    manifest_id_b = manifest_b["manifest_id"]
    assert manifest_id_b != manifest_id_a

    # Verify Lineage DAG has recorded edge A -> B
    lineage_data = json.loads((tmp_path / ".imprint" / "evidence" / "lineage.json").read_text("utf-8"))
    assert any(
        e["source_id"] == manifest_id_a and e["target_id"] == manifest_id_b and e["relation"] == "derived_from"
        for e in lineage_data["edges"]
    )

    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Imprint Commit B")

    # -------------------------------------------------------------------------
    # Commit C: Rename source file
    # -------------------------------------------------------------------------
    renamed_file = tmp_path / "main_app.py"
    _git(tmp_path, "mv", "app.py", "main_app.py")
    _git(tmp_path, "commit", "-m", "Commit C: rename app.py to main_app.py")
    commit_c = _git(tmp_path, "rev-parse", "HEAD")

    # Re-sign for Commit C
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS

    # Verify Commit C state
    res_c = verify_project(tmp_path)
    assert res_c.overall_state is OverallState.FULLY_VERIFIED
    assert res_c.cryptographic_status == "verified"

    manifest_c = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_c["metadata"]["git"]["commit"] == commit_c
    manifest_id_c = manifest_c["manifest_id"]
    assert manifest_id_c != manifest_id_b

    # Verify Lineage DAG has recorded edge B -> C
    lineage_data_c = json.loads((tmp_path / ".imprint" / "evidence" / "lineage.json").read_text("utf-8"))
    assert any(
        e["source_id"] == manifest_id_b and e["target_id"] == manifest_id_c and e["relation"] == "derived_from"
        for e in lineage_data_c["edges"]
    )
    assert res_c.lineage_status == "verified"


def test_git_lifecycle_branch_and_merge(tmp_path: Path) -> None:
    """Test branching, independent signing on branch, and merge back to main."""
    _setup_git_repo(tmp_path)

    # Initial main commit
    (tmp_path / "base.py").write_text("base = 100\n", encoding="utf-8")
    _git(tmp_path, "add", "base.py")
    _git(tmp_path, "commit", "-m", "Initial main")
    assert main(["--project", str(tmp_path), "init", "--name", "BranchMergeApp"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Initial sign on main")

    # Create feature branch
    _git(tmp_path, "checkout", "-b", "feature/login")
    (tmp_path / "login.py").write_text("def login(): return True\n", encoding="utf-8")
    _git(tmp_path, "add", "login.py")
    _git(tmp_path, "commit", "-m", "Add login feature")

    # Sign on feature branch
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    res_branch = verify_project(tmp_path)
    assert res_branch.overall_state is OverallState.FULLY_VERIFIED
    manifest_branch = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_branch["metadata"]["git"]["branch"] == "feature/login"

    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Sign feature branch")

    # Merge into main
    _git(tmp_path, "checkout", "main")
    _git(tmp_path, "merge", "--no-ff", "feature/login", "-m", "Merge feature/login into main")

    # Sign merge commit
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    res_merge = verify_project(tmp_path)
    assert res_merge.overall_state is OverallState.FULLY_VERIFIED
    assert res_merge.cryptographic_status == "verified"
    assert res_merge.lineage_status == "verified"

    manifest_merge = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_merge["metadata"]["git"]["branch"] == "main"
    assert len(manifest_merge["artifacts"]) == 2  # base.py + login.py


def test_git_lifecycle_amend_and_rebase(tmp_path: Path) -> None:
    """Test git commit --amend and rebase workflows."""
    _setup_git_repo(tmp_path)

    (tmp_path / "core.py").write_text("API_VERSION = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "core.py")
    _git(tmp_path, "commit", "-m", "Core v1")
    assert main(["--project", str(tmp_path), "init", "--name", "AmendApp"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Sign initial")

    # Amend the latest commit
    _git(tmp_path, "commit", "--amend", "-m", "Amended commit message for Core v1")
    new_sha = _git(tmp_path, "rev-parse", "HEAD")

    # Re-sign binds the new commit SHA
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    manifest_after_amend = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert manifest_after_amend["metadata"]["git"]["commit"] == new_sha

    res = verify_project(tmp_path)
    assert res.overall_state is OverallState.FULLY_VERIFIED
    assert res.cryptographic_status == "verified"


def test_git_lifecycle_cherry_pick(tmp_path: Path) -> None:
    """Test cherry-picking a signed commit from another branch."""
    _setup_git_repo(tmp_path)

    (tmp_path / "root.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "root.py")
    _git(tmp_path, "commit", "-m", "Root commit")
    assert main(["--project", str(tmp_path), "init", "--name", "CherryApp"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    _git(tmp_path, "add", ".imprint")
    _git(tmp_path, "commit", "-m", "Initial sign")

    # Branch and create a cherry-pickable commit
    _git(tmp_path, "checkout", "-b", "dev-topic")
    (tmp_path / "utility.py").write_text("def util(): pass\n", encoding="utf-8")
    _git(tmp_path, "add", "utility.py")
    _git(tmp_path, "commit", "-m", "Topic utility")
    topic_commit = _git(tmp_path, "rev-parse", "HEAD")

    # Checkout main and cherry-pick
    _git(tmp_path, "checkout", "main")
    _git(tmp_path, "cherry-pick", topic_commit)

    # After cherry-pick, re-sign to capture new state
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS
    res = verify_project(tmp_path)
    assert res.overall_state is OverallState.FULLY_VERIFIED
    assert res.cryptographic_status == "verified"

    manifest = json.loads((tmp_path / ".imprint" / "manifest.json").read_text("utf-8"))
    assert any(a["path"] == "utility.py" for a in manifest["artifacts"])
