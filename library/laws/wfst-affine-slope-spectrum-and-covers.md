# Drift-Slope Spectra, Exact Pair-Orbit Multipliers, and Optimal Period-Capped Affine Covers for Weighted FSTs

- **id:** `wfst-affine-slope-spectrum-and-covers`
- **kind:** `law` (theorems, exact classifications, optimal algorithms, and checked obstructions)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$ ($n = |Q| \ge 1$), finite alphabet $A$, transition function $\delta : Q \times A \to Q$, initial state $q_0 \in Q$, and integer step weight $w : Q \times A \to \mathbb{Z}$, extended additively to $A^*$.
  - $P \subseteq Q \times Q$: set of reachable comparable state pairs $(s, t)$ ($q_0 \leadsto s$, $q_0 \leadsto t$, and either $s \leadsto t$ or $t \leadsto s$); $G_P(M)$: synchronous comparable-pair graph with edges $(s, t) \xrightarrow{a} (\delta(s, a), \delta(t, a))$ carrying relative weight $\Delta(s, t; a) = w(t, a) - w(s, a)$.
  - $f_u(q) = \delta(q, u)$ for $u \in A^\ell$ ($\ell \ge 1$): one-lap state map, with single-state preperiod $\mu_q \ge 0$, cycle length $h_q \ge 1$, pair preperiod $\mu(s, t) = \max(\mu_s, \mu_t)$, pair cycle multiplier $h(s, t) = \operatorname{lcm}(h_s, h_t)$, and global common period $H(u) = \operatorname{lcm}_{q \in Q} h_q$.
  - $\lambda(s, t; u) = K(s, t; u) / (h(s, t)\ell) \in \mathbb{Q}$: exact per-byte asymptotic drift slope on periodic stretch $u^\infty$; $\Lambda(M) \subseteq \mathbb{Q}$: set of all drift slopes realised over $(s, t) \in P$ and $u \in A^+$.
  - $g(n) = \max\{\operatorname{lcm}(c_1, \dots, c_k) : \sum c_i \le n\}$: Landau's function.
  - $\Delta[0 \dots m - 1] \in \mathbb{Z}^m$: relative-offset increment sequence along a BWT forward adjacency chain of $m$ edges (where $D(j) = Z_{q_0 + j} - Z_{p_0 + j}$ and $\Delta[j] = D(j + 1) - D(j)$).
  - $S^*_{\le P}(\Delta)$: exact minimum number of zero-transient $p$-periodic affine segments ($1 \le p \le P$) covering $\Delta$.
  - $\mathrm{RLE1}_q$: bzip2 run-length-1 transducer over $\{0, \dots, q - 1\}$ ($q \ge 2$) with byte-state automaton $Q_{\text{byte}}$ ($4q + 1$ states: $S$, $(c, 1..3)$, $P(c)$) and length-minimal automaton $Q_{\text{len}}$ ($3q + 2$ states: $S$, $(c, 1..3)$, $P$); $H(T)$: count of maximal unary runs $x^m$ ($m \ge 4$) in $T$; $r(T)$: BWT run count of $T\$$.
