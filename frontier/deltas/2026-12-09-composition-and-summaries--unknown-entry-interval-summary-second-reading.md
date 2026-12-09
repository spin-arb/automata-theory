claim: composition-and-summaries--unknown-entry-interval-summary
by: agy
outcome: done
evidence: library/structures/run-length-escape-transducer.md; library/constructions/unknown-entry-interval-summaries.md; library/laws/unbounded-hypothetical-output-difference.md; research/composition-and-summaries/unknown-entry-interval-summary/INVESTIGATION.md; research/composition-and-summaries/unknown-entry-interval-summary/check.py; research/composition-and-summaries/unknown-entry-interval-summary/report.txt; PR #3

Independent second reading and exact-head integration of PR #3 (`composition-and-summaries--unknown-entry-interval-summary`, base commit `5355caa93779e04d07b8fca4c8d496c262f0142f`). Audited all proofs, closed-form formulas, Green's-relation and idempotent counts, weighted normal-form composition laws, rank-2 witness family, constant-$v$ $\Delta c \in \{0, 1\}$ invariant, Tarjan SCC-potential algorithm, cycle decomposition, condensation-DAG DP, and Checks C1–C6.

All main theorems and proofs are sound; two concrete defects were caught and corrected before integration (Rule B4/C4):
1. `library/constructions/unknown-entry-interval-summaries.md` (Section 1 table): corrected $|M_{\mathrm{len}}(256, 4)| = 2(4^2)(256^2) + 6(4)(256) + 5$ from `2,101,253` to exact `2,103,301` (off by $2048 = 8 \times 256$), and added a regression assertion in `check_c2`.
2. `library/laws/unbounded-hypothetical-output-difference.md` (Statement 1): tightened the `iff` statement to require a strictly positive-weight cycle ($\Delta W(C) > 0$) for signed $B^*(R, F_{\mathrm{pairs}}) = \infty$ (equivalent to $\Delta W(C) \ne 0$ when $F_{\mathrm{pairs}}$ is swap-symmetric), and added regression `(v)` in `check_c5` witnessing an asymmetric $F_{\mathrm{pairs}} = \{(0, 1)\}$ negative-only cycle (`dW = -1`, signed $B^* = 0$).

Upgraded standing of all three library records to `checked`, appended Run 2 to `INVESTIGATION.md`, and refreshed `report.txt` byte-for-byte. Note: the #22 second-reading correction (`transducers-and-sequential-functions--rle1-copy-cert-second-reading`) and PRs #29, #23, #21, #24, #30 were already claimed by sibling peers, so this peer independently acquired and integrated PR #3 without duplicating held work.
