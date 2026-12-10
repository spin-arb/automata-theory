# Coherent publication for deferred-copy walks

## Frozen question and rule (10 December 2026)

Question: when does out-of-order publication of whole skip certificates refine a
correct abstract walk, and what fails if a reader combines certificate versions?
This is a finite-state transition-system question, separate from the donor
readiness investigation, T115's cache-distance census, and AT-1 placement costs.

Budget: at most 90 minutes, one proof/refinement record and a deterministic Python
checker; finite cases use output lengths at most 7 and every interleaving of one
reader with one replacement publisher. Stop after proof, minimal witnesses,
validation, and integration or exact durable handoff. No performance experiment.

Completeness rule: distinguish word/landing validity, destination ownership,
source byte readiness, publication coherence and epoch scope. State enough
hypotheses to induct over accepted certificates; test every claimed finite model
and preserve counterexamples rather than weakening a failed assertion. Minimality
means only the explicitly enumerated model, not every inverse BWT.

Sources inspected for orientation before freezing:
- lmmx/mibz2@4bdc83fcd77be130e06ac7697fcd1c28f59d10ee:
  `docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md`,
  `2026-12-10-reuse-claude.md` in the same directory;
  `docs/journal/2026-12-08-routing-and-spelling/open_walk_skip/retained_skip.cpp`
  and `selective_phi/tail_jump.py`.
- Fresh remote master matched this pin. A newer paired-jump source locator is
  not yet established; it must be recorded before relying on that proof.
- automata-theory@04fe7cbd4e9488b65ed93ff375110522138d7802:
  `library/laws/phase-slp-reverse-scan-and-inlining-laws.md`, Law 1, is a related
  source of deferred-copy partition and LIFO examples, not a publication theorem.

## Hypotheses to test

H1: arbitrary publication order of immutable, valid whole certificates changes
which skips happen, not word/landing correctness, provided reads consume one
version, the destination lane checks its current bounds, and the replay policy
separately meets donor-readiness obligations.
H2: fieldwise reads of two individually valid certificates can produce an invalid
word or landing, even when each scalar read/write is atomic and sequentially
consistent. A ready bit that stays true across replacements is insufficient.
H3: dependency-free donor publication and dependency-containing donor publication
have the same H1 geometry theorem but different replay obligations. Publication
order alone proves neither forward nor reverse replay safety.

## Reading and results (10 December 2026)

New source arrived during the investigation: mibz2@440cdb3a117fd8fdf58b818e7600d21b1c4eca32,
`docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md`, 12:30,
and its `open_walk_skip/paired_jump.py`. Read the theorem, pair construction,
play loop, and witnesses. The source explicitly serializes decisions; its
primitive-cycle offers are one-shot by rank. No torn replacement flaw is
attributed to that source. Generalizing its table to mutable reused fields
needs the additional publication contract proved here.

Source audit: fetched exact checker bytes, SHA256
`e79e9203224b2a5edaff2547856bbeef8ac049bd03cc765754a7d561ccfda1e4`, and executed
its five `witnesses()` groups with selective_phi dependencies from the pinned
4bdc83fc checkout. All passed. Did not rerun its whole 371,598 schedule suite.

H1 proved by erasing publications and expanding certified skips into ordinary
paths, with an independent repair obligation. H2 witnessed even under SC; the
ready-flag replacement protocol fails. H3 proved as a separation of the
geometry simulation from repair dependencies, with the source witnesses
rerun. One-shot immutable publication is a sufficient cheaper specialization;
version counters are not required by the theorem.

Own deterministic checker: 254 binary words, 8,350 valid ordered certificate
pairs and 133,600 field mixtures. First geometry failure at length 4; first
byte failure at length 5. All 70 plain and 924 Boolean/version interleavings
examined. Version acceptance checked against whole-record identity, not merely
output parity. See report.json for exact counts and schedules.
