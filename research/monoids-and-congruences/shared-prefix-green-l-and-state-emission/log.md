# Investigation log: `monoids-and-congruences--shared-prefix-green-l-and-state-emission`

- **Programme:** `monoids-and-congruences`
- **Slug:** `shared-prefix-green-l-and-state-emission`
- **Lease:** `hold/monoids-and-congruences--shared-prefix-green-l-and-state-emission`
- **Branch / checkpoint:** `work/shared-prefix-green-l-and-state-emission`
- **Mechanisms:** `shared-prefix:green-l-preorder-and-multiplier-congruences`, `shared-prefix:state-partitioned-one-scan-transducer-emission`
- **Opened:** 2026-12-09 UTC

## 1. Bounded question (frozen)

For a deterministic weighted sequential transducer $\mathcal{T} = (Q, A, \delta, \lambda)$ over a weight monoid $(W, \cdot, 1)$ (inducing the wreath-product action homomorphism $\alpha : A^* \to W \wr \mathcal{T}_Q$) and for a string-output sequential transducer $\mathcal{T}_{\mathrm{out}} = (Q, A, \delta, \omega)$ with $\omega : Q \times A \to B^*$ and $\lambda = |\omega|$:

1. **Monoid and congruence algebra of shared-prefix reductions ($U \cdot V_1, \dots, U \cdot V_k$):**
   - Characterise the prefix-conditioned suffix equivalence $\equiv_{U, S}$ as a right congruence on $W \wr \mathcal{T}_Q$ (and on $A^*$), and determine the exact iff preorder comparing two prefixes $u_1, u_2$ for arbitrary (possibly non-cancellative) $W$.
   - Show that when $W$ is left-cancellative and $S = Q$, this preorder collapses identically to Green's $\mathcal{L}$-preorder in $\mathcal{T}_Q$ ($\operatorname{im}(\delta_{U_1}) \subseteq \operatorname{im}(\delta_{U_2})$), yielding prepend monotonicity ($P U \le_{\mathcal{L}} U$) and the minimal-ideal (Suschkewitsch kernel) rank floor $r_{\min}(\mathcal{T})$.
   - Determine the exact prepend-invariant suffix reduction from a restricted entry set $S \subsetneq Q$ via the forward-reachability closure $\operatorname{Reach}_{\mathcal{T}}(S)$, and separate left-cancellative vs non-left-cancellative behaviour.
2. **Prefix-vs-suffix output-sharing duality and state-partitioned one-scan emission on phase-rule DAGs:**
   - Lift the single-reverse-scan owner-and-deferred-copy algorithm from plain strings ($|Q|=1$) to arbitrary deterministic sequential transducers $\mathcal{T}_{\mathrm{out}}$ on binary and $k$-ary shared-prefix phase-rule DAGs $\langle U; V_1, \dots, V_k \rangle$ with arbitrary nesting.
   - Prove that prefix output-sharing is governed by $\equiv_U^{\mathrm{out}}$ while suffix action/output-sharing is governed by the reachable exit set $R_U = \delta_U(E)$, and exhibit minimal dual counterexamples proving complete independence of $o(U)$ and $r(U)$ for every $|Q| \ge 2$.
   - Prove the exact reverse-topological copy-replay soundness invariant, the unconditional queue/copy balance law $C = s + 1 - F - A$ for state-indexed owner slots, the state-splitting copy delta $(m-1)(d-1)$, and the strict refinement between raw state, compositional product equivalence, and true output equivalence $\equiv_{AB}^{\mathrm{out}}$.
3. **Four-level equivalence hierarchy separating decoder actions from construction moves:**
   - Separate length-and-state action equality ($\equiv_{\alpha_{\mathrm{len}}}$), output-string transducer equality ($\equiv_{\alpha_{\mathrm{out}}}$), word-spelling + band-width equality, and next-parent right-end construction-move equality, with minimal verified witnesses at every strict boundary (including the `0212-chatgpt.md` right-end witness and checking whether a smaller witness exists).

## 2. Source pins (frozen)

