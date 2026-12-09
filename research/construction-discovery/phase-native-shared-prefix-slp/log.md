# Investigation Log: Phase-Native Shared-Prefix Straight-Line Programs and Right-End Induction Width Obstructions

- **Investigation ID:** `construction-discovery--phase-native-shared-prefix-slp`
- **Programme:** `construction-discovery`
- **Started (UTC):** 2026-12-09
- **Session:** `667e95f3bbf7`
- **Checkpoint branch:** `work/phase-native-shared-prefix-slp`
- **Base commit:** `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`

## 1. Bounded Question

Formalise $n$-ary shared-prefix (phase-native) straight-line programs $\langle U; V_1, \dots, V_k \rangle$ arising from same-winner phases of right-end induction on interval exchanges / BWT permutations, and settle the exact algebraic, algorithmic, and combinatorial questions raised in the 02:12 exchange pair (`lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`), disjoint from the single-phase child-payload minimization investigation (`composition-and-summaries--shared-prefix-transducer-actions`) and its companion obstructions (`transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`):

1. **Single reverse-scan ownership & copy balance:** Does the first-encounter reverse-scan ownership writer extend exactly to $n$-ary phase-SLPs? What is the exact queue balance invariant $Q$, is $Q \le s$ tight, what is the exact multiplicity copy-delta for merging $m$ identical definitions of non-terminal arity $d$, why does consecutive-operand/last-use ownership fail, and what is the exact in-place storage-capacity separation between binary SLPs and phase-SLPs?
2. **$L$-threshold inlining ($W_L$) composition:** How does an $n$-ary phase rule compose with inline word storage up to length $L$, and what happens to deferred copies of $U$ across the three regimes $|U| < L$, $|U| = L$, and $|U| > L$?
3. **Nesting & $O(1)$ dispatch dichotomy:** When a phase child $(p, i) = U \cdot V_i$ becomes a child (prefix or loser) of a later phase rule, does string expansion still admit $O(1)$ dispatch per virtual child, and what happens for random-access weighted-transducer evaluation without child summary materialization?
4. **Right-end induction invariants & phase-length detection:** Prove in a standalone IET/combinatorics-on-words setting (a) unique formal births across all three cut cases (including non-rebirth of dead words), (b) twin-birth contiguity and immediate-left-adjacency in lexicographic/image order, and (c) whether right-end induction preserves any monotone structure on phase loser widths that would allow $O(1)$ phase-length detection without inspecting all $k$ loser widths.

## 2. Source Pins and Provenance

- `docs/REMIT.md@d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- `sources/registry.tsv@d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (citing `mibz2-routing-spelling`, `mibz2-fibre-evaluation`, `word-algebra-equal-past`)
- Motivating exchange notes (read-only provenance, not copied): `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, paths `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `docs/journal/2026-12-08-exchange/0212-claude.md`.
- Live companion investigation (drawn on for provenance only, strict path/mechanism disjointness): `composition-and-summaries--shared-prefix-transducer-actions`.

## 3. Hypotheses Frozen Before Verification

- **H1 (Reverse-scan invariant & tightness):** On any reachable phase-SLP with root $r \notin \mathcal{A}$, first-encounter reverse-scan ownership satisfies $Q = s + 1 - F - A \le s$ at every expansion step $s$ (tightly achieved with $Q = s$ by the squaring chain $x_t = x_{t-1} \cdot x_{t-1}$), every deferred copy is strictly non-overlapping, and LIFO replay reproduces $\operatorname{val}(r)$ identically.
- **H2 (Multiplicity copy-delta & storage obstruction):** Merging $m \ge 2$ identical single-use definitions with $d \in \{0, 1, 2\}$ non-terminal operands changes total deferred copies by exactly $(m - 1)(1 - d)$. Expanding a single phase of $k$ reached children can emit up to $2k$ local deferred copies (failing per-phase queuing by $\Theta(k)$), and while $Q \le s_{\text{children}}$ holds globally, in-place queuing inside single-operand child slots fails whenever command width exceeds child-slot width.
- **H3 ($L$-threshold trichotomy):** For inline threshold $L \ge 1$: (i) $|U| < L$ splits phase $p$ into inline leaves ($|U|+|V_i| \le L$) and a trimmed phase rule whose prefix $U \in \mathcal{A}$ generates $0$ deferred copies; (ii) $|U| = L$ yields $I_{\text{short}} = \emptyset$ and still $0$ deferred copies of $U$; (iii) $|U| > L$ yields $I_{\text{short}} = \emptyset$ and $\ge m_p - 1$ deferred copies of $U$ for $m_p$ reached children.
- **H4 ($O(1)$ dispatch dichotomy):** Reverse-scan string expansion achieves strict $O(1)$ dispatch per reached phase child (with 1 ownership slot per child), independent of nesting depth, whereas random-access weighted-transducer evaluation on unmaterialized nested phase chains of depth $d$ incurs an $\Omega(d)$ lower bound even for a 2-state parity transducer.
- **H5 (Right-end induction laws & phase-width obstruction):** Formal births are globally unique via injectivity of elementary Nielsen/Rauzy–Veech morphisms $\sigma_t : \mathcal{L}_{t+1}^* \hookrightarrow \mathcal{L}_t^*$; live twins form a contiguous image-order block with every new birth strictly at its left extreme (immediate successor is an old twin whenever one exists); and **every** positive integer sequence $(w_1, \dots, w_k)$ is realised as the exact loser-width sequence of a single same-winner phase of an explicit BWT word over a fixed 5-symbol alphabet `{$ , a, b, c, d}`, yielding an $\Omega(k)$ width-inspection lower bound without auxiliary prefix-sum structures.

