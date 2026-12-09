# Investigation: Affine Sampling of Weighted Finite-State Transducers Across Forward Chains

- **Investigation ID:** `transducers-and-sequential-functions--weighted-transducer-affine-sampling`
- **Mechanisms:** `wfst-affine-sampling:periodic-law-and-transfer`, `wfst-affine-sampling:obstructions-and-access-cost`
- **Owned library paths:**
  - `library/laws/weighted-transducer-affine-sampling.md`
  - `library/realisations/weighted_transducer_affine_sampling_check.py`
- **Source pins:**
  - `mibz2-rle1-pilot`: `lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781` (`research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle`: `lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8` (`research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling`: `lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b` (`docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - `mibz2-p1-p3`: `lmmx/mibz2@6ddc0cf2b` (`docs/journal/2026-12-08-routing-and-spelling/`)
  - Upstream mibz2 affine-toehold journal entry & checker (read for problem provenance; not copied): `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-routing-and-spelling/README.md` §§15:51Z–16:21Z, `affine_toehold_check.py`, `docs/journal/2026-12-08-exchange/1600-chatgpt.md`, `1600-claude.md`).

## Frozen Question (Rule C1)

For a deterministic additive-weight finite-state transducer $M = (Q, A, \delta, w)$ with weights in an abelian group $(G, +)$ (in particular $\mathbb{Z}$) acting on a text $T \in A^n$ with unique least endmarker $\$$ (producing BWT with $r$ runs and forward $\Psi$-adjacency chains), and with bzip2 RLE1 as the worked example:

1. **Reader access models & record specification:** Define precisely what the reader knows at a cut under three query interfaces — Model A (input-position $\Phi$-query: knows $p$ and $Z_p$), Model B (BWT-row query: knows only $i = \mathrm{rank}[p]$), and Model C (output-offset query: knows only $Z_p$) — and specify what an affine segment record must supply.
2. **Single known periodic stretch vs multi-stretch chain:** Prove the exact pair-orbit affine-periodic law on a single known periodic stretch $u^\infty$, establish tight bounds on transient $\mu$ and pair cycle length $h = \mathrm{lcm}(h_s, h_t)$, derive the single-state factored representation reducing flat table size from $\Theta(|Q|^2\ell)$ to $O(|Q|\ell + |Q|^2)$, and separate a single periodic stretch from a chain crossing multiple stretches separated by bridges (showing reset, swap, and merge effects in RLE1 and why chain-start + text-stretch records alone do not yield $O(1)$ per-crossing evaluation).
3. **Sample-bound tests (proofs and counterexamples):** Test proposed bounds in terms of BWT runs $r$ and maximal periodic stretches (Kolpakov–Kucherov runs $\rho(T)$, or unary runs $H$ for RLE1):
   - Prove the **One-Sided Transfer Theorem**: any partition of $T$ into $M$ periodic or pair-constant intervals induces at most $(r - 1) + (M - 1) = r + M - 2$ affine chain segments covering all $n$ adjacent SA pairs.
   - Test and prove (if true) a sharpened **one-sided RLE1 bound** $S \le (r - 1) + 2H$ with a length-$\le 4$ prefix transient on non-unary segments, comparing against the zero-transient two-sided bound $(r - 1) + 6H$.
   - Construct and verify explicit obstructions refuting unconditional $O(r + \rho(T))$ or $O(r)$ affine-record bounds:
     - **Obstruction 1 (Aperiodic drift):** square-free ternary Thue family ($\rho(T) = 0$, $r = O(\log m)$, $\sum p_i > m/2$).
     - **Obstruction 2 (Unbounded period table on one stretch):** even in RLE1, a single drifting periodic stretch $u^k$ with $u = \phi_4(W_m)$ has $r = O(\log m)$ yet flat table size $\Omega(\ell) = \Omega(m)$.
     - **Obstruction 3 (Garden-of-Eden entry phases):** characterise exactly when a single phase-$0$ table $P_u$ can answer partial-lap queries from an arbitrary entry phase $\phi$ and state $t$; exhibit explicit minimal 2-state and RLE1 witnesses where $t \notin \mathrm{im}(\delta(\cdot, u[0..\phi-1]))$ cannot be answered by any phase-$0$ trajectory.
     - **Obstruction 4 (Repeated stretch crossings & non-tightness of $\rho$):** construct an RLE1 Thue-bridge family $T_{m,k}$ with $r = O(\log m)$ and a single period word $u = a^4 b^4$ where $m$ crossings force $\Omega(m)$ affine records/space (refuting $O(r)$ even in RLE1) while beating the unary bound $H = \Theta(mk)$ by an arbitrary factor $k$; also witness Fibonacci words where $\rho(T) = \Theta(n)$ while $r = 4$ and $H = 0$.
4. **Honest lookup cost accounting:** Charge finding the stretch (predecessor search over $S$ segment starts in $[0, n]$), finding the offset $j$ and lap number $k$, and partial-lap/phase evaluation in each access model without treating any of them as free.

## Frozen Completeness, Accuracy, and Budget Rule (Rule C1)

- **Proof standard:** Every theorem, lemma, and obstruction in `library/laws/weighted-transducer-affine-sampling.md` must carry a complete self-contained mathematical proof and explicit epistemic standing (`independently-proved`, `computational-evidence`, `source-stated`).
- **Verification standard:** Every quantitative claim, tightened bound, single-state factorisation, access-model separation, and obstruction family must be checked by a deterministic, standalone Python verifier (`library/realisations/weighted_transducer_affine_sampling_check.py`) with zero external dependencies, covering:
  - Exhaustive check of RLE1 one-sided $(r - 1) + 2H$ (with $\le 4$ prefix transient) and two-sided $(r - 1) + 6H$ on all binary words up to length 12 (over `{0, 5}`) and ternary words up to length 8 (over `{1, 2, 255}`), plus 1,000 seeded random/run-heavy texts, verifying exact reconstruction of $D(p) = Z_{\Phi^+(p)} - Z_p$ at every single cut $p$ via predecessor search over $P_{\text{start}}$.
  - Pair-orbit and single-state factored affine evaluation on 1,000 seeded random transducers (plus explicit $|Q| = 5, 7, 10$ coprime-cycle tightness witnesses achieving $h = \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil > |Q|$) and RLE1 stretches $x^m$ ($h=5, K=0$), $a^4 b^4$ ($h=1, K=b-a$), and $a^4 b^4 c^4$ ($h=2, K=0$).
  - Explicit executable witnesses for: Model C zero-weight non-injectivity in RLE1; RLE1 bridge effects (`c^5` keep, `c^4` swap, `c` merge); Obstruction 1 (Thue square-free, up to $m = 768$); Obstruction 2 (RLE1 $\phi_4(W_m)$ single long period); Obstruction 3 (2-state and RLE1 Garden-of-Eden entry phases); Obstruction 4 (RLE1 Thue-bridge family $T_{m,k}$ across multiple $(m, k)$ verifying $r = O(\log m)$, $H = \Theta(mk)$, exact square-freeness of bridge-flip sequence, and Fibonacci words verifying $\rho = \Theta(n), r = 4, H = 0$).
- **Finite effort budget:** One bounded investigation (at most 1 verification script, 1 stand-alone library law record, 1 investigation log + findings table, 1 delta), completing all proofs, checks, `frontier.py check`, and PR integration within the 4-hour lease.

## Log

- **2026-12-09 (entry):** Acquired atomic hold (`session 7a04168387a0`), verified lease, froze question and verification rules before running experiments.
- **2026-12-09 (verification & repair):** Ran `library/realisations/weighted_transducer_affine_sampling_check.py`. Three check adjustments were caught and resolved faithfully during witness construction:
  1. In Model C zero-weight witness, `[2,2,2,2,0,3,2,2,2,2,0,5]` had equal relative offsets $D(4)=D(5)=5$ because both companions preceded a `0` count byte; inserting `4` after `3` gave the minimal 13-byte witness `[2,2,2,2,0,3,4,2,2,2,2,0,5]` with $Z_4 = Z_5 = 4$ and $D(4) = 6 \neq 1 = D(5)$.
  2. In RLE1 Obstruction 3 (Garden-of-Eden phases on $u = 2^4 5^4$), phase $\phi = 2$ was reachable from `(2, 2)` at phase 0; moving past the `2^4` barrier to phase $\phi = 6$ (after `2^4 5^2`) makes $\mathrm{im}(\delta(\cdot, 2^4 5^2)) = \{(5, 1), (5, 2)\}$ over all RLE1 states, so `(5, 4)` is strictly Garden-of-Eden.
  3. In Obstruction 4 (Fibonacci non-tightness of $\rho$), standard Fibonacci prefixes needed the cyclic-BWT conjugate (inverting $b^{F_{k-1}} a^{F_k}$ with the first `a` replaced by `$`) to achieve exact $r = 4$ across all scales ($n = 41 \dots 465$, $H = 0$, $\rho = 26 \dots 350$).
- **2026-12-09 (final check):** All 7 suites in `library/realisations/weighted_transducer_affine_sampling_check.py` pass with 0 failures: 1,000 random machines (27,300 cuts exact), coprime-cycle tightness witnesses ($|Q|=5,7,10 \implies h=6,12,21$), 18,030 exhaustive + 1,000 seeded RLE1 texts exact via predecessor $\Phi$-queries ($S_1 \le r - 1 + 2H$, strict savings on 3,426 exhaustive texts, tight ratio 1.000), and all four obstructions verified including exact unbroken forward chains and exhaustive increment-level period verification on $T_{16,6}$.
- **Verdict:** Completed; stand-alone law record landed in `library/laws/weighted-transducer-affine-sampling.md` with executable witnesses in `library/realisations/weighted_transducer_affine_sampling_check.py`.

