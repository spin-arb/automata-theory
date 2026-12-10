# Donor capacity and visit ceilings for paired deferred copies

- **id:** deferred-copy-donor-capacity
- **kind:** law, construction, counterexample
- **notation:** `m=V+D`; V ordinary edge visits, D logical steps skipped including each jump's dispatch rank, J jumps; charged visit credit `D-J`.
- **standing:** independently proved below; computational evidence in the companion checker; no independent second reading yet.
- **statement:** Ordinary donors with at most b uses per donor rank imply `D≤bV`. For adjacent-rank donors of dependency depth H, `m≤(2H+1)V`, or `m≤(H+1)V` when every donor lies to the left. Nested admissible paired jumps can exceed both the half and two-thirds ordinary-donor ceilings.
- **hypotheses:** A deterministic retained forward permutation on one primitive cycle; each rank visited ordinarily or skipped exactly once; valid paired-word/landing descriptors; accepted copy dependencies are acyclic and terminate at ordinary writes; no extra destination writes. The family uses singleton output words and all rows retained.
- **sources:** lmmx/mibz2 `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`, `docs/journal/2026-12-08-exchange/2026-12-10-online-tail-chatgpt.md` (half-visit and unrefined policies), `2026-12-10-walk-skip-claude.md`, `2026-12-10-reuse-claude.md`; and `440cdb3a117fd8fdf58b818e7600d21b1c4eca32`, same directory's `2026-12-10-paired-jump-chatgpt.md` (paired paths, old-hole exclusion and component roots).
- **dependencies:** Paired equality `W[x]=W[x+1]` and `f(x+1)=f(x)+1` along every skipped step; the source's reverse-issue theorem supplies acyclicity. The quantitative proofs below do not assume a particular publication implementation.

## 1. A capacity inequality, with its units exposed

Map each skipped rank to its corresponding donor rank. This map preserves one
logical step, even when edge words have unequal lengths elsewhere. If every
donor is ordinarily walked and each ordinary rank receives at most b preimages,
then counting the D skipped ranks gives `D≤bV`. Since `m=V+D`,

```
D/m ≤ b/(b+1),             (D-J)/m ≤ b/(b+1) - J/m.
```

This counts visits, not encoded bytes. Unequal edge-word lengths do not justify
replacing either side by byte coverage without a separate weighted argument.
For adjacent-rank pairs, a fixed donor can serve only its two neighbours, so
b≤2. If the donor is always the left neighbour, b≤1. Thus the half ceiling
survives overlapping donor intervals when their *rank multiplicity* stays one;
interval disjointness is a sufficient condition, not the essential counting
invariant. The bidirectional ordinary-donor ceiling is two-thirds.

These bounds concern actual ordinary donor ranks. A rank whose output will be
supplied by another jump is not counted in V. Counting it as ordinary is the
precise failed step when extending the half ceiling to the newer paired policy.
Reusing one ordinary rank for both adjacent destinations invalidates the half
bound even without dependencies; abstract path `copy ← walk → copy` is the
smallest such rank witness. It does not claim a three-rank BWT jump of length≥2.

### Sharpness with ordinary donors on a four-symbol BWT

The two-thirds bound is attainable asymptotically even with complete,
ordinarily walked donors and arbitrary repair order. Use k=3 columns of length
h≥3 and the permutation of §3, with F=0 on every row except the last, whose
letters are 1,2,3. Walk the middle column completely. Copy the first h−1 edges
of each outer column from the middle; walk each outer final edge. Both paired
paths land on their own distinct final letter. The same stable-sort argument
as §3 proves this is a primitive BWT over four symbols.

Here `m=3h, V=h+2, D=2h−2, J=2`. Either repair order is valid, and gross and
net savings approach two-thirds. At h=5 (15 ranks), D=8 exceeds half gross;
at h=9 (27 ranks), net credit is 14 and exceeds half. These are the first such
members of this displayed ordinary-donor family. With k=2, walk the left
column and copy the right prefix: `V=h+1,D=h−1,J=1`, approaching one-half.
These sharpness families allow jumps at anchor starts, unlike the staircase
policy in §3; both distinctions are explicit.

