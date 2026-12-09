# Shared-Prefix Rank Ideals, Minimal-Kernel Floor, and the Image-vs-$\mathcal{L}$-Preorder Gap

- **id:** `shared-prefix-rank-ideals-and-kernel-floor`
- **kind:** `law` (with minimal `counterexample` witnesses)
- **notation:**
  - $\mathcal{T} = (Q, A, M, \delta, \omega)$: complete deterministic weighted sequential transducer with finite state set $Q$, finite alphabet $A$, weight monoid $(M, \cdot, 1_M)$, transition map $\delta : Q \times A^* \to Q$ written $\delta_w(q) = \delta(q, w)$, and weight cocycle $\omega : Q \times A^* \to M$ written $\omega_w(q) = \omega(q, w)$ satisfying $\omega_{uv}(q) = \omega_u(q) \cdot \omega_v(\delta_u(q))$.
  - $\alpha_w : Q \to Q \times M$, $\alpha_w(q) = (\delta_w(q), \omega_w(q))$: the state-weight action in the wreath product $M^Q \rtimes \mathcal{T}_Q$, with left-to-right composition $(\alpha_u \alpha_v)(q) = (\delta_v(\delta_u(q)),\, \omega_u(q) \cdot \omega_v(\delta_u(q)))$.
  - $T = \delta(A^*) \subseteq \mathcal{T}_Q$ and $T^+ = \delta(A^+)$: transition monoid and nonempty transition semigroup, composed left-to-right: $(st)(q) = t(s(q))$.
  - $R(U) := \operatorname{Im}(\delta_U) = \{\delta_U(q) : q \in Q\} \subseteq Q$ and $r(U) := |R(U)|$: reachable exit set and rank of prefix $U \in A^*$.
  - $I_k := \{t \in T : |\operatorname{Im}(t)| \le k\}$: $k$-th rank ideal of $T$.
  - $K(T^+)$: minimal two-sided ideal (Suschkewitsch kernel) of the finite semigroup $T^+$, with constant rank $r_{\min}(T) := \min_{w \in A^+} r(w)$.
  - $\equiv_U$: prefix-induced right congruence on $A^*$ defined by $V \equiv_U V' \iff \alpha_{UV} = \alpha_{UV'}$ on all of $Q$.
  - $\le_{\mathcal{L}}^T$: Green's $\mathcal{L}$-preorder in $T$, $x \le_{\mathcal{L}}^T y \iff \exists w \in T,\; wy = x$.
