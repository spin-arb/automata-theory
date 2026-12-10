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

## Results and independent dependency check, 12:45 UTC

`check_intervals.py` passed: 18,247 partial parent maps, 1,441 rooted maps, minimum contiguous-base interval-cover DP agrees for every rooted map; 5,294 binary base assignments and 46,094 flat cell repair orders agree. The paired note's second nine-byte witness has text `010110110` and precisely five root fragments; both original snapshot orders fail, all 120 flat orders succeed. Doubling m=1..10 and shift n=2..257 attain the proved descriptor counts. No retained-walk policy acquisition or timing experiment was performed.

The companion root theorem at automata-theory `05be7a1ebf770ffc1d0a244639fedd0a468e49d4:library/constructions/deferred-copy-root-normal-form.md` was independently read: one terminal object per functional weak component, exact completion count, root substitution and unknown-versus-base distinction all agree with the explicit hypotheses and the independent propagation oracle here. The original criterion obligation is met by that pinned proof plus the local elementary justification and checks, without competing ownership.

Additional derived law: fragment count has a boundary-only associative cut-and-glue summary. Before its supplemental checker run, the rule was exact equality with full-range F for every two-cut triple decomposition of every rooted map in the same n<=5 domain, including empty pieces. Both associations passed; this extends rather than relaxes the original completeness rule. See saved `results.json` for the count.

## Independent second reading

A different participant (`composition-and-summaries--deferred-copy-root-normal-form`) read README at `fade5fbe0016781ba8a0ebd14e69715c88e16cf0`, confirmed the unique-minimum proof under universal base assignments, associative boundary summary, both expansion families and the five-fragment source witness. That participant independently ran `check_intervals.py` from its own clone and diffed the saved JSON byte-for-byte; no correction was requested. This is a bounded proof/checker second reading, not a production or performance validation. The proof and executable files are unchanged since that reviewed pin.
