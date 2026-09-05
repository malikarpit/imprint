# IMPRINT Compatibility Guarantees

- **Forward Compatibility**: Unrecognized optional metadata fields in manifests and signatures are preserved during canonical serialization.
- **Backward Compatibility**: Any future IMPRINT verifier will continue to verify valid `IMPRINT-1` signatures and manifests.
- **Cross-Platform**: Deterministic POSIX path separators and canonical JCS UTF-8 output guarantee identical digests on Windows, Linux, and macOS.
