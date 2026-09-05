# IMPRINT Marker Model

Source: `MARKER-SPEC.md`, `MARKER-PLACEMENT.md`

IMPRINT defines five distinct marker classes to ensure redundant and survivable attribution across varied environments.

---

## 🏷 Marker Taxonomy

- **M1 Visible Attribution**: Human-readable notices in `README.md`, `LICENSE`, or About sections.
- **M2 Metadata Markers**: Structured machine-readable entries in `pyproject.toml`, `package.json`, HTML `<meta>` tags.
- **M3 Structural Markers**: AST-safe source code comments, function annotations, or docstrings.
- **M4 Distributed Markers**: Redundant attribution across multi-file repositories.
- **M5 Cryptographic References**: Direct signed manifest digest references.
