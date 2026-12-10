---
id: deferred-copy-component-touch-cover
kind: law
notation: "G: good-neighbour graph; O: ordinary ranks; lambda: edge-line map; I(C): lines intersecting C"
standing: provisional; independent proofs with bounded computational evidence, not second-reader checked
statement: "Rooted neighbour copies require an ordinary rank in every good-neighbour component; the exact minimum number of touched lines in the scalar rank-copy relaxation is an interval transversal number."
hypotheses: "Finite completed walk; every consumed rank is ordinary or has a donor parent across a good-neighbour edge; ancestry terminates at ordinary ranks; immutable ordinary words; aligned contiguous edge entries for the interval algorithm."
sources: "lmmx/mibz2@440cdb3a117fd8fdf58b818e7600d21b1c4eca32, docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md, What might this save?; 2026-12-10-reuse-claude.md, section 3; 2026-12-10-walk-skip-claude.md, section 4"
dependencies: "Finite rooted functional graphs; interval transversal argument proved below"
---

## 1. Model and the source boundary

There are m retained ranks, a forward permutation f, and nonempty encoded edge
words W[x]. Put an undirected edge {x,x+1} in G precisely when x+1<m,
W[x]=W[x+1], and f(x+1)=f(x)+1 without wrap. G is a subgraph of a path, so its
components C=[a,b] are rank intervals, including singleton ranks.

The source's paired descriptor consumes two equal word paths in lockstep. Each
skipped rank x has a donor rank p(x)=x-1 or x+1 across an edge of G. A full
primitive-cycle traversal consumes every rank once. More generally the argument
applies to any finite consumed set closed under p, with the induced graph. Every
rank is either ordinary (in O) or copied and assigned one parent. Ordinary words
remain available until all dependent repairs finish. No assumption about byte
values makes uninitialized storage an ordinary word.

The key hypothesis is **rootedness**: repeated p reaches O. Ordinary-only donors
give depth one and permit arbitrary repair order when copy destinations are
disjoint. Donors containing holes can give deeper ancestry. The paired proof's
exclusion of older source holes, disjoint new destinations and total issue order
imply that every copied parent belongs to a strictly later issue. Finiteness then
gives rootedness and permits reverse-issue repair. Text position, offer order and
publication order need not agree with that order. Coherent publication and
retained storage are separate implementation obligations; this law does not
establish them.

## 2. Root-component law

**Independently proved.** Every component of G meets O.

For x in C, follow p until its ordinary root r. Every parent edge is in G, so
r remains in C. This proves the assertion without requiring donor text positions
to precede destinations. In particular |O| is at least the number of components.
For arbitrary finite graphs the same assertion holds; the path structure is only
needed for the interval optimisation below.

Rootedness cannot be replaced by pairwise disjoint source and destination
intervals. With two equal one-byte words, jobs 0<-1 and 1<-0 have internally
disjoint intervals and disjoint destinations, but no root. Starting both bytes
uninitialized cannot repair either job. This is the smallest non-self-copy cycle.
It is an abstract rank-copy witness, not a claim that the paired policy issues it.

## 3. Compulsory line cover

Let lambda(x) name the memory line containing the edge entry for rank x. The
ordinary edge-line set is L(O)={lambda(x):x in O}. This counts demanded edge
lines, assuming an ordinary dispatch reads its edge. It excludes descriptor
passes, prefetch, output traffic and all cache replacement effects.

For each component define I(C)={lambda(x):x in C}. The root-component law gives

    L(O) intersects I(C), for every C.

Thus the minimum hitting-set size tau of {I(C)} is a lower bound on |L(O)|.
This formulation remains valid for arbitrary storage layouts. With contiguous
equal-size entries that do not straddle lines, write

    lambda(x) = floor((x + offset)/B),  0 <= offset < B,
    I([a,b]) = [lambda(a), lambda(b)],

where B is entries per line. Entries straddling lines need sets of all required
lines and a different optimisation; the displayed formula does not cover them.

**Independently proved exact relaxation.** Allow each copied rank word to choose
any adjacent parent in G, and allow any rooted forest and its dependency-respecting
repair order. Then tau is the exact minimum possible number of ordinary edge
lines. Given a minimum hitting set H, choose in each component one rank whose
line lies in H, ordinarily produce that word, and direct every other rank along
the component path toward it. Words are equal along each component. Distance to
the root decreases, so the construction is rooted. It uses a subset of H and
the lower bound forbids a smaller set.

The relaxation does not enforce d>=2, segment anchors, first-arrival offers,
monotone lane cursors or forward-path descriptor acquisition. Its upper
construction is not a schedule for Open. Those restrictions can only increase
the actual minimum; this record establishes a lower bound for that implementation.

## 4. Linear scan and a dual certificate

Sort component line intervals by right endpoint; rank order already has this
property. Keep the last chosen line h. For each [l,r], if h is absent or h<l,
choose h=r. Otherwise the interval is already hit. This gives tau in O(m) time
from good-neighbour flags and O(1) extra working space beyond the output; it does
not require a text walk. Building the flags still has its own cost.

**Independent optimality proof.** Each new selected r belongs to the current
interval. The intervals which trigger selections are pairwise disjoint: the
next such interval begins after the preceding selected right endpoint. Any
hitting set needs one point for each of these disjoint intervals, and the scan
uses exactly that many. The selected triggering intervals are therefore a
checkable dual certificate, and tau is their maximum possible count.

A particular line ell is unavoidable in the relaxation exactly when some I(C)
equals {ell}. The forward implication is immediate. Conversely, if no component
is confined to ell, choose one root outside ell separately in every component.
This characterises individually compulsory lines, but counting only these lines
can miss the stronger global bound tau.

For B=2, offset=0, components [0,2], [3,4], [5,6] meet respectively lines
[0,1], [1,2], [2,3]. No individual line is compulsory, yet tau=2. The greedy
certificate consists of the first and third intervals. This graph is obtained
from the single cycle f(x)=(x+2) mod 7 and W=AAABBCC. It is a valid abstract
word-labelled retained permutation; no BWT-origin claim is needed. Exhaustive
search certifies 7 as the smallest m for this phenomenon with B=2, offset=0.

## 5. What the bound does not say

A skipped rank can precede its donor's actual edge access. The two-rank witness
has an equal-word neighbour edge, rank 0 copied from rank 1, and rank 1 produced
ordinarily later. With one entry per line, line 0 is never ordinarily read.
Rootedness is satisfied. So adjacency does not imply that the destination line
has already been touched, or even that it will ever be touched. The cited paired
note separately provides a real retained-walk first-touch witness with 32-bit
edge entries. This scalar witness only isolates the logical implication.

Even where a whole component lies in a line and therefore that line is required,
the law does not determine *when* it is touched, how often it misses cache,
whether another lane touched it, or whether descriptor acquisition already
loaded it. It gives no numerical ceiling such as 0.36% or 5.5% on miss savings.
It is compatible with fewer ordinary dispatches on the same mandatory lines.
Static line cover and dynamic reuse distance answer different questions.

## 6. Executable evidence

Run `python3 research/composition-and-summaries/deferred-copy-touch-cover/check.py`.
The standalone checker enumerates all good-neighbour masks through 9 ranks,
widths B=1..4 and every alignment offset. It compares the scan with brute-force
line hitting sets and maximum disjoint interval sets, checks every ordinary-root
subset against existence of an explicitly constructed parent forest, and checks
the stated small witnesses. The saved report records exact counts. Enumeration
supports the implementation and minimality claim; the arguments above establish
the unbounded laws. The source's full paired schedule suite was not rerun here.
