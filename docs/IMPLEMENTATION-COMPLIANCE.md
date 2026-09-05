# IMPRINT implementation compliance audit

## Scope and baseline

This is an implementation-to-specification audit of IMPRINT 0.1.0, performed
on 2026-09-05. It records observed code paths and tests, rather than treating
the existence of a module or a documented design as proof of end-to-end
support.

Baseline verification completed before this audit:

```text
Python 3.14.6
pytest: 69 passed
```

The checkout available for this audit is not a Git worktree, so it could not
be committed or tagged as the requested `v0.1.0` baseline. Restore it to a
Git worktree before creating that immutable release tag.

The release build and checksum verification pass from the project virtual
environment. The release tooling has been adjusted not to reinstall `build`
when it is already available; an externally managed system Python still needs
an isolated project environment to build safely.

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
| Fingerprinting | Yes | Yes | Yes | No | Partial | Extractors/scoring and CLI commands exist, but initialization does not persist fingerprints and verification reports `not_available`. |
| Markers | Yes | Yes | Yes | No | Partial | Injection/extraction/validation tests exist, but verification does not evaluate marker evidence. |
| Provenance | Yes | Partial | No | No | Planned | Manifest reference fields exist, but the verifier does not resolve or validate provenance. |
| Lineage | Yes | Yes | Yes | No | Partial | DAG and relation tests exist, but verification does not load or validate a lineage graph. |
| Verification | Yes | Partial | Yes | Partial | Partial | Signature and content bindings are evaluated; provenance, lineage, markers, and fingerprints are not. |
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
| Signing and raw integrity | 3 | Unit/integration coverage, including tampering; adversarial input coverage remains incomplete. |
| Manifest/canonicalization | 2 | Unit coverage exists, but no broad malformed-input/property suite. |
| Fingerprinting | 2 | Extraction and scoring are unit tested, not persisted or verified E2E. |
| Markers | 2 | Marker primitives are unit tested, not connected to the verification result. |
| Provenance | 0 | Reference fields exist but no resolved verification path. |
| Lineage | 2 | DAG operations are unit tested, not resolved during verification. |
| Key lifecycle | 2 | Key primitives are tested, but no key-rotation/historical-release workflow. |
| CLI contract | 2 | Commands are tested, but machine-readable error and exit-code contracts need completion. |
| Releases | 1 | Build and checksum scripts exist but do not currently run in a clean, managed environment. |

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
