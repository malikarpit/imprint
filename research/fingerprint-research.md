# IMPRINT Fingerprint Research Program

**Status:** Experimental / Non-Normative

## 1. Research question

Can a structured engineering fingerprint provide useful corroborating evidence after ordinary source transformations without being mistaken for cryptographic proof?

The target is not:

```text
prove who wrote arbitrary code
```

The target is:

```text
measure whether observed engineering characteristics
are consistent with an established reference corpus
under documented uncertainty
```

## 2. Core hypothesis

A multi-family fingerprint should be more robust than any one stylistic signal.

Candidate families:

```text
LEXICAL
STYLISTIC
STRUCTURAL
ARCHITECTURAL
SEMANTIC
BEHAVIORAL
```

## 3. Feature hierarchy

### Lexical

Examples:

```text
identifier tendencies
literal distributions
comment conventions
token patterns
```

### Stylistic

Examples:

```text
indentation
brace style
spacing
line length
naming
```

### Structural

Examples:

```text
function shapes
control-flow motifs
AST relationships
module organization
dependency patterns
```

### Architectural

Examples:

```text
layer boundaries
abstraction choices
component decomposition
data-flow organization
```

### Semantic

Examples:

```text
API choices
algorithm selection
domain modeling patterns
```

### Behavioral

Examples:

```text
runtime characteristics
build behavior
test structure
```

Behavioral evidence is optional because infrastructure can confound it.

## 4. Transformation-aware comparison

Study feature survival under:

```text
formatting
identifier rename
comment removal
function movement
safe refactoring
```

Normalization must not erase meaningful evidence.

## 5. Controlled transformation corpus

For each reference project, generate controlled variants:

```text
formatter
minifier
identifier renamer
function extractor
function inliner
module reorder
comment stripper
language translator
generated rebuild
AI-assisted rewrite
```

Record the exact operation chain.

## 6. Relationship labels

Every comparison pair should identify its true relationship:

```text
same artifact
same project, modified
same author, different project
collaborator
fork
vendor import
generated output
unrelated
deliberate imitation
```

## 7. Negative sampling

Hard negatives matter.

Use samples sharing:

```text
same language
same framework
same formatter
same tutorial
same code-generation tool
same educational context
```

This tests whether the system is learning ecosystem style instead of individual engineering traits.

## 8. Similarity reporting

Experimental output can expose families separately:

```text
Lexical similarity:      0.81
Stylistic similarity:    0.74
Structural similarity:   0.88
Architectural similarity:0.67
Semantic similarity:     0.59

Coverage:                82%
Robustness class:        R2
Interpretation:          corroborating only
```

The numbers above are illustrative, not protocol thresholds.

## 9. No fake probability

Do not convert a similarity score into:

```text
87% chance this person wrote it
```

unless an appropriately validated statistical model supports that claim.

## 10. Baselines

Every experiment should compare proposed methods against simpler baselines:

```text
lexical-only
stylistic-only
AST-only
architecture-only
random baseline
nearest-neighbor baseline
```

## 11. Ablation studies

Remove one family at a time:

```text
without lexical
without style
without structure
without architecture
without semantics
```

Measure performance degradation.

## 12. Cross-language research

Study evidence that survives translation.

Potentially surviving characteristics:

```text
module decomposition
error-handling philosophy
data model
algorithm selection
```

Potentially language-specific characteristics:

```text
syntax formatting
language idioms
```

Do not assume cross-language invariance.

## 13. Refactoring resilience

Test:

```text
extract method
inline method
rename identifiers
reorder declarations
split module
merge module
replace equivalent constructs
```

Measure degradation quantitatively.

## 14. AI transformation study

Use levels:

```text
L0 — formatting only
L1 — comments/documentation
L2 — local rewrite
L3 — multi-function rewrite
L4 — architectural rewrite
L5 — independent reimplementation
```

Expect progressively weaker evidence.

## 15. Copy detection versus authorship

Keep separate outputs for:

```text
copy similarity
lineage similarity
engineering similarity
authorship evidence
```

High content similarity can indicate copying without proving original authorship.

## 16. Dataset poisoning

Test poisoning attacks by:

```text
adding mislabeled records
injecting stylistically similar examples
adding synthetic duplicates
introducing outliers
```

Track how reference models change.

## 17. Temporal drift

Engineering style evolves.

Measure fingerprints over:

```text
time
projects
languages
toolchains
```

Historical fingerprint generations should remain available rather than assuming style is static.

## 18. Tooling drift

Formatter and IDE changes may overwhelm personal style.

Experiments should attempt to separate:

```text
personal choice
tool-generated behavior
project-wide convention
```

## 19. Team attribution

Evaluate:

```text
single author
small team
large team
shared template
shared formatter
shared review conventions
```

Confidence should generally become more conservative as authorship becomes less separable.

## 20. Generated code

Generated material should be classified:

```text
protobuf output
OpenAPI client
ORM models
compiler-generated source
AI-generated boilerplate
```

Generated content can dominate a fingerprint if not controlled.

## 21. Privacy research

Study:

```text
feature minimization
local-only computation
encrypted storage
selective disclosure
coarse reporting
```

Fingerprints may themselves reveal development habits.

## 22. Experimental evaluation protocol

Each study should define:

```text
reference corpus
validation corpus
held-out corpus
transformation set
negative set
```

Report exclusions.

## 23. Robustness metric

One possible research metric:

```text
robustness =
similarity(after transformation)
/
similarity(before transformation)
```

This is an experimental measurement, not a protocol guarantee.

## 24. Collision study

Measure unrelated-pair similarity and report:

```text
false-positive rate
nearest-neighbor confusion
feature-family contribution
```

High collision rates should prevent strong claims.

## 25. Calibration

If confidence classes are introduced, compare predicted confidence with empirical correctness.

Poor calibration should lead to weaker labels.

## 26. Human review

Reports should make evidence inspectable:

```text
which features matched?
which differed?
what transformations occurred?
what evidence was cryptographic?
what evidence was inferential?
```

## 27. Promotion threshold

A fingerprint technique enters stable IMPRINT only after considering:

```text
robustness
interpretability
security
privacy
cross-domain validity
compatibility
```

## 28. Experimental conclusion vocabulary

Recommended terms:

```text
SUPPORTED
CORROBORATING
WEAKLY_CORROBORATING
INCONCLUSIVE
CONTRADICTORY
UNSUPPORTED
```

Avoid absolute language.

## 29. Long-term directions

Possible future research:

```text
graph fingerprints
learned AST representations
cross-language embeddings
privacy-preserving comparison
robust statistical models
federated reference sets
post-quantum fingerprint records
zero-knowledge selective disclosure
```

## 30. Non-negotiable boundary

```text
fingerprint similarity does not become a cryptographic signature
```

A research model may strengthen an evidence report.

It cannot rewrite the meaning of a signed manifest.
