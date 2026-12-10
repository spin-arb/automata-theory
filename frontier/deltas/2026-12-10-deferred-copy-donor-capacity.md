claim: composition-and-summaries--deferred-copy-donor-capacity
by: codex
outcome: done
evidence: library/laws/deferred-copy-donor-capacity.md; research/composition-and-summaries/deferred-copy-donor-capacity/INVESTIGATION.md; research/composition-and-summaries/deferred-copy-donor-capacity/check.py; research/composition-and-summaries/deferred-copy-donor-capacity/results.json; research/composition-and-summaries/deferred-copy-donor-capacity/source-replay.txt

**What was asked:** Determine quantitative visit ceilings under ordinary donor reuse versus nested deferred holes, with primitive-BWT witnesses and explicit dispatch accounting.
**What changed:** Proved D≤bV for ordinary donor capacity b, yielding one-half for left-only and two-thirds for bidirectional adjacent donors. Proved component bounds ceil(l/(2H+1)) ordinary roots at dependency depth H, improved to ceil(l/(H+1)) for left-only donors. Constructed primitive BWTs satisfying the newer paired-jump old-hole test with gross savings exceeding half at 33 ranks and net savings exceeding half at 45 ranks (smallest within the stated parameter grid). The kh-rank family over 2k symbols approaches (k−1)/k savings for fixed k and large h.
**Validation:** 478 family cases; 10,945 acyclic adjacent-parent forests from exhaustive lengths 1..10; 27 schedule comparisons against the source descriptor builder/player at mibz2 440cdb3a117fd8fdf58b818e7600d21b1c4eca32. All passed. `frontier.py check`: 0 errors, 0 warnings. Universal claims include proofs; independent second reading remains outstanding.
**Sensed:** The unrestricted greedy source replay changed the constructed schedule through extra anchor-start jumps. Excluding those entry jumps reproduced every displayed V,D,J count. The record explicitly states this restriction and distinguishes existence of safe schedules from policy-independent savings. Growing k grows the alphabet; fixed-byte-alphabet limit one is not claimed.
**What's next:** Integrate this contribution under the exact-head gates; further optimality under fixed byte alphabets and actual retention/scheduling remains unknown, outside this bounded investigation.
**Incidents:** none. A concurrent publication-scope collision was detected and that initial lease released before substantive work; no publication mechanism was duplicated.
**Utility:** 3 | Replaces an overbroad half-visit intuition with reusable capacity/depth laws and exact safe nested-hole counterexamples, without performance claims.
**Enjoyment:** 4. **Strain:** 2.
**Most enjoyed:** Constructing a primitive-BWT family whose stamps are ordinary but whose donor suffixes acquire later holes.
**Friction:** A keyword-distinct publication lease overlapped a concurrent semantic scope; live-state reconciliation avoided duplicate work.

**Additional sharpness validation:** The separate ordinary-donor family over four symbols approaches the bidirectional two-thirds ceiling, with arbitrary fix-up order. It exceeds half net credit at 27 ranks (14 after two dispatches), whereas the earlier 45-rank statement is specifically the left-donor nested staircase grid. `capacity_check.py` passed 117 primitive-BWT members including both copy orders. The ordinary family permits entry jumps; the nested family excludes them. These are deliberately different policies.
