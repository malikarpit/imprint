"""Integration test verifying IMPRINT functions in a clean virtual environment without source tree.

Source: Phase 1 / Step 2 clean-wheel verification.
Ensures IMPRINT works when installed like an end-user from a wheel package.
"""

from __future__ import annotations

import os
import subprocess
import sys
import venv
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DIST_DIR = REPO_ROOT / "dist"


@pytest.fixture(scope="module")
def installed_clean_env(tmp_path_factory) -> Path:
    """Create a temporary virtualenv and pip install the built wheel."""
    env_dir = tmp_path_factory.mktemp("clean_imprint_env")
    builder = venv.EnvBuilder(with_pip=True)
    builder.create(env_dir)

    # Locate python and pip binaries in the venv
    if sys.platform == "win32":
        python_bin = env_dir / "Scripts" / "python.exe"
        pip_bin = env_dir / "Scripts" / "pip.exe"
        imprint_bin = env_dir / "Scripts" / "imprint.exe"
    else:
        python_bin = env_dir / "bin" / "python"
        pip_bin = env_dir / "bin" / "pip"
        imprint_bin = env_dir / "bin" / "imprint"

    # Find the newest wheel in dist/
    wheels = sorted(DIST_DIR.glob("imprint-*.whl"))
    if not wheels:
        # Build wheel if not already present
        subprocess.check_call([sys.executable, "-m", "pip", "install", "build"])
        subprocess.check_call([sys.executable, "-m", "build", "--wheel", str(REPO_ROOT), "-o", str(DIST_DIR)])
        wheels = sorted(DIST_DIR.glob("imprint-*.whl"))

    assert wheels, "No wheel found in dist/ directory"
    wheel_to_install = wheels[-1]

    # Install the wheel into the isolated virtual environment
    res = subprocess.run(
        [str(pip_bin), "install", str(wheel_to_install)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res.returncode == 0, f"pip install failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"

    return imprint_bin


def test_clean_install_version_and_capabilities(installed_clean_env: Path, tmp_path: Path):
    """Test --version and capabilities from outside the source repository."""
    imprint_bin = installed_clean_env
    assert imprint_bin.exists(), f"Binary not found at {imprint_bin}"

    # Execute from tmp_path to guarantee no local src/ access
    res = subprocess.run(
        [str(imprint_bin), "--version"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res.returncode == 0
    assert "IMPRINT" in res.stdout

    res_cap = subprocess.run(
        [str(imprint_bin), "capabilities"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_cap.returncode == 0
    assert "CAPABILITIES" in res_cap.stdout
    assert "Python" in res_cap.stdout
    assert "TypeScript" in res_cap.stdout


def test_clean_install_project_lifecycle(installed_clean_env: Path, tmp_path: Path):
    """Test full init -> stamp -> sign -> verify lifecycle in an isolated directory."""
    imprint_bin = installed_clean_env
    proj_dir = tmp_path / "clean_user_project"
    proj_dir.mkdir()

    # Create dummy source files
    (proj_dir / "README.md").write_text("# Clean User App\n\nA test app.\n", encoding="utf-8")
    (proj_dir / "server.py").write_text(
        "#!/usr/bin/env python\n\ndef calculate(a: int, b: int) -> int:\n    return a + b\n",
        encoding="utf-8",
    )

    # 1. Init
    res_init = subprocess.run(
        [str(imprint_bin), "--project", str(proj_dir), "init", "--name", "clean-app"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_init.returncode == 0
    assert "Initialized IMPRINT project" in res_init.stdout

    # 2. Stamp
    res_stamp = subprocess.run(
        [str(imprint_bin), "--project", str(proj_dir), "stamp", "."],
        cwd=str(proj_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_stamp.returncode == 0

    # 3. Preflight
    res_pf = subprocess.run(
        [str(imprint_bin), "--project", str(proj_dir), "preflight", "."],
        cwd=str(proj_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_pf.returncode == 0
    assert "FULLY_COMPATIBLE" in res_pf.stdout

    # 4. Sign
    res_sign = subprocess.run(
        [str(imprint_bin), "--project", str(proj_dir), "sign", "--non-interactive"],
        cwd=str(proj_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_sign.returncode == 0
    assert "Signed: IMPRINT-S-" in res_sign.stdout

    # 5. Verify
    res_verify = subprocess.run(
        [str(imprint_bin), "--project", str(proj_dir), "verify"],
        cwd=str(proj_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert res_verify.returncode == 0
    assert "FULLY_VERIFIED" in res_verify.stdout
    assert "cryptographic_proof" in res_verify.stdout
