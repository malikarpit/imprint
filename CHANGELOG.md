# Changelog

All notable changes to the IMPRINT framework are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