## 4. Frozen Completeness, Accuracy Rule, and Finite Budget

- **Proof obligation:** Every theorem, corollary, and obstruction in `library/` must carry a complete, self-contained mathematical proof with explicit hypotheses and edge cases (empty/trivial root, tie cuts, $|U| = L$ boundary, self-pairing $x = y \cdot y$).
- **Checking obligation:** Ship a self-contained stdlib-only Python 3 checker (`library/realisations/phase-slp-checker/check_phase_slp.py`) that verifies:
  1. Exhaustive small phase-SLPs + $\ge 2{,}000$ randomized phase-SLPs across varying $k_p$ and $L$ for H1–H3, plus all minimal witnesses ($k = 2$ last-use failure, squaring chain $Q = s$, $2k$ single-phase burst, $(m-1)(1-d)$ merge law).
  2. H4: $O(1)$ expansion dispatch up to nesting depth $d = 50$ and sensitivity of every level $1 \le t \le d$ in the depth-$d$ 2-state parity transducer chain for $d \in \{1, \dots, 20\}$.
  3. H5 (births & twins): exhaustive check over all binary words of length $2 \dots 10$ (2,044 words), all ternary words of length $2 \dots 7$ (3,276 words), and 500 random words over alphabets of size $2 \dots 5$ of length $10 \dots 40$ — requiring 0 formal duplicate births and 0 twin-adjacency / contiguity violations.
  4. H5 (universal phase-width realisability): explicit BWT + LF-IET + right-end induction verification on a broad battery of arbitrary non-monotone sequences $(w_1, \dots, w_k)$ (lengths $k = 1 \dots 12$, oscillating, prime/Fibonacci/random widths, and adversarial pairs differing at every single index $t \in \{1, \dots, k\}$).
- **Acceptance rule:** Zero assertion failures across all exhaustive and randomized tests; `frontier.py check` passes cleanly; all commits and PR metadata clean of AI attribution.
- **Finite effort budget:** Single coherent contribution in one session; stop and hand off if any theorem requires unforeseen external infrastructure or unresolved discrepancy.

## 5. Attempt Log (Append-Only)

- **Attempt 1 (2026-12-09):** Formalising definitions, implementing the exhaustive Python reference checker `library/realisations/phase-slp-checker/check_phase_slp.py` first to validate every algebraic law, boundary case, and explicit BWT construction before finalising the library records.

- **Attempt 1 Outcome (2026-12-09):** All five hypotheses H1–H5 proved and computationally verified via `library/realisations/phase-slp-checker/check_phase_slp.py` with zero failures.
  - **Discovery during Attempt 1:** In proving H5's adversarial fixed-$W$ lower-bound construction, an initial draft separating $b$-preceded and $a$-preceded $d$-rotations by block position alone suffered a tie when a single block $i$ contained both types (`b_quota` splitting a block). Appending one letter (`adb a^j bb` for $a$-preceded vs `abdb a^j b` for $b$-preceded, with separator `ab a^j bc`) yields strict lexicographic separation `b a^j b a < b a^j b b < b a^j b c` (preserving one contiguous $d$-run of width $w_i$ in L) AND `d b a^j b a < d b a^j b b` (sorting all $b$-preceded $d$-rotations strictly left of all $a$-preceded ones in F). This strengthened H5 from $W = M + 1$ to **universal $(W; w_1, \dots, w_k)$ realisability** for every $W \ge 1$ and every $(w_1, \dots, w_k) \in \mathbb{Z}_{\ge 1}^k$ over the fixed 5-symbol alphabet `{$ , a, b, c, d}`.
  - **Verification totals:**
    - Law 1 tightness: squaring chain $n \in \{2, 3, 5, 10\}$, exact $Q/s = 1.0$, $Q_{\text{total}} = n - 1$.
    - Law 1 obstruction: minimal $k = 2$ non-consecutive left-reference witness (`abcdabcabd`) breaks consecutive-operand ownership and passes first-encounter scan.
    - Law 2 copy delta: $\Delta Q = (m - 1)(1 - d)$ across all $m \in \{2, \dots, 6\}$, $d \in \{0, 1, 2\}$.
    - Law 3 storage: single-phase $2k$ local copy burst for $k \in \{1, 2, 3, 5, 8\}$; global $Q \le s$ holds.
    - Law 4 $L$-inlining: all three regimes ($|U| < L$, $|U| = L$, $|U| > L$) verified at $L = 6$.
    - Random stress: 2,000 random phase-SLPs (6,126 virtual expansions), 0 failures.
    - Law 5 dispatch: depth-50 $O(1)$ reverse-scan dispatch (`dispatch_ops == s_total`) vs depth-$d$ ($d = 1 \dots 20$) 2-state parity sensitivity at every level $t$ and every entering state $q \in \{0, 1\}$.
    - Derivations 1–2: 5,820 sentinel words (all binary len $2 \dots 10$, all ternary len $2 \dots 7$, 500 random len $10 \dots 40$), 50,233 formal births (0 duplicates), 2,636 live-twin births (100% left-adjacent and contiguous).
    - Derivation 3: 339 explicit 5-symbol BWT constructions across all regimes ($W < M$, $W = M$, $W = M + 1$, $W > M + 1$) plus full fixed-$W$ adversarial families ($k = 6, 10$).
  - **Records created:**
    - `library/structures/phase-native-shared-prefix-slp.md`
    - `library/laws/phase-slp-reverse-scan-and-inlining-laws.md`
    - `library/derivations/right-end-induction-births-and-phase-widths.md`
    - `library/realisations/phase-slp-checker/README.md`
    - `library/realisations/phase-slp-checker/check_phase_slp.py`
