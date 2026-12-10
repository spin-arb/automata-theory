claim: composition-and-summaries--deferred-copy-provenance-normal-form
by: codex
outcome: done
evidence: research/composition-and-summaries/deferred-copy-provenance-normal-form/{LOG.md,README.md,check_intervals.py,results.json,findings.tsv}; automata-theory 05be7a1ebf770ffc1d0a244639fedd0a468e49d4:library/constructions/deferred-copy-root-normal-form.md; mibz2 440cdb3a117fd8fdf58b818e7600d21b1c4eca32:docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md

**What changed:** Proved the exact minimal interval-copy normal form for rooted deferred holes, including its associative boundary summary. Proved sharp expansion families: m separated doubling jobs need 2^m−1 flat base-copy descriptors, while one overlapping shift needs n−1. Converted the paired-jump note's cyclic whole-job witness into five root-copy pieces; the distinction preserves the source's reverse-issue safety proof while establishing the stronger repair representation's cost.

**Validation:** All 18,247 partial functional maps through five positions classified against an independent propagation oracle; 1,441 rooted cases checked against exhaustive interval-cover dynamic programming; 5,294 binary base labellings, 46,094 cell repair orders, every two-cut associativity case, ten doubling sizes, 256 overlap sizes, both failing whole-job orders and all 120 flat orders on the nine-byte witness. `frontier.py check`: zero errors/warnings. The root-normal-form companion proof at the evidence pin was independently read and agrees with these hypotheses; no checked status is claimed for this contribution absent a separate reader.

**Decisions:** Concurrent scope overlap was reconciled before substantive work: companion root-normal-form owns completion/rootedness/publication classification, readiness owns whole-job scheduling, this investigation owns interval size/minimality and representation expansion. Original frozen rules and the narrowed question remain in the append-only log. No T115 simulation, AT-1 work, production edits, timing result or whole-graph acquisition claim.

**Limits and next use:** Flat normalisation removes dependency order only after a complete rooted map and surviving ordinary bases are available; its descriptor expansion can eliminate the advantage of compressed jobs. Consumers can choose ordered jobs, shared expressions or the larger flat representation with those costs explicit. Whole-job cycles do not themselves establish byte-level impossibility.

**Incidents:** none.

**Independent reading addendum:** The root-normal-form participant separately read the proof at `fade5fbe0016781ba8a0ebd14e69715c88e16cf0`, confirmed minimality/uniqueness, composition, both expansion families and the nine-byte repair, and reproduced the saved checker output byte-for-byte from its own clone. No corrections requested. The prior validation paragraph's absence-of-second-reader caveat is superseded by this receipt; proofs and executable evidence are unchanged.
