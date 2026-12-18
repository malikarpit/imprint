# Security Policy

IMPRINT is a cryptographic software provenance and integrity framework. We take security bugs seriously and appreciate responsible, coordinated disclosure.

---

## Supported Versions

| Version | Status | Security Fixes |
| :--- | :--- | :---: |
| `0.2.x` | Active (`IMPRINT-1` frozen) | ✅ |
| `0.1.x` | End of life | ❌ |

---

## Reporting a Vulnerability

**Please do NOT open a public GitHub issue, pull request, or discussion for security vulnerabilities.**

Instead, report vulnerabilities privately through **GitHub Security Advisories**:

- **Private Advisory Form:** https://github.com/malikarpit/imprint/security/advisories/new

### What to Include
To help us triage and reproduce the issue quickly, please provide:
1. Affected component(s) and IMPRINT version (`imprint --version`).
2. Clear description of the vulnerability and security impact.
3. Minimal reproduction steps or proof-of-concept (PoC).
4. Any suggested remediation or mitigation (optional).

### Response & Disclosure Timeline
- **Acknowledgment:** Within **48 hours** of receipt.
- **Initial Triage & Severity Assessment:** Within **5 business days**.
- **Coordinated Disclosure:** We will work with you to validate a fix, prepare a patch release, and publish a GitHub Security Advisory (with reporter credit unless you prefer anonymity).

---

## Security Scope & Threat Boundaries

### In Scope
- **Cryptographic & Signature Verification Bypasses:** Forging, replaying, or bypassing RFC 8032 Ed25519 signature checks or SHA-256 artifact integrity verification.
- **Canonicalization Malleability:** Inputs that violate deterministic RFC 8785 (JCS) canonicalization (`imprint-c14n-1`) or cause digest collisions across platforms.
- **Vault & Key Management Flaws:** Weak key derivation, AES-256-GCM misuse, key-lifecycle bypass (accepting revoked/expired keys), or accidental leakage of `IMPRINT-PRIVATE/` material.
- **Parser & Filesystem Security:** Path traversal (`../` or symlink escapes), arbitrary code execution while scanning untrusted repositories, XXE/XML entity expansion, or unbounded resource exhaustion (DoS).

### Out of Scope
- Compromised signing workstations where an attacker already has root access or an unlocked private key/passphrase.
- Social engineering or attacks against third-party infrastructure outside IMPRINT's control.
- Findings in unmaintained `0.1.x` releases that do not reproduce on `0.2.x`.

---

## Security Controls & Verification

IMPRINT enforces the following baseline controls in code and CI:
- **Cryptography:** RFC 8032 Ed25519 signatures, domain-prefixed SHA-256 digests, RFC 8785 JCS canonicalization, and AES-256-GCM + PBKDF2-HMAC-SHA256 encrypted local vaults.
- **Safe Parsing:** Zero code execution during static analysis; `defusedxml` enforced for XML parsing; symlink rejection and path-containment checks during scanning and verification.
- **Automated Security CI:** Every push, pull request, and weekly schedule runs `bandit -r src/ -ll` (static security analysis) and `pip-audit` (dependency vulnerability scanning).

---

## Verifying Official Release Artifacts

Every tagged release published at https://github.com/malikarpit/imprint/releases includes `SHA256SUMS` covering both the wheel (`.whl`) and source distribution (`.tar.gz`). Verify downloads before installing:

```bash
# Linux
sha256sum -c SHA256SUMS

# macOS
shasum -a 256 -c SHA256SUMS
```
