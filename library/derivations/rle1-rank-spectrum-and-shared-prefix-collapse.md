# Exact $\{1, 2, 5\}$ Rank Spectrum, 3-Interval Input-Kernel Collapse, and Shared-Prefix Compression for RLE1 Automata

- **id:** `rle1-rank-spectrum-and-shared-prefix-collapse`
- **kind:** `derivation` (with minimal `counterexample` witnesses)
- **notation:**
  - $\Sigma = \{0, 1, \dots, q - 1\}$: finite alphabet of size $q \ge 2$ (for byte streams, $q = 256$).
  - $\mathcal{T}_{\mathrm{len}}(q)$ ($3q + 2$ states) and $\mathcal{T}_{\mathrm{byte}}(q)$ ($4q + 1$ states): the minimal deterministic weighted sequential transducers for the run-length-4 expansion rule (`mibz2-rle1-pilot`), with weight monoids $(\mathbb{Z}_{\ge 0}, +, 0)$ and $(\Sigma^*, \cdot, \varepsilon)$ respectively.
  - States of $\mathcal{T}_{\mathrm{len}}(q)$: $\mathsf{S}$ (idle), $\mathsf{P}$ (pending count byte), and $(c, k)$ for $c \in \Sigma$, $k \in \{1, 2, 3\}$.
  - States of $\mathcal{T}_{\mathrm{byte}}(q)$: $\mathsf{S}$, $(c, k)$ for $c \in \Sigma$, $k \in \{1, 2, 3\}$, and $(\mathsf{P}, c)$ for $c \in \Sigma$.
  - $C_a$: the 5-state cycle for letter $a \in \Sigma$, ordered as $C_a = (\mathsf{S}, (a,1), (a,2), (a,3), \mathsf{P})$ in $\mathcal{T}_{\mathrm{len}}(q)$ and $C_a = (\mathsf{S}, (a,1), (a,2), (a,3), (\mathsf{P}, a))$ in $\mathcal{T}_{\mathrm{byte}}(q)$.
  - $U = b_0^{m_0} b_1^{m_1} \cdots b_t^{m_t} \in \Sigma^+$ ($t \ge 0$, $m_j \ge 1$, $b_j \neq b_{j+1}$): canonical run-length decomposition of a nonempty word $U$. Its **internal runs** are $b_1^{m_1}, \dots, b_{t-1}^{m_{t-1}}$ (empty when $t \le 1$).
  - $R(U) = \operatorname{Im}(\delta_U)$, $r(U) = |R(U)|$: reachable exit set and rank of $U$.
