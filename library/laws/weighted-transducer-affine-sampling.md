# Affine Sampling of Weighted Finite-State Transducers Along BWT Forward Chains

- **id:** `weighted-transducer-affine-sampling`
- **kind:** `law` (theorems, sharpened transfer bound, access-model separation, and checked obstructions)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$, transition function $\delta : Q \times A \to Q$ (extended to $Q \times A^* \to Q$), and step weight $w : Q \times A \to G$ valued in an abelian group $(G, +)$ (for decoded byte lengths, $(G, +) = (\mathbb{Z}, +)$), extended additively by $w(q, \varepsilon) = 0$ and $w(q, ua) = w(q, u) + w(\delta(q, u), a)$.
  - $T = T[0 \dots n-1] \in A^n$: input text terminated by a unique least endmarker $T[n] = \$ \notin A$.
  - $\mathrm{SA}[0 \dots n]$ and $\mathrm{rank}[0 \dots n]$: suffix array of $T\$$ and its inverse ($\mathrm{SA}[\mathrm{rank}[p]] = p$); $\mathrm{BWT}[i] = T[\mathrm{SA}[i] - 1]$ if $\mathrm{SA}[i] > 0$ else $\$$; $r$: number of maximal equal-letter runs in $\mathrm{BWT}$.
  - $\Phi^+(p) = \mathrm{SA}[\mathrm{rank}[p] + 1]$ for $p \in \{0, \dots, n\} \setminus \{\mathrm{SA}[n]\}$: successor in suffix order.
  - $q_i = \delta(q_0, T[0 \dots i-1])$ and $Z_i = w(q_0, T[0 \dots i-1])$ ($0 \le i \le n$, $Z_0 = 0$): true entering state and cumulative output offset at cut $i$; relative offset $D(p) = Z_{\Phi^+(p)} - Z_p$ and along a shared factor $W$ at $(p, q)$, $D(j) = Z_{q+j} - Z_{p+j}$.
  - $\rho(T)$: number of Kolpakov–Kucherov runs (maximal periodicities $(i, e, p)$ with smallest period $p$ and $e - i \ge 2p$).
  - $H(T)$: number of maximal unary runs $x^m$ with $m \ge 4$ in $T$ (bzip2 RLE1 long blocks).
- **standing:** `independently-proved` (all theorems, proofs, and obstructions below), with `computational-evidence` from [`library/realisations/weighted_transducer_affine_sampling_check.py`](../realisations/weighted_transducer_affine_sampling_check.py); problem provenance and prior RLE1/Thue checks `source-stated` in the pinned mibz2 journal.
- **statement:** On a single known periodic stretch $u^\infty$ ($\ell = |u|$), the relative offset $D(j) = Z_{q+j} - Z_{p+j}$ of any entering state pair $(s, t)$ obeys an exact affine-periodic law after at most $\mu \le |Q| - 1$ transient laps, with pair cycle length $h = \mathrm{lcm}(h_s, h_t) \le \max(|Q|, \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil)$, and factors into two single-state periodic profiles reducing shared table space from $\Theta(|Q|^2\ell)$ to $O(|Q|\ell + |Q|^2)$ with $O(1)$ evaluation once the within-stretch offset $j$ is known (Theorem 1). Across an arbitrary text $T$, the $n$ adjacent SA pairs partition into exactly $r - 1$ maximal forward chains; any partition of $T$ into $M$ periodic or pair-constant intervals induces at most $(r - 1) + (M - 1) = r + M - 2$ affine chain segments via one-sided cuts (Theorem 2), which sharpens the bzip2 RLE1 segment bound from $(r - 1) + 6H$ to $(r - 1) + 2H$ using a length-$\le 4$ prefix transient on non-unary segments (Corollary 2.1). Locating the stretch and offset $j$ is not free: under input-position $\Phi$-queries (Model A) it costs one predecessor query $T_{\text{pred}}(S, n)$ over $S$ segment starts plus $O(1)$ division for the lap number; under BWT-row-only queries (Model B) neither stretch nor lap number is available without SA access; under output-offset-only queries (Model C) zero weights destroy injectivity even in RLE1, while strictly positive weights admit monotone inversion (Theorem 3). Finally, no unconditional $O(r)$ or $O(r + \rho(T))$ affine-record bound holds: four explicit obstructions separate aperiodic drift ($\rho = 0$), large within-period tables ($\Omega(\ell)$ on one stretch), Garden-of-Eden entry phases (blocking phase-$0$ table sharing unless counting such phases or paying $O(\log \ell)$ via a balanced monoid tree), and repeated slope-switching crossings in RLE1 ($\Omega(m)$ segments/space at $r = O(\log m)$ invariant in lap count $k$, while $\rho = \Theta(n)$ on 4-run Fibonacci words with $H = 0$) (Theorem 4).
- **hypotheses:** Deterministic finite-state transition function $\delta : Q \times A \to Q$; additive weights $w : Q \times A \to (G, +)$ (with $(G, +) = (\mathbb{Z}, +)$ for order/inversion results); unique least endmarker $\$$; word-RAM model with word size $\Theta(\log n)$ for lookup complexity accounting.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/`)
  - Upstream affine-toehold provenance: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-routing-and-spelling/README.md` §§15:51Z–16:21Z, `affine_toehold_check.py`).
