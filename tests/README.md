# IMPRINT Test Suite

The IMPRINT test suite is organized into three levels:
- `unit/`: Unit tests for core domain, crypto, fingerprinting, markers, and verification.
- `integration/`: End-to-end workflow tests (init, sign, verify, registry, git).
- `language/`: Static analysis tests for each Tier-1 language adapter.
- `vectors/`: Deterministic cryptographic test vectors.

Run tests with:
```bash
PYTHONPATH=src pytest tests/ -v
```
