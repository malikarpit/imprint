# Verification state machine

## Purpose

IMPRINT reports separate evidence dimensions before deriving an overall state.
The overall state is a statement about the verification operation; it is never
a claim of human authorship.

## Evidence dimensions

| Dimension | Question answered |
| --- | --- |
| Cryptographic | Does a trusted key verify the signed manifest bytes? |
| Integrity | Do the covered artifacts match the manifest digests? |
| Provenance | Is the asserted project/identity/release relationship present and internally consistent? |
| Lineage | Is the asserted derivation graph valid and internally consistent? |
| Markers | Are expected markers present, valid, missing, malformed, or conflicting? |
| Fingerprint | How similar is the current artifact to stored technical features, and with what coverage? |

Cryptographic and integrity evidence are deterministic within their stated
scope. Marker and fingerprint evidence are inferential and must never upgrade
an invalid cryptographic result.

## Overall states

| State | Rule |
| --- | --- |
| `fully_verified` | Signature is verified and every covered artifact matches. In IMPRINT 0.2+, provenance and lineage must also be verified when their references are declared. |
| `cryptographically_verified` | Signature is valid, but artifact integrity is not fully established or is unsupported. |
| `partially_verified` | Integrity matches, but a required cryptographic proof is unavailable. |
| `modified` | At least one covered artifact is missing or its digest mismatches. This takes precedence over a valid signature. |
| `invalid` | Verification input, signature object, declared evidence, or required relationship is malformed or contradictory. |
| `evidence_present` | IMPRINT metadata exists but a manifest is unavailable. |
| `inconclusive` | Available evidence cannot produce any stronger state. |
| `unsupported` | The target or its protocol cannot be processed. |

## Precedence

```text
modified
  > invalid
  > fully_verified / cryptographically_verified / partially_verified
  > evidence_present / inconclusive / unsupported
```

`modified` has first precedence because bytes covered by a manifest no longer
match. A valid signature over the original manifest remains useful evidence,
but cannot make modified content fully verified.

## Required invariants

1. A covered content change must not return `fully_verified`.
2. A failed or malformed signature must not be rescued by marker or
   fingerprint similarity.
3. Removing a marker reduces marker evidence only; it does not invalidate
   independent cryptographic, integrity, lineage, or fingerprint evidence.
4. A fingerprint similarity score is reported with coverage and cannot be
   converted into an authorship fact by the verifier.
5. Declared evidence references are validated when present. Absent optional
   evidence is reported as unavailable rather than invented.
6. A lineage cycle or a reference to a different project is a conflict and
   cannot be reported as verified lineage.

## Exit-code mapping

| Exit code | Meaning |
| ---: | --- |
| 0 | Verified/successful operation |
| 1 | Verification failed (`modified` or `invalid`) |
| 2 | Invalid CLI input |
| 3 | Unsupported operation/target |
| 4 | Incomplete or unavailable required evidence |
| 5 | Internal error |