- **dependencies:**
  - Executable verification and witnesses: [`library/realisations/weighted_transducer_affine_sampling_check.py`](../realisations/weighted_transducer_affine_sampling_check.py)
  - Investigation log: [`research/transducers-and-sequential-functions/weighted-transducer-affine-sampling/README.md`](../../research/transducers-and-sequential-functions/weighted-transducer-affine-sampling/README.md)

---

## 1. Reader Access Models and Record Specification

At a cut in the text, the feasibility and cost of recovering an exact offset from a compact affine record depend critically on **what coordinate the reader already holds**. We separate three query interfaces for transporting an offset across an adjacent suffix-array pair $(p, q) = (\mathrm{SA}[i], \mathrm{SA}[i+1])$:

1. **Model A (Input-position $\Phi$-query — the weighted r-index interface).**
   - *Reader knows:* the exact input text position $p \in \{0, \dots, n\} \setminus \{\mathrm{SA}[n]\}$ (and, when computing $Z_q$ directly, the already-known offset $Z_p$).
   - *Reader wants:* the suffix-order successor $q = \Phi^+(p)$ and the exact relative offset $D(p) = Z_q - Z_p$ (equivalently $Z_q = Z_p + D(p)$).
2. **Model B (BWT-row query).**
   - *Reader knows:* only the BWT/SA row index $i = \mathrm{rank}[p] \in \{0, \dots, n-1\}$ (not the text coordinate $p$).
   - *Reader wants:* $D(\mathrm{SA}[i]) = Z_{\mathrm{SA}[i+1]} - Z_{\mathrm{SA}[i]}$ (or the stretch and lap number containing row $i$).
3. **Model C (Output-offset query).**
   - *Reader knows:* only the cumulative output offset $Z_p$ (not the input coordinate $p$ or BWT row $i$).
   - *Reader wants:* $p$ and/or $D(p) = Z_{\Phi^+(p)} - Z_p$.

### What an Affine Segment Record Must Supply

Given a forward-chain segment covering $L \ge 1$ consecutive adjacent pairs $(p_0 + j, q_0 + j)$ ($0 \le j < L$) along which the shared input word $W = T[p_0 \dots p_0 + L - 2] = T[q_0 \dots q_0 + L - 2]$ is a prefix of $u^\infty$ ($\ell = |u| \ge 1$), an **affine segment record** supplies:

- **Anchor coordinates and base offset ($O(1)$ words):** segment start $p_0$, companion start $q_0$, length $L$, base offset $D_0 = Z_{q_0} - Z_{p_0}$.
- **Periodic parameters ($O(1)$ words):** period length $\ell$, transient lap count $\mu$, cycle lap count $h$, cycle drift (slope) $K \in G$, and entry phase $\phi \in \{0, \dots, \ell - 1\}$ (if sharing a stretch table aligned to phase $0$).
- **Within-period / transient corrections:** either a flat transient table $T[0 \dots \mu\ell]$ plus within-cycle table $C[0 \dots h\ell - 1]$, or a pointer to a shared single-state 1-lap table $P_u$ plus orbit arrays (Theorem 1b) and, when $\phi > 0$, partial-lap handling (Obstruction 3).

---

## 2. Single Known Periodic Stretch vs Multi-Stretch Chains

### Theorem 1 (Exact Affine-Periodic Law and Single-State Factorisation)
*Standing: `independently-proved`; checked in `check_single_stretch_and_factorisation()`.*

Let $M = (Q, A, \delta, w)$ be a deterministic additive-weight transducer, $u \in A^\ell$ ($\ell \ge 1$) a period word, and $(s, t) \in Q^2$ an ordered pair of entering states on a shared prefix of $u^\infty$. Let $f_u(x) = \delta(x, u)$ be the one-lap state map. For each $x \in Q$, its orbit under $f_u$ has preperiod $\mu_x \ge 0$, cycle length $h_x \ge 1$ with $\mu_x + h_x \le |Q|$, and cycle weight $W_x = w(f_u^{\mu_x}(x), u^{h_x}) \in G$.

1. **(a) Pair-orbit affine law.** Set $\mu = \max(\mu_s, \mu_t)$, $h = \mathrm{lcm}(h_s, h_t)$, and
   $$K = \frac{h}{h_t} W_t - \frac{h}{h_s} W_s \in G.$$
   Let $(s^*, t^*) = (f_u^\mu(s), f_u^\mu(t))$ be the cycle-entry pair, $T[j] = w(t, u^\infty[0..j-1]) - w(s, u^\infty[0..j-1])$ for $0 \le j \le \mu\ell$, and $C[v] = w(t^*, u^\infty[0..v-1]) - w(s^*, u^\infty[0..v-1])$ for $0 \le v < h\ell$. Then for every $j \ge 0$:
   $$D(j) - D(0) = \begin{cases} T[j], & 0 \le j < \mu\ell, \\ T[\mu\ell] + \left\lfloor \dfrac{j - \mu\ell}{h\ell} \right\rfloor K + C\big[(j - \mu\ell) \bmod (h\ell)\big], & j \ge \mu\ell. \end{cases}$$
   Moreover, $\mu \le |Q| - 1$ and
   $$h \le \max\!\left(|Q|,\; \left\lfloor \frac{|Q|}{2} \right\rfloor \left\lceil \frac{|Q|}{2} \right\rceil\right),$$
   and this bound on $h$ is tight for every $|Q| \ge 5$ with coprime summands $a + b = |Q|$ (witnessed for $|Q| = 5, 7, 10$ giving $h = 6, 12, 21$).