## 2. Depth gives a sharper bound than unrestricted branching

Form the undirected graph G whose vertices are retained ranks and whose edges
are the valid good neighbour pairs. G is a disjoint union of finite paths.
Orient an edge from each skipped rank to its chosen donor rank. Ordinary ranks
have no outgoing edge. Under acyclicity, following donors reaches an ordinary
root. Suppose every such chain has length at most H.

For a path component of size l with v ordinary roots, assign each vertex to its
root. Each assigned vertex is within distance H of that root. A radius-H ball
in a path has at most `2H+1` vertices. Hence

```
v ≥ ceil(l/(2H+1)),        V ≥ Σ_components ceil(l/(2H+1)).
```

If all donor edges point left, each root can reach at most H positions to its
right, and the denominator improves to `H+1`. Summing yields the stated global
bounds. For H=0 every rank is ordinary. With no depth bound, retain only one
root per component, precisely the component invariant in the paired-jump note.
The geometric bounds improve the exponential branching estimate because a
path has only linearly many vertices within distance H.

The bounds are sharp for abstract rank forests: put a root in the middle of
blocks of length `2H+1`, and orient toward it; in the left-only case put one
root at each block's left end. Partial last blocks give the ceiling formula.
This is a statement about rank forests, not an assertion that every such
forest is realised by legal maximal descriptors of a fixed BWT.

H=1 recovers two-thirds for bidirectional ordinary donors and one-half for
left donors. Merely bounding immediate donor fan-out by two does **not** keep
the two-thirds ceiling once H grows.

## 3. A primitive-BWT staircase of future donor holes

Choose integers `k≥2`, `h≥k+2`. There are k segments (columns), each h singleton
edges long. Rank `(r,c)` means `rk+c`, for `0≤r<h`, `0≤c<k`. Define

```
f(r,c) = (r+1,c)     if r<h-1,
f(h-1,c) = (0,(c+1) mod k).
```

Set the sorted first column F by

```
F(r,c) = r + [c ≥ k-1-r]    if r<k-1,
F(r,c) = k-1                if k-1≤r<h-1,
F(h-1,c) = k+c.
```

The alphabet is `{0,…,2k-1}`; h does not enlarge it. Define the last column by
`L[f(x)]=F[x]`. F is nondecreasing. Within every equal-letter block, f is
strictly increasing: outside the final row it is translation by k; the final
row has distinct larger letters. Thus stable sorting L reconstructs exactly
F and Ψ=f. The orbit traverses columns 0,1,…,k−1, each top to bottom, so it is
one kh-cycle. It is a valid primitive cyclic BWT, with primary 0. The checker
also sorts cyclic rotations independently for members with kh≤120.

Anchor every column at its rank c. For each c=1,…,k−1 set `r_c=k-c`.
The pair of columns c−1,c differs at row `r_c−1` and agrees at all rows
`r_c,…,h−2`. Their final-row letters differ. Consequently a maximal good
pair starts at ranks `(r_c,c−1)` and `(r_c,c)` and has

```
d_c = h-1-r_c ≥ 2
```

steps, landing at the respective final-row ranks. Both paths omit the cut
edge. No anchor lies inside either path. The start is the image of the preceding
intrinsic cut, so the source descriptor construction discovers it.

Use these descriptors and exclude jumps at anchor starts. This is an explicit
policy restriction, consistent with ordinary segment startup; enabling every
additional anchor-start candidate under a greedy policy need not produce this
schedule or these counts.

Process c from k−1 down to 1:

1. Walk column c−1 through row r_c, stamping its ordinary source start.
2. Walk any remaining prefix of column c up to row r_c, then issue its d_c-step
   jump from column c−1 and land at the final row.
3. After these issues, finish all remaining ordinary edges and fix jobs in
   reverse issue order.

