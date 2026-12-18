# IMPRINT

**Cryptographically verifiable software provenance, integrity, and attribution CLI — built for trust-domain isolation.**

[![CI](https://github.com/malikarpit/imprint/actions/workflows/ci.yml/badge.svg)](https://github.com/malikarpit/imprint/actions/workflows/ci.yml)
[![Security Audit](https://github.com/malikarpit/imprint/actions/workflows/security.yml/badge.svg)](https://github.com/malikarpit/imprint/actions/workflows/security.yml)
[![Docs](https://github.com/malikarpit/imprint/actions/workflows/docs.yml/badge.svg)](https://malikarpit.github.io/imprint/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)](LICENSE)
[![Protocol: IMPRINT-1](https://img.shields.io/badge/protocol-IMPRINT--1%20frozen-informational.svg)](docs/PROTOCOL-FREEZE.md)

---

### Why IMPRINT?

Git commit authors are trivially spoofed, source headers are stripped on copy/fork, and tarballs lose provenance the moment they leave a repository.

**IMPRINT** binds a codebase to a verifiable cryptographic identity without leaking private keys into your repository. It pairs **RFC 8032 Ed25519** signatures and **RFC 8785 (JCS)** deterministic manifests with **6-layer AST fingerprinting across 8 languages** and a **10-stage verification pipeline** — so even a single-byte modification or stripped marker is caught deterministically, with structured evidence and machine-readable exit codes.

- **203/203** automated tests passing (**87%** statement coverage across 4,562 statements)
- **38/38** synthetic adversarial & fault-injection lab scenarios passing
- **351** pairwise attribution benchmark comparisons (**100.0%** precision at $\tau \ge 0.70$)
- **1,102** files validated across 4 real-world open-source repositories

---

## Architecture & Verification Pipeline

IMPRINT enforces **strict three-domain trust separation**: owner secrets never enter the repository, public tooling stays stateless, and anyone can verify a repository offline using only `.imprint/` and the source tree.

```mermaid
flowchart LR
    subgraph D1["Domain 1: Owner Vault (Never Committed)"]
        direction TB
        V["IMPRINT-PRIVATE/<br/>AES-256-GCM Encrypted Keys<br/>Identity & Key Lifecycle Registry"]
    end

    subgraph D2["Domain 2: Signing Engine"]
        direction TB
        S["imprint sign<br/>RFC 8785 JCS + SHA-256<br/>RFC 8032 Ed25519"]
    end

    subgraph D3["Domain 3: Project Repository"]
        direction TB
        SRC["Source Tree<br/>Py · JS · TS · C · C++ · HTML · CSS · SQL"]
        M[".imprint/ Bundle<br/>manifest.json · signature.json<br/>public_key.json · evidence/"]
    end

    subgraph D4["Stateless Verifier"]
        direction TB
        VER["imprint verify<br/>Offline 10-Stage Pipeline<br/>Verdict + Exit Code (0–5)"]
    end

    V -- "Private key<br/>(stays local)" --> S
    SRC -- "Hash & analyze" --> S
    S -- "Writes signed bundle" --> M
    M --> VER
    SRC --> VER

    classDef vault fill:#3b1219,stroke:#f87171,stroke-width:2px,color:#fecaca
    classDef sign fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#e0e7ff
    classDef repo fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#d1fae5
    classDef verify fill:#0c4a6e,stroke:#38bdf8,stroke-width:2px,color:#e0f2fe

    class V vault
    class S sign
    class SRC,M repo
    class VER verify
```

### 10-Stage Verification Pipeline

```mermaid
flowchart LR
    P1["Stages 1–2<br/>Schema & JCS Parse<br/>Key Lifecycle State"]
    P2["Stages 3–4<br/>Ed25519 Signature (P)<br/>SHA-256 Integrity (I)"]
    P3["Stages 5–7<br/>Git Lineage (L)<br/>Markers M1–M5 (M)<br/>6-Layer AST Fingerprint (F)"]
    P4["Stages 8–10<br/>Conflict & Policy Triage<br/>Decoupled Coverage<br/>Verdict & Exit Code (0–5)"]

    P1 --> P2 --> P3 --> P4

    classDef stage1 fill:#1e293b,stroke:#94a3b8,stroke-width:1.5px,color:#f1f5f9
    classDef stage2 fill:#1e1b4b,stroke:#818cf8,stroke-width:1.5px,color:#e0e7ff
    classDef stage3 fill:#064e3b,stroke:#34d399,stroke-width:1.5px,color:#d1fae5
    classDef stage4 fill:#0c4a6e,stroke:#38bdf8,stroke-width:2px,color:#e0f2fe

    class P1 stage1
    class P2 stage2
    class P3 stage3
    class P4 stage4
```

---

## Live Demo: Sign, Verify & Catch a 1-Byte Tamper

Running IMPRINT end-to-end on [examples/polyglot-project](examples/polyglot-project) (Python, JavaScript, C, Markdown):

```text
$ imprint init --name "ExamplePolyglot"
Initialized IMPRINT project: ExamplePolyglot
  Project ID:  IMPRINT-P-d6K3E8NAr9IoQ2cWnbEFbg
  Manifest ID: IMPRINT-MF-pUDeuaA2voNgKj_jJjN1Bg
  Profile:     standard
  Artifacts:   4

$ imprint scan
Scan: polyglot-project
  Files:              4
  Language-supported: 3
  Markers found:      0
  .imprint/ present:  True

$ imprint sign --non-interactive
Signed: IMPRINT-S-KBSfdWIWu_ns1nfPUvhs6g

$ imprint verify
Verification Result: IMPRINT-VR-6dPpsNRRcRBcHZcns5_q1w
  Scope:          project
  Overall:        FULLY_VERIFIED
  Cryptographic:  verified
  Integrity:      match (4/4 matching)
  Provenance:     verified
  Lineage:        verified
  Fingerprint:    match (similarity=1.00)
  Evidence Level: cryptographic_proof
  Confidence:     high
  Coverage:       100.0% (3 imprinted, 1 metadata)
# exit code: 0
```

Now flip **1 single byte** in `checksum.c` (`16777619u` → `16777618u`) and re-verify:

```text
$ imprint verify
Verification Result: IMPRINT-VR-OhIcg_420H0haIfXIJtkKQ
  Scope:          project
  Overall:        MODIFIED
  Cryptographic:  verified
  Integrity:      mismatch (3/4 matching)
  Provenance:     verified
  Lineage:        verified
  Fingerprint:    match (similarity=1.00)
  Evidence Level: strong_evidence
  Confidence:     medium
  Coverage:       100.0% (3 imprinted, 1 metadata)
  Conflicts:      Conflicting evidence: artifact_digest from manifest.json,
                  Cryptographic signature valid but some integrity checks failed.
# exit code: 1 (EXIT_VERIFICATION_FAILED)
```

---

## Measured Runtime Benchmarks

Measured locally on **Apple M3, Python 3.14.11** (5-run median via `time.perf_counter()` and `tracemalloc` peak Python heap in an isolated temporary directory):

| Target Codebase | Files / Size | `imprint scan` | `imprint sign` | `imprint verify` | Peak Python Heap (`verify`) |
|---|---:|---:|---:|---:|---:|
| [`examples/polyglot-project`](examples/polyglot-project) (Py / JS / C / MD) | 4 files (1.3 KB) | **5.71 ms** | **18.14 ms** | **13.57 ms** | 0.28 MB |
| [`src/imprint`](src/imprint) (IMPRINT itself) | 106 files (347.9 KB) | **111.52 ms** | **504.91 ms** | **1,198.68 ms** | 6.19 MB |

Full audit, synthetic lab, and real-world repository validation results are documented in [audit/AUDIT_DOSSIER.md](audit/AUDIT_DOSSIER.md), [validation/VALIDATION_REPORT.md](validation/VALIDATION_REPORT.md), and [research/FINGERPRINT-CALIBRATION-REPORT.md](research/FINGERPRINT-CALIBRATION-REPORT.md).

---

## Core Capabilities

- **Cryptographic Engine (`IMPRINT-1`):** Ed25519 digital signatures (RFC 8032), domain-prefixed streaming SHA-256 digests, RFC 8785 JCS canonicalization (`imprint-c14n-1`), HMAC-SHA256 key derivation, and an AES-256-GCM encrypted local vault with strict key lifecycle transitions (active, rotated, retired, revoked).
- **Decoupled Identity Model:** Hierarchical separation between **Root**, **Master**, **Persona**, and **Project** identities so signing keys can rotate without breaking project lineage.
- **Multi-Class Evidence Aggregation:** Synthesizes **Proof (`P`)**, **Integrity (`I`)**, **Lineage (`L`)**, **Markers (`M`)**, **Fingerprints (`F`)**, and **Human metadata (`H`)** with explicit conflict detection — never silently elevating weak signals into cryptographic proof.
- **8 Tier-1 Language Adapters:** Python, JavaScript, TypeScript, C, C++, HTML, CSS, and SQL — with CRLF/LF and Unicode NFC cross-platform invariance.
- **6-Layer Static Fingerprinting:** Combines structural AST, lexical, stylistic, and semantic dependency signals for resilient similarity scoring (`imprint fingerprint compare`).
- **5-Class Marker Engine (`M1`–`M5`):** Injects and extracts visible README badges (`M1`), metadata (`M2`), structural source headers (`M3`), distributed markers (`M4`), and cryptographic references (`M5`) via `imprint stamp`.
- **Preflight & Diagnostic Triage:** `imprint preflight` and `imprint doctor` decouple verification validity from repository coverage and classify every issue by failure owner (`PROJECT`, `IMPRINT`, `COMPATIBILITY`, `POLICY`).

---

## Threat Model Summary

| Threat / Scenario | IMPRINT Behavior |
|---|---|
| **Post-signing source tampering (1-byte edit, silent backdoor)** | **Defended:** Deterministic SHA-256 digest mismatch against Ed25519-signed JCS manifest → `MODIFIED` (exit `1`). |
| **Manifest or signature forgery / canonicalization malleability** | **Defended:** Strict RFC 8785 JCS canonicalization + Ed25519 signature & key-state verification → `INVALID` (exit `1`). |
| **Marker stripping or file copy without `.imprint/`** | **Detected:** Marker absence + 6-layer AST fingerprint similarity signals degrade evidence explicitly without false claims. |
| **Compromised signing host / stolen unlocked vault key** | **Explicit Non-Goal:** IMPRINT isolates keys in an AES-256-GCM vault and supports revocation, but cannot protect against an active root compromise on the signing machine (pair with hardware keys / HSMs or Sigstore for keyless CI signing). |

---

## Quick Start

### Installation

```bash
git clone https://github.com/malikarpit/imprint.git
cd imprint
pip install -e .
```

For development and running the test suite:

```bash
pip install -e ".[dev]"
python3 -m pytest tests/ -v --cov=imprint --cov-fail-under=80
```

### Try the Included Examples

- [examples/python-project](examples/python-project) — minimal Python library walkthrough (`init → scan → sign → verify → tamper`)
- [examples/polyglot-project](examples/polyglot-project) — multi-language Python + JavaScript + C walkthrough

---

## CLI Command Reference

All commands support `--json`, `--quiet`, `--verbose`, `--no-color`, and `--project <dir>`.

| Command | Purpose |
|---|---|
| `imprint init --name <name>` | Initialize `.imprint/` config, manifest, and profile (`minimal`, `stealth`, `standard`, `maximum`) |
| `imprint scan [target] [--deep]` | Scan project files, language support, and existing attribution markers |
| `imprint sign [--release] [--dry-run]` | Refresh manifest, generate evidence, and sign with Ed25519 |
| `imprint verify [target]` | Run the 10-stage verification pipeline and emit verdict + exit code |
| `imprint inspect [target]` | Read-only inspection of `.imprint/` manifests, signatures, and evidence |
| `imprint stamp [target] [--visible] [--header]` | Inject `M1` README attribution blocks or `M3` source comment headers |
| `imprint fingerprint create \| inspect \| compare` | Extract, inspect, or compare 6-layer structural/stylistic fingerprints |
| `imprint preflight [target] [--strict]` | Non-mutating compatibility and eligibility scan before adoption |
| `imprint doctor [target]` | Itemized project health triage with classified failure ownership |
| `imprint capabilities [query]` | Show supported Tier-1 languages, formats, and engine capabilities |
| `imprint status` | Project provenance and verification status dashboard |
| `imprint key list \| generate \| show` | Manage local Ed25519 signing keys |
| `imprint identity show \| status` | Inspect active Root/Master/Persona identity records |
| `imprint project show` | Display registered project metadata and lineage |

**Structured Exit Codes:** `0` Success / Verified · `1` Verification Failed (`MODIFIED` / `INVALID`) · `2` Invalid Input · `3` Unsupported · `4` Incomplete · `5` Internal Error.

---

## Documentation

Browse the full documentation site at **[malikarpit.github.io/imprint](https://malikarpit.github.io/imprint/)** or read the 20 frozen `IMPRINT-1` specification documents directly in [`docs/`](docs/README.md):

- **Core Architecture:** [Identity Model](docs/IDENTITY-MODEL.md) · [Cryptography](docs/CRYPTOGRAPHY.md) · [Key Management](docs/KEY-MANAGEMENT.md) · [Manifest Format](docs/MANIFEST-FORMAT.md) · [Privacy & Trust Domains](docs/PRIVACY.md)
- **Verification & Analysis:** [Verification Pipeline](docs/VERIFICATION.md) · [Verification State Machine](docs/VERIFICATION-STATE-MACHINE.md) · [Evidence Aggregation](docs/EVIDENCE-AGGREGATION.md) · [Coverage Semantics](docs/PROJECT-COVERAGE-SEMANTICS.md) · [Fingerprint Model](docs/FINGERPRINT-MODEL.md) · [Marker System](docs/MARKER-MODEL.md)
- **Operations & Specs:** [CLI Reference](docs/CLI.md) · [Project Integration](docs/PROJECT-INTEGRATION.md) · [Language Support](docs/LANGUAGE-SUPPORT.md) · [Protocol Freeze](docs/PROTOCOL-FREEZE.md) · [Implementation Compliance](docs/IMPLEMENTATION-COMPLIANCE.md) · [Versioning](docs/VERSIONING.md) · [Compatibility](docs/COMPATIBILITY.md) · [FAQ](docs/FAQ.md)

---

## Security, Contributing & License

- **Security:** See [SECURITY.md](SECURITY.md) for vulnerability reporting and trust-domain guarantees.
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).
- **License:** Released under the [Apache License 2.0](LICENSE).
