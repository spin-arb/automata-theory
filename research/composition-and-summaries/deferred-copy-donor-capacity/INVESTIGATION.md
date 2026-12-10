# Deferred-copy donor capacity and visit ceilings

## Frozen scope — 2026-12-10

Question: which quantitative visit ceilings follow from bounded reuse of ordinarily
walked donors, and which fail when donor spans contain jumps? Seek a sharp family
on primitive cyclic BWTs, with independently reconstructed LF/Psi, and explicit
accounting of ordinary visits, logical skipped steps and charged dispatches.

Sources: lmmx/mibz2 at `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`,
`docs/journal/2026-12-08-exchange/2026-12-10-online-tail-chatgpt.md`
(half-visit ceiling and unrefined retained scheme), `2026-12-10-walk-skip-claude.md`
and `2026-12-10-reuse-claude.md`; newer pin
`440cdb3a117fd8fdf58b818e7600d21b1c4eca32`, same directory's
`2026-12-10-paired-jump-chatgpt.md` (paired descriptor and component lower bound).
These extend the admitted routing-and-spelling seed, cited by commit rather than
transcribed. The source family is all-retained and is not a production claim.

Finite budget: 75 minutes, at most 250,000 finite checker cases. Before measured
comparison, require proofs for universal bounds, exhaustive replay of small
parameter families, and displayed smallest witnesses within explicitly defined
parameter domains. Any claimed BWT witness must reconstruct a single LF cycle,
spelling, pair equalities, non-overlapping destination intervals, and repair
readiness. Provisional results remain unreviewed unless an independent reader
records scrutiny. No corpus/timing work; no T115 or AT-1 duplication.

Non-overlap: the readiness/order, coherent-publication and provenance/root-normal-
form questions are held elsewhere. This contribution assumes an accepted
acyclic dependency order, does not reimplement those mechanisms, and asks what
that order permits quantitatively. An initial publication-coherence lease was
released before files or substantive investigation because a concurrently
acquired lease already covered it.

## Run 1 — completed 2026-12-10

Derived D≤bV for ordinary donor rank capacity b; adjacent pairs give b≤2,
and left-only donors b≤1. Derived the sharper path-depth bound
V≥Σ ceil(component length/(2H+1)), or denominator H+1 for left-only donors.
Built a primitive-BWT staircase with future donor holes that meets the pinned
paired-jump old-hole test. Its exact counts exceed the half ceiling at m=33
(gross) / m=45 (net), and approach (k−1)/k with 2k fixed symbols as h grows.
Growing k gives a limit one over growing finite alphabets; this is deliberately
not claimed for a fixed byte alphabet.

Standalone checker: 478 family cases, including 27 sampled source-replay cases;
10,945 valid acyclic adjacent-parent forests from exhaustive ternary assignments
at lengths 1..10. All assertions passed; checked output is results.json.
The universal bounds have proofs in the library record, not merely enumeration.

Audit discrepancy and resolution: direct replay of an unrestricted greedy
source policy added anchor-start copies for k≥4, changing the prescribed
schedule (at k=20,h=8000: D=87985 instead of 151791). Excluding anchor starts
matches ordinary segment startup and the family schedule. With this stated
restriction the pinned source builder/player agrees exactly on 27 V,D,J and
final-output comparisons. No rule or verdict was relaxed: the family is an
existence witness for admissible schedules, not a claim about every policy.
The adapter loads only pairs/play from the pinned file; its unrelated imported
AT-1 helpers are not called. Supplementary temporary source dependencies came
from the unchanged shared seed checkout; the standalone checker imports none.

No production, corpus, cache or timing claims. Readiness, tuple coherence and
root/provenance normalisation mechanisms remain outside this contribution.

## Run 2 — sharp ordinary-donor capacity

The same frozen question justifies testing sharpness of the ordinary-donor
bound, not only failure under nested donors. Added a two-/three-column primitive
BWT with uniform prefix letters and distinct final letters, over at most four
symbols. Complete ordinary left/middle donors yield limiting gross and net
shares one-half/two-thirds respectively. Direct bidirectional reuse exceeds
half gross at 15 ranks and half net at 27 ranks, with both repair orders passing.
These are distinct family minima, not replacements for Run 1's staircase-grid
minima. Anchor-start jumps are allowed in this ordinary family and explicitly
excluded in the nested family. `capacity_check.py` checks 116 grid members plus
one larger case, independently sorting rotations for all 117. No original
rule or result was overwritten; capacity-results.json records this run.
