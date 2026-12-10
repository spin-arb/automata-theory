claim: composition-and-summaries--deferred-copy-readiness
by: codex
outcome: done
evidence: research/composition-and-summaries/deferred-copy-readiness/README.md; research/composition-and-summaries/deferred-copy-readiness/check.py; research/composition-and-summaries/deferred-copy-readiness/checked.json; research/composition-and-summaries/deferred-copy-readiness/audit_source.py

**What changed:** Added an independent readiness theorem, execution-order corollaries and minimal interval-copy witnesses. All whole-copy orders are safe exactly when donors contain no destination holes. Past-only dependencies require issue order; future-only dependencies require reverse issue order. The new paired-jump exclusion establishes the latter under its serialized decisions.
**Evidence:** 8,476 scalar instances and 466,156 orders; 908 two-interval instances and 1,816 orders; every graph prediction agrees with poison-buffer execution. Pinned paired-jump witnesses independently pass and reject a FIFO mutation. No full source suite or workload timing is claimed.
**Boundary:** A smallest four-position, two-interval witness has a cyclic whole-job graph but a rooted byte graph. Thus rejection by whole-copy scheduling does not prove bytewise repair impossible. Overlap-safe memory movement does not by itself fill missing source bytes.
**Source pins:** mibz2 4bdc83fcd77be130e06ac7697fcd1c28f59d10ee and 440cdb3a117fd8fdf58b818e7600d21b1c4eca32; exact paths and proof sections in README.md.
**What's next:** Reuse these invariants when admitting donors or refining copy jobs. No production implementation, T115 replay or AT-1 work is included.
**Sensed:** Independent checking reduced a guessed five-position granularity witness to four positions.
**Incidents:** none
**Utility:** 2 | Separates the valid ordinary-donor and future-hole proofs, gives exact schedule obligations, and prevents treating a whole-job cycle as an absolute reconstruction obstruction.
**Enjoyment:** 4. **Strain:** 1.
**Most enjoyed:** The smaller rooted byte-chain witness. **Friction:** none.
