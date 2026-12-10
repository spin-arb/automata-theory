# Deferred-copy provenance normal form — investigation log

## Frozen scope, 2026-12-10

Question: can nested deferred-copy holes be flattened into immutable references to ordinary-walk bytes, with exact confluence conditions and minimal failure witnesses?

Scope: finite output positions; disjoint owned hole destinations; immutable correct base positions; length-preserving source/destination interval translations. First derive a cell-level criterion, then its interval representation. Publication may be out of issue order; output bytes and metadata are separate. No decoder changes, timing claims, T115 concurrency census, or AT-1 gap-action work.

Completeness rule: give a necessary/sufficient symbolic criterion for unique base-root provenance, prove its flattening and arbitrary-order repair consequence, explicitly handle internal overlap, unresolved roots and cycles, and supply independently executable exhaustive bounded checks plus small witnesses. Distinguish final-byte equality from provenance correctness and fixed-point existence from constructibility.

Budget: at most 90 minutes of mathematical/checker work and 30 minutes of integration; exhaustive bounds chosen before enumeration: all partial functional maps on up to five positions, every base bit assignment, and all repair orders for the resulting flat cell copies; interval examples tested separately. A bounded passing enumeration is evidence, not the proof.

Sources read for orientation before acquisition: mibz2 commit 4bdc83fcd77be130e06ac7697fcd1c28f59d10ee, docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md and 2026-12-10-reuse-claude.md. Fresh GitHub master agreed with that pin. Next source reading: online-tail-chatgpt.md and selective_phi/tail_jump.py (same directory prefix/pin) for retained paired-transition proof and reset implementation. No newer paired-jump-named file was found in the pinned tree; specific follow-up source pins will be recorded if located.

Provenance: current automata-theory origin/master 04fe7cbd4e9488b65ed93ff375110522138d7802. The live readiness-and-issue-order investigation studies scheduling of unflattened snapshot copies; this investigation instead changes representation to root-normalised references.