- **standing:** `proved` (Theorems 1 and 2 for all $q \ge 2$; Theorem 3 separation); `checked exhaustively` via `research/automata-foundations/shared-prefix-rank-spectrum/verify_rank_spectrum.py` (exact power-set image BFS over $\Sigma^+$ for $q \in \{2, 3, 4, 5\}$ on both automata; exhaustive word-by-word verification on all 8,737 words for $(q, L) \in \{(2,11), (3,7), (4,5)\}$; 7,776 nested composition state checks; exhaustive minimal synchronizing witness search for $q=2, n \le 12$ and $q=3, n \le 8$).
- **statement:**
  1. **Exact $\{1, 2, 5\}$ Rank Spectrum Theorem.** For every alphabet size $q \ge 2$ and every nonempty word $U = b_0^{m_0} b_1^{m_1} \cdots b_t^{m_t} \in \Sigma^+$, both $\mathcal{T}_{\mathrm{len}}(q)$ and $\mathcal{T}_{\mathrm{byte}}(q)$ satisfy $r(U) \in \{1, 2, 5\}$ (ranks $3, 4$, and $\ge 6$ never occur), with exact regular language characterization:
     - $r(U) = 5 \iff t = 0$ (monochromatic $U = a^{m_0}$), where $R(U) = C_a$ and $\langle \delta_a|_{C_a} \rangle \cong \mathbb{Z}_5$ imposes an unbreakable local subgroup rank-5 floor;
     - $r(U) = 2 \iff t \ge 1$ and $m_j \equiv 0 \text{ or } 4 \pmod 5$ for every internal run $1 \le j \le t-1$ (in particular, every two-run word $b_0^{m_0} b_1^{m_1}$ has rank 2);
     - $r(U) = 1 \iff t \ge 1$ and there exists an internal run $1 \le j \le t-1$ with $m_j \equiv 1, 2, \text{ or } 3 \pmod 5$ (synchronizing words).
     The exact number of reachable nonempty images $R(U)$ over $\Sigma^+$ is $8q + 3$ for $\mathcal{T}_{\mathrm{len}}(q)$ (breakdown: $3q+2$ rank-1, $4q+1$ rank-2, $q$ rank-5) and $10q + 1$ for $\mathcal{T}_{\mathrm{byte}}(q)$ (breakdown: $4q+1$ rank-1, $5q$ rank-2, $q$ rank-5). Every state is reachable as a singleton image, and the exact reset threshold (shortest synchronizing word length) is $3$ for all $q \ge 2$.
  2. **3-Interval Input-Kernel Collapse for $\mathcal{T}_{\mathrm{len}}(q)$.** For every non-monochromatic word $U = b_0^{m_0} b_1^{m_1} \cdots b_t^{m_t}$ ($t \ge 1$), the full state-weight action $\alpha_U : Q \to Q \times \mathbb{Z}_{\ge 0}$ on all $3q + 2$ states takes at most $3$ distinct output pairs (at most $2$ when $m_0 \equiv 0, 4 \pmod 5$), determined by partitioning the 5 classes $C_{b_0} = \{\mathrm{default}, (b_0,1), (b_0,2), (b_0,3), \mathsf{P}\}$ into $\{i < i^*\}$, $\{i = i^*\}$, $\{i > i^*\}$ at $i^* = (4 - m_0) \bmod 5$. The bound 3 is tight even for rank-1 synchronizing words ($U = (2, 0, 1)$ has constant exit $(1, 1)$ yet 3 distinct output lengths $\{2, 3, 4\}$). For monochromatic $U = a^{m_0}$, $\omega_U$ takes at most 2 distinct values (tight at $U = (2)$) and $\alpha_U$ takes 5 distinct pairs.
  3. **Shared-Prefix Compression & Synchronizing-vs-Construction Separation.** In any shared-prefix phase $\langle U; V_1, \dots, V_k \rangle$ for $\mathcal{T}_{\mathrm{len}}(q)$: storing $\alpha_U$ once costs $O(1)$ independent of $q$ (first letter $b_0$ + at most 5 or 3 pairs), and each child $V_i$ costs $r(U) \in \{1, 2, 5\}$ state-weight pairs (vs. $3q+2$; at $q=256$, a $154\times$ to $770\times$ reduction per child), surviving arbitrary left-prepends and nested $O(1)$ 2-lookup compositions. Nevertheless, even maximal (rank-1 synchronizing) decoder-action collapse on equal-word, equal-width bands does not determine future construction moves in right-end induction: minimal synchronizing divergence witnesses have length 8 over $q = 3$ ($T = \texttt{aabcabca}$, $W = \texttt{abc}$) and length 12 over $q = 2$ ($T = \texttt{aaababaababa}$, $W = \texttt{aabab}$).
- **hypotheses:** Complete deterministic RLE1 transition rules with 4-equal-byte trigger followed by 1 count byte resetting to $\mathsf{S}$ (success-semantics length and byte monoids).
- **sources:**
  - `mibz2-rle1-pilot` (`sources/registry.tsv`): `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/pilot.py` (exact transition and emission rules).
  - `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md` and `docs/journal/2026-12-08-routing-and-spelling/cells_duplicate_birth_checks/cells_birth_geometry_check.py` (right-end induction model and length-36 witness $T = \texttt{a}(\texttt{a}(\texttt{bc})^8)^2\texttt{a}$).
  - `research/automata-foundations/shared-prefix-rank-spectrum/verify_rank_spectrum.py` (exhaustive verification of O2 and O3).
