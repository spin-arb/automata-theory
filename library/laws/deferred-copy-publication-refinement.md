# Coherent certificate publication refines a deferred-copy walk

- **id:** deferred-copy-publication-refinement
- **kind:** law and counterexample
- **notation:** finite word-labelled transition graph `(X,f,W)`; epoch `e`;
  lane cursor `(x,q)`; certificate `c=(e,x,s,k,y,d)`
- **standing:** independently proved below; bounded computational evidence;
  not independently second-read
- **statement:** publishing valid immutable certificates in arbitrary order
  preserves the abstract walk when each accepted read selects one certificate
  version and revalidates its lane/epoch scope. Publication order does not supply
  a byte-repair order. Replacing scalar fields under a ready bit can break even
  the word/landing part of this statement.
- **hypotheses:** fixed graph and epoch, disjoint lane destination ownership,
  nonempty edge words, retained source storage, and the separate replay contract
  in §2. No claim about arbitrary malformed graphs or a language memory model.
- **sources:** lmmx/mibz2@4bdc83fcd77be130e06ac7697fcd1c28f59d10ee,
  `docs/journal/2026-12-08-exchange/2026-12-10-{walk-skip,reuse}-claude.md`;
  lmmx/mibz2@440cdb3a117fd8fdf58b818e7600d21b1c4eca32,
  `docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md`,
  “What exactly is certified?” and “Which donor is safe?”, and its
  `open_walk_skip/paired_jump.py` checker under routing-and-spelling.
- **dependencies:** word concatenation, induction on a finite event sequence.
- **evidence:** `research/composition-and-summaries/deferred-copy-publication/`
  contains the frozen rule, exhaustive checker and JSON results.

## 1. Geometry, publication and readiness are different facts

For a start rank x, let `W_d(x)` concatenate the d successive edge words and let
`f^d(x)` be the first unconsumed rank. A geometric certificate is valid at a
lane cursor `(x,q)` when `k=|W_d(x)|>0`, `y=f^d(x)`, its logical step count d
fits the lane, and its claimed source interval s of length k has intended word
`W_d(x)`. The interval `[q,q+k)` must lie in that lane's remaining destination
space, with no stopping anchor strictly inside the d-edge path. Exact endpoint
landings are allowed. Source and destination coordinates include a logical
segment identity; a physical slab address alone is not such a coordinate.

A *publication* makes such a certificate available to a reader. It does not
assert that its source bytes are initialized. A *repair* copies actual source
bytes into the hole. These are three different transitions. In particular,
publication time, first-arrival time, hole issue time and materialization time
are not interchangeable order parameters.

**Refinement law (independently proved).** Consider any finite interleaving of
ordinary walk steps, publication events and skip issues. Assume:

1. Every published object is an immutable valid certificate for the graph and
   epoch named in it. Reads select one whole published object, never a mixture.
2. A skip checks the current cursor, epoch, source lifetime and destination
   bounds; it reserves its entire destination span exactly once and advances
   by that object's `(k,y,d)`. Ordinary steps reserve their own disjoint spans.
3. The resulting copy jobs obey a sound repair contract as specified in §2.

Then publication order, missed publications and selection among valid
certificates cannot change the assembled output or the lane's terminal rank.
They may change work, storage, dependency structure and elapsed time.

**Proof.** Erase publication events: they make no output reservation or cursor
change. Replace each accepted skip by its d certified ordinary transitions.
The certificate's word, length and landing make this a local simulation with
the same cursor and logical output at the next event. Destination ownership and
bounds ensure these simulations cover exactly each lane's prescribed output.
Induct on the remaining events. Finally apply the repair contract to replace
symbolic holes by those same words. No step of this argument compares two
publication timestamps. A reader may safely use an older, still valid object;
“latest” is a performance policy, not a premise of this theorem. □

This is a safety theorem, not a schedule-equivalence or liveness claim. It does
not say two parallel executions issue the same jobs. A certificate that fits a
whole block may fail the current lane's bound. For example, at q=3 a length-2
certificate ends at 5; a lane ending at 4 must reject it even if the word and
graph landing are valid globally. Nor does a rank key make a certificate valid
in a reused block: the tuple `(src=0,k=2,y=5,d=2)` at q=3 is valid for `00100`
and invalid for `00101`. An epoch can be implicit when the table cannot outlive
its graph, but that lifetime obligation must still hold.

## 2. The exact replay obligation survives publication reordering

**Ordinary-write donors.** Let H be the union of all hole destinations and O the
ordinary-written complement at the barrier after walking. If every source lies
in O, all destination holes are pairwise disjoint, and source storage survives,
then any permutation of the jobs is safe. Each job reads only initialized
ordinary bytes and changes only H; therefore it cannot invalidate another job's
source. These hypotheses also exclude source/self-destination overlap. This is
the applicable contract for the original retained walk whose run state resets
on a jump. A completed cursor alone does not prove this contract for a variant
that allows holes inside a donor.

