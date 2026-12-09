# Investigation: Smallest Exact Composable Interval Summary under Unknown Entering State

- **Investigation ID:** `composition-and-summaries--unknown-entry-interval-summary`
- **Programme:** `composition-and-summaries`
- **Mechanism:** `rle1:unknown-entry-interval-summary-and-pair-cycle-test`
- **Claimed library records:**
  - `library/structures/run-length-escape-transducer.md`
  - `library/constructions/unknown-entry-interval-summaries.md`
  - `library/laws/unbounded-hypothetical-output-difference.md`
- **Date:** 2026-12-09

## 1. Frozen question, hypotheses and source pins (Rule C1)

### Bounded question
Turn the founding bounded-run-length (RLE1) boundary-state and cut-cocycle pilot into standalone, reusable automata-theory records usable without bzip2 knowledge:

1. **Generalised structure and minimal streaming state:** Formulate the $(k, v)$-run-length escape transducer $T_{q, k, v}$ over a finite alphabet $A$ of size $q \ge 2$, threshold $k \ge 1$, and count-value map $v : A \to \mathbb{Z}_{\ge 0}$, with worked small examples ($q = 2, 3$, $k = 4$). Prove for *all* $q \ge 2, k \ge 2$ (closing the pilot's $q \le 3$ check) the exact minimal streaming state counts for byte output ($kq + 1$) and output-length evaluation ($(k-1)q + 2$ whenever $\exists x \in A$ with $v(x) \ne 1$, collapsing to $1$ when $v \equiv 1$), together with the block-atomic non-subsequentiality obstruction.
2. **Three-way representation comparison under unknown entering state:** Compare on $T_{q, k, v}$:
   - the minimal streaming transducer (known entering state),
   - the interval state-change monoid $M_{\mathrm{state}}(q, k)$ (transition monoid under unknown entering state), computing its *exact closed* cardinality by algebraic closure and establishing its isomorphism between byte and length state spaces and its exact relation to the two-track selector monoid, and
   - the weighted output-length interval summary $\mathrm{nf} : A^+ \to M_{\mathrm{len}}(q, k, v)$ (finite tag + integer counters), proving the exact counter-rank dichotomy: $r = 2$ counters are necessary and sufficient iff $|\operatorname{im} v| \ge 2$, while $r = 1$ counter suffices with uniformly bounded hypothetical spread iff $|\operatorname{im} v| = 1$.
3. **General pair-cycle criterion for unbounded hypothetical output-length differences:** For an arbitrary finite deterministic $\mathbb{Z}$-weighted automaton $\mathcal{A} = (Q, A, \delta, w)$ with admissible entering-state set $R \subseteq Q$ and admissible exit-pair relation $F_{\mathrm{pairs}} \subseteq Q \times Q$ (covering unrestricted exits $Q \times Q$, valid exits $F \times F$, and same-exit/merged exits $\Delta_F$), prove and implement a linear-time SCC-potential pair-cycle criterion deciding whether the hypothetical output-length difference $\sup \{ W(p, u) - W(p', u) : (p, p') \in R \times R,\, u \in A^*,\, (\delta(p, u), \delta(p', u)) \in F_{\mathrm{pairs}} \}$ is finite or unbounded, producing either a verified linear-drift witness cycle $\alpha u^n \beta$ (marking asymmetric counting-exit edges) or the exact supremum $B^*$ and achieving word $u^*$.

### Hypotheses to test before stating as proved
- **H1:** For all $q \ge 2, k \ge 2$, minimal byte states of $T_{q, k, v}$ equal $kq + 1$ (valid-only and streaming-error) and minimal length states equal $(k-1)q + 2$ iff $\exists x \in A, v(x) \ne 1$ (and $1$ if $v \equiv 1$).
- **H2:** On $A^+$, the byte-state and length-state transition semigroups of $T_{q, k, v}$ are isomorphic, and BFS closure yields an exact closed-form formula for $|M_{\mathrm{state}}(q, k)|$.
- **H3:** On $T_{q, k, v}$, if $|\operatorname{im} v| = 1$ ($v \equiv m_0$), every reachable pair-cycle has difference weight $0$ and the hypothetical length difference is uniformly bounded (exact bound $B^*$ to be determined by the DAG DP and proved analytically); if $|\operatorname{im} v| \ge 2$, there is a reachable, same-exit co-accessible pair-cycle of nonzero weight, and the witness family $b d (d^{k-1} b^k d)^x (d^{k+1})^y$ (and its merged-exit extension $b d (d^{k-1} b^k d)^x (d^{k+1})^y b$) certifies counter rank $r = 2$.
- **H4:** For any finite deterministic $\mathbb{Z}$-weighted automaton with $(R, F_{\mathrm{pairs}})$, bounded hypothetical difference is equivalent to conservativity (potential existence) on every SCC of the $(R \times R)$-reachable, $F_{\mathrm{pairs}}$-co-reachable pair subgraph $G_{R, F}$; furthermore, unbounded difference is strictly weaker than counter rank $\ge 2$ (separated by a 2-state counterexample).

### Pinned sources
- `mibz2-rle1-pilot` (`sources/registry.tsv`, `lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
- `mibz2-cut-cocycle` (`sources/registry.tsv`, `lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
- `mibz2-p1-p3` (`sources/registry.tsv`, `lmmx/mibz2@6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/`, `selector_and_alternation_check.py`)
- Newer `lmmx/mibz2` journal commits checked so resolved questions are not treated as open (verified independently, not copied):
  - `lmmx/mibz2@a3c01c1c86d5aff964481e08572773cda3fac3ca` (`weighted_selector_check.py`, 15:15Z: weighted selectors and translation cancellation)
  - `lmmx/mibz2@06020bcae7c32400c2308e92e377e575792c9062` (`twinning_holonomy_check.py`, 15:38Z: periodic-context holonomy as a twinning violation)
  - `lmmx/mibz2@476bae0f9fc829fff9e2527001bb1ec4135c9ffa` (`pair_cycle_toehold_check.py`, 15:51Z: comparable-pair dichotomy for weighted adjacency excess)
- Background literature reference: Choffrut (2003), *Minimizing subsequential transducers: a survey*, TCS 292 (cited via `mibz2-rle1-pilot`; not transcribed).

### Frozen checking obligations (`check.py`) and budget
- **C1 (Streaming minimisation):** Exhaustive independent residual/partition minimisation of $T_{q, k, v}$ across $(q, k) \in \{2,3,4\} \times \{2,3,4\} \cup \{(5,4)\}$ with $v(c)=c$, plus constant $v \equiv 0, 1, 2$, verifying minimal state counts, separating words, and block-atomic non-subsequentiality.
- **C2 (Interval state-change monoid):** Exact BFS closure of both $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$ for $(q, k) \in \{2,3,4\} \times \{2,3,4\}$ (plus $q=5, k=2,3$), checking canonical isomorphism, closed-form cardinality, synchronising constant maps, and mutual independence of state and length summaries.
- **C3 (Weighted output-length normal form & counter rank):** Exhaustive verification of the general-$(q, k, v)$ normal form $\mathrm{nf}$, its constant-time composition law, associativity, rank-2 witness family for $|\operatorname{im} v| \ge 2$ (including same-exit variant), and bounded-spread collapse for $|\operatorname{im} v| = 1$.
- **C4 (General pair-cycle checker on $T_{q, k, v}$):** Run the linear-time SCC potential / witness-cycle checker on $T_{q, k, v}$ under unrestricted, valid-exit, and same-exit regimes for both non-constant and constant $v$; verify every witness cycle and every exact bound $B^*$ independently.
- **C5 (Necessity counterexamples):** Construct and verify minimal weighted automata demonstrating necessity of reachability from $R \times R$, necessity of co-reachability to $F_{\mathrm{pairs}}$, zero-weight nontrivial cycles with exact $B^* > 0$, and the separation between unbounded hypothetical difference and counter rank $\ge 2$.
- **C6 (Cross-check fuzzing):** Cross-check the SCC potential algorithm against Bellman-Ford and bounded-length brute-force enumeration on 500 seeded random $\mathbb{Z}$-weighted deterministic automata across all three exit regimes.
- **Budget:** Single bounded working session; `check.py` standard library only, deterministic, runtime under 30 CPU seconds. Any failure or discrepancy is recorded here before revising a hypothesis.

---

## 2. Execution log (append-only)

### Run 1 (2026-12-09): `python3 research/composition-and-summaries/unknown-entry-interval-summary/check.py > report.txt`
- **Runtime:** ~1.5 s (well within 30 CPU s budget); deterministic standard-library-only execution, verified byte-for-byte reproducible.
- **C1 (Minimal streaming states):** PASS across all 10 standard pairs $(q, k)$ and all 9 constant-$v$ boundary cases, plus all 91 state-pair separating words for $(q = 4, k = 4)$ and block-atomic refusal witness $(01)^n$ ($n = 1..8$).
  - **Refinement discovered against H1:** Under *valid-only* byte semantics, constant $v \equiv m_0$ pulls $c^{m_0}$ forward onto incoming transitions of $P(c)$, collapsing all $q$ pending states to one state $P$ and giving $(k-1)q + 2$ states (whereas eager streaming-error byte semantics keeps $kq + 1$ states whenever $\exists a: v(a) > 0$, collapsing to $(k-1)q + 2$ only when $v \equiv 0$). Under *valid-only* and *streaming-error* length semantics, domain/status alone separates all $(k-1)q + 2$ states even when $v \equiv 1$; collapse to $1$ state occurs only under *total* length semantics with $v \equiv 1$. All sharp conditions are proved in `library/structures/run-length-escape-transducer.md`.
- **C2 (Interval state-change monoids & Green's relations):** PASS across all 10 pairs $(q, k) \in \{2, 3, 4\} \times \{2, 3, 4\} \cup \{(5, 2)\}$.
  - **Refinement discovered against H2:** $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$ are *not* isomorphic (even on $A^+$), because rank-1 constant maps to $P(c)$ and rank-2 adjacent pairs $\{\bot, P(c)\}$ remember the trailing letter $c$ in $M_{\mathrm{byte}}$ and merge under the surjective homomorphism $\pi : M_{\mathrm{byte}}(q, k) \twoheadrightarrow M_{\mathrm{len}}(q, k)$. Exact closed-form cardinalities proved constructively and confirmed by BFS closure:
    - $|M_{\mathrm{byte}}(q, k)| = 2k(k+1)q^2 + (4k+3)q + 2$ ($200$ at $q=2, k=4$, diameter $18$; $419$ at $q=3, k=4$, diameter $14$ — explaining why the pilot's bounded-length counts of $154$ at $L \le 12$ and $215$ at $L \le 8$ were unclosed).
    - $|M_{\mathrm{len}}(q, k)| = 2k^2 q^2 + 6kq + 5$ ($181$ at $q=2, k=4$, diameter $17$; $365$ at $q=3, k=4$, diameter $14$).
  - Complete Green's-relation decomposition proved and verified: both monoids are regular with $q + 3$ $\mathcal{J}$-classes ($= \mathcal{D}$-classes) and exact total idempotent counts $2q^2 + (3k+1)q + 2$ ($M_{\mathrm{byte}}$) and $q^2 + 3kq + 4$ ($M_{\mathrm{len}}$).
- **C3 (Weighted output-length normal form & counter rank):** PASS on exhaustive small words/splits (1,022–1,092 words, 1,284–4,923 splits across 4 parameter sets), 10,000 random associativity triples over $q = 8, k = 4, v(c) \in [0, 255]$, and rank-2 witness families (both unmerged and merged valid exit $(b, 1)$) for $k \in \{2, 3, 4, 5\}$.
- **C4 (SCC-potential pair-cycle checker on $T_{q, k, v}$):** PASS on 5 non-constant-$v$ instances (unbounded witness cycles found and verified for linear drift in unrestricted, valid-exit, and same-valid-exit regimes; every asymmetric step is a counting-exit step at $P$) and 8 constant-$v$ instances ($v \equiv m_0$: bounded in all 3 regimes with exact sharp bound $B^* = |m_0 - 1|$, proved analytically via the two-track counting-exit invariant $\Delta c \in \{0, 1\}$).
- **C5 (Necessity counterexamples):** PASS on all 4 minimal weighted automata (unreachable nonzero cycle, trapped/non-co-reachable nonzero cycle, nontrivial zero-weight cycle with $B^* = 3$, and unbounded spread with rank-1 non-uniform counter $L(u) = |u|(2, 1)$).
- **C6 (Fuzz cross-check):** PASS on 500 seeded random $\mathbb{Z}$-weighted automata: 100% agreement between the linear-time SCC-potential algorithm and Bellman-Ford (335 unbounded, 158 bounded, 7 empty), plus brute-force verification up to length 5 on 100 bounded instances.

### Run 2 (2026-12-09, independent second-reader check): `python3 research/composition-and-summaries/unknown-entry-interval-summary/check.py`
- Independently re-read all proofs, closed-form formulas, and verification suites C1–C6 across all three library records (`run-length-escape-transducer.md`, `unknown-entry-interval-summaries.md`, `unbounded-hypothetical-output-difference.md`).
- Confirmed soundness of all main theorems, minimal state counts, monoid cardinalities, Green's-relation and idempotent formulas, normal-form composition, rank-2 witness family, constant-$v$ $\Delta c \in \{0, 1\}$ invariant, Tarjan SCC-potential algorithm, cycle decomposition, and condensation-DAG DP.
- Caught and corrected two concrete defects (Rule B4/C4):
  1. In `library/constructions/unknown-entry-interval-summaries.md` (Section 1 table), $|M_{\mathrm{len}}(256, 4)| = 2(4^2)(256^2) + 6(4)(256) + 5 = 2{,}103{,}301$ had been entered as `2,101,253` (off by $2048 = 8 \times 256$). Fixed and guarded with a regression assertion in `check_c2`.
  2. In `library/laws/unbounded-hypothetical-output-difference.md` (Statement 1), tightened the `iff` wording to state explicitly that $B^*(R, F_{\mathrm{pairs}}) = \infty$ requires a strictly positive-weight cycle ($\Delta W(C) > 0$), which equals $\Delta W(C) \ne 0$ when $F_{\mathrm{pairs}}$ is swap-symmetric; added regression `(v)` in `check_c5` witnessing an asymmetric $F_{\mathrm{pairs}} = \{(0, 1)\}$ negative-only cycle (`dW = -1`, signed $B^* = 0 < \infty$, unsigned $\sup |W(p, u) - W(p', u)| = \infty$).
- Updated `standing` of all three records to `checked` and refreshed `report.txt` byte-for-byte.

### Disposition
All frozen obligations C1–C6 and second-reader regressions passed; all three standalone records (`library/structures/run-length-escape-transducer.md`, `library/constructions/unknown-entry-interval-summaries.md`, `library/laws/unbounded-hypothetical-output-difference.md`) and `findings.tsv` are checked and ready for integration.