- **standing:** `proved` (all laws and $|Q| \le 2$ sharpness); `checked exhaustively` (all 6 submonoids of $\mathcal{T}_2$, 38 pairs; $|Q| = 3$ minimal counterexample over all $27^2 = 729$ suffix pairs; $|Q| = 2$ right-append non-inclusion witness) via `research/automata-foundations/shared-prefix-rank-spectrum/verify_rank_spectrum.py`.
- **statement:** For a shared-prefix family $P = \langle U; V_1, \dots, V_k \rangle$ representing composite weighted actions $\alpha_{U V_i}$ where $\alpha_U$ is stored once at $P$:
  1. **Image-Preorder Law (left-cancellative $M$).** When $M$ is left-cancellative, $V \equiv_U V' \iff \alpha_V|_{R(U)} = \alpha_{V'}|_{R(U)}$; hence child $i$ requires exactly $r(U)$ state-weight entries, and $R(U_1) \subseteq R(U_2) \implies {\equiv_{U_2}} \subseteq {\equiv_{U_1}}$.
  2. **Two-Sided Rank-Ideal Persistence.** Each $I_k$ is a two-sided ideal of $T$. Consequently:
     - *Left-prepend survival:* For all $W, U \in A^*$, $R(WU) = \delta_U(R(W)) \subseteq R(U)$, so $r(WU) \le r(U)$ and ${\equiv_U} \subseteq {\equiv_{WU}}$. Full-domain restricted child payloads $\alpha_{V_i}|_{R(U)}$ survive arbitrary left-prepends without widening.
     - *Right-append / nested-winner rank monotonicity (without congruence inclusion):* For all $U, V \in A^*$, $R(UV) = \delta_V(R(U))$, so $r(UV) \le \min(r(U), r(V))$. However, ${\equiv_U} \subseteq {\equiv_{UV}}$ can fail even at $|Q| = 2$, because $R(UV)$ need not be a subset of $R(U)$.
     - *Nested $O(1)$ dispatch:* If every phase node $P_t = \langle U_t; V_{t,1}, \dots, V_{t,k_t} \rangle$ stores $\alpha_{U_t}$ on $Q$ once and every child stores $\rho_{t,i} = \alpha_{V_{t,i}}|_{R(U_t)}$ on $R(U_t)$, then evaluating $\alpha_{(P_t, i)}(q)$ takes exactly 2 lookups and 1 monoid multiplication at arbitrary nesting depth; constructing a child $(P_s, j)$ inside $P_t$ takes $O(r(U_t))$ work; and promoting $(P_s, j)$ to winner $U_t$ monotonically maintains $r(U_t) \le r(U_s)$.
  3. **Minimal-Kernel Floor and Subgroup Obstruction.** Every $t \in K(T^+)$ has the same rank $r_{\min}(T) \ge 1$.
     - *Global floor:* No nonempty prefix $U \in A^+$ or nested shared-prefix composition can reduce child payload below $r_{\min}(T)$ state-weight entries (for left-cancellative $M$).
     - *Absorbing synchronizing collapse:* $r_{\min}(T) = 1$ iff $\mathcal{T}$ is synchronizing; whenever $U \in \delta^{-1}(I_1)$, every child $V_i$ collapses to a single state-weight pair $(\delta_{V_i}(q_U), \omega_{V_i}(q_U))$ where $R(U) = \{q_U\}$, and this rank-1 collapse is permanently preserved by all further left-prepends, right-appends, and nested phase compositions.
     - *Local subgroup floor:* If a subsemigroup $H \le T$ contains a subgroup $G$ acting faithfully on $C \subseteq Q$, then every word $U$ with $\delta_U \in G$ satisfies $r(U) \ge |C|$ (even when $r_{\min}(T) = 1$ globally).
  4. **Sharpness of the Image-vs-$\mathcal{L}$-Preorder Gap.** In every submonoid $T \subseteq \mathcal{T}_Q$, $\delta_{U_1} \le_{\mathcal{L}}^T \delta_{U_2} \implies R(U_1) \subseteq R(U_2)$. The converse holds for every submonoid of $\mathcal{T}_Q$ when $|Q| \le 2$, and fails at $|Q| = 3$: the 4-element aperiodic submonoid $T = \{\mathrm{id}, a, b, c_0\} \subsetneq \mathcal{T}_3$ generated by $a = (0,0,1)$ and $b = (0,1,1)$ satisfies $R(a) = R(b) = \{0,1\}$ (hence ${\equiv_a} = {\equiv_b}$ for every left-cancellative weight monoid), yet $b \not\le_{\mathcal{L}}^T a$.
- **hypotheses:** Complete deterministic finite-state transition function $\delta$; left-cancellativity of $M$ (e.g. $(\mathbb{Z}_{\ge 0}, +, 0)$ or $(B^*, \cdot, \varepsilon)$) for exact minimality and the image-preorder equivalence; full entering domain $Q$ for unconditional left-prepend and nested-loser survival.
- **sources:**
  - `docs/REMIT.md` (commit `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`), Founding Questions 4 and 5.
  - `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md` (origin of the shared-prefix phase rule $\langle U; V_1, \dots, V_k \rangle$ and nested dispatch question).
  - `research/automata-foundations/shared-prefix-rank-spectrum/verify_rank_spectrum.py` (exhaustive checks for O1).
- **dependencies:** None (standalone automata/semigroup-theoretic law; complements `composition-and-summaries--shared-prefix-transducer-actions` and `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`).

---

## Definitions and Setup

A **complete deterministic weighted sequential transducer** $\mathcal{T} = (Q, A, M, \delta, \omega)$ associates to each word $w \in A^*$ the map $\alpha_w : Q \to Q \times M$, $\alpha_w(q) = (\delta_w(q), \omega_w(q))$, where $\delta : A^* \to \mathcal{T}_Q$ is a monoid homomorphism into the full transformation monoid $\mathcal{T}_Q$ (composed left-to-right: $(st)(q) = t(s(q))$) and $\omega$ satisfies the 1-cocycle law $\omega_{uv}(q) = \omega_u(q) \cdot \omega_v(\delta_u(q))$.

A **shared-prefix phase rule** $P = \langle U; V_1, \dots, V_k \rangle$ represents the $k$ composite actions $\alpha_{U V_1}, \dots, \alpha_{U V_k}$ by storing $\alpha_U$ once at $P$ together with one child payload per $V_i$. The **reachable exit set** of $U$ is $R(U) = \operatorname{Im}(\delta_U) = \{\delta_U(q) : q \in Q\}$, and its **rank** is $r(U) = |R(U)|$.

