"""Run all test suites and output complete comprehensive results to TEST_OUTPUT.txt."""

import os
import platform
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    output_file = repo_root / "TEST_OUTPUT.txt"
    venv_py = repo_root / ".venv" / "bin" / "python3"
    venv_pytest = repo_root / ".venv" / "bin" / "pytest"
    venv_imprint = repo_root / ".venv" / "bin" / "imprint"

    sections: list[str] = []

    def run_step(title: str, cmd_args: list[str]) -> None:
        print(f"Executing: {title}...")
        start = datetime.now(timezone.utc)
        res = subprocess.run(
            cmd_args,
            capture_output=True,
            text=True,
            cwd=str(repo_root),
        )
        end = datetime.now(timezone.utc)
        dur = (end - start).total_seconds()

        header = [
            "=" * 80,
            f"SECTION: {title}",
            f"COMMAND: {' '.join(cmd_args)}",
            f"DURATION: {dur:.3f}s",
            f"EXIT CODE: {res.returncode}",
            "=" * 80,
        ]
        content = "\n".join(header) + "\n"
        if res.stdout:
            content += "\n[STDOUT]\n" + res.stdout
        if res.stderr:
            content += "\n[STDERR]\n" + res.stderr
        if not res.stdout and not res.stderr:
            content += "\n[NO OUTPUT]\n"
        sections.append(content)

    # 1. Environment Header
    env_header = [
        "=" * 80,
        "IMPRINT-1 TEST EXECUTION REPORT FOR AI AUDITING",
        f"Generated At (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"Operating System: {platform.platform()}",
        f"Python Version: {platform.python_version()} ({sys.executable})",
        f"Repository Root: {repo_root}",
        "=" * 80,
    ]
    sections.append("\n".join(env_header))

    # 2. Installed Packages
    run_step("Installed Environment Packages", [str(venv_py), "-m", "pip", "list"])

    # 3. Verbose Pytest Suite
    run_step("Full Pytest Test Suite (-vv)", [str(venv_pytest), "tests/", "-vv"])

    # 4. Coverage Report
    run_step(
        "Code Coverage Breakdown (term-missing)",
        [str(venv_pytest), "tests/", "--cov=src/imprint", "--cov-report=term-missing"],
    )

    # 5. Slowest Durations
    run_step("Test Execution Durations", [str(venv_pytest), "tests/", "--durations=20"])

    # 6. Release Build & Package
    run_step("Release Packaging Automation", [str(venv_py), "tools/release/package.py"])

    # 7. Release Checksum Verification
    run_step("Release Checksum Verification", [str(venv_py), "tools/release/verify-release.py"])

    # 8. Synthetic Multi-Language End-to-End Workflow
    print("Executing: Synthetic Multi-Language End-to-End Workflow...")
    with tempfile.TemporaryDirectory() as tmp_dir:
        synth_dir = Path(tmp_dir) / "synth_project"
        subprocess.check_call([str(venv_py), "tools/dev/generate-test-data.py", "--target", str(synth_dir)])
        subprocess.check_call([str(venv_imprint), "--project", str(synth_dir), "init", "--name", "AI_Audit_Project"])
        subprocess.check_call([str(venv_imprint), "--project", str(synth_dir), "scan"])
        subprocess.check_call([str(venv_imprint), "--project", str(synth_dir), "sign"])
        res_verify = subprocess.run([str(venv_imprint), "--project", str(synth_dir), "verify", "--json"], capture_output=True, text=True)

        e2e_content = [
            "=" * 80,
            "SECTION: Synthetic Multi-Language Project E2E Verification",
            f"TARGET: {synth_dir}",
            f"EXIT CODE: {res_verify.returncode}",
            "=" * 80,
            "\n[STDOUT]\n" + res_verify.stdout,
        ]
        if res_verify.stderr:
            e2e_content.append("\n[STDERR]\n" + res_verify.stderr)
        sections.append("\n".join(e2e_content))

    # 9. Adversarial Tamper Verification
    print("Executing: Adversarial Tamper Verification...")
    with tempfile.TemporaryDirectory() as tmp_dir:
        tamper_dir = Path(tmp_dir) / "tamper_project"
        subprocess.check_call([str(venv_py), "tools/dev/generate-test-data.py", "--target", str(tamper_dir)])
        subprocess.check_call([str(venv_imprint), "--project", str(tamper_dir), "init", "--name", "TamperAudit"])
        subprocess.check_call([str(venv_imprint), "--project", str(tamper_dir), "sign"])

        res_auth = subprocess.run([str(venv_imprint), "--project", str(tamper_dir), "verify"], capture_output=True, text=True)

        # Inject modification
        (tamper_dir / "src/main.py").write_text('print("UNAUTHORIZED_MODIFICATION")\n')
        res_tampered = subprocess.run([str(venv_imprint), "--project", str(tamper_dir), "verify"], capture_output=True, text=True)

        tamper_content = [
            "=" * 80,
            "SECTION: Adversarial Tamper Security Verification",
            f"Authentic Exit Code: {res_auth.returncode}",
            f"Tampered Exit Code (Expected Failure): {res_tampered.returncode}",
            "=" * 80,
            "\n[AUTHENTIC RUN OUTPUT]\n" + res_auth.stdout,
            "\n[TAMPERED RUN OUTPUT]\n" + res_tampered.stdout,
        ]
        sections.append("\n".join(tamper_content))

    # Clean cache files
    subprocess.check_call([str(venv_py), "tools/dev/clean.py"])

    # Write out file
    output_file.write_text("\n\n".join(sections), encoding="utf-8")
    print(f"\nAll test results successfully written to: {output_file}")
    print(f"File size: {output_file.stat().st_size} bytes")


if __name__ == "__main__":
    main()