2. **(b) Single-state factorisation.** Storing once per period word $u$ the 1-lap prefix-weight table $P_u[q][\tau] = w(q, u[0..\tau-1])$ ($q \in Q$, $0 \le \tau \le \ell$, total size $|Q|(\ell + 1)$ words) together with each state's lap orbit $(f_u^r(x), w(x, u^r))$ for $0 \le r < \mu_x + h_x$ ($\le |Q|^2$ words across all $x \in Q$), we recover $D(j) = D(0) + W_t(j) - W_s(j)$ for every $j \ge 0$ in $O(1)$ time (two integer divisions, two lookups, and additions), writing $j = q_{\text{lap}}\ell + \tau$ ($0 \le \tau < \ell$):
   $$W_x(j) = \begin{cases} w(x, u^{q_{\text{lap}}}) + P_u[f_u^{q_{\text{lap}}}(x)][\tau], & q_{\text{lap}} < \mu_x, \\ w(x, u^{\mu_x + r_{\text{lap}}}) + k_x W_x + P_u[f_u^{\mu_x + r_{\text{lap}}}(x)][\tau], & q_{\text{lap}} = \mu_x + k_x h_x + r_{\text{lap}},\; 0 \le r_{\text{lap}} < h_x. \end{cases}$$
   This reduces table storage for a stretch from $\Theta(|Q|^2 \ell)$ (pair table $C$) to $O(|Q|\ell + |Q|^2)$ for all entering pairs simultaneously.

*Proof.*
For (a), by definition of $\mu_x, h_x$, for every $m \ge \mu_x$ we have $f_u^{m + h_x}(x) = f_u^m(x)$. Since $\mu = \max(\mu_s, \mu_t)$ and $h = \mathrm{lcm}(h_s, h_t)$ is a common multiple of $h_s$ and $h_t$, both coordinates satisfy $f_u^{\mu + kh}(s) = s^*$ and $f_u^{\mu + kh}(t) = t^*$ for all $k \ge 0$. By additivity of $w$, each $h$-lap block $u^h$ starting from $(s^*, t^*)$ contributes $w(t^*, u^h) - w(s^*, u^h) = (h/h_t) W_t - (h/h_s) W_s = K$ identically, and the remaining prefix $u^\infty[0..v-1]$ contributes $C[v]$, yielding the displayed formula. For the bounds: $\mu_x \le |Q| - 1$ since the $\mu_x + 1$ states $x, f_u(x), \dots, f_u^{\mu_x}(x)$ are distinct and the cycle has size $h_x \ge 1$. For $h$: if $s$ and $t$ enter the same cycle of $f_u$, then $h_s = h_t \le |Q|$ so $h = h_s \le |Q|$; if they enter disjoint cycles, then $h_s + h_t \le |Q|$ and $\mathrm{lcm}(h_s, h_t) \le h_s h_t \le \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil$. Tightness follows from a single-letter transducer with two disjoint cycles of coprime lengths $a, b$ ($a + b = |Q|$).
For (b), $D(j) - D(0) = w(t, u^\infty[0..j-1]) - w(s, u^\infty[0..j-1]) = W_t(j) - W_s(j)$. Writing $u^\infty[0..j-1] = u^{q_{\text{lap}}} u[0..\tau-1]$ and splitting $q_{\text{lap}} - \mu_x = k_x h_x + r_{\text{lap}}$ for $q_{\text{lap}} \ge \mu_x$ gives $W_x(j) = w(x, u^{\mu_x + r_{\text{lap}}}) + k_x W_x + w(f_u^{\mu_x + r_{\text{lap}}}(x), u[0..\tau-1])$ by additivity and periodicity of $f_u^{\mu_x + \cdot}(x)$. $\square$

### Worked Example: bzip2 RLE1 on Periodic Stretches

In bzip2 RLE1, states are `(-1, 0)` (fresh) and `(prev, streak)` ($1 \le \text{streak} \le 4$): when $\text{streak} = 4$, the next byte $x$ is a repeat count emitting weight $x$ and transitioning to `(-1, 0)`; otherwise $x$ emits weight $1$ and increments/resets the literal streak. Three periodic regimes already occur inside RLE1:

1. **Unary block $x^m$ ($u = x$, $\ell = 1$):** Every entering state immediately enters the same 5-cycle of weight $4 + x$, so $\mu \le 1$, $h = 5$, and **slope $K = (4 + x) - (4 + x) = 0$**. Relative offsets never drift; they oscillate with period $5$ and amplitude $|x - 1|$.
2. **Two-run drifting period $u = a^4 b^4$ ($a \neq b$, $\ell = 8$):** Entering from `not-pending` (`(-1, 0)`) gives lap weight $4 + b + 3 = b + 7$ and exits `(b, 3)` (not-pending); entering from `pending` (`(c, 4)`) gives lap weight $a + 3 + 4 = a + 7$ and exits `(b, 4)` (pending). Thus $\mu = 0$, $h = 1$, and **nonzero slope $K = a - b$** per 8-byte lap!
3. **Three-run swapping period $u = a^4 b^4 c^4$ ($a, b, c$ distinct, $\ell = 12$):** Each lap swaps `not-pending` and `pending`, so $\mu = 0$, **$h = 2$** (period $24$ bytes), and **slope $K = 0$** (the single-lap offset difference cancels over two laps).

### Separation: Single Stretch vs Multi-Stretch Chain

