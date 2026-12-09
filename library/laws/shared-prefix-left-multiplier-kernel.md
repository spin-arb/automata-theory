# Shared-prefix left-multiplier kernel, prepend survival, and nesting asymmetry

- **id:** `shared-prefix-left-multiplier-kernel`
- **kind:** `law`
- **standing:** `proved` (all theorems proved from first principles; checked exhaustively on 2-state transducers across five monoids — 6,480 composite checks and 11,100 invariant prepend-survival checks — and on explicit minimal 2-state counterexamples in [`check_shared_prefix_kernels.py`](../../research/monoids-and-congruences/shared-prefix-left-kernel-rank-collapse/check_shared_prefix_kernels.py))
- **notation:**
  - $T = (Q, A, \delta, \omega)$: deterministic weighted sequential transducer with finite state set $Q$, input alphabet $A$, transition function $\delta : Q \times A \to Q$, and weight emission $\omega : Q \times A \to M$ in an arbitrary monoid $(M, \cdot, 1)$ (associative with identity $1$; not assumed left-cancellative, commutative, or finite).
  - $\Phi_W = (\delta_W, \omega_W) \in M^Q \rtimes Q^Q$: weighted action induced by a word $W \in A^*$, defined inductively by $\Phi_\varepsilon(q) = (q, 1)$ and $\Phi_{UV}(q) = (\delta_V(\delta_U(q)),\, \omega_U(q) \cdot \omega_V(\delta_U(q)))$.
  - $\mathcal{W}(T) = \{\Phi_W : W \in A^*\} \subseteq M^Q \rtimes Q^Q$: weighted action monoid of $T$.
  - $E \subseteq Q$: non-empty set of allowed entering states; $\Phi_W|_E : E \to Q \times M$ is its restriction to $E$.
  - $R_U(E) = \delta_U(E) = \{\delta_U(q) : q \in E\} \subseteq Q$: reachable exit set of prefix $U$ from $E$, with transformation rank $r_U(E) = |R_U(E)|$.
  - $W_U(q'; E) = \{\omega_U(q) : q \in E,\; \delta_U(q) = q'\} \subseteq M$: fibre weight set of $U$ over exit $q' \in R_U(E)$.
  - $\equiv_S$: for any subset $S \subseteq M$, the right congruence on $M$ defined by $m_1 \equiv_S m_2 \iff \forall w \in S,\; w \cdot m_1 = w \cdot m_2$.
  - $L_{U,E} : M^Q \rtimes Q^Q \to (Q \times M)^E$: left-action map $L_{U,E}(\Phi_V) = (\Phi_U \circ \Phi_V)|_E = \Phi_{UV}|_E$.
- **hypotheses:** $(M, \cdot, 1)$ is an associative monoid with identity $1$; $E \subseteq Q$ is non-empty; exact semantics require recovering both exit state $\delta_{UV}(q)$ and output weight $\omega_{UV}(q)$ for every $q \in E$.
- **sources:**
  - `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
  - `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (`mibz2-rle1-pilot` @ `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`; `mibz2-cut-cocycle` @ `lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`)
  - Contextual motivation (not relied on for proofs): `lmmx/mibz2` @ `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md`.
- **dependencies:** none (self-contained).

---

## Statement

Consider a shared-prefix family $\{U V_1, \dots, U V_k\}$ evaluated by $T$ on an allowed entering-state set $E \subseteq Q$, where $\Phi_U|_E$ is stored once and each child $i$ stores a payload from which $\Phi_{U V_i}|_E$ must be recovered exactly.

### 1. Exact Minimal Child Payload (Fibrewise Left-Multiplier Kernel)

