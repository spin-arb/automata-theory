# When deferred copies can be repaired in any order

- **id:** deferred-copy-readiness
- **kind:** law and counterexample
- **standing:** independent proofs; exhaustive checks in the stated finite classes; no second-reader claim
- **notation:** job i copies the interval S_i to the equal-length interval D_i; j → i means that i reads bytes owned by j
- **statement:** a one-pass order of whole snapshot copies is correct exactly when it is a topological order of the source-to-destination dependency graph
- **hypotheses:** unique, disjoint hole destinations; correct immutable ordinary bytes; geometrically correct equal-word descriptors; every hole initially unwritten; copies read their whole source before writing; final encoded coordinates
- **sources:** the pinned source audit below
- **dependencies:** none for the abstract theorem; the retained-walk application uses the source's paired-path equality and landing proof

A certificate that two paths spell the same word says **what** a copy should
produce. It does not say whether its source memory already contains that word.
This distinction explains both the arbitrary-order fix-up in the 12:21 note
and the reverse-issue fix-up in the later paired-jump proof.

## Exact readiness theorem

Let the final word occupy positions [0,n). The disjoint intervals D_i are the
holes left by jumps. Every other position is ordinary storage O. After the
walks join, O contains the correct word and remains unchanged. Each job has a
source S_i of length |D_i| satisfying the word equality
T[D_i+t] = T[S_i+t] at corresponding offsets. This is an assertion about the
true word, not a claim about the current buffer. Distinct holes have unique
owners. A job executes exactly once, as an abstract snapshot copy.

Put j → i exactly when D_j intersects S_i, including j=i. If K is the set of
already correctly repaired jobs, job i is ready exactly when

    S_i ⊆ O ∪ ⋃_{j∈K} D_j.

Consequently, a permutation of the jobs is safe exactly when every edge j → i
places j before i. A self-loop admits no whole-copy order.

**Sufficiency.** In a topological order, every source position belongs either
to O or to a job already correctly repaired. The geometric equality makes the
new destination correct. Induction proves the result.

**Necessity as a structural guarantee.** Initialize holes to a poison symbol
outside the word alphabet. If i runs before some prerequisite j, a source
position in D_j is still poison because no other job writes D_j. Job i writes
that poison into its own unique destination. No later job repairs that byte.
The final word is wrong. The same argument applies to i=j. This rules out
accidental equality from uninitialized memory; it is not a claim about every
possible incidental initial buffer content.

This theorem yields an exact trichotomy:

| Policy | Exact structural criterion |
|---|---|
| Every permutation of whole jobs is safe | The graph has no edges |
| At least one whole-job order is safe | The graph is acyclic |
| A specified order is safe | Every edge points forward in that order |

Parallel batches obey the same rule: after a synchronization boundary, any
set of ready jobs with no dependencies within the set may run concurrently.
Read/write overlaps across a dependency require ordering; equality of the
intended bytes does not by itself permit a machine data race.

## What the two walk policies guarantee

### Ordinary-walk donors

In `retained_walk`, an observation starts after an ordinary cut or at a
barrier, accumulates only ordinary transitions, and is invalidated after a
jump. It publishes before processing the closing cut's edge. Therefore a
published donor contains no jump destination. The same reset is visible as
`haveRun=false` after the jump in `retained_skip.cpp`.

Under disjoint segment ownership and stable source storage, S_i is a subset
of O for every accepted job. The dependency graph is empty, so **every repair
order is safe**, including parallel repair. A donor can occur earlier or later
in assembled text. Cross-segment publication changes availability of the
certificate during walking, but not this post-join proof. The 12:21 claim is
correct for this policy. It does not extend to an observation kept alive
across a jump.

### Donors allowed to contain holes

There are two opposite, valid issue-order disciplines. Give accepted jobs a
single global issue order; per-lane counters alone do not define one.

1. **Past-only dependencies.** At issue i every donor hole is already issued,
   and no future job may reserve any remaining donor position. Then j → i
   implies j < i: repair in issue order. This describes completed logical
   donor intervals that may contain earlier jump holes.
2. **Future-only dependencies.** At issue i the donor intersects no already
   issued hole and is disjoint from D_i. Future donor bytes may later become
   holes. Then j → i implies j > i: repair in reverse issue order.

The 12:30 paired-jump rule is the second discipline. It stamps a source start
with the number h of existing holes in its segment. Earlier holes end at or
before that start because the segment cursor is monotone. Later hole starts
are appended in offset order. At the consuming issue, testing that entry h is
absent or at least the donor end excludes **all** holes already issued in the
donor interval; one comparison suffices under those hypotheses. The
same-segment separation check excludes the new job's own hole. The future
suffix is owned by its monotone segment cursor. Thus every eventual source
hole has a strictly greater global issue index. Reverse repair follows from
the theorem, even when intersections are partial.

The exclusion test must describe the state at the **consuming issue**, not
merely the older publication event. If metadata can be read inconsistently or
the check and reservation interleave without a valid linearization, the
inequality j > i has not been established. The source proof explicitly
serializes decisions; the theorem does not prove a lock-free implementation.