- **standing:** `independently-proved` (all theorems, algorithms, and obstructions below), with `computational-evidence` from [`library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`](../realisations/wfst_affine_slope_spectrum_and_covers_check.py) (all 6 suites passed in 2.44 s); upstream RLE1 holonomy and affine-toehold framing `source-stated` in the pinned mibz2 records and sibling record [`library/laws/weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md).
- **statement:** Four sharp structural and algorithmic laws govern affine sampling beyond the single-stretch periodic law and one-sided transfer bound:
  1. **Exact pair-orbit multipliers, Landau separation, and RLE1 collapse (Theorem 1):** For every $n = |Q| \ge 1$, the sharp maximum pair-cycle multiplier is $h_{\max}(n) = n$ for $n \in \{1, 2, 3, 4, 6\}$, $(n^2 - 1)/4$ for odd $n \ge 5$, $n^2/4 - 1$ for $n \ge 8, n \equiv 0 \pmod 4$, and $n^2/4 - 4$ for $n \ge 10, n \equiv 2 \pmod 4$ (strictly tightening $\lfloor n/2 \rfloor \lceil n/2 \rceil$ at all even $n \ge 6$), whereas the global common period across all entering pairs reaches Landau's function $H_{\max}(n) = g(n) = \exp((1 + o(1))\sqrt{n \ln n})$ — a super-polynomial separation against $O(n\ell)$ single-state factoring. In bzip2 $\mathrm{RLE1}_q$ ($|Q| = 4q + 1$), despite $h_{\max}(1025) = 262{,}656$ for general 1,025-state machines, every unary period satisfies $\mu \le 1, h \in \{1, 5\}$ and every non-unary period satisfies $\mu + h \le 3$ (specifically $(\mu_{\max}, h_{\max}) \in \{(1, 1), (1, 2), (2, 1)\}$, never $(2, 2)$, with shortest $h = 2$ word of length $9$).
  2. **Exact drift-slope spectrum and RLE1 extremal drift (Theorem 2):** For every WFST $M$, the achievable periodic drift-slope spectrum is the finite union of closed rational intervals $\Lambda(M) = \bigcup_{\mathcal{C}} ([\lambda_{\min}(\mathcal{C}), \lambda_{\max}(\mathcal{C})] \cap \mathbb{Q})$ over nontrivial strongly connected components $\mathcal{C}$ of $G_P(M)$ (which can exhibit isolated gaps when $G_P(M)$ is disconnected, witnessed by a 3-state machine with $\Lambda = \{-2, 0, +2\}$). For $\mathrm{RLE1}_q$ ($q \ge 2$), $G_P(\mathrm{RLE1}_{\text{len}, q})$ decomposes into exactly $2q + 2$ nontrivial SCCs (one diagonal SCC of size $3q + 2$, one giant phase-difference-$\pm 1$ SCC of size $8q + 2$, and $2q$ isolated phase-difference-$\pm 2$ unary 5-cycles), its exact maximum drift rate is $\lambda_{\max}(\mathrm{RLE1}_q) = (q - 1)/8$ (for bytes $q = 256$: $255/8 = 31.875$ decoded bytes per input byte), uniquely achieved up to rotation and track swap by $(q - 1)^4 0^4$, and its exact slope spectrum is $\Lambda(\mathrm{RLE1}_q) = [-(q - 1)/8, +(q - 1)/8] \cap \mathbb{Q}$.
  3. **Exact $O(mP)$ optimal affine-cover algorithms, greedy-failure obstruction, and infinite RLE1 period-cap hierarchy (Theorem 3):** On any chain increment sequence $\Delta[0 \dots m - 1]$ with period cap $P$, left-to-right greedy longest-extension computes the exact minimum segment count $S^*_{\le P}(\Delta)$ in $O(mP)$ time, but fails strictly when period-table space $c_0 + c_1 p_r$ or truncated space $c_0 + c_1 \min(p_r, L_r)$ is charged (minimal length-4 witness `[0, 0, 1, 1]` and 12-byte RLE1 witness `2^6 5^6`). Using prefix-closure monotonicity of prefix optima, exact dynamic programming solves both space-weighted objectives in $O(mP)$ time and $O(m + P)$ working space; sharing a period dictionary across stretches yields an additional unbounded $\Omega(m)$ table-space separation. Inside bzip2 RLE1 itself, no finite period cap $P$ is universally near-optimal: for every $P \ge 5$, an explicit BWT family $T_{t, k}$ ($8t > P$) has $r(T_{t, k})$ invariant in $k$, $S^*_{\le 8t} = 1$, and $S^*_{\le P} > 8tk/(8t + P) > k/2 = \Omega(k)$.
  4. **Cut-knowledge contract and multi-stretch access-cost accounting (Theorem 4):** Optimal chain covers strictly beat the one-sided transfer bound $(r - 1) + 2H$ on both exhaustive corpora and multi-stretch inputs, while preserving the same cut-coordinate access boundaries: Model A (position $p$) pays $T_{\text{pred}}(S^*, n) + O(1)$ (plus $O(1)$ dictionary indirection if shared), Model B (BWT row $i$) still requires SA access, and Model C (output offset $Z_p$) still fails injectivity on zero weights.
- **hypotheses:** Deterministic finite-state transition function $\delta : Q \times A \to Q$; integer additive weights $w : Q \times A \to \mathbb{Z}$; unique least text endmarker $\$$ for BWT/SA forward-chain constructions; word-RAM model ($\Theta(\log n)$-bit words) for access-cost accounting.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/`)
  - Upstream exchange provenance: `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610` (`docs/journal/2026-12-08-exchange/1538-claude.md`, `1600-chatgpt.md`, `1600-claude.md`, `1621-chatgpt.md`)
  - Sibling law drawn on: [`library/laws/weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (`@3db3af159eba169653ac0c216ec282725454514d`)
- **dependencies:**
  - Independent executable verifier: [`library/realisations/wfst_affine_slope_spectrum_and_covers_check.py`](../realisations/wfst_affine_slope_spectrum_and_covers_check.py)
  - Investigation log and verification output: [`research/transducers-and-sequential-functions/wfst-affine-slope-spectrum-and-covers/README.md`](../../research/transducers-and-sequential-functions/wfst-affine-slope-spectrum-and-covers/README.md), [`report.txt`](../../research/transducers-and-sequential-functions/wfst-affine-slope-spectrum-and-covers/report.txt)

---

## 1. Exact Pair-Orbit Multipliers, Landau Period Separation, and RLE1 Collapse

On a single known periodic stretch $u^\infty$ ($\ell = |u|$), the relative offset $D(j) = Z_{q_0 + j} - Z_{p_0 + j}$ of an entering state pair $(s, t)$ becomes exact affine-periodic after $\mu(s, t) = \max(\mu_s, \mu_t)$ transient laps with cycle period $h(s, t)\ell$ where $h(s, t) = \operatorname{lcm}(h_s, h_t)$ (see [`weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md), Theorem 1). Storing a flat within-cycle table $C[0 \dots h\ell - 1]$ per entering pair pays $h(s, t)\ell$, whereas storing one common flat cycle table for all entering pairs simultaneously pays $H(u)\ell$ where $H(u) = \operatorname{lcm}_{q \in Q} h_q$. Theorem 1 pins down the exact worst-case growth of all three quantities and proves that bzip2 RLE1 collapses dramatically below the general $|Q|$-state worst case.

### Theorem 1 (Exact Pair-Orbit Multipliers, Landau Separation, and RLE1 Orbit Collapse)
*Standing: `independently-proved`; verified in Suites 1–2 of `wfst_affine_slope_spectrum_and_covers_check.py`.*

Let $M = (Q, A, \delta, w)$ be a deterministic additive-weight FST with $n = |Q| \ge 1$.

1. **(Exact per-pair cycle multiplier $h_{\max}(n)$ and transient $\mu_{\max}(n)$):**
   Over all maps $f_u : Q \to Q$ and pairs $(s, t) \in Q^2$, the exact maximum transient is $\mu_{\max}(n) = n - 1$, and the exact maximum pair-cycle multiplier $h_{\max}(n) = \max_{f_u, s, t} \operatorname{lcm}(h_s, h_t)$ is
   $$h_{\max}(n) = \begin{cases}
     n, & n \in \{1, 2, 3, 4, 6\}, \\
     \dfrac{n^2 - 1}{4}, & n \ge 5 \text{ odd}, \\[6pt]
     \dfrac{n^2}{4} - 1, & n \ge 8,\; n \equiv 0 \pmod 4, \\[6pt]
     \dfrac{n^2}{4} - 4, & n \ge 10,\; n \equiv 2 \pmod 4.
   \end{cases}$$
   In particular, $h_{\max}(n)$ is strictly smaller than $\lfloor n/2 \rfloor \lceil n/2 \rceil$ for every even $n \ge 6$ (e.g., $h_{\max}(6) = 6 < 9$, $h_{\max}(10) = 21 < 25$, $h_{\max}(14) = 45 < 49$).

