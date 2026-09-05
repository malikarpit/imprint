# IMPRINT Development Roadmap

This document outlines the phased development roadmap for the **IMPRINT-1** framework according to `Docs/README.md §11` and architecture specifications.

---

## 🎯 Implementation Milestones

### Stage 1: Architecture & Specifications ✅
- [x] Complete domain ontology & identity lifecycle (`IDENTITY-MODEL.md`, `IDENTITY-LIFECYCLE.md`)
- [x] Cryptographic specification & key management model (`CRYPTOGRAPHIC-SPEC.md`, `KEY-MANAGEMENT.md`)
- [x] Manifest format & canonicalization rules (`MANIFEST-SPEC.md`, `CANONICALIZATION.md`)
- [x] Verification pipeline & evidence aggregation model (`VERIFICATION-SPEC.md`, `EVIDENCE-MODEL.md`)
- [x] Marker system hierarchy (M1–M5) & survivability guidelines (`MARKER-SPEC.md`, `MARKER-PLACEMENT.md`)
- [x] Fingerprint 6-layer model & authorship scoring (`FINGERPRINT-SPEC.md`, `AUTHORSHIP-ATTRIBUTION.md`)
- [x] JSON Schemas (Signature, Manifest, Fingerprint, Verification Result, Policy, Registry)

---

### Stage 2: Core Implementation ✅
- [x] **Core Domain**: Identifiers (`IMPRINT-{TYPE}-{opaque}`), Root/Master/Project/Artifact identities, Manifest bindings, Policies
- [x] **Cryptographic Engine**:
  - Deterministic JCS canonicalization (`imprint-c14n-1`)
  - Streaming SHA-256 with domain separation
  - Ed25519 signing, contextual sign-then-bind verification
  - HMAC-SHA256 key and ID derivation
- [x] **Private Vault & Keystore**:
  - AES-256-GCM encrypted keystore with PBKDF2-HMAC-SHA256
  - POSIX permission enforcement (`0700` directories, `0600` files)
  - Key lifecycle management (generate, verify, register, authorize, activate)
- [x] **Private Registry**:
  - Storage for Identities, Projects, Artifacts, Versions, Releases, and Lifecycle Audit Trail

---

### Stage 3: Language Adapters & Marker/Fingerprint Systems ✅
- [x] **Language Adapter Framework**:
  - Safe static analysis (zero code execution)
  - Unified `LanguageAdapter` interface with capability declarations
  - Built-in Tier-1 adapters: Python, C, C++, JavaScript, TypeScript, HTML, CSS, SQL
  - Global extensible `LanguageRegistry`
- [x] **Marker Engine**:
  - Extraction, injection, validation, and canonical stripping
  - M1 (Visible), M2 (Metadata), M3 (Structural), M4 (Distributed), M5 (Cryptographic Reference)
- [x] **Fingerprint Subsystem**:
  - Normalization engine for syntax invariance
  - Multi-layer feature extractors (Lexical, Stylistic, Structural, Semantic)
  - Conservative multi-dimensional similarity scoring and coverage bounding

---

### Stage 4: Verification, CLI & Integrations ✅
- [x] **10-Stage Verification Pipeline**:
  - Structural validation, signer resolution, crypto verification, artifact comparison, marker evaluation, fingerprint scoring
  - Strict separation of Proof, Evidence, and Claim
  - Structured `VerificationResult` schema and human-readable terminal reports
- [x] **CLI Tool (`imprint`)**:
  - Commands: `init`, `sign`, `verify`, `scan`, `fingerprint`, `inspect`, `status`, `key`, `identity`, `project`, `version-info`
  - Global flags (`--json`, `--quiet`, `--verbose`, `--no-color`, `--project`)
  - Standardized exit codes (`0`–`5`)
- [x] **Ecosystem Integrations**:
  - Git integration (safe commit/branch/dirty state capture)
  - CI environment detection (GitHub Actions, GitLab CI, generic CI)
  - Docker OCI metadata labels & GitHub Actions workflow generator

---

### Stage 5: Testing, Hardening & Releases 🚀
- [x] Unit test suite for all modules
- [x] Integration test suite for E2E workflows
- [x] Language adapter test suite
- [x] Security and adversarial test suite (path traversal, signature tampering, cyclic lineage)
- [x] Deterministic test vectors (Crypto, Identifiers, Manifests, Fingerprints)
- [ ] Hardware token / FIDO2 / PKCS#11 key provider support
- [ ] Distributed registry sync & cross-device backup protocols
