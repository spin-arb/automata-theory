# Deferred-copy component touch cover

## Frozen scope, 10 December 2026

Question: what compulsory edge-line touches follow solely from rooted neighbour-copy
dependencies? Is the resulting static bound exact when individual equal rank words
may be copied along any good-neighbour edge?

Sources: lmmx/mibz2 at `440cdb3a117fd8fdf58b818e7600d21b1c4eca32`,
`docs/journal/2026-12-08-exchange/2026-12-10-walk-skip-claude.md`,
`2026-12-10-reuse-claude.md`, `2026-12-10-paired-jump-chatgpt.md`, and
`docs/journal/2026-12-08-routing-and-spelling/open_walk_skip/paired_jump.py`.
The shared read-only checkout was older (`4bdc83fcd`); the paired note and checker
were read through the GitHub API at the explicit newer pin.

Rule: distinguish source statements, independent proofs and bounded executable
evidence. Prove the root-component invariant, formulate the exact minimum line
transversal for interval components, and prove a matching construction only in
the stated rank-copy relaxation. Check all neighbour graphs through 9 ranks,
line widths through 4 and alignment offsets, comparing the greedy bound to brute
force. Include minimal counterexamples to eliminating rootedness and to reading
the result as a bound on first-touch order or cache misses. Do not claim production
schedule attainability or timing improvement.

Budget: at most 90 minutes and one bounded checker run after implementation,
with targeted correction runs if an assertion fails. No T115 lane simulation,
AT-1 acquisition work, hardware experiment or modification of mibz2. No changes
to live readiness, root-normal-form or publication investigations.

Completion: a locally intelligible provisional law, standalone checker and exact
report, findings, delta, repository validation and author-owned integration under
the existing gates. A second reader has not yet checked this contribution.

## Results

The first full checker run passed: 511 neighbour graphs, 5,110 line configurations,
174,762 ordinary-root subsets, 31,519 rooted forests and 9,895 minimum-cover
forests. It compared greedy interval stabbing with independent brute-force
hitting sets and disjoint interval packings. The smallest aligned width-two
collective obstruction has seven ranks, not the eight-rank preliminary example:
components [0,2], [3,4], [5,6]. This correction tightened the witness without
changing the frozen criterion or any previously published verdict.

The law proves the general root-component invariant and the exact static
rank-copy relaxation, while explicitly excluding claims of paired-schedule
attainability and cache-miss savings. The two-rank witnesses are abstract scalar
copy witnesses; the seven-rank example additionally has a single-cycle labelled
permutation. No BWT provenance is asserted for it. The source paired suite was
not rerun; a sibling independently owns source issue-order testing.

Validation before publication: `frontier.py check` reported zero errors and zero
warnings. Record standing remains provisional pending a separate reader.
