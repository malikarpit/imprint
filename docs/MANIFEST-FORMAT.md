# IMPRINT Manifest Format

Source: `MANIFEST-SPEC.md`

The manifest (`.imprint/manifest.json`) is the central binding object for an IMPRINT project snapshot.

---

## 📄 Manifest Structure

```json
{
  "object_type": "imprint_manifest",
  "schema_version": "1",
  "manifest_id": "IMPRINT-MF-...",
  "protocol": "IMPRINT-1",
  "manifest_type": "project",
  "project_id": "IMPRINT-P-...",
  "created_at": "2026-09-05T00:00:00Z",
  "artifacts": [
    {
      "artifact_id": "IMPRINT-F-...",
      "version_id": "IMPRINT-V-...",
      "path": "src/main.py",
      "artifact_type": "source",
      "size": 1024,
      "digest": {
        "algorithm": "sha256",
        "value": "...",
        "scope": "raw_bytes"
      }
    }
  ]
}
```

### Invariants
- Manifests are strictly canonicalized using `imprint-c14n-1` prior to digest calculation and signing.
- Artifact paths must be relative, normalized POSIX paths without path traversal (`..`).
