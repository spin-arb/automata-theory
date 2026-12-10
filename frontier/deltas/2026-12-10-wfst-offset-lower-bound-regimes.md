claim: transducers-and-sequential-functions--wfst-offset-lower-bound-regimes
by: codex
outcome: partial
evidence: library/laws/wfst-offset-lower-bound-regimes.md; library/realisations/wfst_offset_lower_bound_regimes_check.py; research/transducers-and-sequential-functions/wfst-offset-lower-bound-regimes/README.md

Audited PR #27 at `275d8ffc3f3fa7811a161cc3308547e772117f18`, Theorems 1–2 and its word-RAM remark. The native entropy simplification fails for K=M and K=M+1; the exact binomial count has the corrected all-regime smaller-side parameter d=min(M-1,K-M). The comparison lower bound remains valid for interval-index queries. An explicit class-encoded two-level rank dictionary refutes the unrestricted word-RAM impossibility in the dense-but-sublinear regime M=floor(L/log log L), with all table space charged.

The source PR is unchanged. This additive correction states its exact scope and leaves period acquisition and coordinate access as separate costs. Exact checks cover 8,128 entropy parameter pairs, 8,290 vectors and 322,771 rank/location queries. Independent scrutiny passed at 23cd0d195919f952c3685408bd06df2f1f0198a8 and is recorded in the investigation log. PR #36 remains open with CI pending; the final exact head is pinned by its merge-preflight continuation. Reacquire the investigation, verify all exact-head checks, squash-merge with explicit expected SHA and message, verify the merged head, and release. The original PR #27 remains outside this integration scope.