**Donors containing holes.** If job i reads any byte assigned to job j's
destination, j must be repaired before i. Reverse issue order is sufficient
when every such dependency has `j>i`. The paired-jump source obtains that
strict inequality by excluding all old holes at issue time and excluding
self-overlap, under serialized issue decisions. A whole-certificate read
preserves this argument's inputs but cannot replace that old-hole test.
Partial intersections count as dependencies; pairwise source/destination
disjointness alone does not exclude a cycle between different jobs.

The source's jobs `(dst=0,src=3,k=3)` then `(dst=5,src=7,k=2)` exhibit a later
job supplying part of the earlier source; arbitrary order fails. Its other
nine-byte example rejects a dependency cycle. These are source-stated witnesses
independently rerun in this investigation, not new minimality claims. Reverse
registration order or reverse publication order is safe only if separately
shown to respect the same dependency edges. Neither is identified with issue
order by the refinement law.

Overlapping final destinations would also violate the reservation proof;
identical intended bytes alone would not justify concurrent racing writes.
Supporting a self-overlapping copy requires a different sequential expansion
or byte-dependency argument: `memmove` does not conjure uninitialized bytes.
These qualifications are independent of how certificates become visible.

## 3. Smallest torn-tuple witnesses in a bounded model

Use a unit-edge word path, a single destination q, nonempty donors entirely
before q, and a four-field record `(src,k,landing,d)`. Exhaustively enumerate
binary words through length 7, all q, all valid old/new record pairs and their
16 field mixtures: 254 words, 8,350 ordered pairs, 133,600 mixtures.

- At length 4, word `0000`, q=2, records `(0,1,3,1)` and `(0,2,4,2)` are both
  valid. Mixing length 1 with landing 4 is invalid. Mixing count 2 with the
  first record's other fields is invalid too; the checker records the latter
  as its first witness. No shorter word has two different possible lengths
  with a disjoint earlier donor, since length 2 requires two source and two
  destination positions.
- At length 5, word `00100`, q=3, old `(1,1,4,1)` and new `(0,2,5,2)` are
  valid. Mixed `(1,2,5,2)` has correct landing/count and disjoint intervals,
  yet reads `01` for the required `00`. This refutes repairing the problem by
  rechecking only landing, count and bounds. The checker finds no shorter
  byte-mismatch mixture in the stated model; this is bounded computational
  minimality, not a claim about primitive BWT graphs.

For the latter pair, enumerate all interleavings of one publisher and reader
with scalar fields written/read in the listed order. Plain field replacement
accepts 37 invalid reads among 70 schedules. A Boolean ready flag cleared
before replacement and set afterward, with the reader checking it both before
and after the fields, accepts 121 invalid reads among 924 schedules (212 reads
accepted in total). The reader can see true, overlap the whole false interval,
and see true again. These are sequentially consistent counterexamples, so
relaxed visibility is not needed for the failure.

A nonwrapping sequence version, odd throughout replacement and even outside,
accepts only equal even brackets. In the same 924 schedules its 2 accepted
reads select an entire old or new version; none is invalid. **Proof in this
model:** equality of the monotone versions excludes a writer event between the
brackets; evenness excludes a reader wholly inside replacement. This assumes
one writer or serialized writers and indivisible scalar steps. It is not
permission to use non-atomic racing fields in C++ or Rust. Version wrap and
object reclamation need separate protection.

## 4. Cheap specialisation: one-shot entries

An immutable descriptor plus one atomically published handle is a simple
abstract implementation of the whole-object read. Publication may be out of
order, provided visibility includes prior descriptor initialization and the
object stays alive. Real code must supply the corresponding synchronization.
An entry initialized once and never replaced within an epoch needs only a
one-shot publication protocol; the replacement witnesses do **not** imply a
version counter is necessary for such a table. In particular, a ready indicator
with proper release/acquire initialization can publish an immutable one-shot
entry. The counterexample assumes the reader can overlap replacement.

The checked paired-jump Python source constructs `table` before execution and
serializes dispatches. Its `offers[x]` stamp is assigned on an ordinary visit
of x. On its primitive cycle each rank is dispatched at most once, so the same
key has no same-epoch replacement. Its tuple operations are abstract whole
objects. The source therefore does not exhibit the torn-replacement bug.
Out-of-order publication of distinct one-shot entries requires visibility and
lifetime, not monotone text order or latest-writer arbitration. Reusing those
entries across blocks, permitting repeated visits, or storing independently
updated fields changes the implementation contract.

The result adds a publication refinement condition to the source proofs; it
neither corrects their serialized checker nor claims a speedup. T115 remains
an empirical schedule/cache question, and AT-1 remains an acquisition question.
