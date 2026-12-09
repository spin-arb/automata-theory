# Stepwise-Agreement Partition Monoids, Same-Topology Two-Loop Obstructions, and Pre-Inversion Cut Acquisition for Weighted FSTs

- **id:** `wfst-skip-monoid-and-rank-obstruction`
- **kind:** `law` (with exact algebraic classification, constructive obstruction, and acquisition algorithm)
- **notation:**
  - $\mathcal{T} = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$ ($q = |A|$), total transition function $\delta : Q \times A \to Q$, and step-weight function $w : Q \times A \to G$ into an abelian group $(G, +)$ (for lengths, $G = \mathbb{Z}$). Extend $\delta$ and $w$ inductively to $A^*$ by $\delta(s, \varepsilon) = s$, $\delta(s, ua) = \delta(\delta(s, u), a)$, $w(s, \varepsilon) = 0$, $w(s, ua) = w(s, u) + w(\delta(s, u), a)$.
  - $f_u : Q \to Q$: state-transition map $f_u(s) = \delta(s, u)$; $\mathrm{Trans}(Q)$: transformation monoid on $Q$ composed left-to-right ($(f_u \cdot f_v)(s) = f_v(f_u(s))$).
  - $\mathrm{Part}(Q)$: lattice of set partitions of $Q$ ordered by refinement ($\pi_1 \le \pi_2$ iff every block of $\pi_1$ is contained in a block of $\pi_2$), with top element $\top_Q = \{Q\}$, meet (common refinement) $\wedge$, and pullback $f^{-1}(\pi)$ defined by $s \equiv_{f^{-1}(\pi)} t \iff f(s) \equiv_{\pi} f(t)$.
  - $\Pi_u \in \mathrm{Part}(Q)$: **stepwise-agreement partition** of $u \in A^*$, defined by $s \equiv_{\Pi_u} t \iff \forall\, 0 \le j < |u|,\; w(\delta(s, u[0..j)), u[j]) = w(\delta(t, u[0..j)), u[j])$.
  - $\Sigma_u \in \mathrm{Part}(Q)$: **net-weight equivalence** of $u \in A^*$, defined by $s \equiv_{\Sigma_u} t \iff w(s, u) = w(t, u)$.
  - $D(j) = Z_{q_0 + j} - Z_{p_0 + j}$: relative cumulative weight offset at cut $j$ along a text-forward LF-adjacency chain spelling a shared word $W = T[p_0..p_0+m) = T[q_0..q_0+m)$ entered in comparable state pair $(s_0, t_0)$.
  - bzip2 RLE1 minimal length transducer $\mathrm{RLE1}_A$: state set $Q_{\text{len}} = \{\mathrm{idle}, \mathrm{pending}\} \cup \{(a, k) : a \in A,\; k \in \{1, 2, 3\}\}$ ($|Q_{\text{len}}| = 3q + 2$); on input $x \in A$, $\mathrm{pending}$ emits weight $x$ and moves to $\mathrm{idle}$; $\mathrm{idle}$ emits $1$ and moves to $(x, 1)$; $(a, k)$ emits $1$ and moves to $(a, k+1)$ if $a = x, k < 3$, to $\mathrm{pending}$ if $a = x, k = 3$, and to $(x, 1)$ if $a \neq x$.
  - $H$: number of maximal homogeneous blocks $x^m$ ($m \ge 4$) in $T$; $r$: number of BWT runs of $T\$$ (with unique least endmarker $\$$).
- **standing:** `independently-proved` (all theorems, classifications, and obstructions proved below) and `computational-evidence` (all five suites verified by [`wfst_skip_monoid_and_rank_obstruction_check.py`](../realisations/wfst_skip_monoid_and_rank_obstruction_check.py)).
- **statement:** Four stand-alone results governing how drifting affine/non-affine stretches are discovered, when BWT/LF topology fails to determine affine collapsibility, and how RLE1 cut offsets are acquired before block inversion:
  1. **Stepwise-Agreement Partition Monoid (Theorem 1):** $\Phi(u) = (f_u, \Pi_u)$ is a monoid homomorphism $A^* \to \mathrm{Trans}(Q) \ltimes \mathrm{Part}(Q)$ certifying exact interior-cut constant-offset agreement ($s \equiv_{\Pi_u} t \iff D(j) = D(0)$ for all $0 \le j \le |u|$). Along any periodic stretch $u^k$, $\Pi_{u^k}$ stabilises at its first fixed point in at most $|Q| - 1$ laps (tight, and separated from $\Theta(|Q|^2)$ pair-orbit periods). Net-weight equality $\Sigma_u$ is strictly coarser than $\Pi_u$ (missing cancelling interior disagreements) and $(f_u, \Sigma_u)$ is not a right congruence. Annotating an SLP $\mathcal{G}$ of height $H_{\mathcal{G}}$ with $(f_X, \Pi_X)$ finds all $k$ disagreement positions along a chain in $O(1 + k H_{\mathcal{G}})$ visited nodes ($O(1)$ skip when $k = 0$).
  2. **Exact RLE1 Stepwise-Agreement Partition Classification (Theorem 2):** On the 5 canonical first-letter entry phases $\{0=\mathrm{other/idle}, 1=(b,1), 2=(b,2), 3=(b,3), 4=\mathrm{pending}\}$, RLE1 reaches exactly $4$ nonempty partitions when $b \neq 1$ and $6$ when $b = 1$ (overlap $1$), giving exactly **$9$** reachable partitions (4 bits per piece, replacing $\binom{5}{2} = 10$ pair counters) whenever $1 \in A$ and $A \setminus \{1\} \neq \emptyset$. On the full $(3q + 2)$-state minimal length transducer $\mathrm{RLE1}_A$, the exact global reachable partition count is $1$ if $A = \{1\}$, $3q + 2$ if $1 \notin A$, and $3q + 3$ if $1 \in A$ with $q \ge 2$ ($771$ for 256-byte alphabets, i.e., $10$ bits out of Bell number $B_{770}$).
  3. **Same-Topology Two-Loop Obstruction (Theorem 3):** For $U = a^4 b^4 e^4 f^4$, $V = c^4 d^4 e^4 f^4$, and any $B \in \{0, 1\}^k$, the text $T(B) = W(B)\# x^4 W(B)\$$ places both copies of $W(B)$ on one unbroken $16k$-edge forward LF-adjacency chain entered in $(\mathrm{pending}, \mathrm{idle})$. Two order-preserving byte assignments $(2,3,4,5,6,7)$ and $(2,3,4,6,7,8)$ share the **identical** suffix array, symbolic BWT, LF permutation, Rauzy-induction path, and comparable-pair state trajectory, yet the first collapses to a single universal affine-plus-potential law $8(D_1(j) - D_1(0)) = j + h(v_j) - h(v_0)$ (slope $\lambda = 1/8$, $O(1)$ block-cut space) while the second obeys $D_2(16j) - D_2(0) = 2j + \#_V(B[0..j))$ and forces $\ge k$ bits in the worst case across $B \in \{0, 1\}^k$.
  4. **Pre-Inversion RLE1 Cut Acquisition (Theorem 4):** Physical RLE1 count positions satisfy the exact recurrence $C_t \iff A_t \land \neg(C_{t-1} \lor C_{t-2} \lor C_{t-3} \lor C_{t-4})$, where $A_t = [T[t-4..t-1] \text{ constant}]$. Linking each candidate in $\mathcal{A} = \{t : A_t = 1\}$ (found via BWT backward search $I(x^4)$ plus four $\Psi$ steps) to the next candidate within distance $4$ yields disjoint paths whose greedy distance-$\ge 5$ acceptance recovers all count bytes (including count values $0$ and $1$). When $|\mathcal{A}|$ is large, marking only the $\le 2H$ run endpoints in $I(x^4)$ ($L \neq x$ and $I(x^4) \setminus I(x^5)$) plus $m$ target cuts yields all $m$ exact decoded cut offsets in $O((r + H + m)\log^2 n)$ time and $O(r + H + m)$ words via marked-orbit coordinates and an $O(H)$ left-to-right phase sweep.