For any prefix $U \in A^*$ and non-empty $E \subseteq Q$, define the **fibrewise left-multiplier payload** of an action $\Phi_V \in M^Q \rtimes Q^Q$ by
$$\pi_{U,E}(\Phi_V) \;:=\; \Big(\, q' \longmapsto \big(\delta_V(q'),\; [\omega_V(q')]_{\equiv_{W_U(q'; E)}}\big) \,\Big)_{q' \in R_U(E)} \;\in\; \prod_{q' \in R_U(E)} \Big(Q \times \big(M / {\equiv_{W_U(q'; E)}}\big)\Big).$$

1. **Exactness and Minimality.** For all $\Phi_{V_1}, \Phi_{V_2} \in M^Q \rtimes Q^Q$,
   $$\Phi_{U V_1}|_E = \Phi_{U V_2}|_E \iff \pi_{U,E}(\Phi_{V_1}) = \pi_{U,E}(\Phi_{V_2}).$$
   Hence $\ker(\pi_{U,E}) = \ker(L_{U,E})$ is the exact coarsest equivalence relation on child actions from which $\Phi_{UV}|_E$ is recoverable given $\Phi_U|_E$. Restricted to $A^*$, $\ker(L_{U,E})$ is always a **right congruence**: $V_1 \sim_{U,E} V_2 \implies V_1 S \sim_{U,E} V_2 S$ for all $S \in A^*$.
2. **Reconstruction.** Given $\Phi_U|_E$ and $\pi_{U,E}(\Phi_V)$, for each $q \in E$ let $q' = \delta_U(q) \in R_U(E)$ and choose any representative $\overline{m} \in [\omega_V(q')]_{\equiv_{W_U(q'; E)}}$. Then
   $$\Phi_{UV}(q) = \big(\delta_V(q'),\; \omega_U(q) \cdot \overline{m}\big),$$
   independent of the choice of representative, in $O(1)$ table lookup plus one monoid multiplication per state $q \in E$.
3. **Left-Cancellativity Dichotomy.**
   - If every $w \in W_U(q'; E)$ is left-cancellative in $M$ (in particular whenever $M$ is left-cancellative, such as $(\mathbb{N}, +, 0)$ for output length or $B^*$ for output strings), then $\equiv_{W_U(q'; E)}$ is equality on $M$ for every $q' \in R_U(E)$, so $\pi_{U,E}(\Phi_V) = \Phi_V|_{R_U(E)}$ — an irreducible table of $r_U(E) = |R_U(E)|$ pairs in $Q \times M$.
   - If $M$ is **not** left-cancellative (for example saturating length $(\{0,\dots,K\}, \oplus_K, 0)$, error-absorbing monoids $(M_0 \cup \{\bot\}, \cdot_\bot)$, or tropical $(\mathbb{N}\cup\{\infty\}, \min, \infty)$), then $\equiv_{W_U(q'; E)}$ can be **strictly coarser** than equality even when $U$ acts bijectively on $E$ ($r_U(E) = |E|$), collapsing the weight coordinate strictly below $|R_U(E)|$ entries (down to a singleton class on any fibre whose weights are all left-absorbing).

### 2. Exact Prepend-Survival Criterion and Non-Invariant Obstruction

Let $P \in A^*$ be a further prefix prepended to $U V_i$, forming $P \cdot (U V_i) = (P U) V_i$ evaluated on $E$. Given $\Phi_{PU}|_E$ (equivalently $\Phi_P|_E$ and $\Phi_U|_{R_P(E)}$):

1. **Necessary and Sufficient Survival Criterion.** The reduced child payload $\pi_{U,E}(\Phi_V)$ suffices to determine $\Phi_{PUV}|_E$ for all actions $\Phi_V \in M^Q \rtimes Q^Q$ (assuming $|Q| \ge 2$) **if and only if**:
   - **(i) Reachable-exit containment:** $R_{PU}(E) \subseteq R_U(E)$, and
   - **(ii) Fibrewise multiplier coarsening:** for every $q' \in R_{PU}(E)$, the equivalence $\equiv_{W_U(q'; E)}$ refines $\equiv_{W_{PU}(q'; E)}$ (i.e., $m_1 \equiv_{W_U(q'; E)} m_2 \implies m_1 \equiv_{W_{PU}(q'; E)} m_2$).
2. **Unconditional Survival under $\delta$-Invariant Entry Sets.** Whenever $\delta_P(E) \subseteq E$ (in particular whenever $E$ is $\delta$-invariant, such as $E = Q$ or the full reachable state set from an initial state), **both (i) and (ii) hold automatically for every associative monoid $M$ and every $P \in A^*$**.
3. **Obstruction for Non-Invariant $E$.** When $\delta_P(E) \not\subseteq E$, survival can fail in two independent ways:
   - Reachable-exit failure: $R_{PU}(E) \not\subseteq R_U(E)$ (occurs even over left-cancellative $(\mathbb{N}, +)$).
   - Weight-annihilation failure with unchanged reachable exits: $R_{PU}(E) = R_U(E)$ holds, yet (ii) fails because $P$ routes $E$ through a state outside $E$ whose $U$-weight is not annihilating.

### 3. Bijective Zero-Savings Obstruction and Nested Shared-Rule Asymmetry

1. **Bijective Zero-Savings Obstruction.** If $M$ is left-cancellative and $\delta_U|_E$ is injective (so $r_U(E) = |E|$), then storing $\Phi_U|_E$ once plus $\pi_{U,E}(\Phi_{V_i})$ for $k$ children requires $|E| + k|E| = (k+1)|E|$ pairs in $Q \times M$, strictly more than the $k|E|$ pairs of $k$ freshly materialized binary rules. Thus any per-child entry reduction over a left-cancellative monoid requires either state-rank drop $r_U(E) < |E|$ or transducer-specific structural relations inside $\mathcal{W}(T) \subsetneq M^Q \rtimes Q^Q$.
2. **Nested Shared Rule as Winner vs. as Child.** Suppose $E$ is $\delta$-invariant and a shared-prefix child $X_i = (U, i)$ representing $U V_i$ participates in a later shared-prefix rule:
   - **As a winner** $\langle X_i; W_1, \dots, W_m \rangle$: reachable exits are monotonically non-increasing, $r_{U V_i}(E) = |\delta_{V_i}(R_U(E))| \le r_U(E)$, so child-table sizes of $W_j$ can only shrink or stay equal.
   - **As a child (loser)** of a later winner $P$, forming $P \cdot (U V_i)$:
     - *Rank-1 parent ($r_P(E) = 1$, $R_P(E) = \{p^*\}$):* flattening $X_i$ inside $P$ requires **one** pair $(\delta_{V_i}(\delta_U(p^*)), [\omega_U(p^*) \cdot \omega_{V_i}(\delta_U(p^*))]_{\equiv_{W_P(p^*; E)}})$, achieving **$O(1)$ space and $O(1)$ dispatch** regardless of $r_U(E)$.
     - *Rank-$\ge 2$ parent ($r_P(E) \ge 2$) over rank-1 child ($r_U(E) = 1$, $R_U(E) = \{q^*\}$):* the exit state $\delta_{P U V_i}(q) = \delta_{V_i}(q^*) = q_i^*$ is constant on $E$, **yet** the child weight on $p' \in R_P(E)$ is $\omega_U(p') \cdot \omega_{V_i}(q^*)$, which varies over $p' \in R_P(E)$ whenever $\omega_U|_{R_P(E)}$ is non-constant. Therefore:
       - Flattening $X_i$ inside $P$ requires up to $r_P(E)$ weight entries per child (losing the rank-1 saving unless $\omega_U|_{R_P(E)}$ is factored out again).
       - Unflattened delegation stores only $(q_i^*, [\omega_{V_i}(q^*)])$ plus a pointer to $U$, adding $+1$ dispatch hop; across $d$ nested levels with rank-$\ge 2$ parents, unflattened evaluation requires $\Theta(d)$ hops to accumulate weights along the spine.

### 4. Separation of Decoder-Action Equivalence from Construction Moves

Equality of decoder actions ($\Phi_{W_1}|_E = \Phi_{W_2}|_E$, or $\Phi_{U V_1}|_E = \Phi_{U V_2}|_E$) is logically independent of equality of future construction moves (next parents) in right-end induction:
- Equal words with equal band widths (hence identical $\Phi_W$ on all states $Q$) can have different next parents in right-end induction.
- Distinct words can have identical unconditional actions $\Phi_{V_1} = \Phi_{V_2}$ (or identical prefix-conditioned actions $\Phi_{U V_1}|_E = \Phi_{U V_2}|_E$ while $\Phi_{V_1} \neq \Phi_{V_2}$).

---

## Proofs

### Proof of 1 (Fibrewise Left-Multiplier Kernel)

For any $V_1, V_2$, by definition of composition:
$$\Phi_{U V_1}|_E = \Phi_{U V_2}|_E \iff \forall q \in E,\; \delta_{V_1}(\delta_U(q)) = \delta_{V_2}(\delta_U(q)) \;\land\; \omega_U(q) \cdot \omega_{V_1}(\delta_U(q)) = \omega_U(q) \cdot \omega_{V_2}(\delta_U(q)).$$
Grouping $q \in E$ by $q' = \delta_U(q) \in R_U(E)$:
- The state condition holds for all $q \in E$ iff $\delta_{V_1}(q') = \delta_{V_2}(q')$ for every $q' \in R_U(E)$.
- The weight condition holds for all $q \in E$ with $\delta_U(q) = q'$ iff $w \cdot \omega_{V_1}(q') = w \cdot \omega_{V_2}(q')$ for every $w \in W_U(q'; E)$, which is by definition $\omega_{V_1}(q') \equiv_{W_U(q'; E)} \omega_{V_2}(q')$.

This proves $\Phi_{U V_1}|_E = \Phi_{U V_2}|_E \iff \pi_{U,E}(\Phi_{V_1}) = \pi_{U,E}(\Phi_{V_2})$ and shows reconstruction is well-defined and exact. Right-congruence follows from associativity of action composition: if $(\Phi_U \circ \Phi_{V_1})|_E = (\Phi_U \circ \Phi_{V_2})|_E$, then for every $S \in A^*$,
$$\Phi_{U V_1 S}|_E = ((\Phi_U \circ \Phi_{V_1})|_E) \circ \Phi_S = ((\Phi_U \circ \Phi_{V_2})|_E) \circ \Phi_S = \Phi_{U V_2 S}|_E.$$
If every $w \in W_U(q'; E)$ is left-cancellative, then $w \cdot m_1 = w \cdot m_2 \implies m_1 = m_2$ (since $W_U(q'; E)$ is non-empty for $q' \in R_U(E)$), so $\equiv_{W_U(q'; E)}$ is equality. $\square$

### Proof of 2 (Prepend-Survival Criterion and Invariant Survival)

*Sufficiency:* Suppose (i) and (ii) hold, and let $\pi_{U,E}(\Phi_{V_1}) = \pi_{U,E}(\Phi_{V_2})$. Take any $q \in E$ and set $q' = \delta_{PU}(q) \in R_{PU}(E)$. By (i), $q' \in R_U(E)$, so $\delta_{V_1}(q') = \delta_{V_2}(q')$ and $\omega_{V_1}(q') \equiv_{W_U(q'; E)} \omega_{V_2}(q')$. By (ii), $\omega_{V_1}(q') \equiv_{W_{PU}(q'; E)} \omega_{V_2}(q')$. Since $\omega_{PU}(q) \in W_{PU}(q'; E)$, we obtain $\omega_{PU}(q) \cdot \omega_{V_1}(q') = \omega_{PU}(q) \cdot \omega_{V_2}(q')$. Hence $\Phi_{PU V_1}(q) = \Phi_{PU V_2}(q)$ for all $q \in E$.

*Necessity over $M^Q \rtimes Q^Q$ ($|Q| \ge 2$):*
- If (i) fails, pick $q^* \in R_{PU}(E) \setminus R_U(E)$ and choose two distinct states $s_1 \neq s_2 \in Q$. Define $\Phi_{V_1}, \Phi_{V_2} \in M^Q \rtimes Q^Q$ agreeing on $Q \setminus \{q^*\}$ with $\delta_{V_1}(q^*) = s_1 \neq s_2 = \delta_{V_2}(q^*)$. Then $\pi_{U,E}(\Phi_{V_1}) = \pi_{U,E}(\Phi_{V_2})$ (since $q^* \notin R_U(E)$), yet for $q \in E$ with $\delta_{PU}(q) = q^*$ we have $\delta_{PU V_1}(q) = s_1 \neq s_2 = \delta_{PU V_2}(q)$.
- If (i) holds and (ii) fails at $q^* \in R_{PU}(E)$, pick $m_1, m_2 \in M$ with $m_1 \equiv_{W_U(q^*; E)} m_2$ and $m_1 \not\equiv_{W_{PU}(q^*; E)} m_2$. Define $\Phi_{V_1}, \Phi_{V_2}$ with identical $\delta$ and weights everywhere except $\omega_{V_1}(q^*) = m_1$, $\omega_{V_2}(q^*) = m_2$. Then $\pi_{U,E}(\Phi_{V_1}) = \pi_{U,E}(\Phi_{V_2})$, yet $\exists q \in E$ with $\delta_{PU}(q) = q^*$ and $\omega_{PU}(q) \cdot m_1 \neq \omega_{PU}(q) \cdot m_2$, so $\Phi_{PU V_1}|_E \neq \Phi_{PU V_2}|_E$.

*Survival under $\delta_P(E) \subseteq E$:* Take any $q \in E$ and let $\tilde{q} = \delta_P(q) \in E$ and $q' = \delta_{PU}(q) = \delta_U(\tilde{q})$. Then $q' \in \delta_U(E) = R_U(E)$, establishing (i). Moreover, $\omega_{PU}(q) = \omega_P(q) \cdot \omega_U(\tilde{q})$ with $\omega_U(\tilde{q}) \in W_U(q'; E)$. If $m_1 \equiv_{W_U(q'; E)} m_2$, then $\omega_U(\tilde{q}) \cdot m_1 = \omega_U(\tilde{q}) \cdot m_2$; multiplying on the left by $\omega_P(q)$ and using associativity of $M$ yields
$$\omega_{PU}(q) \cdot m_1 = \omega_P(q) \cdot \big(\omega_U(\tilde{q}) \cdot m_1\big) = \omega_P(q) \cdot \big(\omega_U(\tilde{q}) \cdot m_2\big) = \omega_{PU}(q) \cdot m_2.$$
Since $q \in E$ with $\delta_{PU}(q) = q'$ was arbitrary, $m_1 \equiv_{W_{PU}(q'; E)} m_2$, establishing (ii). $\square$

### Proof of 3 (Bijective Obstruction and Nesting Asymmetry)

If $M$ is left-cancellative and $\delta_U|_E$ is injective, $r_U(E) = |E|$ and by Law 1(3) each child payload is the full restriction $\Phi_{V_i}|_{R_U(E)}$ of size $|E|$ entries; storing $\Phi_U|_E$ once plus $k$ child payloads totals $(k+1)|E| > k|E|$ entries.

For nesting on $\delta$-invariant $E$:
- As winner, $R_{U V_i}(E) = \delta_{V_i}(\delta_U(E)) = \delta_{V_i}(R_U(E))$, so $|R_{U V_i}(E)| \le |R_U(E)|$.
- As child of $P$, Law 1 applied to prefix $P$ and child $X_i = U V_i$ shows the exact flattened payload of $X_i$ inside $P$ has domain $R_P(E)$ of size $r_P(E)$. When $r_P(E) = 1$ with $R_P(E) = \{p^*\}$, this table has 1 entry. When $r_P(E) \ge 2$ and $r_U(E) = 1$ with $R_U(E) = \{q^*\}$, for every $p' \in R_P(E)$ we have $\delta_{U V_i}(p') = \delta_{V_i}(q^*) = q_i^*$ (constant) while $\omega_{U V_i}(p') = \omega_U(p') \cdot \omega_{V_i}(q^*)$, which takes as many distinct values (mod $\equiv_{W_P(p'; E)}$) as $\omega_U|_{R_P(E)}$ does under right-multiplication by $\omega_{V_i}(q^*)$. Without flattening (or sharing $\omega_U|_{R_P(E)}$), evaluating $\omega_{P_d \cdots P_1 V}(q)$ traverses all $d$ parent levels. $\square$

---

## Minimal Counterexamples and Witnesses (Checked)

All witnesses below are verified programmatically in [`check_shared_prefix_kernels.py`](../../research/monoids-and-congruences/shared-prefix-left-kernel-rank-collapse/check_shared_prefix_kernels.py):

1. **Strict non-cancellative collapse with bijective $U$ (`sat_2` and `absorbing_error`).**
   Take $Q = E = \{0, 1\}$, $M = (\{0, 1, 2\}, \oplus_2, 0)$ (saturating addition $\min(2, a+b)$), and bijective $U$: $0 \mapsto (0, 2)$, $1 \mapsto (1, 0)$. Then $R_U(Q) = \{0, 1\}$, yet $W_U(0; Q) = \{2\}$ collapses all weights on fibre $0$ to one class. Thus $V_1 : 0 \mapsto (1, 0), 1 \mapsto (0, 1)$ and $V_2 : 0 \mapsto (1, 2), 1 \mapsto (0, 1)$ satisfy $\Phi_{V_1}|_{R_U(Q)} \neq \Phi_{V_2}|_{R_U(Q)}$ while $\Phi_{U V_1} = \Phi_{U V_2}$ and $\pi_{U,Q}(V_1) = \pi_{U,Q}(V_2)$. The identical construction works over $(M_0 \cup \{\bot\}, +_\bot)$ with $\omega_U(0) = \bot$.
2. **Non-invariant weight-annihilation obstruction with unchanged reachable exits.**
   Take $Q = \{0, 1\}$, $E = \{0\}$ (not $\delta$-invariant), $M = (\mathbb{N}\cup\{\bot\}, +_\bot)$ (or `sat_2`). Let $U : 0 \mapsto (0, \bot),\; 1 \mapsto (0, 0)$ and $P : 0 \mapsto (1, 0),\; 1 \mapsto (1, 0)$. Then $R_U(E) = \{0\} = R_{PU}(E)$ (reachable exits unchanged!), yet $W_U(0; E) = \{\bot\}$ while $W_{PU}(0; E) = \{0\}$. Children $V_1 : 0 \mapsto (0, 0)$ and $V_2 : 0 \mapsto (0, 1)$ have identical payloads $\pi_{U,E}(V_1) = \pi_{U,E}(V_2)$ but $\Phi_{P U V_1}(0) = (0, 0) \neq (0, 1) = \Phi_{P U V_2}(0)$.
3. **Non-invariant reachable-exit obstruction over $(\mathbb{N}, +)$.**
   Take $Q = \{0, 1\}$, $E = \{0\}$, $U = \mathrm{id}$ (weight $0$), $P = \text{swap}(0, 1)$ (weight $0$). Then $R_U(E) = \{0\}$ while $R_{PU}(E) = \{1\} \not\subseteq R_U(E)$, breaking $\pi_{U,E}$.
4. **Bijective zero savings over $(\mathbb{N}, +)$.**
   Take $Q = E = \{0, 1\}$, $U : 0 \mapsto (1, 1),\; 1 \mapsto (0, 2)$. All $36$ distinct actions $V \in (\{0,1,2\} \times \{0,1\})^2$ yield $36$ distinct composites $UV$.
5. **Rank-2 parent over rank-1 child weight spread.**
   Take $Q = E = \{0, 1\}$, $M = (\mathbb{N}, +)$, rank-1 $U : 0 \mapsto (0, 1),\; 1 \mapsto (0, 10)$, rank-2 $P = \mathrm{id}$ (weight $0$), and $V_i : 0 \mapsto (1, c_i)$. Under $U$, child $V_i$ has payload size $1$; nested under $P$, $X_i = U V_i$ has constant exit state $1$ yet weight $0 \mapsto 1 + c_i$, $1 \mapsto 10 + c_i$ (spread $9$, requiring $2$ flattened entries per child or $+1$ hop to $U$).
6. **Depth-$d$ nested rank-2 weight chain.**
   With $P_j : 0 \mapsto (1, 0),\; 1 \mapsto (0, 2^j)$ ($j = 0, \dots, d-1$) over $(\mathbb{N}, +)$, unflattened delegation accumulates weights across all $d$ levels (verified for $d = 6$, $\omega(0) + \omega(1) = 2^6 - 1 = 63$).

---

## Consequences

- **Operative rule for shared-prefix representations:** Whenever $E$ is $\delta$-invariant (in particular $E = Q$), both reachable-exit restriction and fibrewise weight-annihilation quotients compose safely under arbitrary further prepends $P \cdot (U V_i)$ over any associative monoid $M$.
- **Exact savings diagnostic:** For left-cancellative weight monoids (lengths, output bytes), per-child table savings from storing $U$ once are governed strictly by the transformation rank ratio $r_U(E) / |E|$ (plus any transducer-specific submonoid structure). See [`rle1-rank-trichotomy-shared-prefix-collapse`](../derivations/rle1-rank-trichotomy-shared-prefix-collapse.md) for the exact $\{1, 2, 5\}$ collapse on RLE1.