- **dependencies:** `library/laws/shared-prefix-rank-ideals-and-kernel-floor.md`.

---

## Automaton Specification (Self-Contained)

Fix an alphabet $\Sigma = \{0, 1, \dots, q - 1\}$ with $q \ge 2$. Each letter $b \in \Sigma$ acts on states as follows:

- In $\mathcal{T}_{\mathrm{byte}}(q)$ ($4q + 1$ states: $\mathsf{S}$, $(c, k)$ for $c \in \Sigma, k \in \{1,2,3\}$, and $(\mathsf{P}, c)$ for $c \in \Sigma$):
  - $\mathsf{S} \xrightarrow{b / (b)} (b, 1)$;
  - $(\mathsf{P}, c) \xrightarrow{b / c^b} \mathsf{S}$ (consumes $b$ as a repeat count of $c$ and resets to idle);
  - $(c, k) \xrightarrow{b / (b)} (c, k + 1)$ if $b = c$ and $k \in \{1, 2\}$;
  - $(c, 3) \xrightarrow{b / (b)} (\mathsf{P}, c)$ if $b = c$;
  - $(c, k) \xrightarrow{b / (b)} (b, 1)$ if $b \neq c$.
- In $\mathcal{T}_{\mathrm{len}}(q)$ ($3q + 2$ states): merge all $q$ states $(\mathsf{P}, c)$ into a single state $\mathsf{P}$ with $\mathsf{P} \xrightarrow{b / b} \mathsf{S}$, and emit length $1$ on every transition out of $\mathsf{S}$ or $(c, k)$.

Both weight monoids $(\mathbb{Z}_{\ge 0}, +, 0)$ and $(\Sigma^*, \cdot, \varepsilon)$ are left-cancellative, so by `shared-prefix-rank-ideals-and-kernel-floor`, the minimal child payload for a shared prefix $U$ has exact width $r(U) = |R(U)|$.

---

## Proof of Theorem 1: Exact $\{1, 2, 5\}$ Rank Spectrum

Let $P_a$ denote $\mathsf{P}$ in $\mathcal{T}_{\mathrm{len}}(q)$ and $(\mathsf{P}, a)$ in $\mathcal{T}_{\mathrm{byte}}(q)$, and index the 5-element set $C_a = \{\mathsf{S}, (a,1), (a,2), (a,3), P_a\}$ by $\mathbb{Z}/5\mathbb{Z}$ as:
$$0 \leftrightarrow \mathsf{S}, \qquad 1 \leftrightarrow (a,1), \qquad 2 \leftrightarrow (a,2), \qquad 3 \leftrightarrow (a,3), \qquad 4 \leftrightarrow P_a.$$

**Step 1 (Single letter and monochromatic words $t = 0$).**
Reading a single letter $a \in \Sigma$ from any state $s \in Q$:
- Every pending state $P_c$ (all $c \in \Sigma$) maps to $\mathsf{S}$ (index $0$ in $C_a$).
- $(a, 3) \mapsto P_a$ (index $4$); $(a, 2) \mapsto (a, 3)$ (index $3$); $(a, 1) \mapsto (a, 2)$ (index $2$).
- $\mathsf{S}$ and every $(c, k)$ with $c \neq a$ map to $(a, 1)$ (index $1$).

Thus $R(a) = C_a$ has exact size $5$ for every $a \in \Sigma$ (independent of $q$). Moreover, restricted to $C_a$, $\delta_a$ acts as the 5-cycle $i \mapsto (i + 1) \bmod 5$. By induction, for every $m_0 \ge 1$:
$$R(a^{m_0}) = C_a, \qquad r(a^{m_0}) = 5.$$
Because $\langle \delta_a|_{C_a} \rangle \cong \mathbb{Z}_5$ is a faithful cyclic group action on $C_a$, no monochromatic word can ever drop below rank 5.

