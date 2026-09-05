# IMPRINT Project Integration

Source: `GIT-INTEGRATION.md`

IMPRINT integrates seamlessly into software engineering workflows.

---

## 🔧 Git Integration
- Tracks commit SHAs, active branch names, and repository dirty state.
- Automatically excludes `.git/`, `.gitignore` entries, and temporary files during project scans.

## 🐳 Docker Integration
Generates and inspects OCI metadata labels:
```dockerfile
LABEL org.imprint.identity="IMPRINT-P-..."
LABEL org.imprint.project="IMPRINT-P-..."
LABEL org.imprint.manifest="IMPRINT-MF-..."
```

## 🚀 CI / CD Workflows
Run non-interactive integrity checks in GitHub Actions or GitLab CI:
```bash
imprint verify --json
```
