# Minimal interval forms for deferred copies

**id:** deferred-copy-interval-normal-form  
**kind:** construction, law, counterexample  
**standing:** independently-proved below; bounded computational evidence in `results.json`; independently second-read at `fade5fbe0016781ba8a0ebd14e69715c88e16cf0` with byte-for-byte checker reproduction (receipt in `LOG.md`)  
**notation:** `[a,b)` denotes integer positions; a job `(d,s,l)` states `X[d+k]=X[s+k]` for `0<=k<l`.  
**statement:** A rooted copy dependency has a unique minimal partition into contiguous copies from immutable ordinary bytes. The number of pieces can be exponential in the original number of nonoverlapping copy jobs, or linear in output length for one internally overlapping job.  
**hypotheses:** finite output; each position is either a base byte or belongs to exactly one hole; every hole has one source pointer; all pointer chains terminate at base positions; base storage remains immutable and addressable through repair.  
**sources:** mibz2 `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`, `docs/journal/2026-12-08-exchange/2026-12-10-{walk-skip,reuse}-claude.md`, `2026-12-10-online-tail-chatgpt.md`, and `docs/journal/2026-12-08-routing-and-spelling/selective_phi/tail_jump.py`; mibz2 `440cdb3a117fd8fdf58b818e7600d21b1c4eca32`, `docs/journal/2026-12-08-exchange/2026-12-10-paired-jump-chatgpt.md`, “Which donor is safe?” and second nine-byte test. These are exact source assertions/applications, not dependencies of the elementary interval proof.  
**dependencies:** finite functional-graph rooting, restated and justified in §1; companion record `library/constructions/deferred-copy-root-normal-form.md` at automata-theory `05be7a1ebf770ffc1d0a244639fedd0a468e49d4` proves the general completion-count/rootedness result (independently read for this contribution). `composition-and-summaries--deferred-copy-readiness` owns the whole-job scheduling theorem. This record concerns the cost and expressive boundary of changing representation.

## 1. From dependencies to immutable origins

Let `V={0,...,n-1}` be partitioned into base positions `B` and holes `H`. For each `x in H`, let `p(x)` be the location from which its eventual value must come. A translated interval job supplies `p(d+k)=s+k`. Follow `p` until a base position is reached and call it `rho(x)`; set `rho(b)=b` on `B`.

We require that every chain reaches `B`. A finite chain either reaches `B`, encounters unresolved metadata, or repeats a hole. Thus a complete acyclic hole dependency is enough, and deciding that a chain is rooted never requires reading the eventual byte values. Under rooting, repeated substitution proves `X[x]=X[rho(x)]`. Conversely assigning arbitrary values at the bases and propagating this equality satisfies all copy equations. The origins are determined by the pointers, including when two base bytes happen to have the same value.

The data repair `X[x] <- X[rho(x)]` now reads only `B`. With disjoint destination ownership it succeeds in any order, including parallel writes to disjoint target cells, once all base bytes exist. This is a representation change: it does not establish that the original interval jobs can execute in any order. Nor does a `memmove` operation supply missing donor values; it only handles overlap among values that already exist.

If the full parent map is unavailable, no conclusion is drawn by this record. A not-yet-walked location is not automatically a base. Under concurrent out-of-order publication, the root map must refer to a complete, consistent ownership version; publication order by itself gives neither rootedness nor base readiness. Metadata can precede bytes only if repair waits for immutable base readiness and storage lifetime is preserved.

## 2. The unique minimal interval partition

The representation class is deliberately precise. A **root-copy descriptor** `(d,b,l)` writes a nonempty contiguous destination contained in `H`, reads the contiguous interval `[b,b+l)` contained in `B`, and is valid for **every independent assignment of base bytes**. Descriptors partition `H`: no target is duplicated and no base is written. Sources may overlap one another. The alphabet has at least two values; no accidental equality between different base positions is usable as a certificate.

A descriptor is valid if and only if

`rho(d+k)=b+k` for every `0<=k<l`.

The reverse direction follows by substitution. For the forward direction, if a source position differs from the prescribed root, choose their base values differently. This disproves universal validity even over a binary alphabet.

Define the break count

`F = |{x in H : x-1 not in H or rho(x) != rho(x-1)+1}|`.

Here `x-1 not in H` includes `x=0`. The **normal form** starts a fragment at each such break and continues until the next break or the end of the contiguous hole component.

**Theorem (minimality and uniqueness).** The normal form has exactly `F` descriptors, is valid, and is the unique minimum-size root-copy partition, up to descriptor ordering.

**Proof.** Inside a fragment the roots increase by one at every target step, so they form a contiguous base interval; this is a valid descriptor. No valid descriptor can cross a hole-component boundary because it would write a base, and none can cross a root increment other than one because a contiguous source increments by one. Therefore every break forces a new descriptor. The construction meets this lower bound. A partition of the same size cannot insert any further boundary, hence has exactly the same fragments and source starts. ∎

