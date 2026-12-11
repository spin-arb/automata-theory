# Multi-Stretch Affine Bit-Complexity Lower Bounds and BWT-Suspension Band Cochains

- **id:** `wfst-affine-bit-bounds-and-bwt-cochain`
- **kind:** `law` (information-theoretic lower bounds, comparison-model lower bounds, topological stratum and boundary-cochain theorems, and RLE1 separation witnesses)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$, transition function $\delta : Q \times A \to Q$, and additive weight $w : Q \times A \to (\mathbb{Z}, +)$.
  - $T = T[0 \dots n-1] \in A^n$: input text; for sentinel-terminated suffix arrays $T\$$ uses a unique least endmarker $\$ \notin A$, with $\mathrm{SA}$, $\mathrm{rank}$, $\mathrm{BWT}$ ($r$ maximal runs), forward chains of adjacent SA pairs $(p, q)$, true offsets $Z_t = w(q_0, T[0 \dots t-1])$, and relative offset $D(j) = Z_{q_0 + j} - Z_{p_0 + j}$.
  - $H(T)$: number of maximal unary runs $x^m$ ($m \ge 4$) in $T$ (bzip2 RLE1 long blocks).
  - For a primitive cyclic word $T \in A^n$ over $q \ge 2$ occurring letters: $L \in A^n$ is the cyclic BWT last column (whose LF permutation is a single $n$-cycle), with $r$ maximal equal-letter runs $R_1, \dots, R_r$, stable-sort rank map $p : \{1, \dots, r\} \to \{1, \dots, r\}$ (extended by $p(0) = 0$, $p(r+1) = r+1$), and Veech endpoint permutation $\tau(i) = p^{-1}(p(i) + 1) - 1$ on $\{0, \dots, r\}$ with $\kappa$ cycles.
  - $\partial : \mathbb{Z}^r \to \mathbb{Z}^\kappa$: band boundary operator $(\partial w)_C = \sum_{i=1}^r w_i(\mathbf{1}_C(i) - \mathbf{1}_C(i-1))$ for $C \in \mathrm{Cycles}(\tau)$; $\mathbb{Z}^\kappa_0 = \{v \in \mathbb{Z}^\kappa : \sum_C v_C = 0\}$.
  - $\hat{r}$: number of maximal runs in $L$ on which both the letter and the anchored row weight $w_{\mathrm{row}}(k)$ are constant; $\hat{r} - r \ge 0$ is the intra-run weighted excess.
- **standing:** `independently-proved` (all theorems, proofs, and witnesses below), with `computational-evidence` from [`library/realisations/wfst_affine_bit_bounds_and_inversion_check.py`](../realisations/wfst_affine_bit_bounds_and_inversion_check.py); stratum bound and band-cochain problem provenance `source-stated` in `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-exchange/1652-chatgpt.md` §§1–2).
- **statement:**
  1. **Multi-stretch bit-complexity and comparison-model lower bounds (Theorems 1–2):** Along a single forward chain of length $L$ crossing $M$ heterogeneous periodic stretches, any exact cut-offset representation reproducing $j \mapsto D(j)$ requires at least $\lceil \log_2 \binom{L-1}{M-1} \rceil = \Omega(M \log(L/M))$ bits for a 2-state WFST and at least $\lceil \log_2 \binom{K-1}{M-1} \rceil = \Omega(M \log(L/M))$ bits ($L = 5K$) natively inside bzip2 RLE1—even when every stretch has period $5$ and zero slope, and both $r$ and $H$ remain $O(M)$ and independent of $L$. Moreover, locating the stretch index $m(j)$ from $j$ in the comparison model requires at least $\lceil \log_2 M \rceil$ binary comparisons (vs. $0$ comparisons and $O(1)$ division on a single known periodic stretch).
  2. **BWT-suspension Veech endpoint cycles and band boundary cochains (Theorems 3–4):** For every single-cycle cyclic BWT with $r$ maximal runs over $q \ge 2$ occurring letters, $\tau$ is an even permutation (via the commutator identity $\tilde{\tau} = [\sigma^{-1}, \tilde{p}^{-1}]$ in $S_{r+2}$), so $r + 1 - \kappa$ is always even and $g = (r + 1 - \kappa)/2 \in \mathbb{Z}_{\ge 0}$; every cycle of $\tau$ uses at least one of the $q - 1$ letter-bucket joins, giving $\kappa \le q - 1$ (sharp for every $q \ge 2$ via the $3q - 2$ single-cycle surgery family with $q - 1$ zeros of order $2$); the zero orders satisfy $k_C = |C| - 1 - \mathbf{1}_{0 \in C} - \mathbf{1}_{r \in C}$ with $\sum_C k_C = 2g - 2$; the $q$ letter-constant cochains $\{\mathbf{e}^{(a)}\}$ trace a single walk visiting every cycle of $\tau$ and span $\mathbb{Z}^\kappa_0$ integrally; and refining every band to unit rows adds $n - r$ regular marked points whose nonzero boundary coordinates count precisely $\hat{r} - r$.
  3. **Cohomological independence from intra-run weighted excess (Theorem 5):** Base-surface peripheral cohomology ($\exists \lambda \in \mathbb{Q} : \partial(w - \lambda \mathbf{1}) = 0$) and intra-run weighted excess ($\hat{r} - r = 0$) are logically independent even inside bzip2 RLE1: the 7-byte primitive text `(2, 2, 2, 2, 5, 3, 3)` ($r = 5$, $\kappa = 2$, $g = 2$, non-vacuous length-3 run $R_2$) has $\partial \mathbf{1} = (0, 0)$ and $\partial(w - \lambda \mathbf{1}) = (4, -4) \neq (0, 0)$ for all $\lambda \in \mathbb{Q}$, yet $\hat{r} - r = 0$; conversely, `2^(5m) 5` ($q = 2$, $\kappa = 1$, $r = 2$) has $\partial w = (0)$ identically yet $\hat{r} - r = 2m - 1 = \Theta(n)$.
