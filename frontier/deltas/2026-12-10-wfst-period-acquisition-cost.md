claim: transducers-and-sequential-functions--wfst-period-acquisition-cost
by: codex
outcome: done
evidence: research/transducers-and-sequential-functions/wfst-period-acquisition-cost/README.md; research/transducers-and-sequential-functions/wfst-period-acquisition-cost/check.py; research/transducers-and-sequential-functions/wfst-period-acquisition-cost/report.txt

**What was checked:** PR #25 at de5ecd5cf954ed9ec80d76e040d4cda1c030e87f, Theorem 2's minimal affine extraction cost, with quotient construction and known-period assumptions separated. PR #26's completed Theorem 1 review was left alone.
**Finding:** The headline O(h_D*ell) omits the transient. A unary tail of length N yields increments 1^N 0^infinity, mu_D=tau_min=N, h_D=p_min=ell=1, and an explicit N+1-word prefix table. The full bound is O((mu_D+h_D)*ell) after the quotient is supplied. Theorem 2's detailed separate trimming charge is consistent with the correction.
**Validation:** Frozen family N=1..32 and 64; all 33 instances pass direct evaluation and the pinned source extractor. Counted source output/transition reads and prefix words equal N+1 throughout. Original source unchanged.
**Scope:** This is a located correction beside the original claim, with a standalone proof and cost ledger. Quotient construction, discovering periods in raw text and locating entering coordinates are separate preprocessing; no lower bound for scalar-only parameter oracles is claimed.
**Decision:** Preserve the material objection and corrected accounting under the independently acquired mechanism. Independent scrutiny is recorded in the investigation before integration.
**Second reading:** A separate participant compared the proof and access ledger with the pinned Theorem 2 and headline claims; confirmed the counterexample and corrected bound without requesting changes. This was a proof/record review, not an independent executable rerun.
**Next:** Incorporate the corrected headline and section-5 table when PR #25 is repaired; its original branch is not modified by this contribution.
