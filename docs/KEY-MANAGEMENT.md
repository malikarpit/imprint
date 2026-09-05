# IMPRINT Key Management

Source: `KEY-MANAGEMENT.md`

IMPRINT enforces strict key isolation and lifecycle management to protect private signing material.

---

## 🔑 Key Lifecycle

```text
GENERATE → VERIFY → REGISTER → AUTHORIZE → ACTIVATE → [ROTATE / REVOKE]
```

- **Storage**: Private keys are stored in `IMPRINT-PRIVATE/vault/` encrypted with AES-256-GCM.
- **Permissions**: Directories must be `0700`, files `0600`.
- **Zeroization**: Sensitive bytes are wiped from memory as soon as operations complete.
- **Redaction**: Keys are never printed in logs or error messages.
