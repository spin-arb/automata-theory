# Investigation: Threshold run-length summary monoids, Green's relations, and congruence hierarchy

- **Investigation ID:** `monoids-and-congruences--rle1-summary-monoid-and-congruences`
- **Programme:** `monoids-and-congruences`
- **Started:** 2026-12-09
- **Checkpoint branch:** `work/rle1-summary-monoid-and-congruences`
- **Owned paths:**
  - `research/monoids-and-congruences/rle1-summary-monoid-and-congruences/`
  - `library/structures/threshold-rle-summary-monoid.md`
  - `library/laws/rle1-summary-monoid-greens-relations.md`
  - `library/derivations/rle1-syntactic-congruence-vs-transition-monoid.md`
  - `library/realisations/rle1-summary-monoid-checker.md`

## 1. Bounded mathematical question

Abstract the founding RLE1 decoding rule into a self-contained family of finite-state sequential transducers $R_{q,L}$ (threshold-$L$ run-length escape decoders over a finite alphabet $A = \{0, \dots, q-1\}$ with $q \ge 2$ and run threshold $L \ge 2$, specialising to bzip2's RLE1 at $L = 4$ and admitting $q = 2, L = 2$ as a hand-checkable small example) usable without any bzip2 knowledge. Settle two linked questions from `docs/REMIT.md` (Question 4) and `docs/campaigns/2026-12-08.md`:

1. **Complete Green's-relation structure of the summary monoids.** For general $(q, L)$ with $q \ge 2, L \ge 2$, determine the exact cardinality, reachability, Green's relations ($\mathcal{R}, \mathcal{L}, \mathcal{H}, \mathcal{D}, \mathcal{J}$), idempotents, maximal subgroups, sandwich-matrix regularity (group vs non-group $\mathcal{H}$-cells), and $\mathcal{J}$-order for:
   - the **literal finite tag monoid** $T_{q,L}$ (forgetting the two integer counters in the cut-cocycle normal form);
   - the **state-transition monoid** $M^{\mathrm{state}}_{q,L}$ (the transition monoid of the minimal byte-output sequential transducer on $Lq + 1$ states) and the **length-state transition monoid** $M^{\mathrm{len}}_{q,L}$ (on $(L-1)q + 2$ states);
   - the **weighted (counter-carrying) summary monoid** $\widehat{M}_{q,L}$ (how the $\mathbb{Z}^2$ counters lift the finite Green layers and the 4-element exit-selector update monoid $\mathbb{Z}_2 \cup \{c_0, c_1\}$).
   In particular, resolve the apparent discrepancy across the pinned seed records between the 154 state maps observed up to length 12 for $q=2, L=4$ (`mibz2-rle1-pilot`), the 228 break tags observed in `mibz2-cut-cocycle`, and the $70q^2 + 10q + 1 = 301$ literal tag count reported in newer `mibz2` journal notes (14:01Z, commit `359249af85b8947b2a70a04a8d3347087455234a`).
2. **Exact comparison of congruences and minimal representations.** For both the **word-output** evaluation $f^{\mathrm{word}}_{q,L}$ and the **length-output** evaluation $f^{\mathrm{len}}_{q,L}$ of $R_{q,L}$ (plus the validity-language evaluation $V_{q,L}$), compute and compare:
   - the right Myhill–Nerode / Choffrut residual equivalence (minimal sequential/subsequential transducer state space);
   - the state-transition monoid $M^{\mathrm{state}}_{q,L}$ (and $M^{\mathrm{len}}_{q,L}$);
   - the two-sided syntactic (contextual) congruence $\sim_f$ of the word-valued and length-valued functions (and of the validity language $V_{q,L}$);
   - the literal finite tag monoid $T_{q,L}$ and the exact weighted summary monoid $\widehat{M}_{q,L}$.
   Prove every inclusion, collapse, and strict separation with explicit minimal distinguishing witnesses and closed-form formulas for general $(q, L)$.

## 2. Source pins checked before freezing

From `sources/registry.tsv`:
- `mibz2-rle1-pilot`: `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`
- `mibz2-cut-cocycle`: `lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`, `cutglue.py`
- `mibz2-p1-p3`: `lmmx/mibz2` commit `6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/selector_and_alternation_check.py`

Newer `lmmx/mibz2` journal commits inspected (checked through HEAD `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, 2026-12-09T02:19:28Z):
- `359249af85b8947b2a70a04a8d3347087455234a` (14:01Z, `docs/journal/2026-12-08-routing-and-spelling/README.md`, lines 960–1003): reports literal tag size $70q^2 + 10q + 1$, four $\mathcal{J}$-layers (identity, $C_5$ per byte, rank-2 layer of size-2 $\mathcal{H}$-cells with $4q^2 + 6q$ of $25q^2$ cells as groups, rectangular-band minimal ideal).
- `a5d331be12c06443164baa5626254ca7386dfa21` (14:28Z, same file, lines 1094–1100): interprets $(b, m \bmod 5)$ as $\mathcal{R}$-index, unordered exit edge / frozen exit as $\mathcal{L}$-class, and orientation $C_2$ + counters as active payload.
- `a3c01c1c86d5aff964481e08572773cda3fac3ca` (15:15Z, same file, lines 1195–1225): projective sandwich-column classes ($4q + 1$) and tropical / weighted $T_2$ selector action.

None of these journal entries contains a standalone proof for general $(q, L)$, a complete Green's-relation computation distinguishing $T_{q,L}$, $M^{\mathrm{state}}_{q,L}$, and $M^{\mathrm{len}}_{q,L}$, a resolution of the 154 vs 228 vs 301 discrepancy, or the syntactic-congruence vs transition-monoid vs minimal-transducer comparison.

## 3. Frozen stop test (Rule C1)

1. **Proof completeness:** Every closed-form count (monoid cardinality, $\mathcal{J}$-class count, $\mathcal{R}$-class count, $\mathcal{L}$-class count, $\mathcal{H}$-class size, regular vs non-regular $\mathcal{H}$-cell count, idempotent count, maximal subgroup isomorphism type, and congruence refinement/separation) must be proved algebraically for all $q \ge 2, L \ge 2$ without relying on bzip2 internals or unverified journal claims.
2. **Independent computational verification:** A single standalone standard-library Python script `check_rle1_monoid.py` must:
   - construct $M^{\mathrm{state}}_{q,L}$, $M^{\mathrm{len}}_{q,L}$, $T_{q,L}$, and the validity syntactic monoid $M^{\mathrm{val}}_{q,L}$ from first principles by BFS generation over $A^*$ (not by hard-coding the conjectured tables);
   - compute all Green's relations ($\mathcal{R}, \mathcal{L}, \mathcal{H}, \mathcal{D}, \mathcal{J}$), idempotents, maximal subgroup sizes/isomorphism types, and $\mathcal{J}$-order directly from the generated multiplication tables;
   - verify exact agreement with every closed-form theorem across at least $(q, L) \in \{(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 2), (4, 4)\}$ (with full BFS closure where tractable, and exact transition-graph closure + constructive reachability witnesses for larger $(q, L)$);
   - verify the exact word-length horizons that reproduce the seed counts (154 state maps and 228 break tags for $q = 2, L = 4$ up to length 12, and show the exact shortest words reaching the remaining elements beyond length 12 or proving why they are unreachable);
   - check every minimal distinguishing witness in the congruence hierarchy (word-output syntactic congruence, length-output syntactic congruence, validity syntactic congruence, Choffrut minimal byte/length transducers, $M^{\mathrm{state}}_{q,L}$, $M^{\mathrm{len}}_{q,L}$, $T_{q,L}$, $\widehat{M}_{q,L}$).
3. **Failure / discrepancy handling:** If any journal formula (such as $70q^2 + 10q + 1$ or $4q^2 + 6q$ group cells) turns out to overcount unreachable tags, miscount regular cells, or fail for some $(q, L)$, record the exact counterexample and corrected theorem without softening the test.
4. **Effort budget:** Single coherent contribution, checker runtime under 60 CPU seconds with Python 3 standard library only, ending in four clean standalone library records, investigation log, `findings.tsv`, delta, `frontier.py check` pass, and clean integration.

---

## 4. Results and verification log

All proofs and checks required by the frozen stop test (Section 3) passed with **0 failures** in 9.7 s CPU time (`python3 research/monoids-and-congruences/rle1-summary-monoid-and-congruences/check_rle1_monoid.py`, Python 3.12, standard library only). No journal formula failed; the 14:01Z $L = 4$ literal-tag counts ($70q^2 + 10q + 1$ elements, $4q^2 + 6q$ group $\mathcal{H}$-cells in $D_2$) were independently proved and generalised to all $q \ge 2, L \ge 2$, alongside the distinct transition monoids $M^{\mathrm{state}}_{q,L}$ and $M^{\mathrm{len}}_{q,L}$ and the full congruence lattice.

### Summary of established results

1. **Standalone records written:**
   - `library/structures/threshold-rle-summary-monoid.md`: self-contained definition of $R_{q,L}$, $Q^{\mathrm{word}}_{q,L}$ ($Lq+1$), $Q^{\mathrm{len}}_{q,L}$ ($(L-1)q+2$), $\widehat{M}_{q,L}$, $T_{q,L}$, $M^{\mathrm{state}}_{q,L}$, $M^{\mathrm{len}}_{q,L}$, worked at $(q, L) = (2, 2)$ and specialised at $L = 4$.
   - `library/laws/rle1-summary-monoid-greens-relations.md`: closed-form Green's relations ($\mathcal{R}, \mathcal{L}, \mathcal{H}, \mathcal{D} = \mathcal{J}$, idempotents, maximal subgroups $1, C_{L+1}, C_2, 1$, height-4 $\mathcal{J}$-poset of $q+3$ classes), constructive reachability proof and exact Cayley diameters ($4L+3 / 3L+3$ for $T_{q,L}$, $4L+2 / 3L+2$ for $M^{\mathrm{state}}_{q,L}$, $4L+1 / 3L+2$ for $M^{\mathrm{len}}_{q,L}$), exact resolution of the seed horizon counts (`154/200` and `228/290` for $q=2, L=4, \le 12$; `215/419` and `354/645` for $q=3, L=4, \le 8$), derivation of the 4-element selector monoid $T_2 = \mathbb{Z}_2 \cup \{c_0, c_1\}$, and proof that $\widehat{M}_{q,L}, E_{q,L}, M^{\mathrm{syn,len}}_{q,L}, M^{\mathrm{syn,word}}_{q,L}$ are $\mathcal{J}$-trivial.
   - `library/derivations/rle1-syntactic-congruence-vs-transition-monoid.md`: proof of minimality of $Q^{\mathrm{len}}_{q,L}$ as the DFA of $V_{q,L}$ (settling the general-$(q, L)$ minimal length-transducer bound $(L-1)q + 2$, i.e. $3q+2$ at $L=4$), exact characterisations of $\sim_{f^{\mathrm{word}}}$ and $\sim_{f^{\mathrm{len}}}$, complete Step-Shift / $r = 0$ / unit-byte kernel theorem for $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$, and explicit general-$(q, L)$ witnesses for every strict refinement and incomparability in the 8-node congruence lattice plus the two one-sided Choffrut right congruences.
   - `library/realisations/rle1-summary-monoid-checker.md`: reproducible verification record for `check_rle1_monoid.py`.

2. **Exact computational verification run (`check_rle1_monoid.py`):**
   - Full BFS + full $O(|M|^2)$ Green's decomposition + quotient surjections $T_{q,L} \twoheadrightarrow M^{\mathrm{state}}_{q,L} \twoheadrightarrow M^{\mathrm{len}}_{q,L}$ + $T_2$ selector closure + validity-DFA minimality + all 9 separation witness families on all 9 pairs $(q, L) \in \{2, 3, 4\}^2$: 0 failures.
   - Exact reproduction of `mibz2-rle1-pilot` and `mibz2-cut-cocycle` horizon counts (`154/200`, `228/290` at `(2, 4, <=12)`; `215/419`, `354/645` at `(3, 4, <=8)`): 0 failures.
   - Exhaustive check of the canonical-form kernel $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$ over 12,696 words across `(2, 2)`, `(2, 3)`, `(2, 4)` (length $\le 10$) and `(3, 2)`, `(3, 3)` (length $\le 7$): 0 mismatches.
