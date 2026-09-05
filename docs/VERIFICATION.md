# IMPRINT Verification Engine

Source: `VERIFICATION-SPEC.md`, `EVIDENCE-MODEL.md`

Verification evaluates untrusted artifacts against all available cryptographic facts and attribution evidence without reducing multi-dimensional findings to a single misleading boolean.

---

## 🔍 10-Stage Pipeline

1. **Parse**: Ingest target artifacts, manifests, and signatures.
2. **Validate**: Check JSON Schema compliance and format constraints.
3. **Resolve Identity**: Look up public identity and keys.
4. **Validate Context**: Check protocol version and domain separation bindings.
5. **Reconstruct Canonical Representation**: Normalize and canonicalize manifest data.
6. **Verify Cryptography**: Validate Ed25519 signatures.
7. **Verify Content Bindings**: Check SHA-256 digests against on-disk files.
8. **Evaluate Markers & Fingerprints**: Extract markers and compute code similarity.
9. **Evaluate Lineage & Provenance**: Validate predecessor/successor version links.
10. **Produce Structured Evidence**: Output machine-readable `VerificationResult` and human terminal reports.

---

## ⚖ Evidence Classes

- **P**: Cryptographic proof (valid digital signatures).
- **I**: Content integrity (exact SHA-256 hash match).
- **L**: Lineage evidence (version ancestry).
- **M**: Marker evidence (extracted attribution comments/metadata).
- **F**: Fingerprint evidence (statistical code style match).
- **H**: External / human statements.
