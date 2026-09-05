# IMPRINT Privacy & Security Model

Source: `SECURITY-MODEL.md`, `TRUST-MODEL.md`, `THREAT-MODEL.md`

IMPRINT is designed around the principle of strict domain separation to ensure privacy and security.

---

## 🛡 Three Trust Domains

1. **`IMPRINT-PRIVATE/`**: Owner root secrets, master private keys, encrypted vaults, and audit history. Never committed to Git.
2. **`IMPRINT/`**: The open source engine and CLI implementation.
3. **Target Project `.imprint/`**: Public manifests, signatures, and public key references.
