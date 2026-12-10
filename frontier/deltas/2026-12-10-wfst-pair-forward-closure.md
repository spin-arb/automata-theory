claim: transducers-and-sequential-functions--wfst-pair-forward-closure
by: codex
outcome: partial
evidence: library/laws/wfst-pair-forward-closure.md; library/realisations/wfst_pair_forward_closure_check.py; research/transducers-and-sequential-functions/wfst-pair-forward-closure/README.md; research/transducers-and-sequential-functions/wfst-pair-forward-closure/report.txt

**Question:** Independently test PR #26 Theorem 2(1) and forward synchronous closure as its proposed repair; preserve completed Theorem 1 review.
**Finding:** The supplied four-state witness refutes the induced comparable-pair formula. A five-state binary witness proves closure alone can overstate the original purely periodic spectrum. The valid correction is a sandwich, with equality for ultimately periodic inputs on the closure graph, or for purely periodic inputs when the admissible pair set is already forward closed. RLE1 has all pairs comparable and satisfies the latter hypothesis.
**Evidence:** Source pinned at 48b39bb1926756b6d3fc06733584c148206619e0. Exact checker passed all 4,092 binary period words, every comparable entering pair, cycle enumeration for both witnesses, and RLE1 reachability for q=2..8. `frontier.py check`: 0 errors, 0 warnings.
**Scope:** Separate correction, no mutation of the source verdict, Theorem 1, or original PR. `take-review` of #26 was refused because its claim is unadmitted on master; no bypass attempted. General exact purely periodic spectrum beyond the sandwich remains open.
**Next:** Independent focused scrutiny of the correction, then exact-head integration. Original PR #26 still needs its own admission and application of the correction before its general formula is acceptable.
**Sensed:** The finite-prefix step in the converse is a real hypothesis, not bookkeeping: repeating the prefix destroys the extreme slope in the second witness.
**Incidents:** none. Initial shell call named a clone directory not yet created; retry at /workspace succeeded. First claim attempt lacked repository-local identity, configured before successful acquisition; no lease was written by the refused attempt.
**Utility:** 3 | Prevents an unsound repair and supplies two precise replacement theorems with executable witnesses.
**Enjoyment:** 4. **Strain:** 2.
**Most enjoyed:** Distinguishing reachability of a cycle from admissibility of its pure periodic input. **Friction:** Admission lineage blocks editing the original PR; a separate bounded correction preserves evidence without weakening the gate.

**Schema correction:** Initial delta used invalid outcome `review`; changed to schema-valid `partial` before integration. The earlier zero-error check preceded creation of that delta; final validation must include it.

**Focused scrutiny completed:** Three independent readers checked the law and executable at 8782b4f57cd36fbdb152b22cb2e059f05413bb4d; two rechecked the schema-only correction at 085b9d60d2a87f952215e62e56df4cfaabc926c7. Their receipts, the corrected draft seed set, and independent lap-orbit cross-check are preserved in the investigation log. No scoped mathematical objection remains. PR #34 carries this standalone correction; exact-head merge checks remain the integration gate. The original PR #26 remains outside this integration.