- **hypotheses:** Deterministic finite-state transition function $\delta$ and additive integer weights $w$ (Part I); single-cycle cyclic BWT over $q \ge 2$ distinct letters (Part II).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - Upstream exchange provenance: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-exchange/1652-chatgpt.md` §§1–2).
- **dependencies:**
  - Builds alongside [`library/laws/weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (which establishes the single-stretch affine law, one-sided transfer bound $S \le r + M - 2$, and word-RAM access models A–C).
  - Companion inversion constructions: [`library/constructions/wfst-output-offset-inversion.md`](../constructions/wfst-output-offset-inversion.md).
  - Executable verification suite: [`library/realisations/wfst_affine_bit_bounds_and_inversion_check.py`](../realisations/wfst_affine_bit_bounds_and_inversion_check.py).

---

## Part I: Bit-Complexity and Comparison Lower Bounds for Multi-Stretch Chains

On a **single known periodic stretch** $u^\infty$ ($\ell = |u| = O(1)$), one affine record stores $O(\log n + \log |K| + \ell \log W_{\max})$ bits and evaluates $D(j)$ from $j$ in $O(1)$ integer arithmetic (no stretch search). When a forward chain crosses $M \ge 2$ stretches with non-uniform boundary positions $0 = b_0 < b_1 < \dots < b_{M-1} < b_M = L$, storing the stretch endpoints and locating which stretch contains $j$ both incur unavoidable costs—even when every stretch is periodic with tiny period and zero drift.

### Theorem 1 (Information-Theoretic Bit Lower Bound for Multi-Stretch Endpoint Encoding)
*Standing: `independently-proved`; exhaustively checked for 202 two-state WFST instances and 109 native RLE1 instances (plus $r$-invariance at $K = 10, 25, 50$) in `check_pillar1_bit_and_comparison_bounds()`.*