**Step 2 (First letter change: $C_a \xrightarrow{b_1}$ rank 2).**
Now suppose $t \ge 1$ and $b_1 \neq b_0$. Apply $\delta_{b_1}$ to $C_{b_0}$:
- $P_{b_0} \mapsto \mathsf{S}$ (index $0$ in $C_{b_1}$);
- $\mathsf{S}, (b_0, 1), (b_0, 2), (b_0, 3) \mapsto (b_1, 1)$ (index $1$ in $C_{b_1}$).

Hence $R(b_0^{m_0} b_1) = \{\mathsf{S}, (b_1, 1)\}$, the consecutive pair $\{0, 1\}$ on the 5-cycle $C_{b_1}$, of exact size $2$.

**Step 3 (Evolution along a run $b_j^{m_j}$ and across run boundaries).**
Suppose immediately after the first letter of run $b_j^{m_j}$ ($j \ge 1$), the current image is the pair $\{0, 1\}$ on $C_{b_j}$. Reading the remaining $m_j - 1$ copies of $b_j$ rotates this pair along the 5-cycle $C_{b_j}$ to the consecutive pair:
$$\{(m_j - 1) \bmod 5,\; m_j \bmod 5\} \subseteq C_{b_j},$$
which still has exact size $2$. In particular, if $j = t$ (this is the final run), then $r(U) = 2$.

If $j < t$, the next letter is $b_{j+1} \neq b_j$. On $C_{b_j}$, $\delta_{b_{j+1}}$ sends index $4$ ($P_{b_j}$) to $\mathsf{S}$ (index $0$ in $C_{b_{j+1}}$) and sends all four indices $\{0, 1, 2, 3\}$ to $(b_{j+1}, 1)$ (index $1$ in $C_{b_{j+1}}$). Therefore:
- **Persistence of rank 2:** The image stays size $2$ (becoming $\{0, 1\}$ on $C_{b_{j+1}}$ again!) if and only if index $4$ belongs to $\{(m_j - 1) \bmod 5,\; m_j \bmod 5\}$, which holds if and only if $m_j \equiv 4 \text{ or } 0 \pmod 5$.
- **Collapse to rank 1 (synchronization):** If $m_j \equiv 1, 2, \text{ or } 3 \pmod 5$, then $4 \notin \{(m_j - 1) \bmod 5,\; m_j \bmod 5\}$, so both states map to $(b_{j+1}, 1)$, collapsing the image to the singleton $\{(b_{j+1}, 1)\}$. Since $I_1$ is a two-sided ideal, every further letter keeps the image a singleton (rank 1).

By induction on $j = 1, \dots, t - 1$, this proves the exact $\{1, 2, 5\}$ rank trichotomy and the regular language characterization for all $q \ge 2$ on both $\mathcal{T}_{\mathrm{len}}(q)$ and $\mathcal{T}_{\mathrm{byte}}(q)$.

**Step 4 (Reachable image counts and reset threshold).**
- **Rank 5:** Exactly the $q$ sets $C_a$ ($a \in \Sigma$).
- **Rank 2:** For each $b \in \Sigma$, the 5 consecutive pairs on $C_b$ are all realized by $a b^m$ ($a \neq b$, $m \in \{1, 2, 3, 4, 5\}$). In $\mathcal{T}_{\mathrm{byte}}(q)$, these $5q$ pairs are pairwise distinct. In $\mathcal{T}_{\mathrm{len}}(q)$, the pair $\{4, 0\} = \{\mathsf{P}, \mathsf{S}\}$ is independent of $b$, while the other 4 pairs per $b$ contain $(b, k)$ and are distinct; this yields $4q + 1$ distinct rank-2 images.
- **Rank 1:** For any $c \in \Sigma$ and $a \neq b \neq c$ (or $a = c \neq b$ when $q = 2$), $R(a b c) = \{(c, 1)\}$ has length 3. Appending $c, c^2, c^3, c^4$ yields $\{(c, 2)\}, \{(c, 3)\}, \{P_c\}, \{\mathsf{S}\}$, realizing every state in $Q$ as a singleton image ($3q + 2$ for $\mathcal{T}_{\mathrm{len}}(q)$, $4q + 1$ for $\mathcal{T}_{\mathrm{byte}}(q)$).
- **Totals over $\Sigma^+$:** $q + (4q + 1) + (3q + 2) = 8q + 3$ for $\mathcal{T}_{\mathrm{len}}(q)$, and $q + 5q + (4q + 1) = 10q + 1$ for $\mathcal{T}_{\mathrm{byte}}(q)$.
- **Reset threshold:** Every word of length 1 has rank 5; every word of length 2 is either $aa$ (rank 5) or $ab$ ($a \neq b$, rank 2); and $aba$ ($a \neq b$) has length 3 and rank 1. Thus the reset threshold is exactly $3$ for all $q \ge 2$. $\square$

