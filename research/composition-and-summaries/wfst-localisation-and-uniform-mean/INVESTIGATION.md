# Investigation: Bad-Stretch Localisation, Uniform-Cycle-Mean Affine Collapse, and RLE1 Pair-Graph SCC Classification

- **Investigation ID:** `composition-and-summaries--wfst-localisation-and-uniform-mean`
- **Programme:** `composition-and-summaries`
- **Mechanisms:** `wfst-localisation:closed-walk-union-and-slp-bound`, `wfst-cohomology:uniform-cycle-mean-affine-criterion`
- **Owned paths:**
  - `research/composition-and-summaries/wfst-localisation-and-uniform-mean/`
  - `library/laws/wfst-localisation-and-uniform-mean.md`
  - `library/realisations/wfst_localisation_and_uniform_mean_check.py`
- **Draws on (provenance):**
  - `sources/registry.tsv@16b3266a59a7e5a920115bcfd2295afb428b6863`
  - `docs/REMIT.md@16b3266a59a7e5a920115bcfd2295afb428b6863`
  - Seed records in `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`:
    - `docs/journal/2026-12-08-exchange/1538-claude.md`
    - `docs/journal/2026-12-08-exchange/1600-chatgpt.md`
    - `docs/journal/2026-12-08-exchange/1600-claude.md`
    - `docs/journal/2026-12-08-exchange/1621-chatgpt.md`
    - `docs/journal/2026-12-08-exchange/1621-claude.md`
    - `docs/journal/2026-12-08-routing-and-spelling/affine_toehold_check.py`
    - `docs/journal/2026-12-08-routing-and-spelling/bad_stretch_check.py`
  - Seed RLE1 pilot `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/README.md`)
- **Distinctness from concurrent live investigations:**
  - `composition-and-summaries--unknown-entry-interval-summary` covers minimal unknown-entry interval summaries (two-counter form) and the pair-cycle test for bounded relative offset.
  - `transducers-and-sequential-functions--weighted-transducer-affine-sampling` covers the periodic-stretch affine law $D(\mu\ell + kh\ell + v) = D(\mu\ell) + kK + C(v)$, single-stretch vs multi-stretch periodic chains, $O(r + \text{periodic stretches})$ tests and Thue/Garden-of-Eden/slope-switching obstructions.
  - **This investigation** establishes the complementary multi-stretch localisation and cohomological theory beyond periodicity: (1) the closed-walk-union localisation theorem with exact sharp $\le P$ component and $\le P-1$ exception bounds and $O(Pr + |Q|g_B)$ single-state grammar evaluation; (2) the uniform-cycle-mean iff criterion, $O(|V|+|E|)$ linear-time certifying algorithm, and 3-rung cohomological classification on pair-graph SCCs (covering aperiodic affine collapse); (3) the 4-run Fibonacci separation proving that the exact same bad stretch collapses to $O(1)$ at Rung 1 yet forces $\Omega(\log m)$ RLSLP increment-grammar rules at Rung 2; and (4) the exact $2q+1$ SCC decomposition and cycle-mean spectrum $[-(x_{\max}-x_{\min})/8, +(x_{\max}-x_{\min})/8]$ of the minimal RLE1 length transducer, plus cyclic-seam and primary-row sensitivity.

## Bounded Question

For a deterministic additive-weight finite-state transducer $T = (Q, \Sigma, \delta, w)$ (with $\mathbb{Z}$-valued edge weights) acting along LF adjacency chains of a text $X_\$ = X\$$:

