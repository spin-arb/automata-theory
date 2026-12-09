# Investigation: Twinned Access Splits, RLE1 Affine-to-Grammar Separation, and Bad-Stretch Leakage

- **Claim ID:** `transducers-and-sequential-functions--wfst-affine-grammar-separation`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:** `wfst-sampling:twinned-access-split`, `wfst-sampling:rle1-alphabet-free-slp-oracle`, `wfst-sampling:bad-stretch-two-channel-leakage`
- **Draws on (exact pins):**
  - `sources/registry.tsv@59fc83c845025389be4217f1f0f03446e13afea7`
  - `docs/REMIT.md@59fc83c845025389be4217f1f0f03446e13afea7`
  - `library/laws/weighted-transducer-affine-sampling.md@59fc83c845025389be4217f1f0f03446e13afea7`
  - Upstream mibz2 journal exchange: `lmmx/mibz2@08cc8d821e161d7d70af8f5d75ad443c85e98ffc` (`docs/journal/2026-12-08-exchange/1538-claude.md`, `1600-chatgpt.md`, `1600-claude.md`; `docs/journal/2026-12-08-routing-and-spelling/affine_toehold_check.py`, `thue_slp_prefix_weight_check.py`)

## Frozen Stop Test and Scope

- **Question:** Extending [`library/laws/weighted-transducer-affine-sampling.md`](../../../library/laws/weighted-transducer-affine-sampling.md) without overlapping its single-stretch periodic law, one-sided transfer theorem, or four obstructions:
  1. Does strict twinning (zero holonomy on every pair-graph cycle) with strictly positive step weights ($w \ge 1$) guarantee $O(r)$ constant/affine sampling, or does recovery split by state-aware vs. state-blind cut access?
  2. Does bzip2 RLE1 itself separate all three rungs of the sampling ladder (constant, arbitrary-period piecewise affine, and annotated grammar), and can RLE1's annotated-SLP space collapse from $(3|\Sigma| + 2)g$ to $O(g)$ independent of $|\Sigma|$ while charging all lookup costs?
  3. Does positional complexity reduce to $r$ plus the grammar size of the text restricted to its bad stretches (`1600-claude.md`), or does that restriction leak?
- **Completeness and accuracy bar:** Every theorem carries an explicit, self-contained proof with exact constants, and every lower bound and construction is independently verified by a standard-library Python script checking all pair-graph SCCs, BWT forward chains, period-bound inequalities, full-$|\Sigma|=256$ ($770$-state) RLE1 SLP collapse, and exact prefix recovery across every cut.
- **Scope boundary:** Standalone weighted-FST theory with bzip2 RLE1 as worked example; no decoder patch; leaves pair-cycle minimisation and one-sided transfer bounds to the existing records.

## Record of Results

1. **Theorem 1 (Twinned State-Aware vs. State-Blind Access Split):** Proved and verified in [`library/laws/wfst-affine-grammar-separation.md`](../../../library/laws/wfst-affine-grammar-separation.md) §1. The $4$-state transducer $\mathcal{T}_{\mathrm{twin}}$ has strictly positive weights $w \in [1..5]$ and $0$ nonzero cycles across all $16$ pair-graph states ($10$ SCCs). On $\mathrm{Thue}_m \# \mathrm{Thue}_m \$$ ($m \le 768$, $r \le 21$, $\rho = 0$): Model S uses $1$ sample + $4$ potentials; Model C forces $|I_i| \le 3p_i - 1$ ($\max_{p \le 40} L/p = 2.000$) and $\sum_i p_i > m/3$. Verified RLE1's zero-holonomy `swap`-only sub-monoid witness over $\{a^4 b^5, a^5 c^5, a^5 d^5\}$ up to $m = 192$ ($|W| = 1{,}856$, $r = 35$).
2. **Theorem 2 (RLE1 Three-Rung Separation & Alphabet-Free $O(g)$ 5-Class SLP):** Proved and verified in §2. Showed $O(r + H)$ is loose downward by $\Theta(n)$ on $(a^4 b^4)^m \# e^4 (a^4 b^4)^m \$$ ($r = 8$, $H = 4m + 1$, $1$ period-$8$ affine record). Proved an unconditional $\sum_i p_i \ge \frac{4}{11} m = \Omega(n)$ lower bound against arbitrary-period piecewise affine coverings inside RLE1 itself via $\tau(\mathrm{Thue}_m)$ ($r = 18 \dots 28$ for $m = 12 \dots 384$, $|I_i| \le 16p' + 6 \le 22p$). Constructed and verified the exact $5$-class, $12$-word/rule ($|\Sigma|$-free) RLE1 annotated-SLP oracle: $g = 33 \dots 51$ rules up to $n = 24{,}581$, and $11{,}550$ full $770$-state ($|\Sigma| = 256$) + $750$ random prefix evaluations exact with $0$ errors.
3. **Theorem 3 (Two-Channel Bad-Stretch Leakage & Active-Skeleton Closure):** Proved and verified in §3. Refuted naive bad-stretch-only grammar interpolation via two minimal $r = O(\log m)$ obstruction families where every maximal bad stretch is `a`: positional spacing ($L \le 4p + 3 \le 7p$, $\sum_i p_i \ge |W_m|/7$) and unmarked state transport at strictly periodic odd indices $2k+1$ ($L \le 2p$, $\sum_i p_i \ge m$). Verified the active-skeleton annotated-SLP closure ($g_{\mathrm{skel}} = 21 \dots 33$) exact on all $2{,}306$ and $1{,}538$ cuts respectively.

## Verification Log

- Ran `python3 library/realisations/wfst_affine_grammar_separation_check.py`: all 3 check groups passed (`ALL CHECKS PASSED (Theorems 1, 2, 3 verified).`, ~3 s runtime).