When a single forward chain crosses multiple periodic stretches $u_1^{e_1} v_1 u_2^{e_2} \cdots v_{m-1} u_m^{e_m}$ separated by bridges $v_i$, a single affine record cannot span across stretch boundaries:
- **Bridge effects in RLE1** (verified on $u = 2^4 5^4$ with initial slope $K = -3$):
  - $v = c^5$ ($c = 7$, residue $0 \bmod 5$): preserves `(not-pending, pending)` → slope stays $-3$ (**keep**), shifting only base offset.
  - $v = c^4$ (residue $4 \bmod 5$): swaps `(not-pending, pending)` → slope negates to $+3$ (**swap**).
  - $v = c$ (residue $1 \bmod 5$): merges both states onto the same trajectory on $a^4$ → slope collapses to $0$ (**merge**).
- **Why chain-start + text-stretch records do not suffice for $O(1)$ cross-stretch lookup:** Suppose we store only one base record at each of the $r - 1$ chain starts plus separate descriptions of the $m$ text stretches (without per-crossing records). Knowing the chain start $(p_{\text{ch}}, q_{\text{ch}})$ and the stretch $u_k^{e_k}$ containing $p$ does **not** determine the entering state pair $(q_{b_k}, q_{q_{\text{ch}} + (b_k - p_{\text{ch}})})$ or the base offset $D(b_k)$ at the entrance $b_k$ of stretch $k$, because both depend on the cumulative composition of all preceding stretches $1, \dots, k - 1$ along that chain. Computing them on the fly requires $\Omega(k)$ sequential compositions (or $O(\log m)$ with a balanced composition tree of size $\Theta(m)$ over the chain's crossings, which still pays $\Omega(m)$ space).

---

## 3. Vertex-Chain Decomposition and the One-Sided Transfer Theorem

### Lemma 2.0 (Exact Vertex-Chain Decomposition)
*Standing: `independently-proved`; verified on all 19,030+ texts in `vertex_forward_chains()`.*

Define the directed $\Psi$-adjacency graph $G_T = (V, E)$ on the $n$ adjacent suffix-array pairs $V = \{0, 1, \dots, n - 1\}$ (identifying vertex $i$ with $(p_i, q_i) = (\mathrm{SA}[i], \mathrm{SA}[i+1])$) by placing an edge $i \to i'$ iff $p_i, q_i < n$, $T[p_i] = T[q_i]$, and $\mathrm{rank}[q_i + 1] = \mathrm{rank}[p_i + 1] + 1$ (with $i' = \mathrm{rank}[p_i + 1]$). Then:
1. $|E| = (n + 1) - r$.
2. Every vertex has in-degree $\le 1$ and out-degree $\le 1$, and $G_T$ is acyclic (every edge advances $(p, q) \mapsto (p + 1, q + 1)$).
3. $G_T$ decomposes into **exactly $r - 1$** vertex-disjoint directed paths (forward chains, including 1-vertex chains of 0 edges), whose lower-SA coordinates $p_i$ form a disjoint partition of $\{0, \dots, n\} \setminus \{\mathrm{SA}[n]\}$.

*Proof.*
An adjacent pair $(k, k+1)$ of BWT rows satisfies $\mathrm{BWT}[k] = \mathrm{BWT}[k+1] = c \in A$ iff $\mathrm{SA}[k], \mathrm{SA}[k+1] > 0$ and $T[\mathrm{SA}[k]-1] = T[\mathrm{SA}[k+1]-1] = c$ (since $\$$ occurs once). Prepending the same letter $c$ preserves suffix-array adjacency, so $p = \mathrm{SA}[k] - 1$, $q = \mathrm{SA}[k+1] - 1$ satisfy $\mathrm{rank}[q] = \mathrm{rank}[p] + 1$ and give a unique edge $\mathrm{rank}[p] \to k$ in $E$. Conversely, every edge $i \to i'$ arises from $\mathrm{BWT}[i'] = \mathrm{BWT}[i' + 1] = T[p_i]$. Hence $|E|$ equals the number of equal adjacent BWT pairs, which is $(n + 1) - r$. Because $G_T$ is a forest of directed paths on $n$ vertices with $n + 1 - r$ edges, the number of connected components (chains) is $n - (n + 1 - r) = r - 1$. Since $\mathrm{SA}$ is a bijection on $\{0, \dots, n\}$, each $p \in \{0, \dots, n\} \setminus \{\mathrm{SA}[n]\}$ appears as $p_i$ for the unique vertex $i = \mathrm{rank}[p]$. $\square$

### Theorem 2 (One-Sided Transfer Bound for Periodic Decompositions)
*Standing: `independently-proved`; checked in `check_rle1_transfer_bounds()`.*

Let $0 = b_0 < b_1 < \dots < b_{M-1} < b_M = n$ partition $[0, n)$ into $M$ contiguous character intervals $I_m = [b_m, b_{m+1})$ ($0 \le m < M$), with $M - 1$ interior cut points $\mathcal{C} = \{b_1, \dots, b_{M-1}\}$. Assign each vertex $i \in V$ with $p_i < n$ to the region $m$ containing $p_i$, and assign the endmarker vertex $p_i = n$ to region $M - 1$. Split every forward chain immediately before each vertex $i'$ with $p_{i'} \in \mathcal{C}$ (one-sided cut on the lower-SA coordinate only). Then:

1. **Segment count:** The total number of resulting chain segments covering all $n$ adjacent SA pairs is at most
   $$S \le (r - 1) + (M - 1) = r + M - 2.$$
