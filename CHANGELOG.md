# Changelog

All notable changes to the IMPRINT framework are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.2.1] - 2026-09-06

### Added
- Known-ground-truth attribution benchmark (`testing/attribution_benchmark/`) and fingerprint calibration report (`research/FINGERPRINT-CALIBRATION-REPORT.md`).
- Expanded Validation Lab to 38 scenarios with `DIAG` suite and full Git lifecycle E2E tests.
- Decoupled verification state vs. coverage metrics (`docs/PROJECT-COVERAGE-SEMANTICS.md`), itemized `imprint doctor` triage, and failure-ownership tests.
- Automated clean-wheel installation test and v0.2.0 backward-compatibility fixtures (`fixtures/v0.2.0`).
- Subsystem hardening for vault resilience (magic header validation, atomic writes, corruption handling).
- `imprint stamp` CLI command for injecting visible (`M1`) and structural (`M3`) attribution markers.

### Fixed
- Line-bounded and idempotent Markdown section replacement in marker injection.

---

## [0.2.0] - 2026-09-06

### Added
- Non-mutating `imprint preflight`, `imprint doctor`, and `imprint capabilities` CLI commands.
- Validation Lab harness and real-world repository validation across 4 external projects (1,102 files).

---

## [0.1.1] - 2026-09-05

### Added
- Formalized IMPRINT-1 protocol freeze (`docs/PROTOCOL-FREEZE.md`) and evidence aggregation specification.
- Strict key lifecycle state transitions and key rotation chain verification tests.
- Adversarial security test suites (manifest tampering, path traversal, JCS canonicalization, conflicting evidence).
- Automatic manifest refresh during `imprint sign` and multilingual lifecycle E2E tests.

---

## [0.1.0] - 2026-09-05

### Added
- Complete implementation of **IMPRINT-1 Protocol**.
- Core domain identity, manifest, and artifact models.
- Cryptographic engine (deterministic JCS canonicalization, streaming SHA-256, Ed25519 signing/verification, HMAC-SHA256 key derivation).
- Private encrypted vault with AES-256-GCM.
- 8 Tier-1 language adapters: Python, C, C++, JavaScript, TypeScript, HTML, CSS, SQL.
- 5-class marker engine (`M1` visible, `M2` metadata, `M3` structural, `M4` distributed, `M5` crypto ref).
- 6-layer fingerprint extraction, normalization, and scoring subsystem.
- 10-stage verification pipeline and multi-dimensional evidence model.
- Unified `imprint` CLI with commands: `init`, `sign`, `verify`, `scan`, `fingerprint`, `inspect`, `status`, `key`, `identity`, `project`, `version-info`.
- Full automated test suite (47 tests) and test vectors.