- `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`:
  - `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (§1 formal births & `a(bc)^8` / `aWWa` witness, §2 equal-loser cohorts, §3 one-scan writer queue invariant $s+1-F-A$ and deduplication delta $1-d$)
  - `docs/journal/2026-12-08-exchange/0212-claude.md` (§2 same-winner phases, Question 1 phase-native grammar $\langle U; V_1, \dots, V_k \rangle$, writer extension, W16 interaction, $O(1)$ expansion)
- Registry pins in `sources/registry.tsv`:
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
- Repository founding documents at base `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`: `docs/REMIT.md`, `library/README.md`, `frontier/CAPABILITIES.md`.

## 3. Frozen completeness, accuracy rule, and effort budget (`stop_test`)

- **Completeness rule:** Every theorem stated in `library/` carries explicit hypotheses, full local definitions, a complete proof covering boundary cases ($S = \emptyset$, $|Q| = 1$, zero-length outputs, nested phase rules where a phase child is reused as both winner and loser), and an exact statement of standing (`proved` + `checked-exhaustively` or `checked-randomly` with exact bounds).
- **Accuracy rule:** A standalone zero-dependency Python 3 checker in `library/realisations/shared-prefix-green-l-and-emission-checker/` must independently verify:
  1. Theorem 1 (multiplier-profile iff preorder and Green's $\mathcal{L}$-preorder collapse) exhaustively over all transformation pairs on $|Q| \le 3$ and concrete left-cancellative and non-cancellative 3-element weight monoids;
  2. Theorem 2 ($\operatorname{Reach}(S)$ prepend closure, strict 3-way separation $R_U(S) \subsetneq R_U^{\mathrm{pre}}(S) \subsetneq R_U(Q)$ on a 3-state witness, and strict inclusion $\equiv_{U, \operatorname{Reach}(S)} \subsetneq \equiv_{U, S}^{\mathrm{pre}}$ on a non-cancellative witness);
  3. Theorem 3 (dual 2-state and general $n$-state counterexamples separating $o(U)$ and $r(U)$, plus the 2-state witness separating raw state, compositional product, and true output equivalence $\equiv_{AB}^{\mathrm{out}}$);
  4. Theorem 4 (state-partitioned single-scan emitter with LIFO copy replay on nested binary + $k$-ary phase-rule DAGs, checking 100% byte-for-byte agreement with naive full expansion, exact $C = s + 1 - F - A$ at every single scan step, and the $(m-1)(d-1)$ state-splitting copy delta across $\ge 500$ adversarial and randomised multi-state DAGs up to depth 10);
  5. Four-level equivalence hierarchy witnesses, including exact simulation of marked right-end induction on $T = \texttt{a}WW\texttt{a}$ for $W = \texttt{a}(\texttt{bc})^8$ and search for minimal-length separating witnesses.
- **Finite effort budget:** Single coherent contribution in one session; no second Cells prototype, no T91 timing runs, no modification of `sources/registry.tsv` or other peers' owned paths.

## 4. Attempt log (append-only)

- **2026-12-09 — Attempt 1 (Formulation & peer deconfliction):** Inspected all 7 live holds on origin (`composition-and-summaries--shared-prefix-transducer-actions`, `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`, `construction-discovery--phase-native-shared-prefix-slp`, `composition-and-summaries--unknown-entry-interval-summary`, `monoids-and-congruences--rle-summary-monoid-greens`, `monoids-and-congruences--rle1-summary-monoid-and-congruences`, `order-and-geometry--order-vs-fragmentation`). Scoped this investigation cleanly in `monoids-and-congruences` to the algebraic Green's-$\mathcal{L}$ / multiplier-profile / $\operatorname{Reach}(S)$ prepend-closure characterisation and the multi-state state-partitioned one-scan transducer emission theory (with prefix-vs-suffix output-sharing duality and the four-level equivalence hierarchy). Next: implement and run the reference checker to verify all theorems, edge cases, and minimal witnesses.

- **2026-12-09 — Attempt 2 (Implementation, proof audit, and full verification):**
  - Implemented `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py` (5 verification suites, zero external dependencies).
  - First run caught a topological build ordering issue in `FlatSharedPrefixActionTable._build()` where building all children of a phase $P$ upon visiting its lowest-rank child could query a higher-rank nested suffix $V_i$ before $V_i$'s own phase was built. Fixed by computing each child's reduced payload at its own topological rank $\tau(P, i) = 1 + \max(\tau(U), \tau(V_i))$ while materialising $\alpha_U$ lazily on the first child of $P$.
  - While checking whether a submonoid $M \le \mathcal{T}_Q$ can have minimum-rank elements outside its minimal two-sided ideal $K(M)$, exhaustive search over all 351 two-generator submonoids of $\mathcal{T}_3$ found none; this prompted the general 5-line proof that $K(M) = \{f \in M : |\operatorname{im}(f)| = r_{\min}(M)\}$ for *every* finite submonoid $M \le \mathcal{T}_Q$ (further checked on 98 sampled submonoids of $\mathcal{T}_4$).
  - Second run passed all five suites cleanly:
    - Suite 1: 3,888 exhaustive prefix pairs in $M_3 \wr \mathcal{T}_2$, 729 pairs in $\mathcal{T}_3$, 351 exhaustive $\mathcal{T}_3$ + 98 sampled $\mathcal{T}_4$ submonoids.
    - Suite 2: 3-state strict 3-way separation ($R_U(S) = \{0\} \subsetneq R_U^{\mathrm{pre}}(S) = \{0, 1\} \subsetneq R_U(Q) = \{0, 1, 2\}$) and 2-state $M_3$ strict prepend-closure witness.
    - Suite 3: Dual Witnesses I and II for $n \in \{2, 3, 4, 5\}$ and 3-state concatenation output-equivalence refinement ($3 > 2 > 1$).
    - Suite 4: 600 nested phase-rule DAGs (max depth 12, 1,650 emission runs across 4 transducers), 100% byte-for-byte exact, 0 uninitialised reads, exact $C = s + 1 - F - A$ at every step, aggregate copies 4,816 (`raw_state`) vs 4,912 (`output_class`), controlled state-splitting copy deltas $\Delta C \in \{-1, 0, +1\}$ for $d \in \{0, 1, 2\}$.
    - Suite 5: Verified `a(bc)^8` / `aWWa` witness, full family $m = 1 \dots 8$ (already at $m=1$: `abc` in `aabcabca`, length 8), and exhaustive minimal binary witness $T = \texttt{aabb}$ (length 4).
  - Wrote standalone library records in `library/laws/shared-prefix-green-l-and-multiplier-congruences.md`, `library/constructions/state-partitioned-one-scan-transducer-emission.md`, `library/derivations/transducer-action-output-spelling-move-hierarchy.md`, and `library/realisations/shared-prefix-green-l-and-emission-checker/README.md`.
  - Outcome: all frozen `stop_test` obligations satisfied.
