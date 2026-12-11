# Investigation: Affine-Slope Spectrum, Exact Pair-Orbit Multipliers, and Optimal Period-Capped Affine Covers for Weighted FSTs

- **Investigation ID:** `transducers-and-sequential-functions--wfst-affine-slope-spectrum-and-covers`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `wfst-affine-spectrum:exact-drift-slopes-and-orbit-multipliers`
  - `wfst-affine-covers:optimal-partition-and-rle1-period-hierarchy`
- **Base commit:** `3db3af159eba169653ac0c216ec282725454514d`
- **Owned paths:**
  - `research/transducers-and-sequential-functions/wfst-affine-slope-spectrum-and-covers/`
  - `library/laws/wfst-affine-slope-spectrum-and-covers.md`
  - `library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`

## Frozen Plan (before substantive work)

### Bounded Question
For deterministic additive-weight finite-state transducers $M = (Q, A, \delta, w)$ over $(\mathbb{Z}, +)$ acting on BWT forward adjacency chains (with bzip2 RLE1 as the worked example), resolve four complementary open questions left beyond the single-stretch affine-periodic law and one-sided transfer bound of [`library/laws/weighted-transducer-affine-sampling.md`](../../../library/laws/weighted-transducer-affine-sampling.md):

1. **Exact pair-orbit multipliers and period-table separation:** What is the exact tight closed form of $h_{\max}(n) = \max_{s,t,f} \operatorname{lcm}(h_s, h_t)$ for every $|Q| = n \ge 1$ (sharpening the parity gap at $n \equiv 0, 2 \pmod 4$), how does it separate from the global shared-table period $H_{\max}(n) = g(n)$ (Landau's function) and single-state $O(n\ell)$ factoring, and what exact orbit collapse $(\mu_{\max}, h_{\max})$ holds for bzip2 RLE1 for all $q \ge 2$?
2. **Exact achievable drift-slope spectrum $\Lambda(M)$:** What is the exact set of per-byte affine drift slopes $\lambda(s, t; u) = K(s, t; u) / (h|u|)$ realised across all comparable pairs and periodic words $u \in A^+$? Prove the general SCC Rational-Interval Realisability Theorem (including disconnected-SCC spectrum gaps) and determine the exact SCC decomposition, extremal drift $\lambda_{\max}(\mathrm{RLE1}_q)$, unique extremal cycle, and exact rational slope spectrum $\Lambda(\mathrm{RLE1}_q)$ for every $q \ge 2$.
3. **Exact optimal affine-cover algorithms and period-cap hierarchy:** Along a forward chain of $m$ relative increments with period cap $P$, what are the exact time/space complexities of minimising (a) affine segment count $S^*_{\le P}$ and (b) total space $\sum (c_0 + c_1 p_i)$ or truncated-table space $\sum (c_0 + c_1 \min(p_i, L_i))$? Does greedy longest-extension remain optimal under table-space weighting or shared-dictionary amortisation? Does any finite period cap $P$ suffice for bzip2 RLE1?
4. **Cut-knowledge and multi-stretch access-cost accounting:** Explicitly charge stretch lookup, lap number, period-table indirection, and optimal-cover vs. one-sided-transfer ($r - 1 + 2H$) trade-offs across reader access models (input position $p$, BWT row $i$, output offset $Z_p$).

### Hypotheses
- **H1:** $h_{\max}(n)$ equals $n$ for $n \in \{1,2,3,4,6\}$, $(n^2-1)/4$ for odd $n \ge 5$, $n^2/4 - 1$ for $n \ge 8, n \equiv 0 \pmod 4$, and $n^2/4 - 4$ for $n \ge 10, n \equiv 2 \pmod 4$; global common period $H_{\max}(n) = g(n)$ grows super-polynomially; in RLE1 ($|Q| = 4q+1$), unary words satisfy $\mu \le 1, h \in \{1, 5\}$ and non-unary words satisfy $\mu + h \le 3$ (specifically $(\mu, h) \in \{(0,1), (1,1), (1,2), (2,1)\}$, never $(2,2)$).
- **H2:** For any WFST $M$, $\Lambda(M) = \bigcup_{\mathcal{C}} ([\lambda_{\min}(\mathcal{C}), \lambda_{\max}(\mathcal{C})] \cap \mathbb{Q})$ over nontrivial SCCs $\mathcal{C}$ of $G_P(M)$ (allowing isolated gaps when SCCs are disconnected). For $\mathrm{RLE1}_q$ ($q \ge 2$), the length pair graph has exactly $2q + 2$ nontrivial SCCs (one diagonal SCC of size $3q+2$, one giant phase-$\pm 1$ SCC of size $8q+2$, and $2q$ isolated phase-$\pm 2$ unary 5-cycles), exact extremal slope $\lambda_{\max} = (q-1)/8$ uniquely achieved by $(q-1)^4 0^4$, and exact spectrum $[-(q-1)/8, +(q-1)/8] \cap \mathbb{Q}$.
- **H3:** Under fixed period cap $P$, left-to-right greedy computes exact minimum segment count $S^*_{\le P}$ in $O(mP)$ time, fails strictly under table-space cost $c_0 + c_1 p_i$ (and truncated cost $c_0 + c_1 \min(p_i, L_i)$), while exact DP computes minimum space in $O(mP)$ time and $O(m+P)$ working space using monotonicity of prefix optima (plus one sliding-min deque for truncated cost). Inside RLE1, for every cap $P \ge 5$ there is an explicit BWT chain family $T_{t,k}$ ($8t > P$) with $r(T_{t,k}) = O(\log t)$ invariant in $k$, $S^*_{\le 8t} = 1$, and $S^*_{\le P} > 8tk/(8t+P) > k/2 = \Omega(k)$ (and unbounded $k$-fold separation between $S^*_{\le 5}$ and $S^*_{\le 8}$ on $(2^4 5^4)^k$).
- **H4:** Optimal covers strictly improve segment count over the one-sided $r - 1 + 2H$ bound on multi-byte periodic stretches while still requiring predecessor lookup $T_{\text{pred}}(S, n)$ in Model A, SA access in Model B, and failing non-injectivity on zero count bytes in Model C.

### Source Pins
- `sources/registry.tsv@3db3af159eba169653ac0c216ec282725454514d`:
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b`)
- Upstream mibz2 exchange context on RLE1 holonomy and affine toeholds: `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610` (`docs/journal/2026-12-08-exchange/1538-claude.md`, `1600-chatgpt.md`, `1600-claude.md`, `1621-chatgpt.md`).
- Merged sibling record drawn on: `library/laws/weighted-transducer-affine-sampling.md@3db3af159eba169653ac0c216ec282725454514d`.

### Finite Effort Budget and Checking Obligations
- Single bounded investigation: one standalone law record (`library/laws/wfst-affine-slope-spectrum-and-covers.md`), one standard-library executable checker (`library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`) running in under 15 seconds, one append-only `findings.tsv`, and one delta.
- Frozen verification criteria:
  1. Exhaustive check of $h_{\max}(n)$ and $H_{\max}(n) = g(n)$ for $1 \le n \le 60$; exhaustive check of RLE1 $(\mu, h)$ on all words of length $\le 10$ ($q=2$, 2,046 words) and $\le 7$ ($q=3$, 3,279 words), plus explicit tight witnesses for $(1,5), (1,1), (1,2), (2,1)$.
  2. Exact Karp maximum cycle mean and Tarjan SCC classification on $G_P(\mathrm{RLE1}_q)$ for $q = 2, 3, 4, 5$; constructive rational-slope verification across 60+ rational targets in $[-(q-1)/8, +(q-1)/8]$ (including $q = 256$) AND on actual finite-text BWT forward chains; explicit disconnected-SCC gap transducer witness; disjoint-cycle bridge construction witness.
  3. Exact $O(mP)$ greedy and DP cover verification against brute-force $O(m^2 P)$ DP on 500 random trials (both fixed-table and truncated-table costs); minimal greedy-failure witness; shared-dictionary $\Omega(m)$ separation witness; explicit RLE1 period-cap hierarchy witness $T_{t,k}$ for $P = 5, 8, 16, 24$ with verified BWT chain extraction, exact $r$, $S^*_{\le P}$, $S^*_{\le 8t} = 1$, and exact offset reconstruction at every cut; exhaustive comparison of $S^*_{\le 5}, S^*_{\le 8}$ against one-sided $r - 1 + 2H$ over binary ($q = 2$, lengths $1 \dots 10$) and ternary ($q = 3$, lengths $1 \dots 7$) texts.
  4. Zero errors/warnings from `frontier.py check`, full verification of exact-head CI before merge.

## Execution Summary and Outcomes

All four hypotheses (H1–H4) were proved independently and verified computationally by [`library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`](../../../library/realisations/wfst_affine_slope_spectrum_and_covers_check.py) (all 6 suites passed in 2.44 s; full output archived in [`report.txt`](report.txt)).

- **Record landed:** [`library/laws/wfst-affine-slope-spectrum-and-covers.md`](../../../library/laws/wfst-affine-slope-spectrum-and-covers.md)
- **Executable verifier:** [`library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`](../../../library/realisations/wfst_affine_slope_spectrum_and_covers_check.py)
- **Circulated findings:** [`findings.tsv`](findings.tsv)
- **Key refinements discovered during checking:**
  1. Exact $h_{\max}(n)$ strictly tightens $\lfloor n/2\rfloor \lceil n/2\rceil$ at every even $n \ge 6$ ($n$ at $n=6$, $n^2/4 - 1$ for $n \equiv 0 \pmod 4$, $n^2/4 - 4$ for $n \equiv 2 \pmod 4, n \ge 10$); Landau's $g(40) = 27{,}720$ (partition $8+9+5+7+11$) vs. $h_{\max}(40) = 399$.
  2. In bzip2 RLE1, the non-unary orbit collapse satisfies the sharp sum bound $\mu + h \le 3$ (excluding $(2, 2)$ completely), and the shortest non-unary swap word achieving $h = 2$ has exact length $9$ ($0^4 1^5$).
  3. On $G_P(\mathrm{RLE1}_{\text{len}, q})$, all $2q$ phase-difference-$\pm 2$ unary 5-cycles form isolated SCCs of slope $0$, leaving a single giant phase-difference-$\pm 1$ SCC of size $8q + 2$ whose unique critical extremal cycle is $(q - 1)^4 0^4$ with exact slope $\pm (q - 1)/8$.
  4. Prefix-closure monotonicity of $\mathrm{dp}[j]$ eliminates per-period deques for fixed-table space-optimal DP ($O(mP)$ time, $O(m + P)$ space), and a single shared sliding-window deque extends exact $O(mP)$ complexity to honest truncated-table space $c_0 + c_1 \min(p, L)$.
