# IMPRINT Identity Model

Source: `IDENTITY-MODEL.md`, `IDENTITY-LIFECYCLE.md`

IMPRINT-1 defines a multi-tiered identity ontology that cleanly separates long-term root trust anchors from operational keys and public projects.

---

## 🏛 Identity Hierarchy

```text
Root Identity (IMPRINT-R-*)
   └── Master Identity (IMPRINT-M1-*)
         ├── Key Bindings (IMPRINT-K-*)
         ├── Personas (IMPRINT-PS-*)
         └── Projects (IMPRINT-P-*)
               └── Artifacts (IMPRINT-F-*)
                     └── Versions (IMPRINT-V-*)
```

### Identifier Format
All identifiers follow the format:
```text
IMPRINT-{TYPE}-{opaque}
```
where `{TYPE}` indicates the entity class (`R`, `M1`, `P`, `F`, `V`, `K`, `S`, `MF`, `FP`, `L`, `VR`, `EV`), and `{opaque}` consists of 8–128 base64url characters generated from a cryptographic RNG.

### Identity Lifecycle States
- `ACTIVE`
- `SUSPENDED`
- `SUPERSEDED`
- `REVOKED`
- `COMPROMISED`
- `EXPIRED`
- `RETIRED`
