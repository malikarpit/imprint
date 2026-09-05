# IMPRINT Fingerprint Model

Source: `FINGERPRINT-SPEC.md`, `AUTHORSHIP-ATTRIBUTION.md`

Engineering fingerprints provide heuristic and stylistic attribution evidence based on static code analysis.

---

## 🔬 6-Layer Extraction Architecture

1. **L1 Lexical**: Identifier casing patterns, token frequencies, and vocabulary distribution.
2. **L2 Stylistic**: Indentation style/width, line length statistics, and quote preferences.
3. **L3 Structural**: AST tree depth, branch density, and cyclomatic complexity.
4. **L4 Architectural**: Import dependency graphs and module coupling.
5. **L5 Semantic**: Exception handling specificity and type annotation patterns.
6. **L6 Behavioral**: Runtime invariants (future specification).

### Normalization
Code is normalized by stripping comments/docstrings and replacing identifiers with positional placeholder tokens to resist superficial reformatting.
