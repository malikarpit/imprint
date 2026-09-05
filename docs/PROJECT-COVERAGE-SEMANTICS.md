# IMPRINT Project Coverage Semantics

**Specification:** `PROJECT-COVERAGE-SEMANTICS.md`  
**Framework:** IMPRINT-1 Personal Engineering Identity & Attribution Framework  
**Status:** Canonical Reference (v0.2.1)  

---

## 1. The Distinction: Verification State vs. Coverage State

Prior to IMPRINT 0.2.1, developers could easily conflate two orthogonal concepts:
1. **Verification State**: Cryptographic and digest validity of the project's manifest and covered artifacts.
2. **Coverage State**: The degree of language-aware AST understanding achieved across the project's filesystem objects.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        VERIFICATION STATE                              │
│  "Everything that the manifest claims to cover is cryptographically    │
│   and byte-level valid."                                               │
│                                                                        │
│  Outcomes: FULLY_VERIFIED, CRYPTOGRAPHICALLY_VERIFIED,                 │
│            PARTIALLY_VERIFIED, MODIFIED, INVALID, INCONCLUSIVE         │
└────────────────────────────────────────────────────────────────────────┘
                                    +
┌────────────────────────────────────────────────────────────────────────┐
│                          COVERAGE STATE                                │
│  "How deeply does IMPRINT understand the files in the workspace?"      │
│                                                                        │
│  Metrics: Discovery Ratio, Eligible Ratio, Full Ratio                  │
│  Status:  FULL, PARTIAL, DEGRADED                                      │
└────────────────────────────────────────────────────────────────────────┘
```

> [!IMPORTANT]
> **The Golden Rule**:
> `FULLY_VERIFIED` **does NOT mean** every single file in the workspace received deep AST structural fingerprinting or in-source comment parsing.
>
> `FULLY_VERIFIED` **does mean**:
> 1. The Ed25519 signature over the canonical manifest is valid.
> 2. 100% of all artifacts listed in the manifest match their on-disk SHA-256 byte digests.
> 3. All expected markers are present without conflicting evidence.
> 4. No files were added, deleted, or altered after signing.

---

## 2. Formal Coverage Metrics

For any scanned workspace, IMPRINT computes three deterministic coverage ratios:

### 2.1 Eligible Coverage ($C_{\text{eligible}}$)
The proportion of language-eligible source files (files with active Tier-1 language adapters) that were successfully parsed and imprinted without parser errors or crashes:

$$C_{\text{eligible}} = \frac{N_{\text{imprinted}}}{N_{\text{eligible}}}$$

- **Target**: $100\%$ on clean projects.
- **Degradation**: Drops below $1.0$ if source files contain syntax errors (`PARSER_ERROR`) or adapter exceptions (`PARSER_CRASH`).

### 2.2 Discovery Coverage ($C_{\text{discovery}}$)
The proportion of discovered filesystem objects that received an explicit, non-ambiguous disposition:

$$C_{\text{discovery}} = \frac{N_{\text{total}} - (N_{\text{ambiguous}} + N_{\text{unprocessable}})}{N_{\text{total}}}$$

- Under the **Zero Silent Omissions Guarantee**, every file receives a disposition. Discovery coverage measures the absence of unprocessable or ambiguous files.

### 2.3 Full Project Coverage ($C_{\text{full}}$)
The overall proportion of project files safely covered under either deep AST imprinting or metadata/digest tracking:

$$C_{\text{full}} = \frac{N_{\text{imprinted}} + N_{\text{metadata}}}{N_{\text{total}}}$$

---

## 3. Coverage Status Classification

| Status | Eligible Coverage | Discovery Coverage | Meaning |
| :--- | :---: | :---: | :--- |
| **`FULL`** | $100\%$ | $100\%$ | All eligible code is fully imprinted; non-code is safely metadata-covered. |
| **`PARTIAL`** | $100\%$ | $< 100\%$ | All eligible code is imprinted, but some files are unsupported (e.g. `.rs` in a C repo) or ambiguous. |
| **`DEGRADED`** | $< 100\%$ | Any | One or more eligible code files failed to parse (syntax error or parser crash). |

---

## 4. Machine-Readable Schema

In `imprint verify --json`, the `verification` and `coverage` blocks are explicitly separated:

```json
{
  "object_type": "imprint_verification_report",
  "verification": {
    "overall_state": "fully_verified",
    "cryptographic_status": "verified",
    "integrity_status": "match",
    "matching_files": 121,
    "expected_files": 121,
    "evidence_level": "cryptographic_proof",
    "confidence": "high"
  },
  "coverage": {
    "status": "partial",
    "discovery_coverage": 0.9669,
    "eligible_coverage": 1.0,
    "full_coverage": 0.9669,
    "total_files": 121,
    "imprinted_files": 54,
    "metadata_files": 63,
    "unsupported_files": 2,
    "unprocessable_files": 0,
    "ambiguous_files": 2,
    "policy_excluded_files": 0
  }
}
```

---

## 5. Real-World Case Studies

### Case Study A: `project-a-mgil` (121 Files)
- **Discovered Files**: 121
- **Eligible Code Files**: 54 (53 Python, 1 C)
- **Fully Imprinted**: 54 ($C_{\text{eligible}} = 100\%$)
- **Metadata-Covered**: 63 (docs, configs, weights)
- **Unsupported**: 2 (`.m` Objective-C bridge, `.task` model binary)
- **Ambiguous**: 2 (extensionless dotfiles `.gitignore`, `.python-version`)
- **Outcome**:
  - `verification.overall_state = "fully_verified"` (all 121 files match signed digest)
  - `coverage.status = "partial"` ($C_{\text{discovery}} = 96.7\%$)

### Case Study B: `project-c-sqlmap` (860 Files)
- **Discovered Files**: 860
- **Eligible Code Files**: 707 (Python + SQL)
- **Fully Imprinted**: 707 ($C_{\text{eligible}} = 100\%$)
- **Metadata-Covered**: 153
- **Outcome**:
  - `verification.overall_state = "fully_verified"`
  - `coverage.status = "full"` ($C_{\text{eligible}} = 100\%$, $C_{\text{full}} = 100\%$)