Before its jump, column c already walked through row `r_c−1` when serving as
the donor for column c+1. Every source stamp is therefore an ordinary visit,
even though the remainder of that donor will contain a future hole. At issue,
its existing source prefix is ordinary and its suffix has no older hole. The
next job in column c−1 starts at row `r_c+1`; it is strictly newer. Jobs have
disjoint column destinations. All source intervals lie earlier in assembled
text, but issue order is opposite to the dependency repair order. Reverse
issue repair (also forward text order in this particular family) is exact.

This construction satisfies the newer old-hole exclusion; it does not reopen
an invalidated stamp, stamp a skipped start, or reuse the older ordinary-only
publication rule across a jump. There are k−2 jobs with unresolved donor holes
after walking when k≥2. The deepest dependency chain has k−1 edges.

The exact accounting is

```
m = kh,
J = k-1,
D = (k-1)(h-1) - k(k-1)/2,
V = h + (k-1) + k(k-1)/2,
net visit credit = D-J.
```

For fixed k and h→∞, both D/m and `(D-J)/m` tend to `(k-1)/k`. Thus no universal
half or two-thirds ceiling applies to these admissible left-donor chains.
Over growing finite alphabets, k→∞ and h=k³ give a limit of one. Over byte
alphabets this displayed family permits k≤128; for any fixed such k the limit
is `1-1/k`, **not** a claim of limit one for a fixed byte alphabet.

For k=3,h=11 the primitive 33-rank witness has `V=16,D=17,J=2`: gross skipped
steps exceed half, while net credit is 15. For k=3,h=15, the 45-rank witness
has `V=20,D=25,J=2`: even net credit 23 exceeds half. These are the smallest
respective witnesses in the frozen grid `2≤k≤10, k+2≤h≤60`, not global minima.
The first grid member exceeding two-thirds gross savings has k=5,h=22,
`m=110,V=36,D=74,J=4`. At k=20,h=8000 (40 symbols),
`m=160000,V=8209,D=151791,J=19`: net credit is 94.8575% of ranks.

## 4. What transfers, and what remains unknown

The ordinary-donor bounds and depth bounds are universal under their explicit
rank hypotheses; the family is a constructive sharpness direction for the
depth dependence. It preserves paired equality, primitive-BWT validity and the
newer reverse-issue safety premise. It refutes extending the old policy's half
ceiling to all safe paired schedules. It does not refute the old ceiling under
its stated single-use ordinary-donor assumptions.

The examples use all rows retained and a deliberately chosen schedule, not
Open's fixed thin-run retention, 16 segments or four-lane round robin. They do
not predict corpus visit savings, cache misses, acquisition cost, speedup or
T115 outcomes. The gap between finite-byte-alphabet optimality and this
explicit family remains unknown.

## 5. Reproduction and audit status

Run `python3 research/composition-and-summaries/deferred-copy-donor-capacity/check.py`
and compare its JSON with `results.json` in that directory. It checks 478 family
members (477 grid cases plus one larger case) and all three-choice adjacent-
parent assignments on paths of lengths 1 through 10, of which 10,945 are valid
acyclic forests. The latter verifies both depth inequalities and explicit
sharp abstract cases; enumeration corroborates rather than proves the laws.

`compare_source.py SOURCE_DIR` additionally loads the pinned source's
`open_walk_skip/paired_jump.py`, calls only its descriptor builder and schedule
player, and compares V,D,J and final bytes on 27 cases after excluding anchor
starts. Its result is `source-replay.txt`. This replay is supplementary to the
standalone checker. Initial unrestricted-greedy replay disagreed on k≥4 because
additional anchor-start copies changed the schedule; the corrected statement
explicitly fixes that policy distinction rather than treating the counts as
policy independent.

An additional independent `capacity_check.py` checks 116 ordinary-donor family
members (k=2,3 and 3≤h≤60), plus h=120,k=3, including rotation-sort BWT validity,
pair landings and both repair orders. The saved output is `capacity-results.json`.
This establishes concrete primitive-BWT sharpness for §1 separately from the
nested-hole family and preserves the original grid verdicts.