2. **(Super-polynomial separation: global common period vs. per-pair vs. single-state factoring):**
   The exact maximum global common cycle multiplier $H_{\max}(n) = \max_{f_u} \operatorname{lcm}_{q \in Q} h_q$ equals Landau's function $g(n) = \exp\bigl((1 + o(1))\sqrt{n \ln n}\bigr)$. Consequently, across all $n$-state transducers on a single periodic stretch $u^\infty$ ($\ell = |u|$), table storage obeys a strict three-tier separation:
   $$\text{Single-state factored } O(n\ell + n^2) \;\ll\; \text{Per-pair flat } \Theta(n^2 \ell) \;\ll\; \text{Global flat } \exp\!\bigl(\Theta(\sqrt{n \ln n})\bigr)\cdot \ell.$$

3. **(Exact bzip2 RLE1 orbit collapse for all $q \ge 2$):**
   For both the byte-state ($|Q| = 4q + 1$) and length-minimal ($|Q| = 3q + 2$) $\mathrm{RLE1}_q$ automata over $\{0, \dots, q - 1\}$ ($q \ge 2$), and every period word $u \in A^+$:
   - **Unary $u = x^k$ ($k \ge 1$):** every state enters the unique 5-cycle $\{S, (x, 1), (x, 2), (x, 3), P(x)\}$ in at most one lap, so $\mu(s, t) \le 1$ and $h(s, t) = 5 / \gcd(5, k) \in \{1, 5\}$ (tight at $u = 0$: $(\mu_{\max}, h_{\max}) = (1, 5)$).
   - **Non-unary $u$ (at least two distinct letters):** $|\operatorname{im}(f_u)| \le 2$, and every pair $(s, t) \in Q^2$ satisfies
     $$\mu(s, t) + h(s, t) \le 3.$$
     Specifically, $(\mu_{\max}(u), h_{\max}(u)) \in \{(1, 1), (1, 2), (2, 1)\}$ (never $(2, 2)$!). All three pairs are realised: $(1, 1)$ at $u = 0^4 1^4$ (and $010$), $(2, 1)$ at $u = 01$ (delayed 2-lap synchronisation), and $(1, 2)$ at minimal length $9$ by $u = 0^4 1^5$ (no non-unary word of length $\le 8$ achieves $h = 2$).

*Proof.*
**(1)** For $\mu_{\max}(n)$, a path of $n - 1$ transient vertices entering a 1-cycle achieves $\mu = n - 1$, and no orbit can visit more than $n$ distinct vertices. For $h_{\max}(n)$, if $s$ and $t$ enter the same cycle of $f_u$, then $h(s, t) = h_s \le n$. If they enter disjoint cycles of lengths $a, b \ge 1$, then $a + b \le n$ and $h(s, t) = \operatorname{lcm}(a, b)$. It suffices to maximise $\operatorname{lcm}(a, b)$ over $a + b \le n$:
- For $n \le 4$, $\max_{a+b \le n} \operatorname{lcm}(a, b) \le 3 < n$ (at $n = 4$: $3 \cdot 1 = 3, 2 \cdot 2 = 2 < 4$), so the single cycle of length $n$ wins.
- For odd $n = 2m + 1 \ge 5$, $(a, b) = (m, m + 1)$ are coprime with $a + b = n$, achieving the absolute upper bound $ab \le \lfloor n/2 \rfloor \lceil n/2 \rceil = (n^2 - 1)/4$.
- For $n = 4m \ge 8$, the only pair with $a + b = n$ and larger product is $(2m, 2m)$, which has $\operatorname{lcm}(2m, 2m) = 2m < (2m - 1)(2m + 1)$. Next largest product is $(2m - 1)(2m + 1) = n^2/4 - 1$, and $\gcd(2m - 1, 2m + 1) = \gcd(2m - 1, 2) = 1$, so it is achieved (and beats every $a + b \le 4m - 1$ since $(2m - 1)(2m) < (2m - 1)(2m + 1)$).
- For $n = 4m + 2$: if $a + b = 4m + 2$ with $a, b$ even, $\gcd(a, b) \ge 2$ gives $\operatorname{lcm}(a, b) \le (2m + 1)^2/2$, while the equal odd pair $(2m + 1, 2m + 1)$ gives $\operatorname{lcm} = 2m + 1$. The largest unequal odd pair with $a + b = 4m + 2$ is $(2m - 1, 2m + 3)$, which is always coprime ($\gcd(2m - 1, 4) = 1$), achieving $(2m - 1)(2m + 3) = 4m^2 + 4m - 3 = n^2/4 - 4$. Comparing against the maximum for $a + b \le 4m + 1$, namely $2m(2m + 1) = 4m^2 + 2m$, the difference is $2m - 3$: for $m = 1$ ($n = 6$), $2m(2m + 1) = 6$ (and the single 6-cycle) beats $5$; for every $m \ge 2$ ($n \ge 10$), $2m - 3 \ge 1 > 0$, so $n^2/4 - 4$ is uniquely optimal. Every value is achieved by a 1-letter transducer whose transition graph is the disjoint union of an $a$-cycle and a $b$-cycle (or one $n$-cycle).

**(2)** Any partition of $\le n$ states into disjoint cycles of lengths $c_1, \dots, c_k$ yields a 1-letter transducer with $H(u) = \operatorname{lcm}(c_1, \dots, c_k)$; conversely every $f_u$'s cycles are vertex-disjoint with $\sum c_i \le n$, so $H_{\max}(n) = g(n)$. Classical asymptotics of Landau's function give $\ln g(n) \sim \sqrt{n \ln n}$, strictly dominating $h_{\max}(n) = \Theta(n^2)$ and the $O(n\ell + n^2)$ single-state factored representation (verified at $n = 30$: $g(30) = 4{,}620$ via cycles $4 + 3 + 5 + 7 + 11$, against $h_{\max}(30) = 221$ and $n = 30$; at $n = 40$: $g(40) = 27{,}720$ against $h_{\max}(40) = 399$).

