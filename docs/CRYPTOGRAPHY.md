# IMPRINT Cryptographic Architecture

Source: `CRYPTOGRAPHIC-SPEC.md`, `CANONICALIZATION.md`

IMPRINT-1 uses established, modern cryptographic primitives to provide mathematically verifiable authorship, integrity, and provenance.

---

## 🔒 Cryptographic Primitives

- **Asymmetric Signatures**: Ed25519 (RFC 8032) for deterministic, high-performance signatures.
- **Hashing**: SHA-256 (FIPS 180-4) with explicit domain separation (`IMPRINT/MANIFEST`, `IMPRINT/ARTIFACT`, `IMPRINT/IDENTITY`).
- **Canonicalization**: JCS (RFC 8785) via profile `imprint-c14n-1` for bit-for-bit deterministic JSON serialization.
- **Key Derivation**: HMAC-SHA256 (RFC 2104) with context binding.
- **Vault Encryption**: PBKDF2-HMAC-SHA256 (600,000 iterations) + AES-256-GCM.

---

## 📜 Sign-Then-Bind Paradigm

Signatures bind the canonical payload digest together with protocol context:
```json
{
  "protocol_version": "IMPRINT-1",
  "domain": "IMPRINT/MANIFEST",
  "object_type": "manifest",
  "object_id": "IMPRINT-MF-...",
  "operation": "sign_manifest",
  "canonicalization": "imprint-c14n-1",
  "payload_digest": "..."
}
```
This guarantees cross-protocol replay prevention, domain separation, and operation binding.
