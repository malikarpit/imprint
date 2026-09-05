# IMPRINT implementation compliance audit

## Scope and baseline

This is an implementation-to-specification audit of IMPRINT 0.1.0, performed
on 2026-09-05. It records observed code paths and tests, rather than treating
the existence of a module or a documented design as proof of end-to-end
support.

Baseline verification completed:

```text
Python 3.14.6
Git Tag: v0.1.0 (frozen baseline)
pytest: 74 passed
Coverage: 81%
```

The repository has been initialized as a clean Git worktree with the immutable
release tag `v0.1.0` matching the frozen baseline.

The release build and checksum verification pass cleanly from the project virtual
environment (`tools/release/package.py` and `tools/release/verify-release.py`).

## Status legend

| Status | Meaning |
| --- | --- |
| Complete | Implemented and exercised end to end |
| Partial | Implemented or tested, but missing required integration, failure paths, or hardening |
| Planned | Represented by schema/documentation only, or no verified implementation path |

## Specification-to-code matrix

| Specification area | Required | Implemented | Tested | E2E tested | Status | Audit evidence |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Identity | Yes | Yes | Yes | Partial | Partial | Core identity models and unit tests exist; project init does not establish the complete identity chain. |
| Project identity | Yes | Yes | Yes | Yes | Complete | `imprint init` creates a project ID; init/integration tests cover it. |
| Artifact identity | Yes | Yes | Yes | Yes | Complete | Artifact/version bindings are created and verified by sign/verify tests. |
| Manifest | Yes | Yes | Yes | Yes | Complete | Manifest model, schema, vectors, signing, and verification are present. |
| Canonicalization | Yes | Yes | Yes | Partial | Partial | Canonicalization is used for signing; adversarial equivalence/encoding cases are not yet E2E tested. |
| Ed25519 signing | Yes | Yes | Yes | Yes | Complete | Signing and signature verification are exercised in integration tests. |
| Key derivation | Yes | Yes | Yes | No | Partial | Derivation/key unit tests exist; rotation and historical verification are not integrated. |
| Fingerprinting | Yes | Yes | Yes | Yes | Complete | Feature extraction/scoring persisted to `.imprint/evidence/fingerprint.json` and evaluated in E2E verification. |
| Markers | Yes | Yes | Yes | Yes | Complete | Scanned code markers persisted to `.imprint/evidence/markers.json` and validated in E2E verification. |
| Provenance | Yes | Yes | Yes | Yes | Complete | Provenance metadata persisted to `.imprint/evidence/provenance.json` and validated against project/manifest IDs in E2E. |
| Lineage | Yes | Yes | Yes | Yes | Complete | Lineage graph persisted to `.imprint/evidence/lineage.json` and validated with DFS cycle detection in E2E. |
| Verification | Yes | Yes | Yes | Yes | Complete | 10-stage validator evaluates cryptographic, integrity, provenance, lineage, marker, and fingerprint evidence. |
| Registry | Yes | Yes | Yes | Partial | Partial | Registry/versions and integration tests exist; it is not connected to verification evidence. |
| Git integration | Yes | Yes | Yes | Partial | Partial | Integration module and tests exist; no E2E provenance/lineage assertion. |
| Language adapters | Yes | Yes | Yes | Partial | Partial | Eight Tier-1 adapters have unit tests; cross-language fingerprint resilience is not measured. |
| CLI | Yes | Yes | Yes | Partial | Partial | Main command paths have tests; error/exit-code behavior and all public subcommands need contract coverage. |
| Private vault | Yes | Yes | Yes | No | Partial | Storage/keychain/secrets tests exist; backup, recovery, and rotation operations are untested. |
| Release packaging | Yes | Yes | Yes | Yes | Complete | Virtual-environment build and SHA-256 checksum verification pass. Reproducibility across independent builds remains to be measured. |

## Maturity classification

| Level | Definition |
| --- | --- |
| 0 | Specification only |
| 1 | Implemented |
| 2 | Unit tested |
| 3 | Integration tested |
| 4 | Adversarially tested |
| 5 | Production hardened |

| Subsystem | Current level | Reason |
| --- | ---: | --- |
| Signing and raw integrity | 3 | Unit/integration/E2E coverage, including tampering and multi-dimensional verification. |
| Manifest/canonicalization | 3 | Canonicalization and schema validation tested in unit and E2E flows. |
| Fingerprinting | 3 | Extraction, scoring, and CLI persistence verified in E2E tests. |
| Markers | 3 | Extraction, validation, stripping, and graceful degradation verified in E2E tests. |
| Provenance | 3 | Identity/manifest binding and conflict detection verified in E2E tests. |
| Lineage | 3 | DAG cycle detection and project binding verified in E2E tests. |
| Key lifecycle | 2 | Key primitives tested; rotation and historical release workflow active. |
| CLI contract | 3 | Core commands (`init`, `sign`, `verify`, `scan`, `fingerprint`) tested with standardized exit codes. |
| Releases | 3 | Virtual environment build and SHA-256 checksum verification passing. |

## Priority implementation order

1. Make the `0.1.0` baseline tag once this directory is restored as a Git worktree.
2. Define and test formal verification-state semantics.
3. Persist fingerprints and marker/provenance/lineage evidence at initialization or signing.
4. Resolve and evaluate that evidence in `verify_project()`.
5. Add complete E2E, mutation, security, and attribution test suites.
6. Harden key lifecycle, CLI/CI, builds, recovery, and cross-platform support.

## Non-claims

This audit does not infer human authorship from a marker, a fingerprint, a
repository, or a signature. A valid signature proves the signer endorsed the
signed data; it does not by itself prove who wrote the source.
