# IMPRINT CLI Reference

Source: `CLI-SPEC.md`

The `imprint` command-line tool provides a unified interface for project initialization, signing, verification, evidence discovery, fingerprint analysis, and key management.

---

## 🛠 Commands

### `imprint init`
Initializes a new IMPRINT project and allocates a unique project identifier (`IMPRINT-P-*`).
```bash
imprint init [--name <name>] [--profile standard|minimal|stealth|maximum] [--dry-run]
```

### `imprint sign`
Signs the project manifest with an Ed25519 cryptographic signature.
```bash
imprint sign [--release] [--dry-run] [--non-interactive]
```

### `imprint verify`
Executes the 10-stage verification pipeline against the target project or artifact.
```bash
imprint verify [target_path] [--json]
```

### `imprint scan`
Scans for existing IMPRINT evidence, markers, and supported source files without modifying state.
```bash
imprint scan [target_path] [--deep]
```

### `imprint fingerprint`
Manages code fingerprints.
```bash
imprint fingerprint create [target_path]
imprint fingerprint compare <path_a> <path_b>
```

### `imprint inspect`
Safely reads and displays project metadata in read-only mode.
```bash
imprint inspect [target_path]
```

### `imprint status`
Displays the project status dashboard.
```bash
imprint status
```

### `imprint key`
Manages signing keys.
```bash
imprint key list
imprint key generate
imprint key show
```

### `imprint version-info`
Displays detailed protocol, implementation, and schema version details.

---

## 🚦 Exit Codes
- `0`: Success (verification / policy passed)
- `1`: Verification or security failure
- `2`: Malformed or invalid input
- `3`: Unsupported feature or protocol
- `4`: Incomplete or inconclusive evidence
- `5`: Internal system error
