# IMPRINT

**Personal Engineering Identity & Attribution Framework**

IMPRINT is a cryptographically verifiable, privacy-first personal engineering identity and attribution framework. It enables software creators, engineers, and researchers to establish persistent, tamper-evident ownership and provenance over their codebases across multiple languages, environments, and distribution channels.

---

## 🌟 Key Features

- **Decoupled Identity Model**: Hierarchical identity separation between Root, Master, Persona, and Project entities.
- **Cryptographic Ground Truth**: Ed25519 digital signatures (RFC 8032), SHA-256 with explicit domain prefixes, and RFC 8785 (JCS) deterministic canonicalization (`imprint-c14n-1`).
- **Trust Domain Separation**: Strict isolation between owner secrets (`IMPRINT-PRIVATE/`), public tooling (`IMPRINT/`), and project metadata (`.imprint/`).
- **Multi-Class Evidence Model**: Synthesizes cryptographic Proof (`P`), cryptographic Integrity (`I`), Lineage (`L`), Marker heuristics (`M`), structural Fingerprints (`F`), and Human metadata (`H`).
- **Multi-Language Support**: Tier-1 language adapters for Python, JavaScript, TypeScript, C, C++, HTML, CSS, and SQL.
- **Multi-Dimensional Fingerprinting**: 6-layer static analysis (structural AST, stylistic, and semantic dependency graphs).
- **10-Stage Verification Pipeline**: Comprehensive project and artifact validation with rich machine-readable (JSON) and human-readable reporting.

---

## 🚀 Quick Start

### Installation

```bash
git clone https://github.com/arpitmalik/imprint.git
cd imprint/IMPRINT
pip install -e .
```

### Initialize a Project

```bash
imprint init --name "MyProject"
```

### Scan & Inspect

```bash
imprint scan
imprint inspect .imprint/manifest.json
```

### Sign Project Manifest

```bash
imprint sign
```

### Verify Attribution and Integrity

```bash
imprint verify
```

---

## 📖 Documentation

Comprehensive specification documents and technical guides are available in the [docs/](docs/README.md) directory:

- [Identity Model](docs/IDENTITY-MODEL.md)
- [Cryptographic Architecture](docs/CRYPTOGRAPHY.md)
- [Key Management](docs/KEY-MANAGEMENT.md)
- [Manifest Format](docs/MANIFEST-FORMAT.md)
- [Marker System](docs/MARKER-MODEL.md)
- [Fingerprint Model](docs/FINGERPRINT-MODEL.md)
- [Verification & Evidence](docs/VERIFICATION.md)
- [Verification State Machine](docs/VERIFICATION-STATE-MACHINE.md)
- [Implementation Compliance](docs/IMPLEMENTATION-COMPLIANCE.md)
- [CLI Reference](docs/CLI.md)
- [Project Integration](docs/PROJECT-INTEGRATION.md)
- [Language Support](docs/LANGUAGE-SUPPORT.md)
- [Privacy & Security](docs/PRIVACY.md)

---

## 🧪 Running Tests

```bash
python3 -m pytest tests/ -v
```

---

## 📜 License

Licensed under the MIT License. See [LICENSE](LICENSE) for details.
