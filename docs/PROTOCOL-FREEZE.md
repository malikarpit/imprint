# IMPRINT-1 Protocol Freeze Specification

**Version**: 0.1.1-frozen  
**Protocol Identifier**: `IMPRINT-1`  
**Schema Version**: `1`  
**Canonicalization Profile**: `imprint-c14n-1`  
**Date**: September 2026  
**Status**: ACTIVE / FROZEN  

---

## 1. Executive Summary

This document formalizes the compatibility, cryptographic, and architectural guarantees frozen in **IMPRINT 0.1.1**. Any implementation compliant with `IMPRINT-1` MUST adhere to these state machine invariants, evidence synthesis rules, and non-claims boundaries.

---

## 2. Core Protocol Invariants

### 2.1 The Non-Claims Boundary (Critical Invariant)
1. **Cryptographic Endorsement**: An Ed25519 signature over an IMPRINT manifest proves that the holder of the designated private key endorsed the canonical state of the specified artifacts at signing time. It **does NOT** prove human biological authorship, copyright ownership, or work creation.
2. **Structural Similarity**: AST and N-gram fingerprints calculate empirical structural similarity between source trees. Fingerprint matches ($1.00$) or partial matches ($0.80–0.99$) **must never be promoted** to human authorship claims.
3. **Marker Observability**: In-source comments and metadata markers indicate embedded attribution metadata; multiple markers **never sum** to cryptographic proof.

### 2.2 Verification State Precedence & The Non-Rescue Invariant
1. **Integrity Precedence**: If any covered artifact content digest does not match the manifest digest, the overall state **MUST degrade to `MODIFIED`**, regardless of whether the cryptographic signature on the manifest is valid.
2. **Non-Rescue Invariant**: A failed cryptographic signature (`signature_invalid`, `content_mismatch`, `signer_unknown`, `key_revoked`) **CANNOT be rescued** by high fingerprint similarity ($1.00$), present source markers, or valid lineage graphs. The state **MUST be `INVALID`**.
3. **Overall State Transitions**:
   - `FULLY_VERIFIED`: Valid cryptographic signature AND 100% artifact integrity match AND no conflicting evidence.
   - `CRYPTOGRAPHICALLY_VERIFIED`: Valid cryptographic signature with partial integrity coverage (e.g. policy exclusions).
   - `PARTIALLY_VERIFIED`: Missing cryptographic signature but artifacts match manifest digests.
   - `MODIFIED`: Valid signature, but one or more covered artifacts have changed on disk.
   - `INVALID`: Signature verification failed, conflicting evidence detected, or key revoked.
   - `INCONCLUSIVE`: Insufficient evidence to produce a verified or invalid determination.

---

## 3. Evidence Aggregation & Synthesis Matrix

Six orthogonal evidence classes are evaluated by the verification engine:

| Class | Name | Primary Source | Trust Tier | Role |
| :--- | :--- | :--- | :--- | :--- |
| **P** | Cryptographic Proof | `signature.json`, Ed25519 key | Tier 1 (Cryptographic) | Authoritative keyholder endorsement |
| **I** | Content Integrity | `manifest.json`, SHA-256 digests | Tier 1 (Cryptographic) | Verifies covered file bytes on disk |
| **L** | Lineage Graph | `lineage.json`, DAG relations | Tier 2 (Structural) | Historical revision & derivation DAG |
| **M** | Source Markers | In-code comments, file headers | Tier 3 (Heuristic) | Embedded project/identity references |
| **F** | AST Fingerprints | `fingerprint.json`, AST n-grams | Tier 2 (Structural) | Cross-refactor similarity detection |
| **H** | External/Human | Git commits, external claims | Tier 3 (Heuristic) | Corroborating environmental context |

### Synthesis Matrix

| Crypto Status (P) | Integrity Status (I) | Fingerprint (F) | Markers (M) | Overall State | Evidence Level | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Verified** | **Match (100%)** | 1.00 (Match) | Present | `FULLY_VERIFIED` | `cryptographic_proof` | High |
| **Verified** | **Mismatch** | $\ge 0.50$ (Partial) | Present | `MODIFIED` | `strong_evidence` | Medium |
| **Verified** | **Missing files** | Any | Any | `MODIFIED` | `strong_evidence` | Medium |
| **Invalid / Foreign**| Any | 1.00 (Match) | Present | `INVALID` | `weak_evidence` / None | Low / None |
| **Absent** | **Match** | 1.00 (Match) | Present | `PARTIALLY_VERIFIED` | `strong_evidence` | Medium |
| **Absent** | Any | $\ge 0.80$ | Present | `EVIDENCE_PRESENT` | `moderate_evidence` | Medium |
| **Absent** | Any | $< 0.80$ | Absent | `INCONCLUSIVE` | `weak_evidence` | Low |

---

## 4. Key Lifecycle State Transitions

Keys managed within the IMPRINT framework follow strict deterministic transitions:

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: Generation & Registration
    ACTIVE --> RETIRED: Scheduled Rotation
    ACTIVE --> REVOKED: Compromise / Revocation
    RETIRED --> HISTORICAL: Archived for Historical Verification
    RETIRED --> REVOKED: Compromise
    HISTORICAL --> REVOKED: Compromise
    REVOKED --> [*]: Terminal State
```

1. **Active**: Key is authorized to generate new signatures.
2. **Retired**: Key cannot sign new manifests, but valid for verifying past releases.
3. **Historical**: Key archived for historical verification; linked via predecessor chains (`predecessor_key_id`).
4. **Revoked**: Terminal state. Revoked keys cannot transition to any other status and cause verification to produce `INVALID`.

---

## 5. Path Traversal & Security Invariants

1. **POSIX Path Normalization**: All artifact paths in manifests and evidence records must use POSIX separators (`/`).
2. **Root Containment**: Any path containing `..` or absolute path prefixes (`/`, `~`, `C:`) must be rejected with `ValidationError`.
3. **Default Exclusions**: Metadata folders (`.imprint/`), version control (`.git/`), build outputs (`dist/`, `build/`), virtual environments (`.venv/`), and dependencies (`node_modules/`) are strictly excluded from scans and manifests.
4. **Symlink Rejection**: Symlinks are rejected by default unless explicit policy overrides are configured.

---

## 6. Compatibility & Upgrade Guarantees

- All minor versions `0.1.x` and `0.2.x` maintain binary and JSON schema backward compatibility with manifests signed under `IMPRINT-1`.
- Any modification to cryptographic primitives (e.g. adding post-quantum algorithms) will increment the protocol identifier to `IMPRINT-2`.