1. **Access models:** Precisely separate what a reader knows at a cut under Model A (single known stretch & local offset), Model B (known chain coordinate `(chain_id, j)`), and Model C (BWT row $i$ or text position $p$), and charge every lookup/navigation/state-localisation cost explicitly.
2. **Multi-stretch localisation (Theorem 1):** Prove that retaining the union $B(\pi)$ of closed subwalks containing a marked edge ($\Delta \neq 0$) equals the union of active vertex spans $[\mathrm{first}(v), \mathrm{last}(v))$, partitions into at most $P$ components with at most $P-1$ uncovered marked edges (both bounds simultaneously sharp on an explicit WFST + LF chain family), projects pairwise disjointly to text coordinates across all $\le r - 1$ chains, and gives exact reconstruction in $O(Pr + |Q| g_B)$ words (with $O(\log P)$ chain-level predecessor search in Model B).
3. **Uniform-cycle-mean affine criterion & 3-rung classification (Theorem 2):** Prove that a strongly connected component $C$ of the comparable-pair graph satisfies a global affine + vertex-potential law $\Delta(\pi) = \lambda j + h(v_j) - h(v_0)$ on **every** walk (periodic or aperiodic) iff every directed (equivalently simple) cycle has mean $\lambda$, iff $[\Delta] = \lambda[\mathbf{1}] \in H^1(C; \mathbb{R})$; prove the $O(|V_C| + |E_C|)$ linear-time certifying decision algorithm (returning either exact rational $(a, b, b\cdot h)$ or an explicit two-cycle discrepancy witness $(\gamma_0, \gamma_1)$); and prove the rooted-arborescence co-tree Birkhoff-sum normal form with at most $\beta_1(C) - 1$ active co-tree counts at Rung 2.
4. **Four-run Fibonacci separation (Theorem 3):** Prove that the doubled terminated Fibonacci family $T_k = V_k \# V_k \$$ has $r(T_k) = 4$ and modular SA for all $k \ge 5$, that any RLSLP containing a fourth-power-free factor $V$ needs $g^{\mathrm{RL}} \ge 1 + \log_5 |V| = \Omega(\log m)$, and that on the identical marked bad stretch $V_k$, a Rung-1 transducer collapses to $O(1)$ space and $O(1)$ Model-C BWT-row queries while a Rung-2 transducer forces $\Omega(\log m)$ RLSLP increment-grammar rules.
5. **RLE1 worked example (Theorem 4):** Prove that for every alphabet $\Sigma \subset \mathbb{Z}_{\ge 0}$ of size $q \ge 2$, the off-diagonal pair graph of the minimal $(3q+2)$-state RLE1 length transducer has exactly $2q+1$ nontrivial SCCs: $2q$ isolated unary Rung-0 5-cycles (phase $\pm 2 \bmod 5$) and one central Rung-2 SCC $C_{\mathrm{cen}}$ of $|V| = 8q+2$, $|E| = 2q^2+8q$, $\beta_1 = 2q^2 - 1$, and exact extreme cycle-mean spectrum $\mu_{\max} = -\mu_{\min} = (x_{\max} - x_{\min})/8$ (proved via an explicit closed-form potential certificate); prove that internal runs of length $1, 2, 3$ unconditionally synchronise every pair so localisation reduces to $H$ long homopolymers; and prove the exact cyclic-to-linear seam correction formula plus primary-row rotation witness.

## Frozen Stop Test & Completeness Rule (C1)

This investigation is complete when ALL of the following hold, without relaxing any criterion:

1. Every theorem (Theorems 1–4) has a complete, self-contained mathematical proof in `library/laws/wfst-localisation-and-uniform-mean.md` with explicit hypotheses, access-model accounting, epistemic standing tags, and source pins.
2. The standalone executable checker `library/realisations/wfst_localisation_and_uniform_mean_check.py` (Python 3.10+, standard library only) executes deterministically in under 60 seconds and passes ALL 7 frozen verification suites with zero failures:
   - **Suite 1 (Closed-walk-union exhaustive & sharpness):** Exhaustive check of the vertex-span identity, $|\mathcal{C}| \le |V_{\mathrm{vis}}|$, $|U| \le |V_{\mathrm{vis}}| - 1$, and vertex-cut property across all $n \in \{0, \dots, 6\}$ on 3-vertex walks and binary mark patterns ($167{,}961$ paths), PLUS verification of the simultaneous sharpness WFST+LF-chain family achieving $|\mathcal{C}| = P$ and $|U| = P - 1$ for $P = 1, \dots, 12$.
   - **Suite 2 (Multi-stretch LF-chain localisation & SLP reconstruction):** Exact reconstruction of all relative offsets along all LF chains using the single-state annotated SLP on 1,000 seeded random WFST traces AND 200 full-text multi-chain BWT/SA/LF instances (verifying pairwise disjointness of lower-SA text projections, chain count $= r - 1$, edge count $= n + 1 - r$, and exact $O(Pr + |Q|g_B)$ reconstruction).
   - **Suite 3 (Linear-time certifying uniform-cycle-mean test & 3-rung classification):** Cross-check our $O(|V| + |E|)$ certifying algorithm against Karp's $O(|V||E|)$ exact min/max cycle-mean oracle on 500 random strongly connected weighted digraphs (covering Rung 0, Rung 1, and Rung 2), verifying exact integer potential certificates for Rung 0/1, exact two-cycle slope discrepancies for Rung 2, AND exact rooted-arborescence Birkhoff-sum reconstruction with $\le \beta_1 - 1$ active co-tree terms on random walks of length up to 100.
   - **Suite 4 (Four-run Fibonacci Rung-1 vs Rung-2 separation):** Independent suffix sorting of $T_k = V_k \# V_k \$$ for $(u, v) \in \{(3,5), (8,13), (21,34), (89,144), (233,377)\}$ ($|V_k|$ up to $609$), verifying fourth-power-freeness of $V_k$, exact $r(T_k) = 4$, exact closed-form modular SA, exact Rung-1 $O(1)$ Model-C BWT-row offset evaluation, and exact Rung-2 increment spelling $c(V_k)$ matching $V_k$ up to terminal relabelling.
   - **Suite 5 (RLE1 pair-graph SCC decomposition & exact cycle-mean spectrum):** Verify across alphabets of sizes $q = 2, 3, 4, 5$ (including $\{0,1\}$, $\{0,2\}$, $\{2,5\}$, $\{0,1,2\}$, $\{2,5,9\}$, $\{0,1,255\}$, $\{3,7,11,19\}$, $\{0,4,9,17,255\}$) that the off-diagonal pair graph has exact SCC count $2q+1$, $2q$ unary Rung-0 5-cycles, one central Rung-2 SCC with $|V| = 8q+2$, $|E| = 2q^2+8q$, $\beta_1 = 2q^2-1$, exact Karp cycle-mean spectrum $\pm (x_{\max}-x_{\min})/8$, AND direct edge-by-edge verification of the closed-form potential certificate on all $2q^2+8q$ edges.
   - **Suite 6 (RLE1 short-run synchronisation & multi-chain physical-cut transfer):** Exhaustively check that every internal run $a x^L b$ ($1 \le L \le 3$, $a \neq x \neq b$) synchronises all $(3q+2)^2$ entering state pairs on $b$ (for $q = 2, 3, 4$), and verify the $r - 1 + 6H$ segment bound and exact offset reconstruction on exhaustive binary/ternary texts plus seeded long-run texts.
   - **Suite 7 (Cyclic-seam correction & primary-row sensitivity):** Exhaustive verification of the cyclic-to-linear homopolymer correction formula on all $4{,}094$ binary words of length $1 \le n \le 11$ (plus ternary sample), and verification of the rotation pair $(2^5, 9, 17)$ vs $(2^4, 9, 17, 2)$ sharing $(r, H_{\mathrm{cyc}}, H_{\mathrm{lin}}) = (3, 1, 1)$ with raw weighted BWT runs $4$ vs $3$.
3. `frontier.py check` passes cleanly, `report.txt` and `findings.tsv` are committed in the investigation directory, a concise delta is added in `frontier/deltas/`, commits use `Louis Maddox <louismmx@gmail.com>` with no AI attribution, and the PR passes exact-head merge gates and is integrated with hold released.

## Finite Effort Budget

- Single coherent contribution in one session (~1–2 hours wall time); no decoder edits, no external downloads, standard-library Python only.
- If any theorem statement fails computational verification, record the counterexample/correction explicitly in the append-only log below before repairing.

## Append-Only Investigation Log

- **2026-12-09T02:38Z:** Acquired atomic hold `composition-and-summaries--wfst-localisation-and-uniform-mean` (session `994083b56286`) at `origin/master` `16b3266a59a7e5a920115bcfd2295afb428b6863`. Froze stop test and 7 verification suites above before implementing the checker or drafting library records.
- **2026-12-09T02:44Z:** Implemented all 7 frozen verification suites in `library/realisations/wfst_localisation_and_uniform_mean_check.py` and executed them deterministically (`report.txt`): ALL 7 SUITES PASSED in 3.21 s with zero failures and zero relaxations of the frozen stop test. Completed standalone library record `library/laws/wfst-localisation-and-uniform-mean.md` (Theorems 1–4 with full proofs, access-model separation table, and worked RLE1 classification) and populated `findings.tsv`.