This gives an output-linear construction after roots are resolved, and `0<=F<=|H|`. It measures descriptor count, not execution time. It also gives a cut-and-glue rule: fragment counts of adjacent target subintervals add, minus one exactly when both boundary positions are holes and their roots are consecutive. Only the boundary hole flags and first/last roots are needed to combine the counts; use an empty identity for zero-length pieces. The summary `(F, first-is-hole, first-root, last-is-hole, last-root)` therefore composes associatively on adjacent intervals: the correction records exactly the one newly internal boundary. The root computation itself remains a separate problem.

The theorem does not cover repeated-source fill instructions, strided gathers, shared expression DAGs, synthetic staging buffers, value-specific compression, or copies from already repaired holes. Those can be smaller and impose different execution obligations.

## 3. Sharp expansion beyond original jobs

### Internally overlapping shift: one job, arbitrarily many pieces

Take `B={0}`, `H=[1,n)`, and the single job `(1,0,n-1)` for `n>=2`. Its equations are `X[x]=X[x-1]`. They are rooted with `rho(x)=0` everywhere. Every target increment has root increment zero, so `F=n-1`. A sequential left-to-right scalar expansion or a fill instruction would be compact; a snapshot copy from an uninitialised donor does not perform that expansion. The normal form's linear count is therefore a property of the base-only contiguous-copy instruction set, not intrinsic incompressibility of the output word.

### Nonoverlapping doubling: m jobs, exponentially many pieces

Start with the two immutable bases at `[0,2)`. For `i=1,...,m`, use

`J_i=(2^i,0,2^i)`.

The destination intervals are mutually disjoint. Each job's source lies strictly before its destination and is disjoint from that destination. The original jobs are safely executable in increasing `i`; later donors contain earlier holes before repair. The output length is `n=2^(m+1)` and `rho(x)=x mod 2`, proved by induction through the doublings. Every maximal fragment is one pair of roots `(0,1)`. Hence

`F=(n-2)/2=2^m-1`.

Thus even pairwise disjoint destinations and internal source/destination separation do not bound the flat base-copy representation by a polynomial in the number of jobs. This family is an interval-copy construction, not a claimed realisation by the retained-rank jump policy. Its equations are valid for the repeated two-byte word for every choice of those two bytes.

A practical choice therefore remains: keep the small job representation and honour its dependency order, retain a compressed shared expression representation, or pay for a potentially larger independently executable root-copy list. Rooting establishes possibility; it does not price the choice.

## 4. A cyclic pair from the newer paired-jump proof

The paired-jump note at mibz2 `440cdb3a` gives column `101111000`, primary `1`, and the tempting jobs

`A=(5,0,2)`, `B=(1,4,3)`.

It rejects the second offer under its old-hole exclusion rule. That rejection is sufficient for its reverse-issue repair policy. The note explicitly leaves open bytewise repair.

The destinations are `[5,7)` and `[1,4)`; neither job overlaps its own source. `A` needs hole `1` written by `B`, while `B` needs holes `5,6` written by `A`. Neither whole snapshot copy can run first. But the cell equations are

`5 -> 0`, `6 -> 1 -> 4`, `2 -> 5 -> 0`, `3 -> 6 -> 1 -> 4`.

They all reach the ordinary positions `0` or `4`. Bases `7,8` are also present. The unique interval normal form is

| Destination | Source | Length |
|---:|---:|---:|
| 1 | 4 | 1 |
| 2 | 0 | 1 |
| 3 | 4 | 1 |
| 5 | 0 | 1 |
| 6 | 4 | 1 |

Our independent stable-sort inversion of the column gives text `010110110` and verifies both asserted equalities. Starting with only the four ordinary positions initialised, both whole-job orders fail and all `5!=120` orders of the flat descriptors succeed. This is a concrete refinement repair for the source's example, not an objection to its whole-job safety proof or permission to omit its old-hole test without replacing the repair method.

## 5. Checks and limits

Run from the repository root:

```sh
python3 research/composition-and-summaries/deferred-copy-provenance-normal-form/check_intervals.py > /tmp/interval-results.json
diff -u research/composition-and-summaries/deferred-copy-provenance-normal-form/results.json /tmp/interval-results.json
```

The exhaustive domain is every parent map on `1<=n<=5`, with each position either base, unresolved, or pointing to any position. Of **18,247** maps, **1,441** are rooted. A synchronous symbolic propagation oracle independently agrees with pointer traversal. For each rooted map, an interval-cover dynamic program that considers every base interval agrees with the normal form's minimum count. All **5,294** binary base assignments and **46,094** flat cell repair orders pass. All **29,272** choices of two cuts also satisfy both associations of the cut-and-glue rule, including empty pieces. The same checker verifies the doubling formula through `m=10` (2,048 bytes), the overlapping shift for `n=2,...,257`, and the source's nine-byte witness.

These tests support the proofs and validate implementation boundaries; they do not prove that all rooted interval graphs are cheaply recognisable without expansion, measure a decoder, reproduce T115, or establish an optimisation over the sufficient reverse-issue policy. Source equality and exact walk landing still need the paired-path certificate. Actual bytes must survive until repair, including slab reuse and any output permutation.