- **hypotheses:** Deterministic total additive-weight finite-state transducer $\mathcal{T} = (Q, A, \delta, w)$; unique least endmarker $\$$ for BWT/LF chain statements (Theorems 3–4); word-RAM arithmetic for lookup and acquisition bounds.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - Upstream mibz2 exchange notes consulted for problem provenance (not copied): `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-exchange/1636-dot.md`, `1652-chatgpt.md`).
- **dependencies:**
  - Complements [`weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (drawn on for context on single-stretch affine laws, one-sided transfer bounds, and access models; all proofs below are self-contained).
  - Executable verifier: [`wfst_skip_monoid_and_rank_obstruction_check.py`](../realisations/wfst_skip_monoid_and_rank_obstruction_check.py).

---

## 1. The Composable Stepwise-Agreement Partition Monoid

In affine sampling across forward chains (cf. `weighted-transducer-affine-sampling.md`), two distinct operational costs must be separated: **(i) representing and querying** relative offsets once stretches are known, and **(ii) discovering** where along a chain two entering states $(s, t)$ actually emit differing weights without scanning the entire chain byte by byte. The following theorem gives the exact finite monoid governing step-by-step disagreement discovery.

### Theorem 1 (Stepwise-Agreement Partition Monoid, Stabilisation, and Separations)
*Standing: `independently-proved`; verified in Suites 1–2 of `wfst_skip_monoid_and_rank_obstruction_check.py`.*

Let $\mathcal{T} = (Q, A, \delta, w)$ be a deterministic additive-weight finite-state transducer. For $u \in A^*$, let $\Phi(u) = (f_u, \Pi_u) \in \mathrm{Trans}(Q) \times \mathrm{Part}(Q)$.

1. **(a) Exact monoid homomorphism.** Equip $\mathrm{Trans}(Q) \times \mathrm{Part}(Q)$ with the operation
   $$(f_1, \pi_1) \cdot (f_2, \pi_2) := \bigl(f_2 \circ f_1,\; \pi_1 \wedge f_1^{-1}(\pi_2)\bigr), \qquad \mathbf{1} := (\mathrm{id}_Q, \top_Q).$$
   This defines a finite monoid $\mathrm{Trans}(Q) \ltimes \mathrm{Part}(Q)$, and $\Phi : A^* \to \mathrm{Trans}(Q) \ltimes \mathrm{Part}(Q)$ is a monoid homomorphism: $\Phi(\varepsilon) = \mathbf{1}$ and $\Phi(uv) = \Phi(u) \cdot \Phi(v)$ for all $u, v \in A^*$.

2. **(b) Exact interior-cut certification and rank-1 syntactic collapse.** For every $u \in A^*$ and pair $(s, t) \in Q^2$:
   $$s \equiv_{\Pi_u} t \iff \forall\, 0 \le j \le |u|,\quad w(t, u[0..j)) - w(s, u[0..j)) = 0.$$
   In particular, $s \equiv_{\Pi_u} t$ certifies zero relative drift at **every interior cut** of $u$. Moreover, the kernel $\ker(\Phi)$ refines the skip-oracle syntactic congruence $u \sim_{\mathrm{skip}} v \iff \forall\, x, y \in A^*,\; \Pi_{xuy} = \Pi_{xvy}$, and this refinement can be **strict** even for a weight-minimal transducer: any two rank-$1$ (synchronising) words $u, v$ with $\Pi_u = \Pi_v$ satisfy $u \sim_{\mathrm{skip}} v$ regardless of whether their constant exit states $f_u(Q) = \{q_1\}$ and $f_v(Q) = \{q_2\}$ coincide.

3. **(c) Periodic stabilisation in at most $|Q| - 1$ laps (sharp, separating from $\Theta(|Q|^2)$ pair orbits).** For any $u \in A^+$, the sequence $\top_Q = \Pi_{u^0} \ge \Pi_{u^1} \ge \Pi_{u^2} \ge \cdots$ in $\mathrm{Part}(Q)$ satisfies:
   - if $\Pi_{u^{m+1}} = \Pi_{u^m}$ for some $m \ge 0$, then $\Pi_{u^k} = \Pi_{u^m}$ for all $k \ge m$;
   - the stabilisation index $m^*(u) := \min\{m \ge 0 : \Pi_{u^{m+1}} = \Pi_{u^m}\}$ obeys $m^*(u) \le |Q| - 1$, computable in $O(\log |Q|)$ monoid squarings of $\Phi(u)$.
   The bound $m^*(u) \le |Q| - 1$ is tight for every $|Q| \ge 2$, yet $m^*(u) \le |Q| - 1$ strictly separates periodic disagreement-freedom from pair-orbit periodicity $h = \mathrm{lcm}(h_s, h_t) = \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil = \Theta(|Q|^2)$.

4. **(d) Strict separation and non-composability of net-weight equality $\Sigma_u$.** For every $u \in A^*$, $\Pi_u \le \Sigma_u$, and:
   - **Cancelling interior disagreements:** $\Pi_u < \Sigma_u$ can hold strictly (in RLE1 on $u = 2^5$, $\mathrm{idle} \equiv_{\Sigma_{2^5}} \mathrm{pending}$ with common total weight $6$, yet $D(j) - D(0) = +1 \neq 0$ at every interior cut $j \in \{1, 2, 3, 4\}$).
   - **Failure of right composability:** $(f_u, \Sigma_u)$ is **not** a right congruence on $A^*$; in RLE1 over $\{2, 3, 4\}$, $u_1 = 3\,2^4\,3$ and $u_2 = 3\,4^4\,3$ share identical $f_{u_1} = f_{u_2}$ and identical $\Sigma_{u_1} = \Sigma_{u_2}$, yet appending $v = 3^3\,2$ yields $\Sigma_{u_1 v} \neq \Sigma_{u_2 v}$.

5. **(e) Grammar-guided disagreement discovery cost.** Let $\mathcal{G}$ be an SLP of size $g$ and height $H_{\mathcal{G}}$ generating a chain's shared word $W$, with each node $X$ annotated by $(f_X, \Pi_X)$ (costing $O(|Q| \log |Q| + \log |\mathcal{P}(\mathcal{T})|)$ bits per rule, where $\mathcal{P}(\mathcal{T}) = \{\Pi_u : u \in A^*\}$). Top-down traversal descending into the children of $X$ iff $s \not\equiv_{\Pi_X} t$ (passing $(f_L(s), f_L(t))$ to the right child) locates all $k$ marked (disagreement) positions of $W$ exactly in at most $1$ visited node when $k = 0$ and at most $1 + 2 k H_{\mathcal{G}}$ visited nodes when $k \ge 1$.

*Proof.*
**(a)** For any $f : Q \to Q$, pullback $f^{-1}$ preserves meets in $\mathrm{Part}(Q)$: $s \equiv_{f^{-1}(\pi_1 \wedge \pi_2)} t \iff f(s) \equiv_{\pi_1 \wedge \pi_2} f(t) \iff (f(s) \equiv_{\pi_1} f(t) \land f(s) \equiv_{\pi_2} f(t)) \iff s \equiv_{f^{-1}(\pi_1) \wedge f^{-1}(\pi_2)} t$, and $(f_2 \circ f_1)^{-1}(\pi) = f_1^{-1}(f_2^{-1}(\pi))$. Hence
$$((f_1, \pi_1) \cdot (f_2, \pi_2)) \cdot (f_3, \pi_3) = \bigl(f_3 \circ f_2 \circ f_1,\; (\pi_1 \wedge f_1^{-1}(\pi_2)) \wedge f_1^{-1}(f_2^{-1}(\pi_3))\bigr) = (f_1, \pi_1) \cdot ((f_2, \pi_2) \cdot (f_3, \pi_3)),$$
so the product is associative with identity $(\mathrm{id}_Q, \top_Q)$. For any $u, v \in A^*$, $s \equiv_{\Pi_{uv}} t$ iff $s$ and $t$ agree on every step of $u$ (i.e. $s \equiv_{\Pi_u} t$) and their exit states $f_u(s), f_u(t)$ agree on every step of $v$ (i.e. $f_u(s) \equiv_{\Pi_v} f_u(t)$, i.e. $s \equiv_{f_u^{-1}(\Pi_v)} t$). Thus $\Pi_{uv} = \Pi_u \wedge f_u^{-1}(\Pi_v)$, and $f_{uv} = f_v \circ f_u$.

**(b)** Because $(G, +)$ is a group, $w(t, u[0..j)) - w(s, u[0..j)) = 0$ holds for all $0 \le j \le |u|$ iff every consecutive difference $w(\delta(t, u[0..j)), u[j]) - w(\delta(s, u[0..j)), u[j])$ vanishes for $0 \le j < |u|$, which is the definition of $s \equiv_{\Pi_u} t$. By (a), $\Phi(u) = \Phi(v) \implies \Phi(xuy) = \Phi(xvy) \implies \Pi_{xuy} = \Pi_{xvy}$, so $\ker(\Phi)$ refines $\sim_{\mathrm{skip}}$. For strictness: if $f_u(Q) = \{q_1\}$ and $f_v(Q) = \{q_2\}$ are both constant, then for every $y \in A^*$, $f_u^{-1}(\Pi_y) = \top_Q = f_v^{-1}(\Pi_y)$, so $\Pi_{uy} = \Pi_u$ and $\Pi_{vy} = \Pi_v$; when $\Pi_u = \Pi_v$, $\Pi_{xuy} = \Pi_x \wedge f_x^{-1}(\Pi_{uy}) = \Pi_x \wedge f_x^{-1}(\Pi_{vy}) = \Pi_{xvy}$ even if $q_1 \neq q_2$. In weight-minimal $\mathrm{RLE1}_{\{2,3\}}$, $u = 2\,3\,2^4$ (constant exit $\mathrm{pending}$) and $v = 2\,3\,2\,3$ (constant exit $(3, 1)$) both satisfy $\Pi_u = \Pi_v = \{\{\mathrm{pending}\}, Q_{\text{len}} \setminus \{\mathrm{pending}\}\}$ and $f_u \neq f_v$.

**(c)** By (a), $\Pi_{u^{k+1}} = \Pi_{u \cdot u^k} = \Pi_u \wedge f_u^{-1}(\Pi_{u^k})$ and also $\Pi_{u^{k+1}} = \Pi_{u^k \cdot u} = \Pi_{u^k} \wedge f_u^{-k}(\Pi_u) \le \Pi_{u^k}$. Therefore $\top_Q = \Pi_{u^0} \ge \Pi_{u^1} \ge \cdots$ is descending. If $\Pi_{u^{m+1}} = \Pi_{u^m}$, then
$$\Pi_{u^{m+2}} = \Pi_u \wedge f_u^{-1}(\Pi_{u^{m+1}}) = \Pi_u \wedge f_u^{-1}(\Pi_{u^m}) = \Pi_{u^{m+1}},$$
and by induction $\Pi_{u^k} = \Pi_{u^m}$ for all $k \ge m$. Each strict refinement $\Pi_{u^{k+1}} < \Pi_{u^k}$ strictly increases the block count $|\Pi_{u^k}|$ by at least $1$, from $|\Pi_{u^0}| = 1$ to at most $|Q|$; hence at most $|Q| - 1$ strict refinements can occur, giving $m^*(u) \le |Q| - 1$. Tightness for $|Q| \ge 2$ is achieved by the unary delay chain $Q = \{0, \dots, |Q|-1\}$ with $\delta(i, a) = \min(i + 1, |Q|-1)$ and $w(i, a) = [i = |Q|-1]$, where $\Pi_{a^k}$ has $k + 1$ blocks for $0 \le k \le |Q| - 1$. Separating $m^*$ from pair-orbit period $h$: two disjoint cycles of coprime lengths $a, b$ ($a + b = |Q|$) with $w(i, x) = [i \in \{0, a\}]$ have pair-orbit period $h = ab = \Theta(|Q|^2)$ for $(0, a)$ while $m^*(x) \le |Q| - 1 < h$.

**(d)** Summing identical step weights yields identical totals, so $\Pi_u \le \Sigma_u$. On $u = 2^5$ in RLE1: from $\mathrm{idle}$, step weights are $(1, 1, 1, 1, 2)$ (sum $6$); from $\mathrm{pending}$, step weights are $(2, 1, 1, 1, 1)$ (sum $6$). Thus $D(j) - D(0) = +1$ for $j \in \{1, 2, 3, 4\}$ and $0$ at $j = 5$, proving $\Pi_{2^5} < \Sigma_{2^5}$. For non-composability on $A = \{2, 3, 4\}$: take $u_1 = 3\,2^4\,3$, $u_2 = 3\,4^4\,3$, and $v = 3^3\,2$. On both $u_1$ and $u_2$:
- $\mathrm{pending} \mapsto \mathrm{idle}$ with total weight $3 + 4 + 3 = 10$;
- $(3, 3) \mapsto (3, 1)$ with total weight $1 + 2 + 3 + 1 = 7$ on $u_1$ and $1 + 4 + 3 + 1 = 9$ on $u_2$;
- every other state in $Q_{\text{len}}$ maps to $\mathrm{idle}$ with total weight $1 + 4 + 3 = 8$.
Thus $f_{u_1} = f_{u_2}$ and $\Sigma_{u_1} = \Sigma_{u_2} = \{\{(3, 3)\}, \{\mathrm{pending}\}, Q_{\text{len}} \setminus \{(3, 3), \mathrm{pending}\}\}$. On $v = 3^3\,2$, $\mathrm{idle}$ emits weight $4$ while $(3, 1)$ emits weight $3 + 2 = 5$. Consequently:
- on $u_1 v$: $(3, 3)$ and $\mathrm{idle}$ both emit $7 + 5 = 8 + 4 = 12$, while $\mathrm{pending}$ emits $14$ (merging $(3, 3)$ with $\mathrm{idle}$);
- on $u_2 v$: $(3, 3)$ and $\mathrm{pending}$ both emit $9 + 5 = 10 + 4 = 14$, while $\mathrm{idle}$ emits $12$ (merging $(3, 3)$ with $\mathrm{pending}$).
Hence $\Sigma_{u_1 v} \neq \Sigma_{u_2 v}$.

**(e)** By (b), $s \equiv_{\Pi_X} t$ iff the expansion of $X$ contains zero marked positions from entering pair $(s, t)$. Therefore the algorithm never skips a subtree containing a marked position (no false skips), and every visited internal node $X$ with $s \not\equiv_{\Pi_X} t$ contains at least one marked leaf in its subtree. When $k = 0$, only the root is visited ($1$ node). When $k \ge 1$, every marked leaf has at most $H_{\mathcal{G}}$ strict ancestors, so at most $k H_{\mathcal{G}}$ internal nodes are expanded; each expanded internal node adds at most $2$ child visits to the root visit, giving at most $1 + 2 k H_{\mathcal{G}}$ visited nodes in total. $\square$

---

## 2. Exact Classification of RLE1's Stepwise-Agreement Partitions

Theorem 1(e) shows that annotating an SLP with $\Pi_X$ costs $\lceil \log_2 |\mathcal{P}(\mathcal{T})| \rceil$ bits per rule (given the exit map $f_X$). For bzip2 RLE1, the reachable partition set collapses from the Bell number $B_{|Q|}$ to an exact small linear family — and reveals an unexpected structural role played by the **invisible-count byte `1`** (whose count weight $1$ equals the literal weight $1$, yet still resets the streak to $\mathrm{idle}$).

### Theorem 2 (Exact RLE1 Local 5-Case and Global $(3q+2)$-State Partition Counts)
*Standing: `independently-proved`; verified by exact BFS closure across 9 alphabets in Suite 3 of `wfst_skip_monoid_and_rank_obstruction_check.py`.*

Consider the minimal $(3q + 2)$-state length transducer $\mathrm{RLE1}_A$ over a byte alphabet $A \subseteq \{0, 1, \dots, 255\}$ of size $q = |A| \ge 1$.

1. **(a) Non-matching-byte collapse.** For every nonempty word $u = b u' \in A^+$ with first letter $b \in A$, all $3(q - 1)$ states $(c, k)$ ($c \in A \setminus \{b\}$, $k \in \{1, 2, 3\}$) lie in the **same block of $\Pi_u$ as $\mathrm{idle}$**. Thus $\Pi_u$ is completely determined by $b$ and its restriction $\Pi_u^{\mathrm{loc}}$ to the $5$ canonical local entry phases $\{0 = \mathrm{other/idle},\; 1 = (b, 1),\; 2 = (b, 2),\; 3 = (b, 3),\; 4 = \mathrm{pending}\}$.

2. **(b) Local 5-case classification (exact count $9$).** Assume $A \setminus \{1\} \neq \emptyset$.
   - For every fixed first byte $b \neq 1$, the set of reachable local partitions $\Pi_u^{\mathrm{loc}}$ over $u \in b A^*$ has size **exactly $4$**:
     $$\{0123 \mid 4\},\quad \{012 \mid 3 \mid 4\},\quad \{01 \mid 2 \mid 3 \mid 4\},\quad \{0 \mid 1 \mid 2 \mid 3 \mid 4\},$$
     witnessed by $b, b^2, b^3, b^4$ (or $b, bc, b^2c, b^3c$ for any $c \neq 1$).
   - For first byte $b = 1$ (when $1 \in A$), the set of reachable local partitions over $u \in 1 A^*$ has size **exactly $6$**: the trivial partition $\{01234\}$ (witness $1^m$) together with the five $2$-block singleton splits $\{r \mid \{0,1,2,3,4\} \setminus \{r\}\}$ for $r \in \{0, 1, 2, 3, 4\}$ (witnessed by $1^m c$ with $c \neq 1$ and $r = (4 - m) \bmod 5$, i.e. $1^4 c, 1^3 c, 1^2 c, 1 c, 1^5 c$).
   - These two families share exactly one partition ($\{0123 \mid 4\}$). Hence the union over all nonempty words $u \in A^+$ has cardinality
     $$|\mathcal{P}_{\mathrm{loc}}(\mathrm{RLE1}_A)| = \begin{cases} 1, & A = \{1\}, \\ 4, & 1 \notin A\text{ (5 including }\varepsilon\text{)}, \\ 4 + 6 - 1 = \mathbf{9}, & 1 \in A\text{ and } A \setminus \{1\} \neq \emptyset. \end{cases}$$
   Thus storing $\Pi_u^{\mathrm{loc}}$ needs **4 bits** per piece (out of $B_5 = 52$ set partitions of $5$ elements), replacing $\binom{5}{2} = 10$ pair-disagreement counters with zero loss of skip-discovery exactness.

3. **(c) Global $(3q + 2)$-state closed form.** Over all $u \in A^*$ (including $\varepsilon$), the global reachable partition set $\mathcal{P}_{\mathrm{glob}}(\mathrm{RLE1}_A) = \{\Pi_u : u \in A^*\} \subseteq \mathrm{Part}(Q_{\text{len}})$ has exact cardinality
   $$|\mathcal{P}_{\mathrm{glob}}(\mathrm{RLE1}_A)| = \begin{cases} 1, & A = \{1\}, \\ 3q + 2, & 1 \notin A,\ q \ge 1, \\ 3q + 3, & 1 \in A,\ q \ge 2. \end{cases}$$
   For the full 256-byte alphabet ($q = 256$, $1 \in A$), $|\mathcal{P}_{\mathrm{glob}}(\mathrm{RLE1}_{256})| = 771$ ($10$ bits globally).

*Proof.*
**(a)** On the first byte $b$, both $\mathrm{idle}$ and every state $(c, k)$ with $c \neq b$ emit weight $1$ and transition to the identical state $(b, 1)$. By Theorem 1(a), they remain in the same block of $\Pi_u$ for every continuation $u'$.

**(b)** First suppose $b \neq 1$. On byte $0$ (value $b \neq 1$), phase $4$ ($\mathrm{pending}$) emits $b \neq 1$ while phases $\{0, 1, 2, 3\}$ emit $1$, so $\{4\}$ splits immediately from $\{0, 1, 2, 3\}$ and moves to $\mathrm{idle}$, while $0, 1, 2, 3$ move to $(b, 1), (b, 2), (b, 3), \mathrm{pending}$ respectively. Write $u = b^m v$ where $m \ge 1$ is maximal ($v = \varepsilon$ or $v$ begins with $c \neq b$).
- On each subsequent $b$ at step $j \in \{1, \dots, \min(m - 1, 3)\}$, phase $4 - j$ is uniquely in $\mathrm{pending}$, emits $b \neq 1$ (splitting as a singleton!), and resets to $\mathrm{idle}$, while all smaller phases $\{0, \dots, 3 - j\}$ emit $1$ and advance their $b$-streak by $1$.
- If $m \ge 4$: after $b^4$, phases $4, 3, 2, 1$ have each split at distinct steps $0, 1, 2, 3$, leaving the discrete partition $\{0 \mid 1 \mid 2 \mid 3 \mid 4\}$.
- If $1 \le m \le 3$: after $b^m$, phases $\{4, \dots, 5 - m\}$ are already singletons, while the unsplit block $B_m = \{0, \dots, 4 - m\}$ sits at states $\{(b, m), \dots, (b, 3), \mathrm{pending}\}$ with phase $4 - m$ uniquely in $\mathrm{pending}$.
  - If $v = \varepsilon$, no further step occurs, giving the $(m + 1)$-block partition $\{0 \dots 4 - m \mid 5 - m \mid \dots \mid 4\}$ (note for $m = 1$, $\{0123 \mid 4\}$; for $m = 2$, $\{012 \mid 3 \mid 4\}$; for $m = 3$, $\{01 \mid 2 \mid 3 \mid 4\}$).
  - If $v$ begins with $c \neq b$: on byte $c$, every state in $B_m \setminus \{4 - m\}$ emits $1$ and **merges into the single state $(c, 1)$**! Meanwhile, phase $4 - m$ (in $\mathrm{pending}$) emits $c$ and moves to $\mathrm{idle}$.
    - If $c \neq 1$, phase $4 - m$ splits immediately at byte $c$, yielding $\{0 \dots 3 - m \mid 4 - m \mid \dots \mid 4\}$; since the remaining block $B_m \setminus \{4 - m\}$ has merged into $(c, 1)$, no suffix of $v$ can split it further.
    - If $c = 1$, phase $4 - m$ emits $1$ (no split at byte $c$) and sits at $\mathrm{idle}$ while $B_m \setminus \{4 - m\}$ sits merged at $(1, 1)$. Hence no future suffix can ever split inside $B_m \setminus \{4 - m\}$; it can at most split the singleton $\{4 - m\}$ from $B_m \setminus \{4 - m\}$, giving either the same partition $\{0 \dots 4 - m \mid \dots \mid 4\}$ (if $v \in 1^+$) or $\{0 \dots 3 - m \mid 4 - m \mid \dots \mid 4\}$ (e.g. if $v = 1^3 d$ with $d \neq 1$).
In every subcase, $\Pi_u^{\mathrm{loc}}$ is one of the $4$ listed partitions, and all $4$ are realised by $b, b^2, b^3, b^4$.

Next suppose $b = 1$. On any prefix $1^m$ ($m \ge 1$), every state in $\{0, 1, 2, 3, 4\}$ emits weight $1$ (since count byte $1$ emits weight $1$!), so $\Pi_{1^m}^{\mathrm{loc}} = \{01234\}$, while phase $k \in \{0, 1, 2, 3, 4\}$ moves cyclically to phase $(k + m) \bmod 5$ (identifying $0 \leftrightarrow \mathrm{idle}, 1..3 \leftrightarrow (1, 1..3), 4 \leftrightarrow \mathrm{pending}$). When the first byte $c \neq 1$ appears at index $m$ ($u = 1^m c v$), **exactly one** phase $r = (4 - m) \bmod 5$ is in $\mathrm{pending}$; on byte $c \neq 1$, phase $r$ emits $c \neq 1$ and moves to $\mathrm{idle}$, while all four remaining phases emit $1$ and **merge into the single state $(c, 1)$**! Hence no further suffix $v$ can split those four phases, so $\Pi_u^{\mathrm{loc}} = \{r \mid \{0,1,2,3,4\} \setminus \{r\}\}$. Letting $m = 1, 2, 3, 4, 5$ achieves all $5$ values of $r \in \{0, 1, 2, 3, 4\}$, plus $\{01234\}$ for $u = 1^m$, giving $6$ partitions. Only $\{0123 \mid 4\}$ ($r = 4$) appears in both families, yielding $4 + 6 - 1 = 9$ when $1 \in A$ and $A \setminus \{1\} \neq \emptyset$.

**(c)** Lifting from local to global partitions via (a):
- $\top_{Q_{\text{len}}}$ is $1$ global partition (realised by $\varepsilon$, and by $1^m$ if $1 \in A$).
- $\{0123 \mid 4\}$ lifts to $\{\{\mathrm{pending}\}, Q_{\text{len}} \setminus \{\mathrm{pending}\}\}$, which is independent of $b$ ($1$ shared global partition whenever $A \setminus \{1\} \neq \emptyset$).
- Each $b \in A \setminus \{1\}$ contributes $3$ distinct $b$-specific global partitions, namely splitting $\{\mathrm{pending}\}$ together with $\{(b, 3)\}$, $\{(b, 2)\}, \{(b, 3)\}$, or $\{(b, 1)\}, \{(b, 2)\}, \{(b, 3)\}$: $3 |A \setminus \{1\}|$ global partitions.
- When $1 \in A$ and $A \setminus \{1\} \neq \emptyset$, $b = 1$ contributes $4$ distinct $1$-specific global partitions ($r = 3, 2, 1, 0$, i.e. splitting $\{(1,3)\}$, $\{(1,2)\}$, $\{(1,1)\}$, or $\{\mathrm{pending}, (1,1), (1,2), (1,3)\}$ from the rest; note $r = 0$ puts $\mathrm{idle}$ and all $(c, k)$ with $c \neq 1$ in the complement block because all of them reach $\mathrm{pending}$ after $1^4$!).
Summing: $1$ if $A = \{1\}$; $1 + 1 + 3q = 3q + 2$ if $1 \notin A$; and $1 + 1 + 3(q - 1) + 4 = 3q + 3$ if $1 \in A$ with $q \ge 2$. $\square$

---

## 3. Same-Topology Two-Loop Obstruction in RLE1

Does the BWT / LF / Rauzy-induction topology — or even the strongly connected component structure of the comparable-pair graph — determine whether a multi-stretch chain admits an affine representation? The following theorem answers **no** in the strongest possible sense, inside RLE1 itself.

### Theorem 3 (Topological Non-Determinism of Affine Collapsibility and Prefix-Rank Lower Bound)
*Standing: `independently-proved`; verified exhaustively over all $2^k$ binary strings for $k = 1 \dots 6$ plus seeded strings up to $k = 32$ ($146$ instances, $16{,}306$ interior cuts) in Suite 4 of `wfst_skip_monoid_and_rank_obstruction_check.py`.*

Let $a < b < c < d < e < f$ be six distinct letters, and define two 16-byte RLE1 loop words:
$$U = a^4 b^4 e^4 f^4, \qquad V = c^4 d^4 e^4 f^4.$$
For any binary string $B = (B_0, \dots, B_{k-1}) \in \{0, 1\}^k$ ($k \ge 1$), set $W(B) = \prod_{i=0}^{k-1} (V \text{ if } B_i = 1 \text{ else } U)$ (length $m = 16k$), and embed $W(B)$ in the single text
$$T(B) = W(B)\; \#\; x^4\; W(B)\; \$, \qquad \$ < \# < a < b < c < d < e < f < x.$$
Compare two strictly order-preserving byte realisations (both with $\# = 1$, $x = 9$, and unique least endmarker $\$$):
- **Realisation 1 (uniform-mean):** $(a, b, c, d, e, f) = (2, 3, 4, 5, 6, 7)$;
- **Realisation 2 (split-mean):** $(a, b, c, d, e, f) = (2, 3, 4, 6, 7, 8)$.

Then for every $k \ge 1$ and every $B \in \{0, 1\}^k$:

1. **(a) Identical BWT, LF, and pair-state topology.** Both realisations $T_1(B)$ and $T_2(B)$ have the **identical** suffix array $\mathrm{SA}$, symbolic BWT, LF permutation, Rauzy-induction path, and symbolic comparable-pair state trajectory. Moreover, the two copies of $W(B)$ (at text offsets $p_0 = 16k + 5$ and $q_0 = 0$) satisfy $\mathrm{rank}[q_0 + j] = \mathrm{rank}[p_0 + j] + 1$ for every $0 \le j \le 16k$, forming a **single unbroken $16k$-edge forward LF-adjacency chain** entered in comparable pair $(\mathrm{pending}, \mathrm{idle})$.

2. **(b) Uniform affine-plus-potential collapse in Realisation 1.** There exists a single universal bounded integer potential $h$ on the $25$ realised symbolic pair states (independent of $k$ and $B$, with range $-44 \dots 3$) such that **every interior cut** $0 \le j \le 16k$ satisfies
   $$D_1(j) - D_1(0) = \frac{1}{8}\, j + \frac{h(v_j) - h(v_0)}{8},$$
   and every block boundary $j = 16i$ ($0 \le i \le k$) satisfies $D_1(16i) - D_1(0) = 2i$ (requiring **$O(1)$ space and $O(1)$ arithmetic** for all $2^k$ choices of $B$ simultaneously!).

3. **(c) Prefix-rank identity and $\ge k$-bit lower bound in Realisation 2.** At every block boundary $j = 16i$ ($0 \le i \le k$),
   $$D_2(16i) - D_2(0) = 2i + \#_V(B[0..i)),$$
   where $\#_V(B[0..i)) = \sum_{t=0}^{i-1} B_t$ is the prefix rank of $V$-blocks in $B$. Consequently:
   - the map $B \mapsto \bigl(D_2(16i) - D_2(0)\bigr)_{i=0}^k$ is **injective** on $\{0, 1\}^k$, so any data structure answering block-cut relative offsets on $T_2(B)$ must use at least **$k$ bits** in the worst case across $B \in \{0, 1\}^k$;
   - no single affine record with bounded period table can cover an aperiodic/incompressible $B \in \{0, 1\}^k$, even though $U$ and $V$ have identical length $16$, return to the same comparable-pair class, and share the exact topology of Realisation 1.

*Proof.*
**(a)** Both byte mappings are strictly increasing on $\{\#, a, b, c, d, e, f, x\}$ (and all bytes are positive, strictly above the empty endmarker $\$$), so lexicographic suffix comparisons are identical; hence $\mathrm{SA}$, symbolic BWT, LF, and Rauzy paths coincide identically. Because RLE1 state transitions depend only on byte equality (not byte magnitudes), the symbolic state sequences also coincide. To verify unbroken adjacency at every $0 \le j \le m$: suffix $S_p = T[p_0 + j..] = W(B)[j..]\$$ and suffix $S_q = T[q_0 + j..] = W(B)[j..] \# x^4 W(B)\$$ agree on $W(B)[j..]$ (length $m - j$) and differ at offset $m - j$ where $\$ < \#$. Any third suffix $S_r$ with $S_p < S_r < S_q$ would have to start with $W(B)[j..]$ and carry a character $c$ at offset $m - j$ with $\$ \le c \le \#$, forcing $c \in \{\$, \#\}$. Because $\$$ occurs only at the end of $S_p$ and $\#$ occurs only at offset $m - j$ of $S_q$, no such $S_r$ exists. Thus $\mathrm{rank}[q_0 + j] = \mathrm{rank}[p_0 + j] + 1$ for all $0 \le j \le m$. At $j = 0$, copy $q_0 = 0$ enters in $\mathrm{idle}$ and copy $p_0 = m + 5$ (immediately after $\# x^4$) enters in $\mathrm{pending}$.

**(b)–(c)** Trace any block $U = a^4 b^4 e^4 f^4$ from $(\mathrm{pending}, \mathrm{not\text{-}pending})$ where $\mathrm{not\text{-}pending} \in \{\mathrm{idle}, (f, 3)\}$ (note $f \notin \{a, c\}$, so $(f, 3)$ behaves identically to $\mathrm{idle}$ on $U$ and $V$):
- Track $q$ ($\mathrm{not\text{-}pending}$): reads $a^4$ (4 literals $\to \mathrm{pending}$), $b$ (count $b \to \mathrm{idle}$), $b^3$ (3 literals), $e^4$ (4 literals $\to \mathrm{pending}$), $f$ (count $f \to \mathrm{idle}$), $f^3$ (3 literals $\to (f, 3)$). Total weight: $14 + b + f$, exiting $(f, 3)$.
- Track $p$ ($\mathrm{pending}$): reads $a$ (count $a \to \mathrm{idle}$), $a^3$ (3 literals), $b^4$ (4 literals $\to \mathrm{pending}$), $e$ (count $e \to \mathrm{idle}$), $e^3$ (3 literals), $f^4$ (4 literals $\to \mathrm{pending}$). Total weight: $14 + a + e$, exiting $\mathrm{pending}$.
Thus each $U$ block adds relative gain $\Delta(U) = (b - a) + (f - e)$ and returns the pair to $(\mathrm{pending}, (f, 3))$, and symmetrically each $V$ block adds $\Delta(V) = (d - c) + (f - e)$ and returns to $(\mathrm{pending}, (f, 3))$.
- Under Realisation 1 $(2,3,4,5,6,7)$: $\Delta(U) = (3 - 2) + (7 - 6) = 2$ and $\Delta(V) = (5 - 4) + (7 - 6) = 2$. Along the first $8$ bytes, $U$ moves $(\mathrm{pending}, \mathrm{not\text{-}pending}) \to (\mathrm{pending}, (b, 3))$ with relative gain $b - a = 1$, while $V$ moves $(\mathrm{pending}, \mathrm{not\text{-}pending}) \to (\mathrm{pending}, (d, 3))$ with the same relative gain $d - c = 1$. On the $9$th byte $e$, both branches merge into the identical pair state $(\mathrm{idle}, (e, 1))$ with identical cumulative relative gain $1 + (1 - e) = -4$, and then traverse the shared suffix $e^3 f^4$ identically back to $(\mathrm{pending}, (f, 3))$ with net block gain $2$. Because both branches from $(\mathrm{pending}, \mathrm{not\text{-}pending})$ to $(\mathrm{idle}, (e, 1))$ have identical length $9$ and identical gain $-4$, every simple cycle in the realised pair graph has mean relative weight $\lambda = 2/16 = 1/8$. Subtracting $1/8$ from every edge weight yields zero sum on every cycle, defining a unique integer potential $h(v)$ (normalised by $h(\mathrm{pending}, \mathrm{idle}) = h(\mathrm{pending}, (f, 3)) = 0$) such that $8(D_1(j) - D_1(0)) = j + h(v_j) - h(v_0)$ at every cut $0 \le j \le 16k$, and $D_1(16i) - D_1(0) = 2i$.
- Under Realisation 2 $(2,3,4,6,7,8)$: $\Delta(U) = (3 - 2) + (8 - 7) = 2$ and $\Delta(V) = (6 - 4) + (8 - 7) = 3$. Summing over the first $i$ blocks gives $D_2(16i) - D_2(0) = 2i + \#_V(B[0..i))$. Since $B_i = (D_2(16(i+1)) - D_2(16i)) - 2 \in \{0, 1\}$, distinct strings $B \in \{0, 1\}^k$ yield $2^k$ distinct cut-offset functions, forcing $\ge \log_2(2^k) = k$ bits in the worst case. $\square$

---

## 4. Charging Pre-Inversion Cut Acquisition in RLE1

Representation bounds such as $S \le (r - 1) + 2H$ (or $r - 1 + 6H$) do not by themselves charge the cost of **finding** the long runs and their entry phases before inverting the BWT. The next theorem proves an exact pre-inversion characterisation of RLE1 count bytes and charges both the sparse candidate-chain algorithm and the worst-case endpoint-marking algorithm.

### Theorem 4 (RLE1 Count-Byte Recurrence and Pre-Inversion Cut Acquisition)
*Standing: `independently-proved` (with standard marked-orbit BWT coordinate complexity cited for the worst-case bound); recurrence, BWT candidate-chain resolution, and $O(H)$ endpoint-marking sweep verified on $11{,}470$ exhaustive + $1{,}000$ seeded texts in Suite 5 of `wfst_skip_monoid_and_rank_obstruction_check.py`.*

Let $T \in \{0, \dots, 255\}^n$ be an encoded RLE1 stream with unique least endmarker $\$$, BWT run count $r$, and $H$ maximal unary runs $x^m$ ($m \ge 4$). For $0 \le t < n$, let $A_t := [t \ge 4 \land T[t-4] = T[t-3] = T[t-2] = T[t-1]]$ and $C_t := [\text{position } t \text{ is consumed as a count byte in } T]$ (with $C_j = \mathrm{false}$ for $j < 0$).

1. **(a) Exact count-byte recurrence.** For every $0 \le t < n$,
   $$C_t \iff A_t \;\land\; \neg(C_{t-1} \lor C_{t-2} \lor C_{t-3} \lor C_{t-4}).$$

2. **(b) Sparse pre-inversion resolution via disjoint candidate chains.** Let $\mathcal{A} = \{t \in [0, n) : A_t = 1\}$. In the BWT of $T\$$, $\mathcal{A}$ is obtained pre-inversion by backward searching $I(x^4)$ for each occurring byte $x$ and taking four $\Psi$ steps from each row in $I(x^4)$ (discarding rows crossing the endmarker seam). Linking each $t \in \mathcal{A}$ to $\min\{t' \in \mathcal{A} : t < t' \le t + 4\}$ (when present) partitions $\mathcal{A}$ into vertex-disjoint directed paths in text order. On each path independently, greedily accepting the first vertex and thereafter the first vertex at text distance $\ge 5$ from the last accepted vertex outputs the **exact** count-byte set $\{t : C_t = 1\}$ — including count bytes of value $0$ and $1$ — in $O(|\mathcal{A}| \cdot T_\Psi)$ time once text coordinates of $\mathcal{A}$ are ordered.

3. **(c) Worst-case endpoint-marking bound ($O((r + H + m)\log^2 n)$).** Even when long unary runs make $|\mathcal{A}| = \sum_x |I(x^4)| = \Theta(n)$, marking only:
   - the $\le H$ rows in $I(x^4)$ with $\mathrm{BWT}[i] \neq x$ (exact starts $\mathrm{lo}$ of maximal unary runs $x^m$, $m \ge 4$),
   - the $\le H$ rows in $I(x^4) \setminus I(x^5)$ (exact positions $\mathrm{hi} - 4$, locating run ends $\mathrm{hi}$),
   - the primary/seam row and $m$ target BWT cut rows,
   gives at most $2H + m + 1$ marked rows. Acquiring their text coordinates on a single-cycle BWT via marked-orbit / straight-line-grammar compression takes $O((r + H + m)\log^2 n)$ time and $O(r + H + m)$ words (cf. I–Köppl marked-orbit bounds cited in `lmmx/mibz2@5a0146ee`, `1652-chatgpt.md` §3). Once the $H$ maximal run intervals $[lo_i, hi_i)$ are sorted in text order, a single **$O(H)$ left-to-right sweep** resolves every long run's $1$-bit entry phase $e_i \in \{0, 1\}$ (whether $lo_i$ is consumed as a count byte of the immediately adjacent preceding run) and every standalone follower count byte, and computes exact decoded offsets $Z_p$ at all $m$ target cuts in $O(H + m)$ arithmetic via the period-5 unary formula
   $$w_{\mathrm{unary}}(e, x, j) = j + (x - 1)\left\lfloor \frac{4e + j}{5} \right\rfloor.$$

*Proof.*
**(a)** By induction on $t$. Position $t$ is consumed as a count byte iff the entering RLE1 state at $t$ has $\mathrm{streak} = 4$.
- ($\Rightarrow$) If $C_t$ holds, then at position $t$ the decoder has just read four consecutive equal literals $T[t-4] = T[t-3] = T[t-2] = T[t-1] = x$ without any intermediate count reset. Thus $A_t$ holds and none of $t - 4, t - 3, t - 2, t - 1$ was a count byte, so $\neg(C_{t-1} \lor C_{t-2} \lor C_{t-3} \lor C_{t-4})$.
- ($\Leftarrow$) Suppose $A_t$ holds (so $T[t-4..t-1] = x^4$) and $C_{t-4} = C_{t-3} = C_{t-2} = C_{t-1} = \mathrm{false}$. Let $s \in \{0, 1, 2, 3\}$ be the entering streak on byte $x$ immediately before position $t - 4$ (setting $s = 0$ if entering $\mathrm{idle}$ or on a byte $y \neq x$; note $s \neq 4$ because $C_{t-4} = \mathrm{false}$). If $s \in \{1, 2, 3\}$, then reading $x$'s at $t - 4, \dots, t - 1$ would reach $\mathrm{streak} = 4$ at position $t - s \in \{t - 3, t - 2, t - 1\}$, forcing $C_{t-s} = \mathrm{true}$, a contradiction. Therefore $s = 0$, so reading the four literals $T[t-4..t-1] = x^4$ advances the streak $0 \to 1 \to 2 \to 3 \to 4$, forcing $C_t = \mathrm{true}$.

**(b)** Every occurrence of $x^4$ at text position $p$ corresponds to a unique row $i \in I(x^4)$ with $\mathrm{SA}[i] = p$; four $\Psi$ steps reach $\mathrm{rank}[p + 4]$ (unless $p + 4 = n$, which hits the endmarker row), yielding $\mathcal{A}$ exactly. In the linking graph, each $t \in \mathcal{A}$ has out-degree $\le 1$ (pointing to the unique smallest $t' \in \mathcal{A} \cap (t, t+4]$) and in-degree $\le 1$ (if $t_1 < t_2 < t'$ both linked to $t' \le t_1 + 4$, then $t_2 \in (t_1, t_1 + 4]$, so $t_1$ would have linked to $t_2$ or earlier, not $t'$!). Since edges strictly increase $t$, the graph is a disjoint union of directed paths. Moreover, for any two consecutive paths, the last vertex of the earlier path and first vertex of the later path are separated by text distance $\ge 5$, so by (a) their $C_t$ values are completely independent. Along a single path $t_0 < t_1 < \dots < t_s$, induction using (a) shows that $t_0$ has no earlier candidate within distance $4$ (so $C_{t_0} = \mathrm{true}$), and thereafter $C_{t_j} = \mathrm{true}$ iff no accepted $t_i < t_j$ lies within distance $4$, which is precisely greedy acceptance at distance $\ge 5$.

**(c)** A maximal unary run $x^m$ ($m \ge 4$) starting at $lo$ and ending at $hi = lo + m$ has $T[lo..lo+3] = x^4$ with $lo = 0$ or $T[lo - 1] \neq x$ (so $\mathrm{rank}[lo] \in I(x^4)$ with $\mathrm{BWT}[\mathrm{rank}[lo]] \neq x$), and has $T[hi-4..hi-1] = x^4$ with $hi = n$ or $T[hi] \neq x$ (so $\mathrm{rank}[hi-4] \in I(x^4) \setminus I(x^5)$). Conversely, every row in those two sets uniquely marks one start or one end$-4$ of a maximal unary run of length $\ge 4$, so sorting the two coordinate lists pairs $(lo_i, hi_i)$ in $O(H \log H)$ time. By (a), a count byte can occur only inside a maximal run $x^m$ ($m \ge 4$) or at its immediate follower $hi_i$. In particular, run $i$ begins with a count byte ($e_i = 1$) iff run $i - 1$ immediately abuts it ($hi_{i-1} = lo_i$) and ends in $\mathrm{pending}$ (i.e. $(4 e_{i-1} + (hi_{i-1} - lo_{i-1})) \equiv 4 \pmod 5$). Inside run $i$, the first $j$ bytes emit $j + (x - 1)\lfloor (4 e_i + j) / 5 \rfloor$ decoded bytes; outside all long runs and their pending follower bytes, every byte emits $1$. Summing prefix weights across the $\le 3H + 1$ resulting text intervals resolves all $m$ target cut offsets in $O(H + m)$ time. $\square$

---

## 5. Summary of Verified Witnesses and Complexity Ledger

| Result | Algebraic / Complexity Law | Executable Witness / Check (`wfst_skip_monoid_and_rank_obstruction_check.py`) |
|---|---|---|
| Stepwise skip monoid (Thm 1a–c) | $\Phi(uv) = (f_v \circ f_u,\, \Pi_u \wedge f_u^{-1}(\Pi_v))$; periodic $\Pi_{u^k}$ stabilises in $m^* \le |Q| - 1$ laps (vs $\Theta(|Q|^2)$ pair-orbit period) | Suite 1: 500 random WFSTs (41,882 cuts); $m^* = |Q| - 1$ tight for $|Q| = 2 \dots 12$; coprime cycles $(2,3),(3,4),(3,7),(6,7)$ with $h = 6,12,21,42 > |Q|$ |
| $\Sigma_u$ obstructions (Thm 1d) | $\Pi_u < \Sigma_u$ (cancelling interior cuts); $(f_u, \Sigma_u)$ not composable | Suite 1: RLE1 $u = 2^5$ ($\Sigma$ merges `idle`/`pending` at weight $6$, $D(1..4) = +1$); $u_1 = 3\,2^4\,3, u_2 = 3\,4^4\,3, v = 3^3\,2$ ($f, \Sigma$ equal yet $\Sigma_{u_1 v} \neq \Sigma_{u_2 v}$) |
| SLP discovery cost (Thm 1e) | $O(1 + k H_{\mathcal{G}})$ visited nodes ($\le 1 + 2 k H_{\mathcal{G}}$); $O(1)$ skip when $k = 0$ | Suite 2: 500 SLP traces (300 random WFST + 200 RLE1, 20,454 positions, 183 root skips), 0 false skips |
| RLE1 partition counts (Thm 2) | Local 5-case: $4$ ($b \neq 1$) + $6$ ($b = 1$) $- 1 = 9$ (4 bits); global $(3q+2)$-state: $1$ ($\{1\}$), $3q+2$ ($1 \notin A$), $3q+3$ ($1 \in A, q \ge 2$) | Suite 3: exact BFS closure over 9 alphabets ($\{1\}$, $q = 1 \dots 4$ with/without byte `1`), exact match ($1; 5,8,11,14; 9,12,12,15$) |
| Same-topology two-loop (Thm 3) | Identical SA/BWT/LF/pair states: $(2,3,4,5,6,7) \implies$ universal $\lambda = 1/8$ + potential ($O(1)$); $(2,3,4,6,7,8) \implies 2j + \#_V$ ($\ge k$ bits) | Suite 4: 146 $T(B)$ instances (all $2^k$ for $k = 1 \dots 6$, seeded $k \le 32$; 16,306 interior cuts), 25-state universal potential ($-44 \dots 3$) and $2^k$-bijection verified |
| RLE1 pre-inversion acquisition (Thm 4) | $C_t \iff A_t \land \neg(C_{t-1} \lor \dots \lor C_{t-4})$; sparse disjoint-chain greedy; worst-case $O((r + H + m)\log^2 n)$ endpoint sweep | Suite 5: 11,470 exhaustive + 1,000 seeded texts (2,610 linked chains, 1,593 count-`0`, 2,434 count-`1`), 0 errors at every cut |
