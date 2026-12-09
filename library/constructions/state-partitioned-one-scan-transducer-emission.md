# State-partitioned one-scan transducer emission on nested phase-rule DAGs

- **id:** `state-partitioned-one-scan-transducer-emission`
- **kind:** `construction` (with laws and dual counterexamples)
- **notation:** $\mathcal{T} = (Q, A, \delta, \omega)$ complete deterministic sequential string transducer with finite state set $Q$, input alphabet $A$, output alphabet $B$, right-acting transitions $q \cdot \delta_X = \delta_X(q)$, outputs $\omega(q, X) \in B^*$, and length weight $\lambda_X(q) = |\omega(q, X)| \in \mathbb{Z}_{\ge 0}$; $G$ an acyclic shared-prefix (phase-rule) DAG with leaves $L$, binary rules $X \to A \cdot B$, and $k$-ary phase rules $P = \langle U; V_1, \dots, V_k \rangle$ defining handles $(P, i) \to U \cdot V_i$; topological rank $\tau$; output equivalence $q_1 \equiv_X^{\mathrm{out}} q_2 \iff \omega(q_1, X) = \omega(q_2, X)$ with index $o_E(X) = |E / \equiv_X^{\mathrm{out}}|$; exit rank $r_E(X) = |\delta_X(E)|$.
- **standing:** proved; checked computationally across 600 nested phase-rule DAGs (up to topological depth 12, 1,650 full state-entry emission runs, 0 discrepancies) and dual witness families for $n \in \{2, 3, 4, 5\}$ in `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`.
- **statement:**
  1. **Flat $O(1)$-query nested shared-prefix action table:** On any nested phase-rule DAG $G$ (where a phase child $(P, i)$ may become both a suffix and a prefix of later phases), materialising $\alpha_U : Q \to Q \times \mathbb{Z}_{\ge 0}$ once per phase $P = \langle U; V_1, \dots, V_k \rangle$ and storing only $\beta_{P, i} = \alpha_{V_i}|_{R_U}$ (size $r_U = |\operatorname{im}(\delta_U)|$) per child yields exact $(\delta_H(q), \lambda_H(q))$ queries in at most two table lookups ($O(1)$, independent of DAG depth) and $O(r_U)$ build work per child.
  2. **Prefix-vs-suffix output-sharing duality:** Across a phase $P = \langle U; V_1, \dots, V_k \rangle$ entered at states $E(P) \subseteq Q$, prefix $U$ produces $o_{E(P)}(U)$ distinct outputs while each suffix $V_i$ sees entering states $R_U(E(P)) = \delta_U(E(P))$ of size $r_{E(P)}(U)$. For every $n = |Q| \ge 2$, the two indices $o(U)$ and $r(U)$ are completely independent: there exist $n$-state transducers with $(r(U), o(U)) = (1, n)$ and with $(r(U), o(U)) = (n, 1)$.
  3. **Strict refinement of output equivalences on concatenation:** For $X = A \cdot B$, the equivalence relations on $Q$ satisfy $(=) \subseteq (\equiv_A^{\mathrm{out}} \cap \delta_A^{-1}(\equiv_B^{\mathrm{out}})) \subseteq \equiv_{AB}^{\mathrm{out}}$, and all inclusions can be strict (minimal 3-state witness with class counts $3 > 2 > 1$).
  4. **State-partitioned one-scan emission and copy-balance laws:** Scanning active handle-class pairs $(H, c)$ (with $c = q$ or $c = [q]_{\equiv_H^{\mathrm{out}}}$) in strictly decreasing topological rank $\tau$, writing leaf outputs directly, claiming first-seen non-leaf owners, and replaying deferred copies in reverse (LIFO) order emits $\omega(q_0, \operatorname{val}(R))$ with zero uninitialised reads. At every expansion step $s$ with $F$ discovered unread instances and $A$ leaf or zero-length references, the exact queued copy count is $C = s + 1 - F - A$ (and $C_{\mathrm{total}} = S_{\mathrm{exp}} + 1 - A_{\mathrm{leaf}}$ at completion). Splitting a non-leaf node with $d \in \{0, 1, 2\}$ already-owned non-leaf children from $1$ into $m$ output-inequivalent classes changes deferred copies by $\Delta C = (m - 1)(d - 1)$.
