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
