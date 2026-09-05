# IMPRINT Evidence Aggregation Specification

## 1. Purpose & Scope

IMPRINT evaluates multi-dimensional technical evidence before deriving an overall verification state and attribution conclusion. The purpose of this pipeline is to provide a deterministic, mathematically defensible synthesis of independent evidence classes without turning technical proofs into false claims of human authorship.

---

## 2. Multi-Class Evidence Architecture

Every verified fact in IMPRINT is represented as a typed, structured `EvidenceRecord`:

```text
                   ┌────────────────────────┐
                   │  Raw Observed Facts    │
                   └───────────┬────────────┘
                               │
       ┌────────┬──────────────┼──────────────┬──────────────┐
       ↓        ↓              ↓              ↓              ↓
     Crypto  Integrity     Provenance      Lineage      Fingerprint
    Class P   Class I       Class L        Class L        Class F
       │        │              │              │              │
       └────────┴──────────────┼──────────────┴──────────────┘
                               ↓
                   Multi-Class Evaluator
                               ↓
                     Conflict Resolver
                               ↓
                   Attribution Synthesizer
                               ↓
              Overall State + Attribution Conclusion
```

### Registered Evidence Classes (EVIDENCE-MODEL.md §2)
| Class | Name | Semantic Scope | Primary Sources |
| :---: | :--- | :--- | :--- |
| **P** | **Cryptographic Proof** | Deterministic digital signature validity over canonical manifest bytes. | Ed25519 signatures, public key certificates |
| **I** | **Integrity Evidence** | Bit-for-bit SHA-256 byte digest equivalence of covered artifacts. | On-disk files, streaming SHA-256 digests |
| **L** | **Lineage & Provenance** | Acyclic derivation relationships and project/manifest identity bindings. | DAG lineage graphs, provenance assertions |
| **M** | **Marker Evidence** | Syntactic presence, partial match, or absence of code comments and headers. | Comment carriers, metadata headers |
| **F** | **Fingerprint Evidence**| Structural, lexical, stylistic, and semantic AST feature similarity. | AST extractors, feature comparison engine |
| **H** | **External Context** | Repository metadata, commit history, and cryptographic vaults. | Git commits, CI environments, identity vault |

---

## 3. Aggregation & Weighting Rules

### Rule 1: Independence of Cryptographic Proof
* Cryptographic proof ($P$) is deterministic within its domain.
* A valid Ed25519 signature proves that the holder of the associated private key signed the exact canonical manifest bytes.
* A valid cryptographic proof stands on its own and is never diluted by low fingerprint similarity or absent markers.

### Rule 2: The Non-Upgrade Invariant
* Inferential evidence ($M$, $F$, $H$) cannot sum to cryptographic proof ($P$).
* Even 100 perfectly matching markers and an exact $1.0$ fingerprint similarity score without a valid signature produce at most `strong_evidence` or `moderate_evidence`, **never** `cryptographic_proof`.

### Rule 3: The Non-Rescue Invariant
* A failed or conflicting cryptographic signature can **never** be rescued by high fingerprint similarity or marker presence.
* If a signature is invalid, tampered, or mismatched, the verifier records a conflict and transitions the state to `INVALID`.

### Rule 4: Content Modification Precedence
* Physical bytes on disk take precedence over digital signatures:
  $$\text{modified} > \text{invalid} > \text{fully\_verified}$$
* If any covered artifact digest mismatches on disk, the state is `MODIFIED`, even if the signed manifest itself was authentic when created.

### Rule 5: Evidence Coverage Capping
* High confidence requires sufficient sample coverage:
  * Confidence is `high` only when coverage $\ge 0.70$ and sample count $\ge 5$.
  * If sample coverage $< 0.30$, confidence is strictly capped to `medium` or `low`, and an explicit limitation note is appended to the report.

---

## 4. Attribution Synthesis Matrix

| Cryptographic ($P$) | Integrity ($I$) | Provenance/Lineage ($L$) | Fingerprint ($F$) | Evidence Level | Confidence | Overall State |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Verified** | **Match** | **Verified** | **Match** ($1.0$) | `cryptographic_proof` | `high` | `fully_verified` |
| **Verified** | **Mismatch** | Verified | Match / Partial | `strong_evidence` | `medium` | `modified` |
| **Signature Invalid** | Match / Mismatch | Any | Match ($1.0$) | `inconclusive` | `low` | `invalid` |
| **Not Available** | **Match** | Verified | Match ($\ge 0.8$) | `strong_evidence` | `medium` | `partially_verified` |
| **Not Available** | **Match** | Verified | None / Absent | `moderate_evidence` | `medium` | `partially_verified` |
| **Not Available** | **Mismatch** | Any | Match ($1.0$) | `weak_evidence` | `low` | `modified` |
| **Not Available** | Absent | Absent | None | `none` | `low` | `inconclusive` |

---

## 5. Non-Claims Governance Boundary

IMPRINT strictly and permanently separates cryptographic and technical facts from human authorship claims:

```text
┌────────────────────────────────────────┐
│             WHAT IMPRINT PROVES        │
├────────────────────────────────────────┤
│ ✓ Byte-for-byte SHA-256 match          │
│ ✓ Private key cryptographic signature  │
│ ✓ Structural AST feature similarity    │
│ ✓ Code marker syntactic presence       │
│ ✓ Acyclic lineage graph derivation     │
└────────────────────────────────────────┘
                   ≠
┌────────────────────────────────────────┐
│           WHAT IMPRINT DOES NOT CLAIM  │
├────────────────────────────────────────┤
│ ✗ Identity of the human at keyboard    │
│ ✗ Intent or intellectual originality   │
│ ✗ Legal copyright ownership            │
│ ✗ Mathematical certainty of authorship │
└────────────────────────────────────────┘
```
