# Deferred-copy provenance normal form — investigation log

## Frozen scope, 2026-12-10

Question: can nested deferred-copy holes be flattened into immutable references to ordinary-walk bytes, with exact confluence conditions and minimal failure witnesses?

Scope: finite output positions; disjoint owned hole destinations; immutable correct base positions; length-preserving source/destination interval translations. First derive a cell-level criterion, then its interval representation. Publication may be out of issue order; output bytes and metadata are separate. No decoder changes, timing claims, T115 concurrency census, or AT-1 gap-action work.

Completeness rule: give a necessary/sufficient symbolic criterion for unique base-root provenance, prove its flattening and arbitrary-order repair consequence, explicitly handle internal overlap, unresolved roots and cycles, and supply independently executable exhaustive bounded checks plus small witnesses. Distinguish final-byte equality from provenance correctness and fixed-point existence from constructibility.

Budget: at most 90 minutes of mathematical/checker work and 30 minutes of integration; exhaustive bounds chosen before enumeration: all partial functional maps on up to five positions, every base bit assignment, and all repair orders for the resulting flat cell copies; interval examples tested separately. A bounded passing enumeration is evidence, not the proof.

Sources read for orientation before acquisition: mibz2 commit 4bdc83fcd77be130e06ac7697fcd1c28f59d10ee, docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md and 2026-12-10-reuse-claude.md. Fresh GitHub master agreed with that pin. Next source reading: online-tail-chatgpt.md and selective_phi/tail_jump.py (same directory prefix/pin) for retained paired-transition proof and reset implementation. No newer paired-jump-named file was found in the pinned tree; specific follow-up source pins will be recorded if located.

Provenance: current automata-theory origin/master 04fe7cbd4e9488b65ed93ff375110522138d7802. The live readiness-and-issue-order investigation studies scheduling of unflattened snapshot copies; this investigation instead changes representation to root-normalised references.

## Scope reconciliation before enumeration, 12:35 UTC

Another independent investigation (`composition-and-summaries--deferred-copy-root-normal-form`) acquired the same cell-rootedness question concurrently. Preserve the frozen rule above; fulfill its criterion/proof obligation by an explicitly pinned dependency and independent check when available. The present contribution now owns the different representation question: canonical maximal-translation interval normal form, sharp descriptor count, overlap/recursive-copy blowups and the boundary between whole-job cycles and cell-level repair. The root-normal-form investigation owns solution counts, rootedness theorem and incomplete-publication classification. The readiness investigation owns one-pass whole-job scheduling and minimal job-cycle witnesses. No original verdict is overwritten.

Additional pre-data obligations: prove the minimal number of contiguous base-only source-copy descriptors equals the maximal-translation fragment count; prove a nonoverlapping m-job doubling family with 2^m−1 repair fragments and an overlapping single-job shift with n−1 repair fragments; test canonicality and minimum count against an independent interval-cover dynamic program for every rooted functional map through five positions. Retain the original all-partial-map, all-base-bits and repair-order checks. The paired-jump nine-byte cyclic-job witness will be evaluated as a concrete application, without claiming a new minimality result.

Fresh source update: mibz2 440cdb3a117fd8fdf58b818e7600d21b1c4eca32, `docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md` (12:30), read via GitHub at exact pin. Its second nine-byte example rejects a source with an older hole because the whole-job graph cycles; it explicitly does not claim bytewise impossibility. This investigation tests that boundary. Its reverse-issue proof remains sufficient and is not weakened by the representation result.
