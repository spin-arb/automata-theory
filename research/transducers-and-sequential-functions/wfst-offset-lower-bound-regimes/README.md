# Offset lower bounds: entropy parameters and query models

Source pin: PR #27 at `275d8ffc3f3fa7811a161cc3308547e772117f18`,
`library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md`, Theorems 1–2 and the
word-RAM remark following Theorem 2. The source branch is not modified.

## Frozen rule and budget — 2026-12-10

One 45-minute investigation: verify the endpoint-family counting inequality at
all parameter boundaries, derive an all-regime expression, and test an explicit
compressed rank construction separating comparison and word-RAM access. Enumerate
all bitvectors through length 12 and 100 seeded larger cases. Accept a correction
only with a proof and exact integer checks; computational tests do not prove
asymptotic bounds. Obtain independent scrutiny before integrating material
objections. Preserve the pinned source and this rule.

## Initial observations

The native construction has L=5K and binom(K-1,M-1) profiles. At K=M its
information content is zero, while M log(L/M)=M log 5. At K=M+1 it is log M,
again not Omega(M). The exact counting claim is distinct from this invalid
asymptotic simplification.

The comparison decision-tree lower bound requires queries access j solely via
comparisons. A word-RAM rank dictionary can access j by division, shifts and
lookup, so that proof supplies no word-RAM lower bound. We test a self-contained
block-encoding construction, including its lookup-table space, rather than
assuming a predecessor result without its parameter regime.

## Result

The complete correction and proof are in
`library/laws/wfst-offset-lower-bound-regimes.md`; the executable and frozen
verification output are recorded below after checking. Existing PR #27's exact
counting and comparison statements retain their scoped role; the unrestricted
native asymptotic and word-RAM impossibility do not.

## Verification and independent scrutiny

The verifier passed the frozen range: 8,128 entropy parameter pairs, 8,290
bitvectors and 322,771 exact prefix/location queries. `report.txt` is the complete
output. The mechanical frontier check reports zero errors and zero warnings.

A separate participant cold-read the final law and checker, fetched PR #36 at
exact head `23cd0d195919f952c3685408bd06df2f1f0198a8` into its own clone, and reran
the pinned verifier with the same passing counts. Its receipt confirms binomial
symmetry and estimates, the K=M+1 obstruction, the K≥2M restriction, comparison
leaf-count scope, and the packed rank construction with all directory and table
space charged. It found no mathematical objection. The one-line change since
`5deedb0cc98682ab7c97cadbd58467e2a5b2d9fa` corrects padding overhead from
O(log L) to O(log² L); this is absorbed in the displayed redundancy. The source
profile-injectivity assertion remains explicitly conditional; unrelated parts
of PR #27 remain unreviewed.

## Exact integration handoff

PR #36 is the reviewable contribution on
`origin/research/wfst-affine-extraction-cost-audit` (the branch name predates the
final scope). The mathematical correction is independently checked. At reviewed
head `23cd0d195919f952c3685408bd06df2f1f0198a8`, exact-head validation passed but
CI validation remained pending. The final handoff commit adds only this receipt
and disposition, and is pinned by the investigation's merge-preflight
continuation. This is a handoff, not a merged verdict.

Next eligible action: reacquire this investigation, verify the exact open PR head
and all applicable checks, inspect any changed head, then squash-merge #36 with
explicit title/body and expected head SHA, run the post-merge exact-head gate,
and release. Do not merge original PR #27 on the strength of this scoped review.
No permission or execution incident occurred; ordinary pending CI is the only
remaining integration dependency.
