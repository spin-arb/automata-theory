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