---

## Proof of Theorem 2: 3-Interval Input-Kernel Collapse for $\mathcal{T}_{\mathrm{len}}(q)$

Let $U = b_0^{m_0} b_1^{m_1} \cdots b_t^{m_t} \in \Sigma^+$ with first letter $a = b_0$.
Partition $Q$ into 5 input classes indexed by $i \in \{0, 1, 2, 3, 4\}$:
- Class $0$ (`default`, size $3q - 2$): $\mathsf{S}$ together with all $(c, k)$ for $c \neq a, k \in \{1,2,3\}$;
- Classes $1, 2, 3$: the singletons $\{(a, 1)\}, \{(a, 2)\}, \{(a, 3)\}$;
- Class $4$: the singleton $\{\mathsf{P}\}$.

On the first letter $a$, every state in Class $0$ emits length $1$ and transitions to $(a, 1)$ — identical to $\mathsf{S}$. Hence $\alpha_U$ is constant on Class $0$, reducing the $3q + 2$ input states to at most 5 behaviours indexed by $i \in \{0, 1, 2, 3, 4\}$.

Tracing the leading run $a^{m_0}$ from index $i \in \{0, 1, 2, 3, 4\}$ on $C_a$:
- Each step from index $4$ ($\mathsf{P}$) emits $a$, while every other step emits $1$.
- During $m_0$ steps starting at index $i$, the transition $4 \to 0$ occurs exactly $c(i, m_0) = \lfloor (i + m_0) / 5 \rfloor$ times.
- Thus the weight emitted over $a^{m_0}$ is $m_0 + (a - 1) \lfloor (i + m_0) / 5 \rfloor$, and the state after $a^{m_0}$ has index $(i + m_0) \bmod 5$ in $C_a$.

If $t = 0$ (monochromatic $U = a^{m_0}$): since $i \in \{0, 1, 2, 3, 4\}$, $\lfloor (i + m_0)/5 \rfloor \in \{\lfloor m_0/5 \rfloor, \lfloor m_0/5 \rfloor + 1\}$ takes at most 2 distinct values (tight for $U = (2)$ with weights $\{1, 2\}$), while the 5 exit states are distinct.

If $t \ge 1$ (non-monochromatic, next letter $b_1 \neq a$): let $i^* = (4 - m_0) \bmod 5 \in \{0, 1, 2, 3, 4\}$ be the unique index with $(i^* + m_0) \bmod 5 = 4$ (landing in $\mathsf{P}$ after $a^{m_0}$). Write $m_0 = 5d + r$ with $r \in \{0, 1, 2, 3, 4\}$:
1. For all $i < i^*$: $i + m_0 < 5d + 4$ (when $r \le 4$ and $i^* = 4 - r$), so $\lfloor (i + m_0)/5 \rfloor = d$ is constant AND $(i + m_0) \bmod 5 \neq 4$, so on $b_1$ all such $i$ merge into $(b_1, 1)$ with the same length $1$ and follow the identical suffix trajectory through $b_1^{m_1-1} \cdots b_t^{m_t}$. Thus $\alpha_U$ is constant on $\{i < i^*\}$.
2. For $i = i^*$: the state after $a^{m_0}$ is $\mathsf{P}$, so $b_1$ is consumed as a count byte (weight $b_1$, entering $\mathsf{S}$). This gives at most 1 distinct pair $\alpha_U$.
3. For all $i > i^*$: $i + m_0 \in [5d + 5, 5d + 8]$, so $\lfloor (i + m_0)/5 \rfloor = d + 1$ is constant AND $(i + m_0) \bmod 5 \neq 4$, so on $b_1$ all such $i$ merge into $(b_1, 1)$ and share the identical suffix trajectory. Thus $\alpha_U$ is constant on $\{i > i^*\}$.