---

## Proofs

### 1. Image-Preorder Law (Left-Cancellative $M$)

**Claim.** If $M$ is left-cancellative, then for any $U, V, V' \in A^*$:
$$V \equiv_U V' \iff \alpha_V|_{R(U)} = \alpha_{V'}|_{R(U)}.$$

**Proof.**
$(\Leftarrow)$ For every $q \in Q$, $r = \delta_U(q) \in R(U)$, so $\alpha_{UV}(q) = (\delta_V(r), \omega_U(q) \cdot \omega_V(r)) = (\delta_{V'}(r), \omega_U(q) \cdot \omega_{V'}(r)) = \alpha_{UV'}(q)$.

$(\Rightarrow)$ Suppose $\alpha_{UV}(q) = \alpha_{UV'}(q)$ for all $q \in Q$, and let $r \in R(U)$. Choose $q \in Q$ with $\delta_U(q) = r$. Equating first coordinates gives $\delta_V(r) = \delta_{V'}(r)$. Equating second coordinates gives $\omega_U(q) \cdot \omega_V(r) = \omega_U(q) \cdot \omega_{V'}(r)$; left-cancellativity of $M$ cancels $\omega_U(q)$ to yield $\omega_V(r) = \omega_{V'}(r)$. Hence $\alpha_V|_{R(U)} = \alpha_{V'}|_{R(U)}$.

Immediately, if $R(U_1) \subseteq R(U_2)$ and $V \equiv_{U_2} V'$, then $\alpha_V$ and $\alpha_{V'}$ agree on $R(U_2) \supseteq R(U_1)$, hence agree on $R(U_1)$, so $V \equiv_{U_1} V'$. $\square$

*(Remark on non-cancellative $M$.)* When $M$ is not left-cancellative (for example, containing an absorbing error/zero element), the exact child payload on $r \in R(U)$ quotients $\omega_V(r)$ by the fibre congruence $x \equiv_{U,r} y \iff \forall q \in \delta_U^{-1}(r),\; \omega_U(q) x = \omega_U(q) y$. This fibre quotient also survives left-prepending $W$: since $\delta_W(q) \in Q$, $\omega_{WU}(q) x = \omega_W(q)(\omega_U(\delta_W(q)) x) = \omega_W(q)(\omega_U(\delta_W(q)) y) = \omega_{WU}(q) y$.

---

### 2. Two-Sided Rank-Ideal Persistence and Nested Composition

**Claim.** For every integer $k \ge 1$, $I_k = \{t \in T : |\operatorname{Im}(t)| \le k\}$ is a two-sided ideal of $T$.

**Proof.** For any $s, t, u \in T$:
- Left multiplication: $\operatorname{Im}(st) = t(\operatorname{Im}(s)) \subseteq t(Q) = \operatorname{Im}(t)$, so $|\operatorname{Im}(st)| \le |\operatorname{Im}(t)|$.
- Right multiplication: $\operatorname{Im}(tu) = u(\operatorname{Im}(t))$, and applying a function cannot increase cardinality, so $|\operatorname{Im}(tu)| \le |\operatorname{Im}(t)|$.

Hence $t \in I_k \implies stu \in I_k$. $\square$

**Consequences for composition and nesting:**
1. **Left-prepend $W \cdot (U \cdot V_i)$:** $R(WU) = \delta_U(R(W)) \subseteq R(U)$ gives both $r(WU) \le r(U)$ and ${\equiv_U} \subseteq {\equiv_{WU}}$. Every state entering $V_i$ still lies in $R(U)$, so the restricted child payload $\rho_i = \alpha_{V_i}|_{R(U)}$ remains exact under arbitrary left-prepends.
2. **Right-append / nested winner $(U \cdot V_i) \cdot Y$:** $R(U V_i) = \delta_{V_i}(R(U))$ gives $r(U V_i) \le \min(r(U), r(V_i))$. Thus promoting a shared-prefix child $(P, i)$ to the winner of a new phase never increases child-payload width.
3. **Failure of ${\equiv_U} \subseteq {\equiv_{UV}}$ on right-append (minimal $|Q|=2$ witness):** On $Q = \{0, 1\}$, take $\delta_U = (0 \mapsto 0, 1 \mapsto 0)$ (image $\{0\}$) and $\delta_V = (0 \mapsto 1, 1 \mapsto 0)$ (swap), so $\delta_{UV} = (0 \mapsto 1, 1 \mapsto 1)$ (image $\{1\}$). Then $r(UV) = 1 \le 1 = r(U)$, yet $y_1 = (0 \mapsto 0, 1 \mapsto 0)$ and $y_2 = (0 \mapsto 0, 1 \mapsto 1)$ satisfy $y_1 \equiv_U y_2$ (both map $0 \mapsto 0$) while $y_1 \not\equiv_{UV} y_2$ (they disagree on $1 \in R(UV)$).
4. **Nested $O(1)$ dispatch:** Suppose every phase node $P_t = \langle U_t; V_{t,1}, \dots, V_{t,k_t} \rangle$ stores $\alpha_{U_t}$ on $Q$ (once) and each child $i$ stores $\rho_{t,i} = \alpha_{V_{t,i}}|_{R(U_t)}$ (size $r(U_t)$). Then for any $q \in Q$:
   $$\alpha_{(P_t, i)}(q) = \bigl(\rho_{t,i}[\delta_{U_t}(q)].\text{state},\; \omega_{U_t}(q) \cdot \rho_{t,i}[\delta_{U_t}(q)].\text{weight}\bigr),$$
   which uses **2 table lookups and 1 monoid multiplication** independent of nesting depth. When an earlier child $(P_s, j)$ becomes a loser $V_{t,i}$ of a new phase $P_t$, computing $\rho_{t,i}$ evaluates $\alpha_{(P_s, j)}(r)$ only at the $r(U_t)$ states $r \in R(U_t)$, costing $O(r(U_t))$ total work. When $(P_s, j)$ becomes a new winner $U_t$, $\alpha_{U_t}$ is materialized once in $O(|Q|)$ (or in $O(|\ker(\alpha_{U_t})|)$ when the input partition collapses), amortized over all $k_t$ children of $P_t$.

---

### 3. Minimal-Kernel Floor and Subgroup Obstruction

**Claim.** Let $T^+ = \delta(A^+)$ be the finite nonempty transition semigroup, and let $K(T^+)$ be its unique minimal two-sided ideal (Suschkewitsch kernel). Then every $t \in K(T^+)$ has rank $r_{\min}(T) = \min_{w \in A^+} r(w)$, and:
1. No nonempty prefix $U \in A^+$ achieves child payload width $< r_{\min}(T)$.
2. $r_{\min}(T) = 1$ iff $I_1 \cap T^+ \neq \emptyset$, in which case $K(T^+) = I_1 \cap T^+$ consists of constant maps, every $U \in \delta^{-1}(I_1)$ reduces child payload to 1 state-weight pair, and $U \in \delta^{-1}(I_1) \implies WUV \in \delta^{-1}(I_1)$ for all $W, V \in A^*$.
3. If a subgroup $G \le T$ acts faithfully on $C \subseteq Q$ (in particular, if $G = \langle t \rangle$ where $t|_C$ is a permutation of $C$), then every $U$ with $\delta_U \in G$ has $r(U) \ge |C|$.

**Proof.**
Since $T^+$ is finite, it possesses a unique minimal two-sided ideal $K(T^+)$ (intersection of all two-sided ideals). Let $r_{\min} = \min_{s \in T^+} |\operatorname{Im}(s)|$. The nonempty set $I_{r_{\min}} \cap T^+$ is a two-sided ideal of $T^+$, hence $K(T^+) \subseteq I_{r_{\min}} \cap T^+$. By minimality of $r_{\min}$, every $t \in K(T^+)$ has $|\operatorname{Im}(t)| = r_{\min}$. Parts (1) and (2) follow immediately from the two-sided ideal property of $I_1$. For (3), let $e \in G$ be the group identity of $G$; for any $g \in G$, $g$ restricts to a bijection on $\operatorname{Im}(e)$, and faithfulness on $C$ forces $|\operatorname{Im}(g)| = |\operatorname{Im}(e)| \ge |C|$. $\square$

*(Bijective special case.)* If $T$ is a permutation group on $Q$ (group automaton, e.g. parity or invertible linear shift), then $r_{\min}(T) = |Q|$, so shared-prefix restriction gives zero payload savings on every prefix.

---

### 4. Exact Sharpness of the Image-vs-$\mathcal{L}$-Preorder Gap

In the **full** transformation monoid $\mathcal{T}_Q$, $x \le_{\mathcal{L}}^{\mathcal{T}_Q} y \iff \operatorname{Im}(x) \subseteq \operatorname{Im}(y)$. In a **proper** transition submonoid $T \subsetneq \mathcal{T}_Q$, the implication is one-way in general:

**Proposition.**
1. For every submonoid $T \subseteq \mathcal{T}_Q$, $x \le_{\mathcal{L}}^T y \implies \operatorname{Im}(x) \subseteq \operatorname{Im}(y)$.
2. If $|Q| \le 2$, the converse $\operatorname{Im}(x) \subseteq \operatorname{Im}(y) \implies x \le_{\mathcal{L}}^T y$ holds in every submonoid $T \subseteq \mathcal{T}_Q$.
3. At $|Q| = 3$, the converse fails minimally: let $a = (0 \mapsto 0, 1 \mapsto 0, 2 \mapsto 1)$ and $b = (0 \mapsto 0, 1 \mapsto 1, 2 \mapsto 1)$. The generated monoid is $T = \{\mathrm{id}, a, b, c_0\}$ (size 4, aperiodic, with $a^2 = ba = c_0$, $ab = a$, $b^2 = b$). Here $\operatorname{Im}(a) = \operatorname{Im}(b) = \{0, 1\}$ (so ${\equiv_a} = {\equiv_b}$ for every left-cancellative $M$) and $a \le_{\mathcal{L}}^T b$ via $ab = a$, yet $w a \in \{a, c_0\}$ for all $w \in T$, so $b \not\le_{\mathcal{L}}^T a$.

**Proof.**
(1) If $wy = x$ with $w \in T$, then $\operatorname{Im}(x) = y(\operatorname{Im}(w)) \subseteq \operatorname{Im}(y)$.

(2) For $|Q| = 1$, $\mathcal{T}_1 = \{\mathrm{id}\}$ is trivial. For $|Q| = 2$, $\mathcal{T}_2 = \{\mathrm{id}, \tau, c_0, c_1\}$ where $\tau$ is the transposition and $c_i$ is constant at $i$. Let $T \subseteq \mathcal{T}_2$ be any submonoid and $x, y \in T$ with $\operatorname{Im}(x) \subseteq \operatorname{Im}(y)$:
- If $y = \mathrm{id}$, then $x \cdot \mathrm{id} = x$, so $x \le_{\mathcal{L}}^T y$.
- If $y = \tau$, then $\tau^2 = \mathrm{id}$ gives $(x\tau)\tau = x$ with $x\tau \in T$, so $x \le_{\mathcal{L}}^T \tau$.
- If $y = c_i$ (rank 1), then $\operatorname{Im}(x) \subseteq \{i\}$ forces $x = c_i = y$, so $\mathrm{id} \cdot y = x$.

(Also checked exhaustively over all 6 submonoids of $\mathcal{T}_2$, 38 pairs.)

(3) Direct multiplication verifies closure of $T = \{\mathrm{id}, a, b, c_0\}$ and $x^2 = x^3$ for all $x \in T$ (aperiodic):
- $a^2 = c_0$, $ab = a$, $ba = c_0$, $b^2 = b$, $c_0 x = c_0$, $x c_0 = c_0$ for all $x \in T$.
Thus $T a = \{a, c_0\} \not\ni b$, so $b \not\le_{\mathcal{L}}^T a$ despite $\operatorname{Im}(a) = \operatorname{Im}(b) = \{0, 1\}$. $\square$

---

## Consequences

- **Exact design criterion for shared-prefix weighted rules:** Child payload reduction depends strictly on the image lattice $\operatorname{Im}(\delta_U)$ (coarse enough to ignore the finer Green $\mathcal{L}$-preorder of $T$ when $|Q| \ge 3$), bounded below globally by $r_{\min}(T)$ and locally on any group subsemigroup by its faithful orbit size $|C|$.
- **Prepend vs. append asymmetry:** Left-prepending preserves both rank bounds and child equivalence (${\equiv_U} \subseteq {\equiv_{WU}}$); right-appending preserves rank bounds ($r(UV) \le \min(r(U), r(V))$) but moves the reachable image $R(U) \mapsto \delta_V(R(U))$, so child equivalences cannot be inherited across right-appends without re-evaluating on the new image.
- **Worked instantiation:** Applied to bzip2's RLE1 automata ($3q+2$ and $4q+1$ states) in `library/derivations/rle1-rank-spectrum-and-shared-prefix-collapse.md`, where the rank spectrum collapses from $O(q)$ to $\{1, 2, 5\}$ with exact regular characterization and reset threshold 3.
