# IMPRINT Research Track

**Status:** Experimental / Non-Normative

The research directory is where ideas are investigated before they can affect IMPRINT protocol semantics.

## 1. Separation rule

Stable protocol materials live under:

```text
docs/
schemas/
src/
```

Experimental material lives under:

```text
research/
```

A research result cannot silently become protocol behavior.

## 2. Research lifecycle

```text
hypothesis
  ↓
dataset
  ↓
experiment
  ↓
replication
  ↓
analysis
  ↓
review
  ↓
proposal
  ↓
protocol decision
```

## 3. Required experiment record

Every meaningful experiment should record:

```text
research question
hypothesis
dataset
ground truth
features
transformations
baseline
metrics
results
limitations
reproducibility information
```

## 4. No hidden promotion

High benchmark accuracy on one corpus is not enough to justify a protocol rule.

Promotion requires an explicit decision record.

## 5. Research categories

Initial research areas:

```text
fingerprint robustness
cross-language representations
code-transformation resilience
marker survivability
AI-generated/AI-rewritten code
provenance graphs
false-positive reduction
privacy-preserving attribution
post-quantum migration
```

## 6. Dataset principles

Datasets should distinguish:

```text
original authored
AI-assisted
synthetically generated
vendor
forked
translated
generated build output
```

Ground truth must be documented.

## 7. Leakage control

Training/reference corpora must not leak evaluation targets.

Prefer disjoint evaluation by project or author where appropriate.

## 8. Metrics

Useful measurements include:

```text
precision
recall
false-positive rate
false-negative rate
coverage
robustness
calibration
```

A single similarity score is insufficient.

## 9. Ethical boundary

Research should not turn coding style into an unsupported accusation about a person.

The preferred result vocabulary is:

```text
SUPPORTED
CORROBORATING
INCONCLUSIVE
UNSUPPORTED
```

## 10. Reproducibility

Each run should retain:

```text
implementation version
protocol version
dataset version
configuration
random seed where relevant
environment
```

## 11. Experimental code

Research code must be clearly marked and should not enter production verification paths unless promoted through protocol review.

## 12. Decision records

Promoted or rejected ideas should eventually document:

```text
proposal
evidence
security impact
privacy impact
compatibility impact
decision
reason
```

## 13. Initial backlog

1. Cross-language structural normalization.
2. Refactoring-resistant fingerprints.
3. Transformation-resistant structural carriers.
4. Marker survival after minification.
5. Fingerprint collision studies.
6. AI rewrite experiments.
7. Privacy-preserving reference storage.
8. Post-quantum migration.
9. Independent verifier implementations.
10. Human factors of attribution reports.