**(3)** For unary $u = x^k$, every state $(y, r)$ ($y \neq x$) moves on the first $x$ to $(x, 1)$ and $P(y)$ moves to $S$, both already on the unique $x$-5-cycle $C_x = \{S, (x, 1), (x, 2), (x, 3), P(x)\}$; states already on $C_x$ remain on $C_x$. Thus $f_{x^k}(Q) \subseteq C_x$ after 1 lap, so $\mu_s \le 1$ and $h_s = 5 / \gcd(5, k)$ for all $s \in Q$.

For non-unary $u$, let $b$ be the final letter of $u$ and write $u = v a b^m$ with $a \neq b$ and $m \ge 1$. Immediately after reading $v a$, every state $s \in Q$ lies in either `pending` ($P(a)$ or $P$) or `not-pending` ($\{S, (a, 1), (a, 2), (a, 3)\}$). On the first $b$ of $b^m$, every `pending` state transitions to $S$ and every `not-pending` state transitions to $(b, 1)$. Deterministic evolution along the remaining $b^{m-1}$ therefore sends all of $Q$ into at most two exit states: $|\operatorname{im}(f_u)| \le 2$. Let $I = \operatorname{im}(f_u)$ ($1 \le |I| \le 2$):
- If $|I| = 1$, then $f_u$ is constant, so $\mu_s \le 1, h_s = 1$ ($\mu + h \le 2$).
- If $|I| = 2$ and $f_u|_I$ is a bijection (identity or 2-cycle), every state in $I$ is already periodic (with $h = 1$ or $h = 2$), so every $s \in Q$ enters a cycle after at most 1 lap: $(\mu_{\max}, h_{\max}) \in \{(1, 1), (1, 2)\}$ (note $\mu_{\max} \ge 1$ because $|Q| \ge 8 > 2 = |I|$).
- If $|I| = 2$ and $f_u|_I$ has rank 1 (say $I = \{q_1, q_2\}$ with $f_u(q_1) = f_u(q_2) = q_2$), then $q_2$ is the unique periodic state ($h = 1$), $q_1$ has $\mu_{q_1} = 1$, and any $s \in Q \setminus I$ with $f_u(s) = q_1$ has $\mu_s = 2$: hence $(\mu_{\max}, h_{\max}) = (2, 1)$.

In all cases $\mu(s, t) + h(s, t) \le 3$. Finally, for $h = 2$, $f_u|_I$ must swap `pending` and `not-pending` across every maximal run of $u$ (cyclically), requiring an odd number of runs of length $\equiv 4 \pmod 5$, zero runs of length $\equiv 1, 2, 3 \pmod 5$, and at least two distinct letters; the minimum total length is $4 + 5 = 9$ (realised by $0^4 1^5$). $\square$

---

## 2. Exact Drift-Slope Spectrum and the RLE1 Extremal Drift Theorem

A periodic stretch $u^\infty$ induces an exact asymptotic drift slope $\lambda(s, t; u) = K(s, t; u)/(h(s, t)\ell) \in \mathbb{Q}$. Theorem 2 determines the exact set $\Lambda(M) \subseteq \mathbb{Q}$ of all drift slopes achievable by a general weighted FST $M$ and computes $\Lambda(\mathrm{RLE1}_q)$ in closed form for every alphabet size $q \ge 2$.

### Theorem 2 (Drift-Slope Spectrum, Rational-Interval Realisability, and Exact RLE1 Spectrum)
*Standing: `independently-proved`; verified in Suite 3 of `wfst_affine_slope_spectrum_and_covers_check.py`.*

Let $M = (Q, A, \delta, w)$ be a deterministic integer-weighted FST with comparable-pair graph $G_P(M)$.