1. **General 2-state WFST:** For all integers $L \ge M \ge 2$, there exists a fixed 2-state deterministic WFST over $A = \{\#, a, b\}$ (with unique least sentinel $\$$) and a family $\mathcal{F}_{L, M}$ of $\binom{L - 1}{M - 1}$ texts of length $2L + 1$ such that every $T(\mathbf{b}) \in \mathcal{F}_{L, M}$ has an unbroken forward chain of $L$ edges crossing $M$ period-1 stretches, and the relative offset profiles $D_{\mathbf{b}} : \{0, \dots, L\} \to \mathbb{Z}$ are pairwise distinct across all $\mathbf{b} \in \mathcal{F}_{L, M}$. Consequently, any bitstring representation answering $j \mapsto D_{\mathbf{b}}(j)$ on $\mathcal{F}_{L, M}$ uses at least
   $$\left\lceil \log_2 \binom{L - 1}{M - 1} \right\rceil \ge (M - 1) \log_2 \frac{L - 1}{M - 1} = \Omega\!\left(M \log \frac{L}{M}\right)\text{ bits.}$$
2. **Native bzip2 RLE1 (zero slope, constant $r$ and $H$ in $L$):** For all integers $K \ge M \ge 2$ and $L = 5K$, there exists a family $\mathcal{F}^{\mathrm{RLE1}}_{K, M}$ of $\binom{K - 1}{M - 1}$ texts of length $n = 10K + 5$ over $\{1, 2, 5, 9\}$ (terminated by $\$$) such that every $T(\mathbf{c}) \in \mathcal{F}^{\mathrm{RLE1}}_{K, M}$ satisfies:
   - $H(T(\mathbf{c})) = 2M + 1$ (independent of $K$), and every stretch in the chain is a maximal unary block of period $5$ and **slope $0$**;
   - $T(\mathbf{c})$ contains an unbroken forward chain of $L = 5K$ edges whose relative offset profiles $D_{\mathbf{c}} : \{0, \dots, 5K\} \to \mathbb{Z}$ are **pairwise distinct** across all $\binom{K - 1}{M - 1}$ choices of $\mathbf{c}$.

   Hence any exact RLE1 cut-offset representation on $\mathcal{F}^{\mathrm{RLE1}}_{K, M}$ requires at least
   $$\left\lceil \log_2 \binom{K - 1}{M - 1} \right\rceil \ge (M - 1) \log_2 \frac{L/5 - 1}{M - 1} = \Omega\!\left(M \log \frac{L}{M}\right)\text{ bits.}$$
   This matches Elias–Fano predecessor encoding of $M - 1$ sorted boundaries in $[0, L)$ ($M \log_2(L/M) + O(M)$ bits) up to lower-order terms.

*Proof.*
For (1), order the alphabet $\$ < \# < a < b$ and define the 2-state WFST with $Q = \{0, 1\}$, initial state $0$, $\delta(0, \#) = 1$, $\delta(q, x) = q$ otherwise, $w(0, x) = 1$, $w(1, a) = 1$, and $w(1, b) = 2$. Given $0 = b_0 < b_1 < \dots < b_M = L$, form $W(\mathbf{b}) = \prod_{k=0}^{M-1} x_k^{b_{k+1} - b_k}$ with $x_k = a$ for even $k$ and $x_k = b$ for odd $k$, and set $T(\mathbf{b}) = W(\mathbf{b}) \# W(\mathbf{b}) \$$. For every $0 \le j \le L$, the suffixes $W(\mathbf{b})[j:]\$$ and $W(\mathbf{b})[j:]\# W(\mathbf{b})\$$ agree on $W(\mathbf{b})[j:]$ and then differ at $\$ < \#$; since $\$$ and $\#$ occur once each and are strictly smaller than $a, b$, no third suffix lies lexicographically between them. Thus $\mathrm{rank}[j + L + 1] + 1 = \mathrm{rank}[j]$ for every $0 \le j \le L$, forming a single unbroken forward chain of $L$ edges. Along this chain, copy 1 stays in state $0$ (weight $1$ per letter) while copy 2 stays in state $1$, so the increment $\Delta_{\mathbf{b}}[j] = D_{\mathbf{b}}(j + 1) - D_{\mathbf{b}}(j)$ equals $0$ iff $W(\mathbf{b})[j] = a$ and $1$ iff $W(\mathbf{b})[j] = b$. Since $\Delta_{\mathbf{b}}$ uniquely determines $W(\mathbf{b})$ and hence $\mathbf{b}$, the map $\mathbf{b} \mapsto D_{\mathbf{b}}$ is injective on the $\binom{L - 1}{M - 1}$ boundary vectors. By pigeonhole, any representation distinguishing all $\binom{L - 1}{M - 1}$ functions requires at least $\lceil \log_2 \binom{L - 1}{M - 1} \rceil$ bits; the standard inequality $\binom{N}{k} \ge (N/k)^k$ gives $(M - 1)\log_2((L - 1)/(M - 1))$.

For (2), take bytes $\$ < \# = 1 < a = 2 < b = 5 < 9$. Given $0 = c_0 < c_1 < \dots < c_M = K$, define $W(\mathbf{c}) = \prod_{k=0}^{M-1} x_k^{5(c_{k+1} - c_k)}$ with $x_k = 2$ for even $k$ and $x_k = 5$ for odd $k$, and set
$$T(\mathbf{c}) = 9^4\, W(\mathbf{c})\, \#\, W(\mathbf{c})\, \$.$$
Because $9 > 5 > 2 > 1 > \$$, no suffix starting inside $9^4$ can lie between $W(\mathbf{c})[j:]\$$ and $W(\mathbf{c})[j:]\# W(\mathbf{c})\$$; hence the two copies of $W(\mathbf{c})$ form an unbroken forward chain of $L = 5K$ edges with $p_0 = 4$ (copy 1) and $q_0 = 5K + 5$ (copy 2). In bzip2 RLE1:
- Reading $9^4$ enters copy 1 at $p_0 = 4$ in pending state `(9, 4)`.
- Inductively over each 5-byte unit $x^5$ ($x \in \{2, 5\}$), entering in any pending state `(y, 4)` consumes the first $x$ as a count byte (weight $x$, state `(-1, 0)`) and then reads four literal $x$'s (weights $1, 1, 1, 1$), exiting in pending state `(x, 4)`. Thus copy 1 ends in `(x_{M-1}, 4)`, so `# = 1` is consumed as a count byte and copy 2 is entered at $q_0$ in fresh not-pending state `(-1, 0)`.
- Inductively over each 5-byte unit $x^5$, entering in not-pending state `(-1, 0)` reads four literal $x$'s (weights $1, 1, 1, 1$) and consumes the fifth $x$ as a count byte (weight $x$), exiting again in `(-1, 0)`.

Therefore, at step $j = 5u$ ($0 \le u < K$), the first increment of unit $u$ is $\Delta_{\mathbf{c}}[5u] = D_{\mathbf{c}}(5u + 1) - D_{\mathbf{c}}(5u) = x - 1$, which equals $1$ if unit $u$ is $2^5$ and $4$ if unit $u$ is $5^5$. Hence $D_{\mathbf{c}}$ uniquely recovers every unit and thus all $M - 1$ cuts $\mathbf{c}$, establishing injectivity over all $\binom{K - 1}{M - 1}$ profiles. Counting maximal unary blocks of length $\ge 4$ gives $1$ (for $9^4$) $+ M$ (copy 1) $+ M$ (copy 2) $= 2M + 1$. (In fact, for fixed $M = 3$, $r(T(\mathbf{c})) = 9$ identically for $K = 9, 10, 25, 50$.) $\square$

### Theorem 2 (Comparison-Model Probe Lower Bound for Multi-Stretch Location)
*Standing: `independently-proved`; binary-search tightness verified for $M \in \{1, 2, 3, 4, 7, 8, 9, 16, 31, 32\}$ in `check_pillar1_bit_and_comparison_bounds()`.*

Suppose an offset query receives a chain-local coordinate $j \in [0, L)$ and must locate the unique stretch index $m(j) \in \{0, \dots, M - 1\}$ satisfying $b_{m(j)} \le j < b_{m(j)+1}$ among $M$ arbitrary non-uniform stretch boundaries $0 = b_0 < b_1 < \dots < b_{M-1} < b_M = L$, accessing $j$ solely through binary order comparisons ($j < t$ or $j \le t$) against stored thresholds. Then:
1. Any comparison decision tree correctly identifying $m(j)$ for all $j \in [0, L)$ has worst-case height at least $\lceil \log_2 M \rceil$ (and average depth at least $\lfloor \log_2 M \rfloor$ when $m(j)$ is uniform on $\{0, \dots, M - 1\}$).
2. Binary search over $(b_0, \dots, b_{M-1})$ achieves exactly $\lceil \log_2 M \rceil$ comparisons, after which computing the lap number $k = \lfloor (j - b_m - \mu_m \ell_m) / (h_m \ell_m) \rfloor$ and phase $v = (j - b_m - \mu_m \ell_m) \bmod (h_m \ell_m)$ requires $O(1)$ integer arithmetic.

*Proof.*
Every stretch $m \in \{0, \dots, M - 1\}$ is non-empty ($b_{m+1} - b_m \ge 1$) and distinct stretches carry distinct affine records (for instance alternating $a = 2$ and $b = 5$ in Theorem 1(2) with arbitrary base offsets $D(b_m)$). Thus any valid decision tree has at least $M$ reachable leaves (one per distinct stretch index $m$). A binary tree of height $d$ has at most $2^d$ leaves, so $2^d \ge M \implies d \ge \lceil \log_2 M \rceil$. Standard binary search halves the candidate interval $\{lo, \dots, hi\}$ of initial size $M$ on each comparison, terminating in at most $\lceil \log_2 M \rceil$ comparisons. Once $m$ and $b_m$ are known, $j - b_m$ is exact and the lap number and within-cycle phase follow from one division with remainder. $\square$

*Remark (Word-RAM vs. comparison model).* In the word-RAM model ($\Theta(\log n)$-bit words), locating $b_m \le j < b_{m+1}$ is static predecessor search on $M$ keys in universe $L$ (`weighted-transducer-affine-sampling.md`, Theorem 3): $O(1)$ time is achievable only at the cost of $\Theta(L)$-bit uncompressed rank bitvectors, whereas $O(M \log(L/M))$-bit compressed predecessor structures cannot answer queries in $O(1)$ time when both $M$ and $L/M$ grow unboundedly.

---

## Part II: BWT-Suspension Endpoint Cycles and Band Boundary Cochains

When working directly in cyclic BWT coordinates (on the $r$ maximal equal-letter runs of a single-cycle last column $L$), the LF permutation acts as an interval exchange on $r$ bands. We establish the exact topological invariants of its suspension and prove that base-surface band cohomology is independent of intra-run weighted excess $\hat{r} - r$.

### Theorem 3 (Veech Endpoint Permutation, Commutator Parity, and Sharp $\kappa \le q - 1$ Stratum Bound)
*Standing: `independently-proved` (with problem statement and $3q - 2$ surgery provenance `source-stated` in `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `1652-chatgpt.md` §1); verified on $L_q$ for $q = 2, \dots, 20$ and exhaustively on 2,685 primitive cyclic BWTs in `check_pillar2_bwt_suspension_cochains()`.*

Let $L \in A^n$ ($n \ge 2$) be the last column of a single-cycle cyclic BWT over $q \ge 2$ occurring letters, with $r$ maximal equal-letter runs $R_1, \dots, R_r$ and stable-sort rank bijection $p : \{1, \dots, r\} \to \{1, \dots, r\}$ (extended by $p(0) = 0$ and $p(r + 1) = r + 1$). Define $\tau : \{0, \dots, r\} \to \{0, \dots, r\}$ by $\tau(i) = p^{-1}(p(i) + 1) - 1$, and let $\kappa$ be the number of cycles of $\tau$. Then:

1. **Bijection and commutator parity:** $\tau$ is an **even permutation** of $\{0, \dots, r\}$. In particular, $r + 1 - \kappa$ is always even, so the genus
   $$g = \frac{r + 1 - \kappa}{2}$$
   is always a non-negative integer, and the zero orders $k_C = |C| - 1 - \mathbf{1}_{0 \in C} - \mathbf{1}_{r \in C}$ satisfy $\sum_{C \in \mathrm{Cycles}(\tau)} k_C = 2g - 2$.
2. **Exact marked-point bound:** Every cycle of $\tau$ contains at least one of the $q - 1$ bucket-join vertices $p^{-1}(e_c)$ ($1 \le c \le q - 1$, where $e_c$ is the last rank in the $c$-th letter bucket). Consequently,
   $$\kappa \le q - 1, \qquad g \ge \frac{r + 2 - q}{2}.$$
   In particular, for every binary single-cycle BWT ($q = 2$), $\kappa = 1$ and the stratum is $\mathcal{H}(r - 2)$.
3. **Sharpness with all positive-order zeros:** For every $q \ge 2$, let $z = (1, 2, \dots, q - 1, 0)$ over $\{0, \dots, q - 1\}$, and form the unit-width last column $L_q$ of length $3q - 2$ by writing $z_1$ followed, for each $i = 1, \dots, q - 1$, by $z_{i+1}, z_i, z_{i+1}$. Then $L_q$ has no equal adjacent letters ($r = 3q - 2$), induces a single-cycle LF permutation on $3q - 2$ rows, and achieves $\kappa = q - 1$ with **every** cycle having zero order $k_C = 2$ (genus $g = q$).

*Proof.*
For (1), extend $p$ to the bijection $\tilde{p}$ on $\{0, 1, \dots, r + 1\}$ fixing $0$ and $r + 1$, and let $\sigma = (0\; 1\; 2\; \dots\; r+1) \in S_{r+2}$ be the cyclic shift $\sigma(x) = (x + 1) \bmod (r + 2)$. Consider the commutator $\tilde{\tau} = \sigma^{-1} \circ \tilde{p}^{-1} \circ \sigma \circ \tilde{p} \in S_{r+2}$:
- For $i \in \{0, \dots, r\}$, $\tilde{p}(i) \in \{0, \dots, r\}$, so $\sigma(\tilde{p}(i)) = p(i) + 1 \in \{1, \dots, r + 1\}$, hence $\tilde{p}^{-1}(p(i) + 1) \in \{1, \dots, r + 1\}$, and $\sigma^{-1}$ subtracts $1$, giving $\tilde{\tau}(i) = p^{-1}(p(i) + 1) - 1 = \tau(i)$.
- For $i = r + 1$, $\tilde{p}(r + 1) = r + 1 \mapsto_\sigma 0 \mapsto_{\tilde{p}^{-1}} 0 \mapsto_{\sigma^{-1}} r + 1$.

Thus $\tilde{\tau}$ fixes $r + 1$ and restricts to $\tau$ on $\{0, \dots, r\}$. Since every commutator in $S_{r+2}$ is an even permutation, $\tau$ is an even permutation of $\{0, \dots, r\}$. Because a permutation of $r + 1$ elements with $\kappa$ cycles has sign $(-1)^{(r + 1) - \kappa}$, we have $(-1)^{(r + 1) - \kappa} = +1$, so $r + 1 - \kappa$ is even and $g = (r + 1 - \kappa)/2 \in \mathbb{Z}_{\ge 0}$. Summing the zero orders gives $\sum_C (|C| - 1 - \mathbf{1}_{0 \in C} - \mathbf{1}_{r \in C}) = (r + 1) - \kappa - 2 = r - 1 - \kappa = 2g - 2$.

For (2), we show that $\tau(i) > i$ for every $i \in \{0, \dots, r\}$ outside the $q - 1$ bucket-join vertices $J = \{p^{-1}(e_1), \dots, p^{-1}(e_{q-1})\}$:
- If $i = 0$: $\tau(0) = p^{-1}(1) - 1$. If $p^{-1}(1) = 1$, then run $1$ (hence row $0$ of $L$) would carry the minimum letter $a_1$, making $\mathrm{LF}(0) = 0$ and contradicting single-cycle LF on $n \ge 2$ rows. Hence $p^{-1}(1) \ge 2$, so $\tau(0) \ge 1 > 0$.
- If $1 \le i \le r$ is not the last run of its letter bucket: then $j = p^{-1}(p(i) + 1)$ is the next run of the same letter in $L$. By maximality of runs, $j \ge i + 2$, so $\tau(i) = j - 1 \ge i + 1 > i$.
- If $i = p^{-1}(r)$ (the last run of the maximum letter $a_q$): $\tau(i) = p^{-1}(r + 1) - 1 = r$. If $i = r$, then the last row $n - 1$ of $L$ would carry $a_q$, making $\mathrm{LF}(n - 1) = n - 1$ and contradicting single-cycle LF. Hence $i \le r - 1 < r = \tau(i)$.
- Note that $i = r$ itself is the last run of its letter bucket $a_c$ ($c < q$), so $r \in J$.

Thus every non-increasing step ($\tau(i) \le i$) occurs at a vertex $i \in J$. Every finite cycle of $\tau$ must contain at least one vertex $i$ with $\tau(i) \le i$ (its maximum element), hence intersects $J$. Since $|J| = q - 1$, $\tau$ has at most $q - 1$ cycles, so $\kappa \le q - 1$.

For (3), $L_q$ begins with $z_1 = 1$, followed for each $i = 1, \dots, q - 1$ by $(z_{i+1}, z_i, z_{i+1})$, so adjacent entries are always distinct ($r = 3q - 2$). In 1-based run positions $\{1, \dots, 3q - 2\}$, letter $0$ occurs at $\{3q - 4, 3q - 2\}$ (stable-sort ranks $1, 2$), letter $1$ occurs at $\{1, 3\}$ (ranks $3, 4$), and each intermediate letter $c \in \{2, \dots, q - 1\}$ occurs at $\{3c - 4, 3c - 2, 3c\}$ (ranks $3c - 1, 3c, 3c + 1$). In 0-based rows $\{0, \dots, 3q - 3\}$, $\mathrm{LF}(x) = p(x + 1) - 1$ evaluates to:
- $\mathrm{LF}(0) = 2$; $\mathrm{LF}(3j - 1) = 3j$ and $\mathrm{LF}(3j) = 3j + 2$ for $1 \le j \le q - 2$; $\mathrm{LF}(3q - 4) = 3q - 3$;
- $\mathrm{LF}(3q - 3) = 1$; $\mathrm{LF}(3j - 2) = 3j + 1$ for $1 \le j \le q - 2$; $\mathrm{LF}(3q - 5) = 0$.

Thus $\mathrm{LF}$ is the single $(3q - 2)$-cycle
$$(0 \to 2 \to 3 \to 5 \to 6 \to \dots \to 3q - 4 \to 3q - 3 \to 1 \to 4 \to 7 \to \dots \to 3q - 5 \to 0).$$
Evaluating $\tau(i) = p^{-1}(p(i) + 1) - 1$ directly gives:
- One 5-cycle $(0 \to 3q - 5 \to 3q - 4 \to 3q - 3 \to 3q - 2 \to 0)$ containing both $0$ and $r = 3q - 2$, of zero order $5 - 1 - 1 - 1 = 2$;
- Exactly $q - 2$ disjoint 3-cycles $(3c - 5 \to 3c - 4 \to 3c - 3 \to 3c - 5)$ for $c = 2, \dots, q - 1$, each avoiding $\{0, r\}$ and hence of zero order $3 - 1 = 2$.

Hence $\kappa = 1 + (q - 2) = q - 1$, every zero has order $2$, and $g = ((3q - 2) + 1 - (q - 1))/2 = q$. $\square$

### Theorem 4 (Band Boundary Cochains, Integral Letter-Weight Spanning, and Exact Extra-Cut Support)
*Standing: `independently-proved` (provenance `source-stated` in `1652-chatgpt.md` §2); verified exhaustively on 2,685 primitive cyclic BWTs in `check_pillar2_bwt_suspension_cochains()`.*

Under the hypotheses of Theorem 3, define $\partial : \mathbb{Z}^r \to \mathbb{Z}^\kappa_0$ by $(\partial w)_C = \sum_{i=1}^r w_i (\mathbf{1}_C(i) - \mathbf{1}_C(i - 1))$. Let $\mathbf{u}_C \in \mathbb{Z}^\kappa$ denote the basis vector of cycle $C$, and let $C(v)$ be the cycle containing vertex $v \in \{0, \dots, r\}$.

1. **Constant-drift boundary:** $\partial \mathbf{1} = \mathbf{u}_{C(r)} - \mathbf{u}_{C(0)}$. In particular, $\partial \mathbf{1} = 0$ if and only if $0$ and $r$ belong to the same cycle of $\tau$.
2. **Integral letter-weight spanning:** For each letter $a_s$ ($1 \le s \le q$ in alphabet order), let $\mathbf{e}^{(a_s)} \in \mathbb{Z}^r$ be the indicator cochain of runs labelled $a_s$, and let $b_s \le e_s$ be the first and last ranks of bucket $a_s$ under $p$. Then
   $$\partial \mathbf{e}^{(a_s)} = \mathbf{u}_{C(p^{-1}(e_s))} - \mathbf{u}_{C(p^{-1}(b_s) - 1)},$$
   and for every $1 \le s < q$, $C(p^{-1}(e_s)) = C(p^{-1}(b_{s+1}) - 1)$. Hence the $q$ vectors $\partial \mathbf{e}^{(a_1)}, \dots, \partial \mathbf{e}^{(a_q)}$ form the directed edge-incidence vectors of **one connected walk** from $C(0)$ to $C(r)$ visiting every cycle of $\tau$, and therefore **generate the entire lattice $\mathbb{Z}^\kappa_0$ over $\mathbb{Z}$**.
3. **Topological extra-cut identity ($\hat{r} - r = \|\partial' w_{\mathrm{row}}\|_{0, \mathrm{new}}$):** Refining every maximal run $R_i$ of length $\ell_i$ into $\ell_i$ unit bands yields an $n$-band permutation whose endpoint permutation $\tau'$ on $\{0, \dots, n\}$ preserves the $\kappa$ original cycles (on run endpoints) and introduces $n - r$ new fixed points $v_{\mathrm{new}} \in \{1, \dots, n - 1\}$ (one at each internal gap between row $k - 1$ and row $k$ with $L[k - 1] = L[k]$). Each new fixed point is a regular marked point ($k_{\{v_{\mathrm{new}}\}} = 0$) whose boundary coordinate under the row-weight cochain $w_{\mathrm{row}} \in \mathbb{Z}^n$ is exactly
   $$(\partial' w_{\mathrm{row}})_{\{v_{\mathrm{new}}\}} = w_{\mathrm{row}}(k - 1) - w_{\mathrm{row}}(k).$$
   Consequently, $\hat{r} - r$ equals precisely the number of newly created regular marked points with nonzero boundary coordinate.

*Proof.*
For (1), $\sum_{i=1}^r (\mathbf{u}_{C(i)} - \mathbf{u}_{C(i-1)}) = \mathbf{u}_{C(r)} - \mathbf{u}_{C(0)}$ telescopes directly.

For (2), let $i_1 < i_2 < \dots < i_m$ be the runs of letter $a_s$ in $L$, so $p(i_t) = b_s + t - 1$. For each $1 \le t < m$, $p(i_t) + 1 = p(i_{t+1})$, hence $\tau(i_t) = i_{t+1} - 1$ and $C(i_t) = C(i_{t+1} - 1)$. Therefore
$$\partial \mathbf{e}^{(a_s)} = \sum_{t=1}^m (\mathbf{u}_{C(i_t)} - \mathbf{u}_{C(i_t - 1)}) = \mathbf{u}_{C(i_m)} - \mathbf{u}_{C(i_1 - 1)} = \mathbf{u}_{C(p^{-1}(e_s))} - \mathbf{u}_{C(p^{-1}(b_s) - 1)}.$$
For consecutive letters $a_s, a_{s+1}$, $e_s + 1 = b_{s+1}$ implies $\tau(p^{-1}(e_s)) = p^{-1}(b_{s+1}) - 1$, so $C(p^{-1}(e_s)) = C(p^{-1}(b_{s+1}) - 1)$. Thus the head of edge $s$ equals the tail of edge $s + 1$, forming a walk from $C(p^{-1}(1) - 1) = C(\tau(0)) = C(0)$ to $C(p^{-1}(r)) = C(\tau^{-1}(r)) = C(r)$. By Theorem 3(2), every cycle $C \in \mathrm{Cycles}(\tau)$ contains at least one bucket-join vertex $p^{-1}(e_s)$ ($1 \le s \le q - 1$), so the walk visits every cycle of $\tau$. For any two cycles $X, Y$, summing the edges along a sub-walk between $X$ and $Y$ yields $\pm(\mathbf{u}_Y - \mathbf{u}_X)$ as a $\mathbb{Z}$-linear combination of $\{\partial \mathbf{e}^{(a_s)}\}$; since differences $\mathbf{u}_Y - \mathbf{u}_X$ generate $\mathbb{Z}^\kappa_0$ over $\mathbb{Z}$, letter-constant cochains span $\mathbb{Z}^\kappa_0$ integrally.

For (3), at an internal gap $k \in \{1, \dots, n - 1\}$ with $L[k - 1] = L[k]$, stable sorting places row $k$ immediately after row $k - 1$, so $p_{\mathrm{row}}(k) + 1 = p_{\mathrm{row}}(k + 1)$ (in 1-based band indices $1 \dots n$ where band $k$ is row $k - 1$ and band $k + 1$ is row $k$). Thus $\tau'(k) = p_{\mathrm{row}}^{-1}(p_{\mathrm{row}}(k) + 1) - 1 = (k + 1) - 1 = k$, so $\{k\}$ is a 1-cycle of $\tau'$ avoiding $\{0, n\}$ (zero order $1 - 1 = 0$). In the sum for $(\partial' w_{\mathrm{row}})_{\{k\}}$, band $k$ contributes $+w_{\mathrm{row}}(k - 1)$ at its right endpoint $k$ and band $k + 1$ contributes $-w_{\mathrm{row}}(k)$ at its left endpoint $k$, giving $w_{\mathrm{row}}(k - 1) - w_{\mathrm{row}}(k)$. This is nonzero iff row $k - 1$ and row $k$ have distinct weights inside the same letter run, which happens at exactly $\hat{r} - r$ internal gaps. $\square$

### Theorem 5 (Complete Independence of Peripheral Obstruction and Intra-Run Weighted Excess in RLE1)
*Standing: `independently-proved`; both witnesses verified in `check_pillar2_bwt_suspension_cochains()`.*

Under bzip2 RLE1 (with anchored row weights $w_{\mathrm{row}}(k) = e_{(\mathrm{rot}[k] - 1) \bmod n}$ on $L$):

1. **Nonzero drift-invariant peripheral obstruction with zero intra-run weighted excess ($\hat{r} - r = 0$):** Take the 7-byte primitive cyclic text $T = (2, 2, 2, 2, 5, 3, 3)$ ($n = 7$, $q = 3$). Its anchored RLE1 weights in text order are $(1, 1, 1, 1, 5, 1, 1)$ (byte `5` at text position $4$ is the sole count byte). Its cyclic BWT is $L = (3, 2, 2, 2, 3, 5, 2)$ with $r = 5$ runs (including the non-trivial length-3 run $R_2 = (2, [1, 4))$):

   | Row $k$ | Rotation | Text pos | $L[k]$ | $L$-pos | $w_L(k)$ | Run $R_i$ | $\mathrm{LF}(k)$ |
   |---:|---|---:|---:|---:|---:|---:|---:|
   | 0 | `(2,2,2,2,5,3,3)` | 0 | 3 | 6 | 1 | $R_1$ | 4 |
   | 1 | `(2,2,2,5,3,3,2)` | 1 | 2 | 0 | 1 | $R_2$ | 0 |
   | 2 | `(2,2,5,3,3,2,2)` | 2 | 2 | 1 | 1 | $R_2$ | 1 |
   | 3 | `(2,5,3,3,2,2,2)` | 3 | 2 | 2 | 1 | $R_2$ | 2 |
   | 4 | `(3,2,2,2,2,5,3)` | 6 | 3 | 5 | 1 | $R_3$ | 5 |
   | 5 | `(3,3,2,2,2,2,5)` | 5 | 5 | 4 | **5** | $R_4$ | 6 |
   | 6 | `(5,3,3,2,2,2,2)` | 4 | 2 | 3 | 1 | $R_5$ | 3 |

   Here every original BWT run has constant weight $w = (1, 1, 1, 5, 1)$ (in particular both internal gaps of $R_2$ have difference $1 - 1 = 0$), so **$\hat{r} - r = 0$**. Yet $\tau = [1, 2, 4, 3, 5, 0]$ has $\kappa = 2$ cycles $C_0 = (0\; 1\; 2\; 4\; 5)$ ($k_{C_0} = 2$) and $C_1 = (3)$ ($k_{C_1} = 0$), genus $g = 2$. Since $0, 5 \in C_0$, $\partial \mathbf{1} = (0, 0)$, while run $R_4$ connects $3 \in C_1$ to $4 \in C_0$, giving
   $$\partial(w - \lambda \mathbf{1}) = \partial w = (5 - 1)(\mathbf{u}_{C_0} - \mathbf{u}_{C_1}) = (4, -4) \neq (0, 0) \qquad \forall\, \lambda \in \mathbb{Q}.$$

2. **Zero peripheral obstruction ($\partial w = 0$) with linear intra-run weighted excess ($\hat{r} - r = \Theta(n)$):** For every integer $m \ge 1$, take the primitive cyclic text $T_m = 2^{5m}\, 5$ ($n = 5m + 1$, $q = 2$). Its cyclic BWT has $r = 2$ runs ($L = 5\, 2^{5m}$), so by Theorem 3(2) $\kappa = 1$ and $\partial w = (0)$ identically for every band cochain. Yet inside the length-$5m$ run of `2`, every fifth text position $4, 9, \dots, 5m - 1$ is a count byte of weight $2$ while the remaining $4m$ positions are literals of weight $1$, creating $2m - 1$ internal weight transitions in $L$—so **$\hat{r} - r = 2m - 1 = \Theta(n)$** (checked for $m = 2, 4, 8, 16$ giving $\hat{r} - r = 3, 7, 15, 31$).

*Proof.*
Both items follow by direct calculation of the sorted rotations, RLE1 weights, $\tau$, and $\partial$, verified identically in `check_pillar2_bwt_suspension_cochains()`. For $T_m = 2^{5m} 5$, the lexicographically sorted rotations are $2^{5m} 5 < 2^{5m-1} 5 2 < \dots < 2 5 2^{5m-1} < 5 2^{5m}$, starting at text positions $0, 1, 2, \dots, 5m$ in exact ascending order. Hence row $0$ has $L[0] = T[5m] = 5$, and every row $k \in \{1, \dots, 5m\}$ has $L[k] = T[k - 1] = 2$ with anchored RLE1 weight $w_L(k) = w_{\mathrm{text}}(k - 1)$. Therefore $w_L(1 \dots 5m)$ is the $m$-fold repetition of $(1, 1, 1, 1, 2)$: each of the first $m - 1$ blocks creates two internal weight transitions ($1 \to 2$ and $2 \to 1$), and the final block creates one ($1 \to 2$), yielding exactly $2(m - 1) + 1 = 2m - 1$ internal weight transitions inside the single run of `2`, so $\hat{r} - r = 2m - 1$. $\square$

---

## Summary Table

| Result | Exact Formula / Bound | Worked RLE1 Instantiation |
|---|---|---|
| Multi-stretch bit lower bound (Thm. 1) | $\ge \lceil \log_2 \binom{L-1}{M-1} \rceil = \Omega(M \log(L/M))$ bits | $T(\mathbf{c}) = 9^4 W(\mathbf{c})\#W(\mathbf{c})\$$: $L = 5K$, $H = 2M + 1$, $r = 9$ (constant in $K$ at $M = 3$), slope $0$, $\ge \lceil \log_2 \binom{K-1}{M-1} \rceil$ bits |
| Stretch-location comparisons (Thm. 2) | $\ge \lceil \log_2 M \rceil$ probes (tight via binary search + $O(1)$ lap division) | $0$ probes on single stretch vs. $\lceil \log_2 M \rceil$ on $M$ heterogeneous stretches |
| BWT-suspension stratum (Thm. 3) | $\tilde{\tau} = [\sigma^{-1}, \tilde{p}^{-1}] \implies 2 \mid (r + 1 - \kappa)$; $\kappa \le q - 1$ | Sharp at $n = r = 3q - 2$ with $q - 1$ order-2 zeros ($g = q$) |
| Band boundary & extra cuts (Thm. 4) | $\{\partial \mathbf{e}^{(a)}\}$ span $\mathbb{Z}^\kappa_0$ over $\mathbb{Z}$; $\hat{r} - r = \|\partial' w_{\mathrm{row}}\|_{0,\mathrm{new}}$ | Exact on all 2,685 checked primitive cyclic BWTs |
| Cohomological independence (Thm. 5) | $\partial(w - \lambda \mathbf{1}) = 0 \;\not\!\Longleftrightarrow\; \hat{r} - r = 0$ | `(2,2,2,2,5,3,3)`: $\partial w = (4,-4)$, $\partial \mathbf{1} = 0$, $\hat{r} - r = 0$; `2^(5m)5`: $\kappa = 1$, $\partial w = 0$, $\hat{r} - r = 2m - 1$ |
