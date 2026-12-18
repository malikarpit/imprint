# Contributing to IMPRINT

Thank you for your interest in contributing to **IMPRINT**! This guide covers local setup, engineering invariants, testing and security gates, and the pull request workflow.

All contributors are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## 1. Development Setup

### Prerequisites
- **Python 3.11+** (CI tests Python `3.11`, `3.12`, and `3.13` across Ubuntu, macOS, and Windows)
- **Git**

### Clone & Install
```bash
git clone https://github.com/malikarpit/imprint.git
cd imprint
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install --upgrade pip setuptools wheel
pip install -e ".[dev]"
```

Optional tools for running the full security and documentation gates locally:
```bash
pip install bandit pip-audit mkdocs-material build twine
```

---

## 2. Repository Structure

| Path | Responsibility |
| :--- | :--- |
| `src/imprint/` | Core Python package (crypto, vault, markers, 8 language adapters, 6-layer fingerprinting, 10-stage verifier, preflight/doctor, CLI) |
| `tests/` | Unit, integration, compatibility (`fixtures/v0.2.0`), security, language, and E2E test suites |
| `testing/` | Synthetic Validation Lab (38 attack scenarios) and Known-Ground-Truth Attribution Benchmark (imported by `tests/`) |
| `docs/` | 20 frozen `IMPRINT-1` protocol specifications (published to [malikarpit.github.io/imprint](https://malikarpit.github.io/imprint/)) |
| `schemas/` | JSON Schemas for manifests, identities, and projects |
| `policies/` | Verification policy definitions |
| `examples/` | Minimal runnable Python and polyglot sample projects |
| `tools/release/` | Release packaging and SHA-256 verification scripts used by `release.yml` |

---

## 3. Non-Negotiable Engineering Invariants

IMPRINT is a security-critical provenance and integrity tool. Every pull request must preserve these guarantees:

1. **Protocol Freeze (`IMPRINT-1`):** Do not introduce breaking changes to RFC 8785 (JCS) canonicalization, RFC 8032 Ed25519 signature payloads, or `schema_version: "1"` manifest formats. Backward-compatibility tests in `tests/compatibility/test_v020_backward_compat.py` must continue to pass untouched.
2. **Trust-Domain Isolation:** Never commit private keys, encrypted vaults, or `IMPRINT-PRIVATE/` artifacts. All tests and examples must run inside isolated temporary directories (`tmp_path` / `tempfile.TemporaryDirectory`).
3. **Cross-Platform Determinism:** Always normalize relative paths with `Path.as_posix()` before storing, hashing, or comparing manifest/evidence entries. Use explicit `encoding="utf-8"` for text I/O so behavior is identical across Linux, macOS, and Windows.
4. **Zero Execution Static Analysis:** Language adapters and parsers (`src/imprint/languages/`, `src/imprint/formats/`) must never execute, evaluate, or dynamically import target repository code. Use `defusedxml` for any XML parsing.
5. **Honest Evidence Boundaries:** Never silently elevate weak heuristics (markers or fingerprints) into cryptographic proof, and never suppress conflicting evidence.

---

## 4. Local Verification Gate

Before opening a pull request, run the exact checks enforced by GitHub Actions:

```bash
# 1. Full test suite + 80% coverage gate
python -m pytest tests/ -v --cov=imprint --cov-fail-under=80

# 2. CLI smoke check
imprint --version
imprint --help

# 3. Static security analysis (0 medium/high issues allowed)
bandit -r src/ -ll -x src/imprint/tests

# 4. Dependency vulnerability scan
pip-audit

# 5. Documentation strict build (if editing docs/ or mkdocs.yml)
mkdocs build --strict
```

---

## 5. Pull Request Workflow

1. **Fork & branch** off `main` using a descriptive branch name (e.g., `fix/windows-path-normalization`, `feat/rust-language-adapter`).
2. **Keep changes focused:** One logical change per PR. Include unit/integration tests covering both happy paths and failure/adversarial cases.
3. **Use Conventional Commits:**
   - `feat(scope): ...` — new user-facing capability
   - `fix(scope): ...` — bug fix
   - `security(scope): ...` — security hardening or vulnerability fix
   - `docs(scope): ...` — specification or documentation update
   - `test(scope): ...` — test additions or fixtures
   - `chore(scope): ...` — CI, packaging, or repo maintenance
4. **Update documentation** in `docs/` or `CHANGELOG.md` whenever CLI flags, exit codes, or verification semantics change.
5. **Complete the PR template checklist** and verify all CI, Security Audit, and Docs checks pass.

---

## 6. Licensing

By submitting a contribution to IMPRINT, you agree that your work will be licensed under the [Apache License 2.0](LICENSE) (see Section 5 — *Submission of Contributions*).