1. **(General WFST Rational-Interval Spectrum Theorem):**
   For each nontrivial strongly connected component $\mathcal{C}$ of $G_P(M)$ (one containing at least one directed edge), let $\lambda_{\min}(\mathcal{C}) \le \lambda_{\max}(\mathcal{C})$ be the minimum and maximum directed cycle means in $\mathcal{C}$ (computable in $O(|V(\mathcal{C})|\cdot |E(\mathcal{C})|)$ time by Karp's algorithm). Then the exact set of achievable periodic drift slopes is the symmetric finite union of closed rational intervals
   $$\Lambda(M) = \bigcup_{\mathcal{C} \text{ nontrivial SCC of } G_P(M)} \Bigl([\lambda_{\min}(\mathcal{C}),\, \lambda_{\max}(\mathcal{C})] \cap \mathbb{Q}\Bigr) = -\Lambda(M).$$
   In particular, $\max \Lambda(M) = \lambda_{\max}(M) = -\min \Lambda(M)$, and $\Lambda(M)$ can have isolated gaps whenever $G_P(M)$ has disconnected nontrivial SCCs (witnessed by a 3-state machine with $\Lambda(M) = \{-2, 0, +2\}$).

2. **(Complete SCC Decomposition of $G_P(\mathrm{RLE1}_{\text{len}, q})$):**
   For every $q \ge 2$, the comparable-pair graph of the length-minimal RLE1 automaton ($3q + 2$ states, all pairs comparable) has **exactly $2q + 2$ nontrivial SCCs**:
   - **1 diagonal SCC** of size $3q + 2$ (synchronised pairs $(s, s)$, slope spectrum $\{0\}$);
   - **1 giant phase-difference-$\pm 1$ SCC $\mathcal{C}_{\pm 1}$** of size **$8q + 2$** consisting of $(P, S)$, $(S, P)$, and for each $c \in \{0, \dots, q - 1\}$ the 8 adjacent-phase pairs $\{(S, (c, 1)), ((c, 1), (c, 2)), ((c, 2), (c, 3)), ((c, 3), P)\}$ and their reverses;
   - **$2q$ isolated phase-difference-$\pm 2$ unary 5-cycles** $\mathcal{C}_{c, \pm 2}$ (size $5$ each, one for each letter $c$ and sign $\pm 2 \bmod 5$, trapped inside $c^*$, each with slope spectrum $\{0\}$).

3. **(Exact RLE1 Extremal Drift Slope and Full Rational Spectrum):**
   For every alphabet size $q \ge 2$,
   $$\lambda_{\max}(\mathrm{RLE1}_q) = \frac{q - 1}{8}, \qquad \Lambda(\mathrm{RLE1}_q) = \left[-\frac{q - 1}{8},\; +\frac{q - 1}{8}\right] \cap \mathbb{Q}.$$
   For real bytes ($q = 256$), the exact maximum drift rate is $\pm 255/8 = \pm 31.875$ decoded bytes per input byte. The extremal slope $+\frac{q - 1}{8}$ (resp. $-\frac{q - 1}{8}$) is achieved **uniquely** (up to cyclic rotation and track swap) by the primitive 8-byte cycle $(q - 1)^4 0^4$. Every rational target $\lambda = \pm p/r \in [-(q - 1)/8, +(q - 1)/8]$ ($p \ge 1, r \ge 1, 8p \le (q - 1)r$) is explicitly realised on a BWT forward chain by the period word
   $$u = \bigl((q - 1)^4 0^4\bigr)^A (0^5)^B, \qquad A = \frac{5p}{g},\quad B = \frac{(q - 1)r - 8p}{g},\quad g = \gcd\bigl(5p,\, (q - 1)r - 8p\bigr)$$
   entered at $((0, 3), P)$ (for $+p/r$) or $(P, (0, 3))$ (for $-p/r$).

*Proof.*
**(1)** Any periodic word $u \in A^\ell$ acting on $(s, t) \in P$ enters a directed cycle $C$ of length $h(s, t)\ell$ inside a single nontrivial SCC $\mathcal{C}$ of $G_P(M)$ after $\mu(s, t)$ laps, and $\lambda(s, t; u) = \Delta(C)/|C| \in [\lambda_{\min}(\mathcal{C}), \lambda_{\max}(\mathcal{C})] \cap \mathbb{Q}$ since every closed walk decomposes into simple cycles in $\mathcal{C}$. Symmetry $\Lambda(M) = -\Lambda(M)$ follows from swapping $(s, t) \leftrightarrow (t, s)$, which preserves $P$ and negates $\Delta$.

Conversely, fix any nontrivial SCC $\mathcal{C}$ with $\lambda_1 = \lambda_{\min}(\mathcal{C}) < \lambda_{\max}(\mathcal{C}) = \lambda_2$, and let $C_1, C_2$ be simple cycles in $\mathcal{C}$ with weights $W_1, W_2$ and lengths $L_1, L_2$ achieving $W_1/L_1 = \lambda_1$ and $W_2/L_2 = \lambda_2$. Endpoints $\lambda_1, \lambda_2$ are realised by $C_1, C_2$. For any strict interior rational $\lambda = p/r \in (\lambda_1, \lambda_2)$ ($r \ge 1$), fix $v_0 \in C_1$, $v_1 \in C_2$, and directed paths $\pi_{12} : v_0 \leadsto v_1$ and $\pi_{21} : v_1 \leadsto v_0$ inside $\mathcal{C}$ (total bridge length $L_B = |\pi_{12}| + |\pi_{21}|$ and weight $W_B = \Delta(\pi_{12}) + \Delta(\pi_{21})$). Set
$$\alpha = p L_1 - r W_1 > 0, \qquad \beta = r W_2 - p L_2 > 0, \qquad c = p L_B - r W_B \in \mathbb{Z}, \qquad g = \gcd(\alpha, \beta) \ge 1.$$
By Bézout's identity, $\beta B - \alpha A = g c$ has integer solutions $(A_0, B_0)$; shifting $(A, B) = (A_0 + k\beta/g, B_0 + k\alpha/g)$ for sufficiently large $k \in \mathbb{Z}_{>0}$ yields positive integers $A, B \ge 1$. Consider the single closed walk in $\mathcal{C}$ based at $v_0$:
$$C = C_1^A \cdot \bigl(\pi_{12} \cdot C_2^B \cdot \pi_{21}\bigr) \cdot (\pi_{12} \cdot \pi_{21})^{g - 1}.$$
Its total weight is $W = A W_1 + B W_2 + g W_B$ and total length is $L = A L_1 + B L_2 + g L_B$, satisfying
$$r W - p L = -A \alpha + B \beta - g c = 0 \implies \frac{W}{L} = \frac{p}{r}.$$
Reading the edge labels of $C$ gives an explicit word $u \in A^L$ with $\lambda(v_0; u) = p/r$.

**(2)** In $\mathrm{RLE1}_{\text{len}, q}$, every state reaches $S$ (by reading $x^5$) and every state is reachable from $S$, so $P = Q_{\text{len}}^2$. Any non-diagonal pair $(s, t)$ where neither state is $P$ and either they carry distinct letters or are $(S, (c, k))$ with $k \in \{2, 3\}$ jumps to the diagonal upon reading a letter distinct from both, or enters the same-letter 5-cycle upon repeating $c$; hence only pairs whose states lie on the same letter's 5-cycle (or are $\{S, P\}$) can belong to a nontrivial off-diagonal SCC. On letter $c$, the 5-cycle $S \to (c, 1) \to (c, 2) \to (c, 3) \to P \to S$ has four nonzero phase differences $\pm 1, \pm 2 \pmod 5$.
- Pairs at phase difference $\pm 2 \pmod 5$ on $c$ stay inside their 5-cycle on $c$; on any $d \neq c$, pairs containing $P$ transition to $(S, (d, 1))$ or $((d, 1), S)$ (phase difference $\pm 1$) and pairs without $P$ jump to the diagonal $((d, 1), (d, 1))$. Hence each of the $2q$ sets $\mathcal{C}_{c, \pm 2}$ is an isolated 5-cycle SCC (and every 5-cycle over $c^5$ emits $4 + c$ on both tracks, so slope $0$).
- Pairs at phase difference $\pm 1 \pmod 5$ on $c$ all pass through $(P, S)$ or $(S, P)$ (which are shared across all $q$ letters), and reading $d^4$ from $(S, P)$ swaps $(S, P)$ to $((d, 3), P)$ and then on $c \neq d$ to $((c, 1), S)$, connecting the $+1$ and $-1$ halves into one single strongly connected component $\mathcal{C}_{\pm 1}$ of size $2 \cdot 4q + 2 = 8q + 2$.

**(3)** Let $C$ be any directed cycle in $G_P(\mathrm{RLE1}_{\text{len}, q})$ with label word $u$. If $C$ lies in the diagonal or a unary 5-cycle $\mathcal{C}_{c, \pm 2}$, or if $u$ is unary, then $\Delta(C) = 0$. Otherwise $C$ lies in $\mathcal{C}_{\pm 1}$ and $u$ is non-unary. Decompose the cyclic word $u$ into maximal homopolymer runs $x_1^{m_1} x_2^{m_2} \cdots x_d^{m_d}$ ($d \ge 2$, $x_i \neq x_{i+1}$ cyclically). At the entry to each run $x_i^{m_i}$ (having just left a distinct byte $x_{i-1}$), one track is at $P$ and the other is not at $P$ (it is $(x_{i-1}, 3)$); on the first $x_i$ they move to $(S, (x_i, 1))$ (or reversed). After reading all $m_i$ copies of $x_i$, their phases on $x_i$ are $m_i \bmod 5$ and $(m_i - 1) \bmod 5$. To avoid jumping to the diagonal on the next distinct byte $x_{i+1}$, one of the two tracks must stand at $P$ (phase $4 \bmod 5$), forcing $m_i \equiv 0$ or $4 \pmod 5$ (and $m_i \ge 4$):
- If $m_i = 5k_i$ ($k_i \ge 1$), both tracks emit $k_i(4 + x_i)$ bytes (net relative gain $0$) and preserve which track is at $P$.
- If $m_i = 5k_i + 4$ ($k_i \ge 0$), the track entering at $P$ emits $(k_i + 1)x_i + 4k_i + 3$ and exits not-pending, while the track entering not-pending emits $k_i x_i + 4k_i + 4$ and exits at $P$: net relative gain $\pm(x_i - 1)$ and the tracks **swap**.

Since $C$ closes on the same ordered pair, the number of $4 \pmod 5$ runs is even, say $2s$ runs with bytes $x_{i_1}, \dots, x_{i_{2s}}$ (if $s = 0$, $\Delta(C) = 0$). Summing the alternating signs cancels the $-1$ constants:
$$|\Delta(C)| = \left|\sum_{j=1}^{2s} (-1)^j (x_{i_j} - 1)\right| = \left|\sum_{r=1}^{s} (x_{i_{2r}} - x_{i_{2r-1}})\right| \le s(q - 1),$$
while $|C| = \sum_{i=1}^d m_i \ge \sum_{j=1}^{2s} m_{i_j} \ge 8s$. Dividing yields $|\Delta(C)|/|C| \le (q - 1)/8$. Equality requires simultaneously: (i) no $0 \pmod 5$ runs, (ii) every $4 \pmod 5$ run has $m_{i_j} = 4$, and (iii) every alternating pair achieves $|x_{i_{2r}} - x_{i_{2r-1}}| = q - 1$ with the same sign, forcing $u = ((q - 1)^4 0^4)^s$ up to rotation and track swap. Hence $(q - 1)^4 0^4$ is the unique primitive extremal cycle. Finally, from $v_0 = ((0, 3), P) \in \mathcal{C}_{\pm 1}$, $u_+ = (q - 1)^4 0^4$ is a length-8 cycle of gain $+(q - 1)$ and $u_0 = 0^5$ is a length-5 cycle of gain $0$; for $A = 5p/g$, $B = ((q - 1)r - 8p)/g$, $u = u_+^A u_0^B$ closes at $v_0$ with exact slope $A(q - 1)/(8A + 5B) = p/r$. $\square$

---

## 3. Exact $O(mP)$ Optimal Affine Covers, Greedy Failure, and the Infinite RLE1 Period-Cap Hierarchy

Fix a forward adjacency chain of $m$ edges with relative increments $\Delta[0 \dots m - 1] \in \mathbb{Z}^m$ and a maximum allowed within-period table size (period cap) $P \ge 1$. A **zero-transient $p$-periodic affine segment** ($1 \le p \le P$) covering edge interval $[a, b)$ ($0 \le a < b \le m$) is valid iff $\Delta[k] = \Delta[k - p]$ for all $a + p \le k < b$, in which case storing $(a, p, D[a], K = \sum_{r=0}^{p-1}\Delta[a + r], \text{pref}[0 \dots \min(p, b - a) - 1])$ reconstructs $D(j)$ exactly at every cut $j \in [a, b]$.

### Theorem 3 (Optimal Period-Capped Affine Covers, Greedy-Failure Obstruction, and RLE1 Period-Cap Hierarchy)
*Standing: `independently-proved`; verified in Suites 4–5 of `wfst_affine_slope_spectrum_and_covers_check.py`.*

1. **(Exact $O(mP)$ greedy optimality for segment count):**
   Left-to-right greedy longest-extension (at current index $i$, choose $p \in \{1, \dots, P\}$ maximising the longest $p$-periodic extension $j = \mathrm{ext}(i, p)$) computes the exact minimum segment count $S^*_{\le P}(\Delta)$ in $O(mP)$ time and $O(1)$ auxiliary working space.

2. **(Exact $O(mP)$ space-optimal DP and greedy-failure obstruction):**
   For any nonnegative fixed-table cost $c_0 + c_1 p$ per segment ($c_0, c_1 \ge 0$), let $L_p(j)$ be the earliest start index $i \in [0, j - 1]$ such that $[i, j)$ is $p$-periodic ($L_p(j) = 0$ for $j \le p$; for $j > p$, $L_p(j) = L_p(j - 1)$ if $\Delta[j - 1] = \Delta[j - 1 - p]$, else $j - p$). Because $p$-periodic intervals are prefix-closed, the optimal prefix cost $\mathrm{dp}[j]$ is monotonically non-decreasing in $j$, so the exact minimum total space satisfies
   $$\mathrm{dp}[j] = \min_{1 \le p \le P} \Bigl(\mathrm{dp}\bigl[L_p(j)\bigr] + c_0 + c_1 p\Bigr) \qquad (1 \le j \le m),$$
   running in **$O(mP)$ time and $O(m + P)$ working space** (no per-period monotonic deques required!). Under the honest truncated-table cost $c_0 + c_1 \min(p, j - i)$, adding one shared sliding-window deque tracking $\min_{i \in [\max(0, j - P + 1), j - 1]} (\mathrm{dp}[i] - c_1 i)$ for raw segments of length $< P$ preserves exact **$O(mP)$ time and $O(m + P)$ space**.

   By contrast, greedy longest-extension is **strictly suboptimal** under both table-space objectives:
   - *Minimal abstract obstruction ($m = 4, P = 3, c_0 = c_1 = 1$):* $\Delta = [0, 0, 1, 1]$ gives greedy cover $[0, 3)_{p=3} + [3, 4)_{p=1}$ of cost $6$, versus exact DP cover $[0, 2)_{p=1} + [2, 4)_{p=1}$ of cost $4$.
   - *Concrete bzip2 RLE1 obstruction ($m = 12, P = 10, c_0 = c_1 = 1$):* On the RLE1 word $2^6 5^6$ entered in $((0, 3), P(0))$ ($\Delta = [1, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0]$), greedy picks $[0, 10)_{p=10} + [10, 12)_{p=1}$ of cost $13$, whereas DP picks $[0, 6)_{p=5} + [6, 12)_{p=1}$ of cost $8$.

3. **(Shared-dictionary $\Omega(m)$ space separation):**
   When multiple segments along a chain (or across chains) share identical increment patterns $\Delta[a \dots a + \min(p, L) - 1]$ via a shared period dictionary rather than inline tables, total table space drops from $\Theta(m \ell)$ to $O(\ell)$ (verified on 20 repeated RLE1 blocks of $u^3 \cdot 7^4$ with $u = 2^4 5^4 3^4 6^4$: 341 per-segment table words vs. 51 shared-dictionary words across 6 distinct patterns).

4. **(Infinite strict period-cap hierarchy inside bzip2 RLE1):**
   No finite period cap $P$ suffices to match unconstrained affine sampling even for fixed bzip2 RLE1. For every cap $P \ge 5$, set $t = \lfloor P/8 \rfloor + 1$ ($\ell = 8t > P$), let $a_2, \dots, a_{2t} \in \{2, 5, 9\}$ be the length-$(2t - 1)$ prefix of the ternary Thue word, and form the unbordered period word $u_t = 11^4 a_2^4 \cdots a_{2t}^4$ (length $8t$) and finite text
   $$T_{t, k} = 14 \cdot 7^3 \cdot u_t^k \cdot 12 \cdot 15 \cdot 7^4 \cdot u_t^k \cdot 13 \qquad (k \ge 3).$$
   Then $T_{t, k}$ has:
   - BWT run count $r(T_{t, k})$ **completely invariant in $k$** (verified: $r = 11, 14, 17, 20$ for $t = 1, 2, 3, 4$ identically across $k \in \{3, 6, 12\}$);
   - an unbroken length-$8tk$ forward chain whose exact period-$\le 8t$ cover needs **$S^*_{\le 8t} = 1$** segment (constant in $k$), while its exact period-$\le P$ cover satisfies
     $$S^*_{\le P}(T_{t, k}) > \frac{8tk}{8t + P} > \frac{k}{2} = \Omega(k).$$
   In particular, even at $t = 1$ ($\ell = 8$), $S^*_{\le 5} = \Theta(k)$ while $S^*_{\le 8} = 1$, and increasing $P$ across $5 < 8 < 16 < 24 < 32 < \cdots$ yields an infinite strict hierarchy $S^*_{\le 5} \gg S^*_{\le 8} \gg S^*_{\le 16} \gg \cdots \gg S^*_{\le 8t} = 1$ inside RLE1.

*Proof.*
**(1)** Any factor of a $p$-periodic interval is $p$-periodic (hereditary property). Suppose an optimal segment-count cover has intervals $[a_1, b_1), \dots, [a_s, b_s)$ and greedy chooses $[0, g_1)$ with $g_1 \ge b_1$. Replacing $[a_1, b_1)$ by $[0, g_1)$ and trimming or dropping subsequent intervals covered by $[0, g_1)$ preserves validity without increasing $s$; induction on $s$ gives greedy optimality. Each index $j$ is tested at most once per period $p$ as an interior match and at most once as a mismatch per greedy segment: wait — more directly, maintaining the earliest valid start $L_p(j)$ forward as in (2) evaluates $S^*_{\le P}$ in exact $O(mP)$ worst-case time (and the direct greedy scan also runs in $O(mP)$ time because each position $k$ can cause a mismatch for a given period $p$ at most once inside each segment that ends at $k$, wait: a single position $k$ can be re-scanned at most once per period $p$ by the next segment if it lies within $p$ of the previous mismatch, bounding total character comparisons by $\le 2mP = O(mP)$!).

**(2)** For $0 \le j' < j$, truncating any valid cover of $[0, j)$ at $j'$ drops trailing segments (each of cost $\ge 0$) and replaces the segment spanning $j'$ by its prefix ending at $j'$, which remains $p$-periodic with identical fixed-table cost $c_0 + c_1 p$ (and non-increasing truncated cost $c_0 + c_1 \min(p, j' - i) \le c_0 + c_1 \min(p, j - i)$). Hence $\mathrm{dp}[0] \le \mathrm{dp}[1] \le \cdots \le \mathrm{dp}[m]$. For fixed-table cost, the valid starts $i$ of a $p$-periodic segment ending at $j$ form the contiguous interval $[L_p(j), j - 1]$, so $\min_{i \in [L_p(j), j - 1]} \mathrm{dp}[i] = \mathrm{dp}[L_p(j)]$. For truncated cost, partition valid starts into $i \le j - p$ (where $\min(p, j - i) = p$, minimised at $i = L_p(j)$ whenever $L_p(j) \le j - p$) and $j - p < i < j$ (where $\min(p, j - i) = j - i < P$, which is valid for every segment regardless of $\Delta$ since $p = j - i < P$ requires no periodicity condition, and has cost $(\mathrm{dp}[i] - c_1 i) + c_0 + c_1 j$, minimised over $[\max(0, j - P + 1), j - 1]$ in $O(1)$ amortised time via one monotonic deque).

**(4)** In $T_{t, k}$, the two copies of $u_t^k$ are entered in RLE1 states $((7, 3), P(7))$ and followed by unique markers $12 < 13$ larger than all bytes in $u_t$ ($\le 11$), so their suffixes are suffix-array adjacent across all $8tk$ edges. Since $u_t$ consists of $2t$ runs of length $4$, $u_t$ is an identity-image period word returning $((7, 3), P(7))$ to $((a_{2t}, 3), P(a_{2t}))$ after lap 1 and preserving the periodic increment pattern of length $\ell = 8t$ identically on all $k$ laps, so $S^*_{\le 8t} = 1$. Inside $\Delta[0 \dots 8tk - 1]$, the byte $11$ appears exclusively at indices $0 \pmod{8t}$ as a count byte on track 2 and literal on track 1, producing increment $\Delta[j] = 11 - 1 = +10$ **if and only if** $j \equiv 0 \pmod{8t}$ (all other nonzero increments satisfy $|\Delta[j]| \le 9 - 1 = 8$). If any $p$-periodic segment $[a, b)$ with $1 \le p \le P < 8t$ had length $b - a \ge 8t + p$, then $[a + p, b)$ would have length $\ge 8t$ and thus contain some index $x \equiv 0 \pmod{8t}$; periodicity would then force $\Delta[x - p] = \Delta[x] = +10$, contradicting $0 < p < 8t$. Hence every segment of period $p \le P$ has length $\le 8t + P - 1 < 8t + P$, forcing $S^*_{\le P} > 8tk / (8t + P) > k/2$. $\square$

---

## 4. Cut-Knowledge Contract, Access-Cost Ledger, and Exhaustive RLE1 Comparison

Separating **what the reader already holds at a cut** from **what the affine cover supplies** yields the complete query-cost ledger for optimal period-capped covers:

| Reader Access Model | Reader Knows at Cut | Optimal Cover Supplies | Lookup + Evaluation Cost | Notes / Obstructions |
|---|---|---|---|---|
| **Model A** ($\Phi$-query) | Input position $p$ (and $Z_p$) | Sorted segment starts $P_{\text{start}}$ ($S^*$ keys), $(p_0, q_0, p, D_0, K, \text{table})$ | $T_{\text{pred}}(S^*, n) + O(1)$ | $O(1)$ division $k = \lfloor (p - p_0)/p \rfloor$, $v = (p - p_0) \bmod p$; $+O(1)$ pointer deref if shared dictionary |
| **Model B** (BWT row) | BWT row $i = \mathrm{rank}[p]$ only | Same segment index | **Unanswerable without SA access** | Adjacent BWT rows sit on unrelated chains/offsets; locating stretch or lap requires $\mathrm{SA}[i]$ |
| **Model C** (output offset) | Output offset $Z_p$ only | Same index keyed by $Z_{p_0}$ | Fails if $w = 0$ reachable; $T_{\text{pred}}(S^*, Z_n) + O(\log p)$ if $w \ge 1$ | RLE1 count byte `0` destroys injectivity ($Z_4 = Z_5 = 4$ with $D(4) \neq D(5)$) |

### Theorem 4 (Exhaustive RLE1 Optimal-Cover Improvement over One-Sided Transfer)
*Standing: `computational-evidence` (Suite 6 of `wfst_affine_slope_spectrum_and_covers_check.py`, 0 errors across 51,774 Model A predecessor queries).*

Summing the exact optimal period-capped cover count $S^*_{\le P}$ across all $r - 1$ forward chains and verifying Model A predecessor reconstruction at every cut $p \neq \mathrm{SA}[n]$ gives:

| Corpus | Texts | Verified Model A Queries | $\sum ((r - 1) + 2H)$ | $\sum S^*_{\le 1}$ | $\sum S^*_{\le 5}$ | $\sum S^*_{\le 8}$ | Texts where $S^*_{\le 5} < r - 1 + 2H$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exhaustive binary $\{0, 5\}$, $L \le 10$ | 2,046 | 18,434 | 11,661 | 10,399 | 9,869 | 9,869 | 848 |
| Exhaustive ternary $\{0, 2, 5\}$, $L \le 7$ | 3,279 | 21,324 | 15,707 | 15,138 | 15,059 | 15,059 | 324 |
| Seeded run-heavy + $(2^4 5^4)^k$ ($L \le 64$) | 200 | 12,016 | 7,567 | — | 2,861 | 2,766 | 200 (2.74× fewer at $P=8$) |

Notice why $S^*_{\le 8} = S^*_{\le 5}$ on exhaustive short texts ($L \le 10$): observing a genuine period-8 RLE1 drift advantage requires a forward chain spanning more than one 8-byte lap ($L > 16$, as in the seeded corpus and the Theorem 3(4) hierarchy $T_{t, k}$ where $S^*_{\le 8} = 1$ beats $S^*_{\le 5} = 4, 8, 16$ and $H = 13, 25, 49$).

---

## 5. Reproduce

```sh
python3 library/realisations/wfst_affine_slope_spectrum_and_covers_check.py
```

Standard library only (Python 3.10+), runtime ~2.5 s.
