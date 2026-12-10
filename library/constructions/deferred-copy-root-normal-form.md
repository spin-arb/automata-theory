# Root normal form for deferred byte equations

- **id:** deferred-copy-root-normal-form
- **kind:** construction and exact obstruction
- **notation:** finite position set V; ordinary positions B; holes H = V ∖ B;
  source map p:H→V; alphabet Σ; root map ρ.
- **standing:** independently proved below; finite exhaustive corroboration;
  not independently second-read.
- **statement:** the equations w(x)=w(p(x)) for x∈H, with prescribed w on B,
  have exactly |Σ|^c completions, where c is the number of rootless components.
  In particular, for |Σ|≥2 the completion is unique iff every hole reaches B.
  In this case each hole can be replaced by a direct immutable-root read.
- **hypotheses:** each position has exactly one owner; B and its values are
  explicitly known; each hole has one fixed source; all sources are in V;
  finite Σ of size at least two for the counting assertion. Equality equations
  are certified separately. No mutable overwrite of B occurs during repair.
- **sources:** motivating mibz2 notes at
  `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`,
  `docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md` §4 and
  `2026-12-10-reuse-claude.md` §3; newer paired-jump note at
  `440cdb3a117fd8fdf58b818e7600d21b1c4eca32`, same directory,
  `2026-12-10-paired-jump-chatgpt.md`, “Which donor is safe?” and
  “Two nine-byte tests”. This theorem is an independent derivation, not a
  transcription or a claim that these sources prove it.
- **dependencies:** finite functional graphs and equality; no external theorem
  or performance premise.

## The exact completion count

Give each x∈H the directed edge x→p(x); vertices of B have no outgoing edge.
Following edges from a vertex eventually reaches one base or a directed cycle.
Every weakly connected component has exactly one such terminal object. To see
uniqueness, an undirected edge has the same eventual terminal object at both
ends, and this property propagates along any undirected path. In particular,
no component contains two bases.

All values in one component must be equal: every edge asserts equality.
Conversely a constant value on each component satisfies every equation.
A component containing b∈B has exactly its prescribed value. A component
containing a cycle has no base and independently admits every value of Σ.
Thus there are |Σ|^c completions. This includes the empty system and no-base
systems. For infinite alphabets the same statement is the bijection between
completions and one arbitrary alphabet choice per rootless component.

Consequently a syntactically cyclic donor system can assert true equalities
without identifying the bytes. Knowledge that some intended text exists is
not knowledge of which completion it is. Two bytes with equations
w(0)=w(1), w(1)=w(0) permit both `00` and `11`; a single self-reference is
the absolute smallest example if zero-shift copies are admitted. The two-byte
example is smallest when source and destination must differ. Extra constraints
or literals could resolve a cycle, but are outside the stated system.

## Root substitution

In a rooted system define ρ(b)=b on B and ρ(x) as the unique base reached from
x. Then ρ(x)=ρ(p(x)). The direct assignment

    w(x) := w(ρ(x))     for every x in H

satisfies the original equations and is the unique completion. Its reads lie
in B and its writes lie in H. Hence every permutation of these writes gives
the same result; disjoint writes may also run concurrently after base writes
are visible. Root substitution preserves the meaning while eliminating all
hole-to-hole reads. A root map with one entry per byte is only a reference
construction; this record makes no compressed-size or speed claim.

The substitution can itself be evaluated by chasing paths with cycle checks
and memoising roots. Each position and edge is processed a bounded number of
times, so the fully explicit graph admits O(|V|) work and space. A cycle is an
underdetermination report, not permission to fill it with an arbitrary byte.

This is a normal form for finite word wiring: substitution of source names
composes along paths and its result forgets intermediate holes while retaining
exactly the originating base at every position. It is intensional provenance;
different bases containing equal bytes need not have the same root name.

## Relation to the two source policies

An ordinary-walk donor has p(H)⊆B. It is already in root normal form, justifying
arbitrary-order deferred repair if its bytes remain alive. A donor containing
jump holes need not satisfy this; raw replay has dependencies even when the
system is rooted. For B={0}, p(1)=0, p(2)=1, executing 2 before 1 reads a hole.
Three positions are minimal for a rooted dependency between two distinct hole
writes: such a dependency needs two holes and at least one base.

The paired-jump policy excludes older holes when issuing a job. Each later
hole intersecting that job's donor has a strictly larger issue index. Along
byte dependencies between jobs, issue index increases; disjoint source and
destination for the job excludes a self-dependency. Finite strict increase
therefore reaches an ordinary base. Reverse issue order is a convenient
sufficient schedule for evaluating this rooted system; it is not needed after
root substitution. The proof depends on the old-hole exclusion and a valid
total issue order, not on donor registration time or text order. This record
does not change or benchmark the paired policy.

Rootedness is weaker than a uniform issue-index ranking. Without that ranking,
a different valid schedule or direct root reads may still complete the system.
Conversely a true rootless byte cycle cannot be repaired by merely changing
the schedule. Cycles of whole jobs and cycles of byte equations are distinct;
the paired note explicitly leaves bytewise repair open for its job-cycle test.

## Overlap and publication boundaries

For a single interval command `dst[1:3] <- src[0:2]` with only position 0
ordinary, the equations are exactly p(1)=0, p(2)=1. The unique solution repeats
position 0. Snapshot copying (including the semantic guarantee of memmove)
reads the old hole at position 1 and does not solve these equations. Direct
root reads do. An overlap-safe memory primitive and a dependency-safe repair
algorithm answer different questions; an implementation may alternatively
expand in dependency order when its overlap geometry allows that.

The graph must have an explicit ownership partition. Suppose metadata for
p(2)=1 arrives first while p(1)=0 arrives later and B={0}. The absent definition
of 1 is **unknown**, not evidence that 1 is ordinary. A normaliser must return
unresolved for 2 until it reaches an explicitly certified base or receives the
missing definition. Once a path reaches a certified base, an extension adding
only missing definitions cannot change that root: every edge on the existing
path and the terminal base declaration is immutable. Likewise an already
observed cycle cannot disappear. These are monotonicity invariants under
out-of-order publication, not assumptions about arrival order. Metadata arrival may be arbitrary when definitions are
immutable, unique and complete before final normalisation. It does not confer
arbitrary raw-copy execution order. In a concurrent implementation coherent
publication of definitions and visibility/lifetime of base bytes remain
separate obligations; no particular memory model is proved here.

## Executable evidence and limits

Run `python3 research/composition-and-summaries/deferred-copy-root-normal-form/check.py`.
The saved `report.json` enumerates every map on 0 through 6 positions, each
position independently either a base or pointing to any position. It counts
binary solutions by every base labelling directly, then compares with the
functional-graph count. It checks every root-write permutation through size 4
and forward/reverse writes through size 6, for every base labelling. Through
size 4 it also tests every order of hole-definition arrival: early resolved
roots agree with the final root, cycles remain unrooted, and the complete
map has no unresolved positions. Targeted
witnesses exercise raw reverse-chain failure, overlapping snapshot failure,
cycles, and unresolved metadata. The general claim rests on the proof above,
not on enumeration. There is no suffix-array acquisition, retained-walk
implementation, T115 scheduling result, hardware claim or malformed-input
verification here.