*(Wait: check $r = 0$, where $i^* = 4$!)* Then $\{i > i^*\} = \emptyset$, and for all $i \in \{0,1,2,3\}$, $\lfloor (i + 5d)/5 \rfloor = d$, so only $\{i < 4\}$ and $\{i = 4\}$ are nonempty (at most 2 pairs). When $r = 4$, $i^* = 0$, so $\{i < i^*\} = \emptyset$, and for all $i \in \{1,2,3,4\}$, $\lfloor (i + 5d + 4)/5 \rfloor = d + 1$, giving at most 2 pairs. In all cases ($r \in \{1,2,3\}$), at most 3 distinct pairs occur.

**Tightness on a synchronizing word:** Take $q = 3$ and $U = (2, 0, 1)$ ($r(U) = 1$, constant exit $(1, 1)$, $b_0 = 2, m_0 = 1, i^* = 3$):
- $i \in \{0, 1, 2\}$ (`default`, $(2,1)$, $(2,2)$): emits $1 + 1 + 1 = 3$;
- $i = 3$ ($(2, 3)$): $2 \to \mathsf{P}$ (1), $0 \to \mathsf{S}$ (0), $1 \to (1,1)$ (1), total $2$;
- $i = 4$ ($\mathsf{P}$): $2 \to \mathsf{S}$ (2), $0 \to (0,1)$ (1), $1 \to (1,1)$ (1), total $4$.

Thus even a shortest synchronizing prefix ($|U| = 3$, rank 1) attains all 3 distinct output lengths $\{2, 3, 4\}$. $\square$

---

## Theorem 3: Shared-Prefix Compression and Separation from Construction Moves

### Exact Shared-Prefix Payload Accounting on $\mathcal{T}_{\mathrm{len}}(q)$

For a shared-prefix phase $P = \langle U; V_1, \dots, V_k \rangle$ over $\mathcal{T}_{\mathrm{len}}(q)$:
- **Naive $k$ binary rules:** $k \cdot (3q + 2)$ state-weight pairs ($770k$ at $q = 256$).
- **Shared-prefix rule using Theorems 1 and 2:**
  - Header $\alpha_U$ stored once: first letter $b_0$ + at most 5 pairs (if $U$ monochromatic) or at most 3 pairs + $m_0 \bmod 5$ (if $U$ non-monochromatic) — **$O(1)$ independent of $q$**!
  - Each child $V_i$: $\rho_i = \alpha_{V_i}|_{R(U)}$ has exact width $r(U) \in \{1, 2, 5\}$ pairs:
    - **1 pair** for every synchronizing winner $U \in L_1$ (the overwhelming majority of words: e.g., $3878/4094 = 94.7\%$ of binary words of length $\le 11$, $3084/3279 = 94.1\%$ of ternary words of length $\le 7$);
    - **2 pairs** for two-run winners and $0,4 \pmod 5$ internal-run chains ($U \in L_2$);
    - **5 pairs** for monochromatic winners $U = a^{m_0}$ (an unbreakable $\mathbb{Z}_5$ subgroup floor).
