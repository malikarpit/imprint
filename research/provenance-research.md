# Provenance & Lineage Research

Source: `LINEAGE-SPEC.md`, `EVIDENCE-MODEL.md`

Research into tamper-resistant code provenance, fork tracking, and dependency chain attribution.

---

## 🔗 Directed Acyclic Graph (DAG) Model

Artifact versions form a DAG linked by explicit `ArtifactLineageEvent` records:
- Directed edges represent `CREATED`, `MODIFIED`, `FORKED`, `DERIVED`, `MERGED`, etc.
- Self-referencing cycles are strictly rejected by the validator.
- Cryptographic signatures bind each node's content digest.