2. **Region containment:** Every character $T[p_i]$ consumed by an edge $i \to i'$ inside a segment of region $m$ lies strictly inside $I_m = [b_m, b_{m+1})$, and equals $T[q_i]$.
3. **Exact affine representation on periodic intervals:** If $I_m$ has period word $u_m$ of length $\ell_m$, then every segment in region $m$ shares a common factor of $u_m^\infty$ at both $p$ and $q$, and therefore obeys Theorem 1 using its entering state pair $(q_{p_0}, q_{q_0})$ **without cutting when $q + j$ crosses $\mathcal{C}$**.
4. **Disjoint start keys:** The segment-start positions $P_{\text{start}} = \{p_0(\sigma) : \sigma \in \mathcal{S}\}$ are $S$ distinct integers in $\{0, \dots, n\}$ whose intervals $[p_0(\sigma), p_0(\sigma) + L(\sigma))$ partition $\{0, \dots, n\} \setminus \{\mathrm{SA}[n]\}$.

*Proof.*
Each interior cut $b_m \in \mathcal{C}$ equals $p_{i'}$ for at most one vertex $i' = \mathrm{rank}[b_m] \in V$, which has in-degree at most $1$ in $G_T$. Deleting the incoming edge into $i'$ (if present) splits at most one chain, increasing the component count by at most $1$. Starting from $r - 1$ chains (Lemma 2.0) and deleting at most $M - 1$ edges gives $S \le (r - 1) + (M - 1) = r + M - 2$. For region containment: an uncut edge $i \to i'$ has $p_{i'} = p_i + 1 \notin \mathcal{C}$. If $m < M - 1$, both $p_i$ and $p_i + 1$ lie in $[b_m, b_{m+1})$, so $p_i \in [b_m, b_{m+1} - 1) \subset I_m$; if $m = M - 1$, $p_i \in [b_{M-1}, n - 1] = I_{M-1}$ even when $p_{i'} = n$. Since $T[p_i] = T[q_i]$ on every chain edge, the shared word consumed along the segment is a factor of $T[b_m \dots b_{m+1} - 1]$. Disjointness of $[p_0(\sigma), p_0(\sigma) + L(\sigma))$ follows from Lemma 2.0(3). $\square$

### Corollary 2.1 (Sharpened One-Sided RLE1 Bound: $S \le (r - 1) + 2H$)
*Standing: `independently-proved`; exhaustively checked on 18,030 texts + 1,000 seeded texts in `check_rle1_transfer_bounds()`.*

For bzip2 RLE1, placing cuts $\mathcal{C}$ solely at the interior starts and ends of the $H$ maximal unary runs $x^m$ ($m \ge 4$) yields $|\mathcal{C}| \le 2H$, hence at most
$$S_{\text{RLE1, 1-sided}} \le (r - 1) + 2H$$
constant-size ($O(1)$-word) segments covering all $n$ adjacent SA pairs (tightening the zero-transient two-sided bound $(r - 1) + 6H$ by a factor of $3$ on the $H$ term):
- On every **unary segment** ($I_m = x^m$, $m \ge 4$), all consumed characters are $x$, so $D(j) - D(0) = w_{\text{unary}}(q_{q_0}, x, j) - w_{\text{unary}}(q_{p_0}, x, j)$ is purely period-5 with slope $0$ ($O(1)$ words).
- On every **non-unary segment** ($I_m$ contains no $x^4$ for any byte $x$), **every non-unit weight emitted by either $q_{p_0}$ or $q_{q_0}$ occurs within the first $4$ consumed bytes ($j \in \{0, 1, 2, 3\}$)**; for all $j \ge 4$, $D(j) = D(4)$ is identically constant! Storing a length-$\le 4$ prefix table $T[0 \dots \min(4, L - 1)]$ ($O(1)$ words) yields exact reconstruction at every cut.

*Proof.*
Let $W = T[p_0 \dots p_0 + L - 2] = T[q_0 \dots q_0 + L - 2]$ be the word consumed on a non-unary segment. Since $W$ is a factor of $I_m$, $W$ contains no $x^4$ for any byte $x$. Write $W = a^c b \cdots$ where $1 \le c \le 3$ and $b \neq a$ (if $W$ is purely $a^c$, then $L - 1 = c \le 3 < 4$ and every cut lies in $j \le 3$). For any entering RLE1 state $(y, s)$: during $a^c b$ (bytes $0, \dots, c$ with $c \le 3$), after reading $b$ at index $c \le 3$, the state is either `(-1, 0)` (if $b$ was consumed as a count byte) or `(b, 1)` (if $b$ was read as a literal). Because $W$ contains no $b^4$, at most $2$ more $b$'s immediately follow index $c$, so from either `(-1, 0)` or `(b, 1)` the streak on $b$ reaches at most $3 < 4$, emitting weight $1$ on each $b$ and entering the next distinct letter $d \neq b$ as `(d, 1)` (synchronized!). Thereafter, since no letter occurs $4$ times consecutively in $W$, neither trajectory can ever reach $\text{streak} = 4$. Thus both $p_0 + j$ and $q_0 + j$ emit weight $1$ for all $j \ge c + 1$ (in particular all $j \ge 4$), so $D(j) = D(4)$ for every $j \ge 4$. $\square$

*Computational evidence:* Checked on all 8,190 binary words over `{0, 5}` (lengths $1 \dots 12$), all 9,840 ternary words over `{1, 2, 255}` (lengths $1 \dots 8$), and 1,000 seeded random/run-heavy texts: 0 errors across all predecessor $\Phi$-queries; 126,081 one-sided segments vs 133,558 two-sided segments (strict savings on 3,426 exhaustive texts); $\max S_1 / (r - 1 + 2H) = 1.000$ (tight).

---

## 4. Charging Stretch Lookup, Lap Number, and Access-Model Separations

### Theorem 3 (Query Complexity Ledger and Access-Model Separations)
*Standing: `independently-proved` (with standard word-RAM predecessor bounds cited); witnesses checked in `check_access_models_and_bridges()`.*

Let $\mathcal{S}$ be an affine segment index with $S = |\mathcal{S}|$ segments covering all $n$ adjacent SA pairs.

1. **Model A (reader knows $p$ and $Z_p$):**
   - *Finding the stretch and within-stretch offset $j$:* By Theorem 2(4), the segment covering $p$ is uniquely identified by $\sigma(p) = \mathrm{pred}_{P_{\text{start}}}(p) = \max\{p_0 \in P_{\text{start}} : p_0 \le p\}$, and $j = p - p_0(\sigma)$. This costs **one predecessor query** $T_{\text{pred}}(S, n)$ over $S$ keys in $[0, n]$ — **not $O(1)$**:
     - sorted array + binary search: $O(S)$ words, $O(\log S)$ time;
     - y-fast trie / van Emde Boas: $O(S)$ words, $O(\log\log n)$ (or $O(\log\log(n/S))$) time;
     - cell-probe lower bound (Pătraşcu–Thorup, STOC 2006): $\Omega(\min(\log\log(n/S), \log S / \log\log n))$ for $O(S \operatorname{polylog} S)$ space.
   - *Finding the lap number $k$ and phase $v$:* Once $j = p - p_0(\sigma)$ is known, computing $k = \lfloor (j - \mu\ell)/(h\ell) \rfloor$ and $v = (j - \mu\ell) \bmod (h\ell)$ (or single-state $q_{\text{lap}} = \lfloor j / \ell \rfloor$, $\tau = j \bmod \ell$) takes $O(1)$ integer arithmetic on a word-RAM.
   - *Evaluating the correction:* $O(1)$ time with flat tables (at space cost charged in Section 5), or $O(\log \ell)$ time if partial first-lap queries use a balanced monoid segment tree (Obstruction 3).
   - *Total Model A query time:* $T_{\text{pred}}(S, n) + O(1)$ (flat tables) or $T_{\text{pred}}(S, n) + O(\log \ell)$ (shared monoid tree).

2. **Model B (reader knows only BWT row $i = \mathrm{rank}[p]$):**
   - Knowing $i$ alone does not supply $p$, $\sigma(p)$, $j$, or $k$: two adjacent BWT rows $i, i + 1$ in the same BWT run generally sit on unrelated chains at unrelated offsets $j$. Without an auxiliary SA-access structure (or walking LF up to $\Theta(n)$ steps to a sampled anchor), an affine segment table cannot even be indexed by $i$.

3. **Model C (reader knows only output offset $Z_p$):**
   - *Non-injectivity obstruction when zero weights exist (including RLE1):* If $w(q, a) = 0$ is reachable, $p \mapsto Z_p$ is not injective. In RLE1, on the 13-byte text $T = [2, 2, 2, 2, 0, 3, 4, 2, 2, 2, 2, 0, 5]$ (where count byte `0` emits $0$ bytes), cuts $p_1 = 4$ and $p_2 = 5$ share identical output offset $Z_4 = Z_5 = 4$, yet $\Phi^+(4) = 11 \neq 6 = \Phi^+(5)$ and $D(4) = 6 \neq 1 = D(5)$. Thus $Z_p$ alone cannot uniquely determine the cut, stretch, or relative offset.
   - *Monotone inversion when $w > 0$ everywhere:* If $w(q, a) \ge 1$ for all $(q, a)$, then $p \mapsto Z_p$ is strictly increasing. A predecessor query on $\{Z_{p_0(\sigma)}\}$ (cost $T_{\text{pred}}(S, Z_n)$) locates $\sigma$, and on a periodic stretch with cycle weight $W_s > 0$, integer division $k_s = \lfloor (Z_p - Z_{p_0 + \mu_s\ell}) / W_s \rfloor$ plus binary search over the monotone cycle prefix table $c_s[0 \dots h_s\ell - 1]$ recovers $j$ (hence $D(p)$) in $O(\log(h_s \ell))$ extra time (verified exact on all 81 cuts of $(2^4 5^4)^{10}$).

---

## 5. Testing Proposed $O(r + \text{periodic stretches})$ Bounds: Four Checked Obstructions

### Theorem 4 (Obstructions to Unconditional $O(r)$ and $O(r + \rho(T))$ Affine Bounds)
*Standing: `independently-proved`; all four families verified in `weighted_transducer_affine_sampling_check.py`.*

No bound of the form $O(r)$ or $O(r + \rho(T))$ holds for the space or record count of affine sampling without counting **aperiodic bad stretches**, **period lengths**, **Garden-of-Eden entry phases**, and **repeated stretch crossings**:

#### Obstruction 1: Aperiodic Drift ($\rho(T) = 0$, $r = O(\log n)$, yet $\Omega(n)$ affine space)
Let $W_m$ be the length-$m$ prefix of the square-free ternary Thue word ($0 \mapsto 012, 1 \mapsto 02, 2 \mapsto 1$, mapped to $\{2, 3, 4\}$), and $T_m = W_m \, \# \, W_m \, \$$ ($\#<2<3<4$). Let $M$ be the 2-state transducer staying in state $0$ (weight $1$) until reading $\#$, then switching to state $1$ (weight $1 + x$).
- $T_m$ is square-free, so **$\rho(T_m) = 0$** (zero maximal periodic stretches).
- $r(T_m) = O(\log m)$ (checked: $m = 96, 192, 384, 768 \implies r = 15, 17, 19, 21$).
- There is a single unbroken forward chain of $m$ edges whose relative increments spell $W_m$ (square-free).
- **Lower bound:** If a $p$-periodic affine segment covered $2p$ consecutive increments $\Delta[a \dots a + 2p - 1]$, then $D(j + p) - D(j) = K$ for $a \le j \le a + p$ implies $\Delta[j + p] = \Delta[j]$ for $a \le j < a + p$, a square in $W_m$ — contradiction. Thus every $p$-periodic segment covers at most $2p - 1$ increments, so any covering by periods $p_1, \dots, p_S$ satisfies
  $$\sum_{i=1}^S (2p_i - 1) \ge m \implies \sum_{i=1}^S p_i > \frac{m}{2} = \Omega(m),$$
  and with bounded period $p_i \le P$, $S \ge m / (2P - 1) = \Omega(m)$.

#### Obstruction 2: Unbounded Within-Period Table on a Single Stretch (Even in RLE1)
For even $m$, let $u_m = \phi_4(W_m) = a_1^4 a_2^4 \cdots a_m^4$ ($\ell = 4m$, mapping $\{0, 1, 2\} \mapsto \{2, 5, 9\}$), and $T = 7^4 u_m^k \# u_m^k \$$ ($k \ge 2$).
- $T$ has an exact unbroken forward chain across $u_m^k$ entered in `(pending, not-pending)`, with $r(T) = O(\log m)$ (checked: $m = 20, 40, 80 \implies \ell = 80, 160, 320$ and $r = 18, 20, 22$, with nonzero slopes $K = -3, -7, -13$).
- **One** periodic stretch $u_m^k$ covers the entire chain with period $\ell = 4m$. Yet its within-period correction table $C[0 \dots \ell - 1]$ has jumps at $4i \to 4i + 1$ equal to $(-1)^{i+1}(a_{i+1} - 1)$, faithfully encoding the entire square-free word $W_m$. Hence a flat within-period table costs $\Omega(\ell) = \Omega(m)$ words (not $O(1)$), showing that counting records without charging period lengths $\sum \ell_m$ hides $\Omega(n)$ table space.

#### Obstruction 3: Garden-of-Eden Entry Phases Block Phase-$0$ Table Sharing
Suppose a single periodic stretch $u^k$ ($\ell = |u|$) is entered by a chain segment at an interior phase $\phi \in \{1, \dots, \ell - 1\}$ in entering state $t \in Q$ (which occurs for the companion coordinate $q$ whenever $q$'s left context differs from $u[0 \dots \phi - 1]$).
- **Exact sharing criterion:** A phase-$0$ table $P_u[q][0 \dots \ell]$ can answer all cuts inside the first partial lap $u[\phi \dots \ell - 1]$ via a single subtraction $P_u[t_0][\phi + j] - P_u[t_0][\phi]$ if and only if $t$ is weight-equivalent on $u[\phi \dots \ell - 1]$ to some state in $\mathrm{im}(\delta(\cdot, u[0 \dots \phi - 1]))$.
- **Minimal 2-state witness:** $A = \{a, b\}$, $\delta(q, a) = 0$ for all $q \in \{0, 1\}$, $w(0, b) = 1$, $w(1, b) = 5$, period $u = ab$, phase $\phi = 1$: $\mathrm{im}(\delta(\cdot, a)) = \{0\}$ misses state $1$, which emits $5 \neq 1$ on $b$.
- **Concrete RLE1 witness:** On $u = 2^4 5^4$ at phase $\phi = 6$ (remaining partial lap $5^2$), because $u[0..3] = 2^4$ forces `prev` $\in \{-1, 2\}$ before $5^2$, across **every** RLE1 state at phase $0$ we have $\mathrm{im}(\delta(\cdot, 2^4 5^2)) = \{(5, 1), (5, 2)\}$ (both giving prefix weights $[0, 1, 2]$ on $5^2$). Yet in $T = 3 (2^4 5^4)^3 \# 5^4 5^2 (2^4 5^4)^2$, the companion position $q$ enters phase $6$ in state `(5, 4)` (pending count!), giving prefix weights $[0, 5, 6] \neq [0, 1, 2]$.
- **Resolution trade-off:** Either count and store flat partial-lap tables for each distinct Garden-of-Eden entry phase $(\phi, t)$, or replace flat tables by a balanced monoid segment tree over $u$ (`MonoidSegmentTree`, verified exact on all 544 `(state, lo, hi)` triples for $Q = 4, \ell = 16$): space remains $O(|Q|\ell)$ per period word, while partial-lap queries pay **$O(\log \ell)$ time** instead of $O(1)$.

#### Obstruction 4: Repeated Crossings in RLE1 Force $\Omega(m)$ Records/Space at $r = O(\log m)$, While $\rho(T) = \Theta(n)$ Is Not a Lower Bound
1. **Repeated crossings (RLE1 Thue-bridge family $T_{m, k}$):** Fix $u = 2^4 5^4$ (slope $\pm 3$ per 8-byte lap) and three equal-length-20 bridges over bytes $\{6, 7, 8\}$:
   $$B_0 = 6^{20}\text{ (keep)},\qquad B_1 = 6^4 7^4 6^4 7^4 8^4\text{ (swap)},\qquad B_2 = 7^4 6^4 7^4 6^4 8^4\text{ (swap)}.$$
   Let $U_{m, k} = \prod_{i=0}^{m-1} (u^k B_{W_m[i]})$ (block length $B = 8k + 20$) and $T_{m, k} = 9^4 U_{m, k} \# U_{m, k} \$$.
   - **BWT runs stay logarithmic and invariant in $k$:** checked for $m = 16, 32, 64$ and $k \in \{2, 6\}$: $r(T_{m, k}) = 31, 34, 37$ identically at both $k = 2$ and $k = 6$!
   - **Unary bound blows up with $k$:** $H(T_{m, k}) = \Theta(mk)$ (e.g., at $m = 64$: $H = 977$ for $k = 2$ and $H = 2,001$ for $k = 6$).
   - **Affine upper bound:** $O(r + m)$ constant-size records (one period-8 record per $u^k$ stretch + one length-20 bridge record per crossing), beating $r - 1 + 2H$ by an arbitrary factor $k$.
   - **Unavoidable $\Omega(m)$ crossing lower bound (even inside RLE1):** For $k \ge 3$ ($8k \ge 24 > 20$), bridge increments satisfy $|\Delta[t]| \in \{5, 6, 7\}$ inside every 20-byte bridge window and never occur inside any $8k$-byte $u^k$ window, while inside $u^k$ the nonzero increments alternate $|\Delta| = 1$ and $|\Delta| = 4$ with period $8$. Hence no period $p \not\equiv 0 \pmod B$ can repeat across $B$ consecutive increments (verified exhaustively for all $1 \le p \le L/2$ on $T_{16, 6}$), and any period $p = qB$ repeating for $2q$ complete blocks would create a square in the sequence of block signatures $(\text{slope}_i, \text{bridge\_inc}_i)$, contradicting square-freeness of $W_m$. Consequently, any affine covering with $S$ records and periods $p_1, \dots, p_S$ satisfies
     $$2S + \frac{2}{B}\sum_{i=1}^S p_i \ge m,$$
     forcing $S = \Omega(m)$ for any bounded period $P < B$, and total space $S + \sum p_i = \Omega(m)$ even with unbounded periods (and merging crossings into long periods $p_i \ge B$ inflates table space to $\Omega(mk)$!). Thus $O(r)$ affine records are impossible even for RLE1 with a single period word $u = a^4 b^4$: **repeated crossings $m$ must be counted**.
2. **Non-tightness of $\rho(T)$ in the reverse direction (Fibonacci conjugates):** Inverting the cyclic Fibonacci BWT $b^{F_{k-1}} a^{F_k}$ with the first $a$ replaced by $\$$ gives $V_k$ and $T_k = V_k \# V_k \$$ with **$r(T_k) = 4$** and **$H(T_k) = 0$** (so RLE1 needs only $r - 1 = 3$ constant records!), yet $\rho(T_k) = \Theta(|T_k|)$ (checked: $n = 41 \to 465$ gives $\rho = 26, 46, 78, 130, 214, 350 \approx 0.75 n$). Hence $\rho(T)$ is neither an upper bound (Obstruction 1) nor a lower bound (Fibonacci conjugates) for affine sampling.

---

## 6. Summary Table: What Must Be Counted and Charged

| Quantity / Aspect | Role in Exact Affine Sampling | Worked RLE1 Behaviour |
|---|---|---|
| BWT runs $r$ | Base number of forward chains is exactly $r - 1$ (Lemma 2.0) | $r = 4$ on Fibonacci; $r = O(\log m)$ on Thue-bridge $T_{m,k}$ |
| Text-partition pieces $M$ | One-sided cuts add $\le M - 1$ segments: $S \le r + M - 2$ (Theorem 2) | $M \le 2H + 1 \implies S \le r - 1 + 2H$ (tight; Corollary 2.1); $M = \Theta(m)$ on $T_{m,k}$ beats $H = \Theta(mk)$ by factor $k$ |
| Period lengths $\ell_m$ & states $\|Q\|$ | Factored 1-lap tables cost $O(\|Q\|\ell_m + \|Q\|^2)$ per distinct period word (Theorem 1b) | $O(1)$ on $x^m$ ($\ell=1$) and $a^4b^4$ ($\ell=8$); $\Omega(\ell) = \Omega(m)$ flat table on $u = \phi_4(W_m)$ (Obstruction 2) |
| Garden-of-Eden entry phases | Block phase-$0$ table sharing inside first partial lap (Obstruction 3) | `(5,4)` at $\phi=6$ on $2^4 5^4$; resolved by counting phases or $O(\log \ell)$ monoid tree |
| Repeated stretch crossings $m$ | Bridges can keep, swap, or merge states; $\Omega(m)$ records/space forced even at $r = O(\log m)$ (Obstruction 4) | $T_{m,k}$ forces $2S + \frac{2}{B}\sum p_i \ge m$ with $r$ invariant in $k$ |
| Stretch & lap lookup cost | Model A: $T_{\text{pred}}(S, n) + O(1)$ (or $+ O(\log \ell)$); Model B: needs SA; Model C: fails with $0$-weights (Theorem 3) | RLE1 count byte `0` breaks Model C injectivity ($Z_4 = Z_5 = 4$, $D(4) \neq D(5)$) |