- **hypotheses:** $\mathcal{T}$ is a complete deterministic sequential transducer with finite $Q$; $G$ is finite and acyclic; every rule's children have strictly smaller topological rank than the rule itself.
- **sources:**
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (§3, reverse first-claim owner scan, queue balance $s + 1 - F - A$, deduplication delta $1 - d$)
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-claude.md` (Question 1: phase-native grammar $\langle U; V_1, \dots, V_k \rangle$, writer extension, $O(1)$ expansion dispatch)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
- **dependencies:** `library/laws/shared-prefix-green-l-and-multiplier-congruences.md`, `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`.

---

## 1. Nested phase-rule DAGs and flat $O(1)$-query action evaluation

### Definition (Phase-rule DAG)

A **shared-prefix (phase-rule) DAG** $G$ over alphabet $A$ consists of:

- **Leaves** $\ell \in L$, each carrying a literal word $w_\ell \in A^*$, with topological rank $\tau(\ell) = 0$;
- **Binary rules** $X \to A_X \cdot B_X$, with $\tau(X) = 1 + \max(\tau(A_X), \tau(B_X))$;
- **$k$-ary shared-prefix phase rules** $P = \langle U; V_1, \dots, V_k \rangle$, defining $k$ handles $(P, i) \to U \cdot V_i$ ($1 \le i \le k$), each with individual topological rank $\tau(P, i) = 1 + \max(\tau(U), \tau(V_i))$.

A handle $H$ of a phase rule may freely appear as a child of a binary rule, as a suffix $V'_j$ of a later phase $P'$, or as the shared prefix $U'$ of a later phase $P'$.

### Construction (Flat 2-lookup shared-prefix action table)

Maintain the following invariant for every built handle $H$ in strictly increasing order of $\tau(H)$:

- Every leaf and binary handle $H$ stores its full action $\alpha_H : Q \to Q \times \mathbb{Z}_{\ge 0}$, $q \mapsto (\delta_H(q), \lambda_H(q))$.
- For each phase $P = \langle U; V_1, \dots, V_k \rangle$, the **first** time any child $(P, i)$ is reached in topological order (at which point $\tau(U) < \tau(P, i)$ so $U$ is already built), materialise $U$'s full action $\alpha_U$ **once** for phase $P$ by querying $U$ on all $q \in Q$, and record its reachable exit set $R_U = \operatorname{im}(\delta_U)$ of size $r_U = |R_U|$.
- For each child $(P, i)$ at its own rank $\tau(P, i)$ (at which point $\tau(V_i) < \tau(P, i)$ so $V_i$ is already built), store only the reduced suffix table
  $$\beta_{P, i} : R_U \to Q \times \mathbb{Z}_{\ge 0}, \qquad p \mapsto \alpha_{V_i}(p),$$
  computed by querying $V_i$ on the $r_U$ states $p \in R_U$.

### Proposition 1 (Depth-independent $O(1)$ dispatch under arbitrary nesting)

1. For every handle $H$ in $G$ and every $q \in Q$, $\alpha_H(q)$ is answered in **at most two lookups** ($1$ lookup if $H$ is a leaf or binary node; $2$ lookups if $H = (P, i)$: first $(p, \ell_1) = \alpha_U(q)$, then $(q', \ell_2) = \beta_{P, i}(p)$, returning $(q', \ell_1 + \ell_2)$), completely independent of the nesting depth $\tau(H)$.
2. Building phase $P = \langle U; V_1, \dots, V_k \rangle$ costs $O(|Q| + k \cdot r_U)$ time and stores $|Q| + k \cdot r_U$ entries (versus $(k + 1)|Q|$ if $U$ and all $k$ children were stored as full $|Q|$-entry tables), even when $U$ or any $V_i$ is itself a child handle $(P', j)$ from an earlier phase.
3. **Obstruction (when flat 2-lookup nesting gives no reduction):** If a child $(P, i)$ is built eagerly with reduced payload on $R_U$, savings vanish precisely when $r_U = |Q|$ (full-rank / bijective prefix $\delta_U$). Conversely, if one omits materialising $\beta_{P, i}$ and instead stores only a raw pointer $(P, V_i)$ without suffix contraction, querying a chain of $d$ nested phase children $U_d (U_{d-1} \cdots (U_1 V))$ requires $\Theta(d)$ pointer hops even when every $U_t$ has rank $1$ (because $\lambda_{U_d}(q) + \lambda_{U_{d-1}}(p_d) + \dots + \lambda_V(p_1)$ still accumulates $d$ prefix weights). Eager contraction onto $R_U$ is therefore the exact boundary achieving depth-independent $O(1)$ query time.

*Proof.* By induction on $\tau(H)$: leaves store exact $\alpha_\ell$ by direct transducer evaluation; binary nodes evaluate $\alpha_{AB}(q) = (\delta_B(\delta_A(q)), \lambda_A(q) + \lambda_B(\delta_A(q)))$ via two $O(1)$ queries on $A$ and $B$ (both of rank $< \tau(X)$); for a phase child $(P, i)$, since $\tau(U) < \tau(P, i)$ and $\tau(V_i) < \tau(P, i)$, $\alpha_U(q)$ is well-defined and exact for all $q \in Q$, its first coordinate $p = \delta_U(q)$ always lies in $R_U$, and $\beta_{P, i}(p) = \alpha_{V_i}(p)$ is well-defined and exact by induction. Hence $(\delta_{V_i}(\delta_U(q)), \lambda_U(q) + \lambda_{V_i}(\delta_U(q))) = \alpha_{U V_i}(q)$ in two lookups. The cost bound follows because each query during construction takes $O(1)$ time. $\square$

---

## 2. Prefix-vs-suffix output-sharing duality

When emitting actual output bytes $\omega(q_0, \operatorname{val}(R)) \in B^*$ (rather than merely lengths and exit states), two distinct equivalence relations govern sharing on a word $U$:

- **Output equivalence:** $q_1 \equiv_U^{\mathrm{out}} q_2 \iff \omega(q_1, U) = \omega(q_2, U)$, with index $o_E(U) = |E / \equiv_U^{\mathrm{out}}|$ on an entry set $E \subseteq Q$.
- **Exit-state kernel:** $q_1 \equiv_U^{\mathrm{exit}} q_2 \iff \delta_U(q_1) = \delta_U(q_2)$, with index $r_E(U) = |\delta_U(E)|$.

### Theorem 1 (Independence of prefix output-sharing and suffix exit rank)

For every $n = |Q| \ge 2$, the pair $(r(U), o(U))$ on $E = Q$ can achieve both extreme corners $(1, n)$ and $(n, 1)$:

1. **Dual Witness I — synchronising prefix, maximally fragmented output ($r(U) = 1$, $o(U) = n$):**
   Take $Q = \{0, \dots, n - 1\}$, $A = \{a, b\}$, $\delta(q, a) = 0$, $\omega(q, a) = \mathrm{char}(\text{'A'} + q)$, $\delta(q, b) = (q + 1) \bmod n$, $\omega(q, b) = \mathrm{char}(\text{'0'} + q)$.
   For $U = a$, $\delta_U(Q) = \{0\}$ so $r(U) = 1$: every suffix $V_i$ enters at state $0$ only, needs a 1-entry child payload, and produces $o_{R_U}(V_i) = 1$ single shareable output string across the whole phase. Yet $\omega(0, a), \dots, \omega(n-1, a)$ are pairwise distinct ($o(U) = n$), so $U$'s own output cannot be copied between any two distinct entering states.

2. **Dual Witness II — output-constant prefix, bijective / unreduced suffix rank ($o(U) = 1$, $r(U) = n$):**
   Take $Q = \{0, \dots, n - 1\}$, $A = \{a, b\}$, $\delta(q, a) = (q + 1) \bmod n$, $\omega(q, a) = \texttt{X}$, $\delta(q, b) = q$, $\omega(q, b) = \mathrm{char}(\text{'0'} + q)$.
   For $U = a$, $\omega(q, a) = \texttt{X}$ for every $q \in Q$ ($o(U) = 1$): $U$'s output is completely shareable in a single physical emission across all entering states. Yet $\delta_U$ is a cyclic bijection ($r(U) = n$), so a suffix $V_i = b$ still enters all $n$ states, requires a full $n$-entry action payload, and fragments into $o_{R_U}(b) = n$ unshareable output emissions.

*Consequence.* Sharing $U$'s action table once for a phase rule $\langle U; V_1, \dots, V_k \rangle$ and emitting $U$'s output bytes once are orthogonal properties: prefix output-sharing is controlled by $o_E(U)$, whereas suffix payload reduction and suffix output-sharing are bounded by $r_E(U)$.

### Proposition 2 (Strict refinement of output equivalences on concatenation)

For any concatenation $X = A \cdot B$, the three equivalence relations on $Q$,
$$(=) \;\subseteq\; \bigl(\equiv_A^{\mathrm{out}} \cap \delta_A^{-1}(\equiv_B^{\mathrm{out}})\bigr) \;\subseteq\; \equiv_{AB}^{\mathrm{out}},$$
can all be strictly distinct.

*Minimal 3-state witness.* Take $Q = \{0, 1, 2\}$, $A = \{a, b\}$ with $\delta(0, a) = \delta(1, a) = 0$, $\delta(2, a) = 2$, $\omega(0, a) = \omega(1, a) = \texttt{x}$, $\omega(2, a) = \texttt{xy}$, and $\omega(0, b) = \omega(1, b) = \texttt{yz}$, $\omega(2, b) = \texttt{z}$. Then:
- Raw states give $3$ classes: $\{0\}, \{1\}, \{2\}$.
- The compositional product $\equiv_a^{\mathrm{out}} \cap \delta_a^{-1}(\equiv_b^{\mathrm{out}})$ merges $0$ and $1$ (both emit $\texttt{x}$ on $a$ and $\texttt{yz}$ on $b$) but separates $2$, giving $2$ classes: $\{0, 1\}, \{2\}$.
- True output equivalence $\equiv_{ab}^{\mathrm{out}}$ merges all three states because $\omega(q, ab) = \texttt{xyz}$ for all $q \in \{0, 1, 2\}$, giving $1$ class: $\{0, 1, 2\}$.

*Consequence.* Exact $\equiv_{AB}^{\mathrm{out}}$ cannot in general be computed solely by intersecting child output-equivalence partitions without inspecting string boundaries; conversely, indexing owner slots by raw state $q \in Q$ (or by the compositional product) is always sound because both refine $\equiv_H^{\mathrm{out}}$.

---

## 3. State-partitioned one-scan transducer emission

### Algorithm (Single reverse-topological scan with LIFO copy replay)

Fix a root handle $R$, initial entering state $q_0 \in Q$, and a state-keying map $\kappa(H, q)$ that refines $\equiv_H^{\mathrm{out}}$ (either the zero-precomputation **raw-state key** $\kappa(H, q) = q$, or the **canonical output-class key** $\kappa(H, q) = [q]_{\equiv_H^{\mathrm{out}}}$). Let $L = \lambda_R(q_0)$ via Proposition 1, and allocate `out[0..L)`.

If $R$ is a leaf or $L = 0$, write $\omega(q_0, w_R)$ directly and stop. Otherwise:

1. Initialise an owner table `owner[(H, c)] = (dst_pos, rep_q)`, a rank-bucketed frontier `buckets[r]`, and an empty deferred-copy stack `copy_stack`. Register `(R, kappa(R, q_0))` at `dst_pos = 0, rep_q = q_0` in `buckets[tau(R)]`.
2. **Reverse-topological scan:** For `rank` from $\tau(R)$ down to $1$, pop every `(H, c)` in `buckets[rank]` with `(dst_pos, rep_q) = owner[(H, c)]`. Let `(left, right)` be the two children of $H$ (for a phase child $(P, i)$, `(left, right) = (U, V_i)` on-the-fly with no binary rule record materialised). Query `(mid_q, left_len) = alpha(left, rep_q)` and `(_, right_len) = alpha(right, mid_q)` in $O(1)$.
   For each of the two child references `(child_h, child_q, child_pos, child_len)` $\in \{(\text{left}, \text{rep\_q}, \text{dst\_pos}, \text{left\_len}), (\text{right}, \text{mid\_q}, \text{dst\_pos} + \text{left\_len}, \text{right\_len})\}$:
   - If `child_len == 0`: do nothing (empty output, counted in $A$).
   - Else if `child_h` is a leaf: write $\omega(\text{child\_q}, w_{\text{child\_h}})$ directly into `out[child_pos .. child_pos + child_len)` (counted in $A$).
   - Else let `ck = (child_h, kappa(child_h, child_q))`:
     - If `ck` is not in `owner`: claim `owner[ck] = (child_pos, child_q)` and insert `ck` into `buckets[tau(child_h)]`.
     - Else let `(src_pos, _) = owner[ck]` and push `(src_pos, child_pos, child_len)` onto `copy_stack`.
3. **LIFO copy replay:** Pop `(src, dst, length)` from `copy_stack` in reverse (last-in, first-out) order and copy `out[src .. src + length)` to `out[dst .. dst + length)`.

### Theorem 2 (Exactness, LIFO safety, and state-partitioned copy-balance laws)

1. **Exactness and dependency-free LIFO replay:** Every byte read by a copy in Step 3 is already finalised (never uninitialised), every output position in `out[0..L)` is written exactly once, and the final buffer equals $\omega(q_0, \operatorname{val}(R))$.
2. **Unconditional step-by-step queue invariant:** After expanding $s$ non-leaf instances $(H, c)$, with $F$ discovered non-leaf instances still unexpanded in `buckets` and $A$ leaf or zero-length child references processed, the number of queued copies satisfies
   $$C = s + 1 - F - A \le s.$$
   At completion ($F = 0$, $s = S_{\mathrm{exp}} = \sum_{H \notin L} N_{\mathrm{emit}}(H)$ where $N_{\mathrm{emit}}(H)$ is the number of owned key classes of $H$),
   $$C_{\mathrm{total}} = S_{\mathrm{exp}} + 1 - A_{\mathrm{leaf}},$$
   and the total number of copies attributed to each owned handle-class $(H, c)$ is $\mu_{\mathrm{eff}}(H, c) - 1$, where $\mu_{\mathrm{eff}}(H, c)$ is the number of references to $(H, c)$ from expanded parent instances.
3. **Owner-slot bounds for phase rules:** In raw-state mode, a general non-leaf handle $H$ claims at most $|E(H)| \le |Q|$ owner slots, while each suffix $V_i$ entered exclusively through phase $P = \langle U; V_1, \dots, V_k \rangle$ claims at most $r_{E(P)}(U) \le |R_U|$ owner slots. In canonical output-class mode, $H$ claims $o_{E(H)}(H)$ slots (at most $|E(H)|$).
4. **State-splitting copy-delta law:** Suppose a non-leaf node $X$ has $d \in \{0, 1, 2\}$ non-leaf children (and $2 - d$ leaf/empty children), and its non-leaf children are already owned in all entering classes they receive from $X$. Splitting $X$ from $1$ shared class into $m \ge 1$ distinct output-inequivalent classes changes $S_{\mathrm{exp}}$ by $+(m - 1)$ and $A_{\mathrm{leaf}}$ by $+(m - 1)(2 - d)$, hence changes total deferred copies by
   $$\Delta C = (m - 1)(d - 1).$$
   This is the exact negation of the deduplication copy delta $(1 - d)$ of `0212-chatgpt.md` §3: losing sharing on a leaf-only node ($d = 0$) *decreases* deferred copies by $m - 1$ (converting copies into direct leaf writes), $d = 1$ is copy-neutral, and losing sharing on a two-non-leaf node ($d = 2$) *increases* deferred copies by $m - 1$ (replacing one copy of $X$ by copies of its two children).

*Proof.*
(1) Every non-leaf instance $(H, c)$ claimed at `owner[(H, c)] = (dst_pos, rep_q)` is allocated a disjoint slice of length $\lambda_H(\text{rep\_q})$ equal to the concatenation of its two children's slices (by exactness of Proposition 1), and any copy of $(H, c)$ entered at $q'$ has $\omega(q', H) = \omega(\text{rep\_q}, H)$ because $\kappa$ refines $\equiv_H^{\mathrm{out}}$. For LIFO safety, proceed by induction on $\tau(H)$: any copy $C$ reading `owner[(H, c)]` was pushed while expanding some parent $P$ with $\tau(P) > \tau(H)$, whereas every leaf write and every copy $C'$ writing inside `owner[(H, c)]` is emitted while expanding $(H, c)$ or its descendants, all of which have rank $\le \tau(H) < \tau(P)$. Because Step 2 visits ranks in strictly decreasing order, every such $C'$ is pushed strictly *after* $C$, hence replayed strictly *before* $C$ in LIFO order. By induction on $\tau(H)$, `owner[(H, c)]` holds $\omega(\text{rep\_q}, H)$ in full before $C$ executes.

(2) Count child references after $s$ expansions: the initial root reference plus $2$ child references per expanded binary or phase-child instance yield $2s + 1$ total references. Each reference performs exactly one of three actions: (i) hits a leaf or zero-length output ($A$ times); (ii) claims a new owner in `owner` ($s + F$ times, since $s$ claimed owners have been expanded and $F$ remain in `buckets`); or (iii) hits an existing owner and pushes one copy ($C$ times). Hence $2s + 1 = A + (s + F) + C$, giving $C = s + 1 - F - A$.

(3) Immediate from the definitions of $E(H)$, $R_U(E(P)) = \delta_U(E(P))$, and $\equiv_H^{\mathrm{out}}$.

(4) Splitting $X$ into $m$ classes adds $m - 1$ expansions to $S_{\mathrm{exp}}$ and $(m - 1)(2 - d)$ leaf references to $A_{\mathrm{leaf}}$ while leaving all other expansions unchanged (since $X$'s $d$ non-leaf children are already owned). Substituting into $C_{\mathrm{total}} = S_{\mathrm{exp}} + 1 - A_{\mathrm{leaf}}$ gives $\Delta C = (m - 1) - (m - 1)(2 - d) = (m - 1)(d - 1)$. $\square$

---

## 4. Computational verification summary

Executed via `python3 library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`:

- **Suite 3 (duality & refinement):** Verified Dual Witness I ($r = 1, o = n$) and Dual Witness II ($o = 1, r = n$) for $n \in \{2, 3, 4, 5\}$, and verified the 3-state concatenation refinement witness (class counts $3 > 2 > 1$).
- **Suite 4 (flat action table & one-scan emission):** Verified across 600 randomised nested binary + $k$-ary phase-rule DAGs (maximum topological depth 12) over four transducers (`DualI(3)`, `DualII(3)`, `EscapeCounter4` with variable- and zero-length outputs, and `Identity1`), totalling 1,650 emission runs in both `raw_state` and `output_class` modes:
  - 100% agreement between 2-lookup action queries and naive full-word transducer evaluation on every handle and every state;
  - 100% byte-for-byte agreement with naive full expansion on all 1,650 runs, with 0 uninitialised reads and exact $C = s + 1 - F - A$ at every expansion step;
  - Aggregate deferred copies across the 1,650 runs: 4,816 (`raw_state`) vs 4,912 (`output_class`) — demonstrating the deduplication copy-delta phenomenon in live multi-state DAGs (coarser output-class sharing reduces expanded instances while increasing copies when leaf-only $d=0$ nodes merge);
  - Controlled $m = 2$ state-splitting delta checks matched $\Delta C = (m - 1)(d - 1)$ exactly: $d = 0 \mapsto -1$ ($1 \to 0$), $d = 1 \mapsto 0$ ($2 \to 2$), $d = 2 \mapsto +1$ ($3 \to 4$).
