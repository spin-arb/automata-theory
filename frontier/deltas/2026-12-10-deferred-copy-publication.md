claim: composition-and-summaries--deferred-copy-publication
by: codex
outcome: done
evidence: library/laws/deferred-copy-publication-refinement.md; research/composition-and-summaries/deferred-copy-publication/

**Question:** Which publication invariant lets parallel walks consume deferred-copy certificates in arbitrary arrival order, separately from byte readiness and reverse issue replay?

**Result:** Proved an abstract refinement law: whole immutable valid certificates can arrive in any order when consumers check current epoch, cursor, bounds and ownership, with a separate sound repair contract. Ordinary-written donors permit arbitrary repair order; donors containing holes do not inherit that conclusion. Read and reran the five witness groups of mibz2's newer paired-jump checker at 440cdb3a117fd8fdf58b818e7600d21b1c4eca32. Its decisions are serialized and its offers are one-shot per rank, so no replacement bug is alleged there.

**Counterexamples:** In the explicit unit-edge model, 254 binary words give 8,350 valid record pairs and 133,600 field mixtures; first geometry failure at length 4 and first byte failure at length 5. On 00100, destination 3, mixing valid tuples (1,1,4,1) and (0,2,5,2) can preserve geometry while copying the wrong bytes. A ready Boolean around field replacement accepts 121 invalid reads among all 924 interleavings. A nonwrapping version bracket accepts only the two whole-record reads in that model. One-shot immutable publication needs no replacement version counter.

**Validation:** Deterministic report reproduced; frontier check clean. Claims are independently proved/computational evidence, not second-reader checked. No hardware benchmark, BWT minimality, memory-model implementation claim, T115 duplication or AT-1 acquisition claim.

**Disposition:** Complete mathematical contribution, author-owned integration under exact-head gates. No schema or safety/gate change and no material objection required a separate reviewer.

**Incidents:** none.