- **Survival under prepends and nesting:** Because $P$ is defined on the full domain $Q$, every restricted child payload $\rho_i$ survives arbitrary left-prepends $W \cdot (U \cdot V_i)$ and composes at arbitrary nesting depth with $O(1)$ 2-lookup dispatch (verified across 7,776 state evaluations on both $\mathcal{T}_{\mathrm{len}}(3)$ and $\mathcal{T}_{\mathrm{byte}}(3)$).
- **Important distinction for synchronizing words:** Even though $U \in L_1$ collapses every child to 1 entry, $\alpha_U$ itself cannot collapse to a single scalar weight because $\omega_U$ can take up to 3 distinct values across $Q$ (Theorem 2).

### Separation: Synchronizing Decoder-Action Collapse vs. Future Construction Moves

Merging two children $(P, i)$ and $(P, j)$ with $\rho_i = \rho_j$ is **100% sound for all future decoder-action evaluations** (since $\alpha_{U V_i} = \alpha_{U V_j}$ on all of $Q$, and $\alpha$ is a monoid homomorphism). However, it is **unsound for merging bands in right-end induction** even when the two bands have:
1. the exact same byte word $W$,
2. the exact same band width $1$,
3. both unmarked, and
4. **rank-1 synchronizing** RLE1 decoder action ($r(W) = 1$, maximally collapsed exit state).

Exhaustive search over primitive cyclic words in right-end induction (`verify_rank_spectrum.py`) establishes the exact minimal witnesses:

| Alphabet $q$ | Marking | Minimal length $|T|$ | Cyclic text $T$ | Synchronizing twin word $W$ (width 1, $r(W) = 1$) | Distinct next parents |
|---:|---|---:|---|---|---|
| 3 | marked | **8** | `aabcabca` | `abc` (length 3 = reset threshold) | `aabc`, `aabcabc` |
| 3 | unmarked | **8** | `aaabcabc` | `abc` (length 3 = reset threshold) | `aabc`, `aabcabc` |
| 2 | marked | **12** | `aaababaababa` | `aabab` (length 5) | `aaabab`, `aaababaabab` |
| 2 | unmarked | **12** | `aaaababaabab` | `aabab` (length 5) | `aaabab`, `aaababaabab` |
| 3 (pinned) | marked | 36 | `a` + (`a(bc)^8`)² + `a` | `a(bc)^8` (length 17, >16 B) | `aW`, `aWW` |

*(Mapping: $0 \mapsto \texttt{a}$, $1 \mapsto \texttt{b}$, $2 \mapsto \texttt{c}$. No synchronizing witness exists for $q=2$ at $|T| \le 11$ or for $q=3$ at $|T| \le 7$.)*

---

## Verification Evidence Summary

All results were verified by `research/automata-foundations/shared-prefix-rank-spectrum/verify_rank_spectrum.py` (standard library only, runtime 1.26 s):

- **Exact image-subset BFS over $\Sigma^+$ (all word lengths):** verified $8q + 3$ (length) and $10q + 1$ (byte), rank set $\{1, 2, 5\}$, and reset threshold $3$ for $q \in \{2, 3, 4, 5\}$.
- **Exhaustive word-by-word checks:** 4,094 words ($q=2, |U| \le 11$), 3,279 words ($q=3, |U| \le 7$), 1,364 words ($q=4, |U| \le 5$) — 8,737 words total, zero discrepancies on rank formula, $\le 5$ input classes, and exact 3-interval input-kernel theorem.
- **Weight tightness:** verified $U = (2, 0, 1)$ (rank 1, 3 distinct weights $\{2, 3, 4\}$) and $U = (2)$ (rank 5, 2 distinct weights $\{1, 2\}$).
- **Nested shared-prefix composition:** 7,776 state checks across $\mathcal{T}_{\mathrm{len}}(3)$ and $\mathcal{T}_{\mathrm{byte}}(3)$ covering single phase, left-prepend, level-2 loser nesting, and level-2 winner promotion.
- **Right-end induction synchronizing witnesses:** verified pinned length-36 witness plus exhaustive minimality at $|T| = 8$ ($q=3$) and $|T| = 12$ ($q=2$).