Ordinary publication order, lane completion order, and assembled text order
need not be either safe issue order. Reordering a correct job list for output
or merging per-lane lists loses its ordering guarantee unless the dependency
order is preserved. Release/acquire publication can make descriptor fields
visible; it does not make future donor bytes exist. A join plus stable,
initialized source storage is still needed before the described repair pass.

## Small separating witnesses

Write `D ← S` for half-open intervals. The true word in every abstract witness
is all `a`; holes initially contain poison. These are witnesses in the
interval-copy model, **not claims of smallest BWT-realizable examples**.

- **Reverse issue fails for past-only donors:** n=3, ordinary position 0;
  issue A: [1,2) ← [0,1), then B: [2,3) ← [1,2). A,B succeeds; B,A copies
  poison. Three positions are minimal for a nontrivial dependency between
  distinct scalar jobs that nevertheless has a successful order: two holes
  and one ordinary root are required.
- **Future-only donors need reverse issue:** n=3, ordinary position 0;
  issue A: [1,2) ← [2,3), then B: [2,3) ← [0,1). B,A succeeds; A,B fails.
  Every donor was free of older holes at its issue, although A's source became
  a later hole. Same minimality class as above.
- **Later text is harmless for ordinary donors:** n=3, ordinary position 2;
  jobs [0,1) ← [2,3) and [1,2) ← [2,3) work in both orders.
- **A genuinely unrooted cycle:** n=2, both positions holes; [0,1) ← [1,2)
  and [1,2) ← [0,1). Neither order can create `a` from poison.

The new source's nine-byte BWT witnesses are stronger geometric realizations
of the same distinctions: `111001100` yields jobs `(0,3,3)` and `(5,7,2)`
(destination,source,length), with the first depending on the second;
`101111000` rejects the old-hole offer that would create a whole-job cycle.
The pinned `witnesses()` routine was independently executed successfully;
changing its repair loop to FIFO makes it fail.

## Overlap and the granularity boundary

The theorem concerns snapshot semantics. Actual C/C++ `memcpy` additionally
requires nonoverlapping source and destination ranges. `memmove` permits
physical overlap but still has snapshot semantics: it does not materialize
unwritten source bytes.

For n=3 with ordinary position 0, job [1,3) ← [0,2) has a self-loop.
A snapshot reads `(a,poison)` and fails. Expanding left to right one byte at a
time produces `aaa`. This is an LZ-style recurrence and a different operation.
A source starting before its destination is therefore insufficient for
ordinary `memcpy`; even `memmove` does not cure the hole. The disjoint stronger
condition `end(S_i) ≤ start(D_i)` for every i makes ascending destination
order safe. Its reflected condition makes descending destination order safe.
These follow directly by orienting every job dependency in text order.

Even individually nonoverlapping copies can have a whole-job cycle while
bytewise refinement succeeds. The smallest instance found in the exhaustive
two-interval class has n=4 and ordinary position 1:

    A: [0,1) ← [3,4)
    B: [2,4) ← [0,2)

A needs B's byte 3 and B needs A's byte 0. No whole job can run first. But the
byte dependency chain is `1 → 3 → 0 → 2`, so splitting B permits repair.
The checker exhausts all two disjoint nonempty destination intervals and all
equal-length source intervals through n=5, including every smaller n. It
confirms that n=4 is minimal **within that class when self-overlap is excluded**.
Thus a whole-job cycle is an exact obstruction to the specified repair pass,
not an impossibility result for all refinements or reconstruction algorithms.

## Checks, source pins, and limits

Run `python3 research/composition-and-summaries/deferred-copy-readiness/check.py`.
It regenerates and compares [checked.json](checked.json):

- 8,476 scalar instances on at most five positions, 466,156 orders;
- 908 two-interval instances on at most five positions, 1,816 orders;
- all safe-order predictions agree with poison-buffer execution;
- for scalar jobs, existence of a safe order agrees with every dependency
  chain reaching an ordinary position.

The enumeration validates the implementation and small witnesses; the proof
establishes the unbounded theorem. It does not census the production workload,
price copy traffic, establish a lock-free publication scheme, or prove a
speedup. No T115 concurrency replay or AT-1 contraction experiment is included.

Located source observations:

- mibz2 `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`,
  `docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md`, questions 1–2;
  `2026-12-10-reuse-claude.md`, section 3;
  `2026-12-10-online-tail-chatgpt.md`, online rule and unrefined experiment;
  `docs/journal/2026-12-08-routing-and-spelling/selective_phi/tail_jump.py`,
  `retained_walk`; `open_walk_skip/retained_skip.cpp`, run resets.
- mibz2 `440cdb3a117fd8fdf58b818e7600d21b1c4eca32`,
  `docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md`,
  “Which donor is safe?” and “Two nine-byte tests”; corresponding
  `open_walk_skip/paired_jump.py`, `play` and `witnesses`.

The first pin was fresh master at entry; the second was fetched after it
appeared during this investigation. This records what was checked, not an
assertion that no other work exists. Source witness reproduction is provided
by [audit_source.py](audit_source.py); it reads exact Git objects from a local
repository that contains the second pin, uses temporary files, and tests the
FIFO mutation without modifying the source checkout.
