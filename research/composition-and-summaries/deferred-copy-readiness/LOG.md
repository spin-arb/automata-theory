# Deferred-copy readiness investigation

## Frozen entry — 2026-12-10

Question: give necessary and sufficient structural readiness conditions for
one-pass deferred interval copies after parallel walks, distinguish ordinary
walk donors from jump-hole donors, and separate text order, issue order,
reverse issue order, overlap, and publication order.

Sources: mibz2 master `4bdc83fcd` (full pin to be recorded), specifically
`docs/journal/2026-12-08-exchange/2026-12-10-{walk-skip,reuse}-claude.md`,
`2026-12-10-online-tail-chatgpt.md`, and
`docs/journal/2026-12-08-routing-and-spelling/selective_phi/tail_jump.py`
plus `open_walk_skip/retained_skip.cpp`. Fresh remote master fetched; no
newer paired-jump proof located by the initial open-PR title search.

Hypotheses to distinguish: final encoded coordinate system; immutable,
correct ordinary writes; disjoint destination holes, each assigned one job;
correct equal-word geometry; snapshot copy versus ordered scalar expansion;
publication issue time distinct from source readiness time.

Finite budget: one investigation, at most 90 minutes for mathematical work
and local checking, then ordinary integration or exact handoff. No corpus
census, workstation request, production decoder edit, T115 or AT-1 work.

Frozen obligations: prove the readiness characterization and scheduling
corollaries independently of BWT geometry; exhaust all singleton-hole maps
through five positions; preserve smallest found counterexamples and their
minimality scope; use poison values to distinguish unwritten memory from
accidental equality; explicitly exclude C/C++ memcpy overlap semantics from
abstract snapshot-copy claims. Every enumerated result must be reproducible.

## Results — 2026-12-10

The whole-job dependency theorem and issue-direction corollaries are proved
in README.md. The standalone checker covers 8,476 scalar instances / 466,156
orders and 908 two-interval instances / 1,816 orders. All predictions matched
poison-buffer execution. An initial guessed five-position granularity witness
was not minimal: the frozen exhaustive search found a four-position witness,
now recorded with its exact minimality class. No theoretical verdict was
weakened to accommodate the result.

During work, source `440cdb3a117fd8fdf58b818e7600d21b1c4eca32` became available.
Read the new paired-jump proof and its `play` / `witnesses` functions. Its
old-hole exclusion implies future-only dependencies, so its reverse issue
proof is valid under its serialized decisions and monotone segment ownership.
Independently ran its pinned witnesses; an in-memory FIFO mutation failed as
expected. No full paired suite was rerun here, and no source timing claimed.

Source pin at entry: `4bdc83fcd77be130e06ac7697fcd1c28f59d10ee`.
The all-order ordinary-donor result remains valid; keeping observations over
jump holes requires a different readiness discipline. The smaller interval
cycle witness was shared with the independently held provenance investigation
as a possible consumer, without changing either participant's scope.
