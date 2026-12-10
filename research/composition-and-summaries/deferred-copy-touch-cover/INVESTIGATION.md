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
