# Universal convexity of finite-state evaluations: acyclicity criterion and floor separation

- **id:** `convex-evaluation-acyclicity-criterion`
- **kind:** `law`
- **notation:** Finite ordered alphabet $(A, <)$; lexicographic order $<_{\mathrm{lex}}$ on $A^*$; complete coloured DFA $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$ defining $\varphi(w) = \lambda(\delta(q_0, w))$; reachable states $Q_{\mathrm{reach}} = R(q_0)$; nonempty/all reachable cones $R^+(q) = \{\delta(q, w) : w \in A^+\}$ and $R(q) = R^+(q) \cup \{q\}$; lex-order precedence digraph $\mathcal{D}_\varphi = (\mathrm{im}\,\varphi, E_\varphi)$; monoid homomorphism $\varphi : A^* \to S$ with generators $h_a = \varphi(a)$.
- **standing:** proved (Theorems 1 and 2, Propositions 3 and 4) and exhaustively verified across all 5,896 complete binary 2- and 3-state 2-coloured DFAs with 0 disagreements in [`checker.py`](../constructions/order-vs-fragmentation-check/checker.py).
- **statement:** A finite-state evaluation $\varphi : A^* \to C$ has $G_\varphi(\mathcal{F}) = Q_\varphi(\mathcal{F})$ on every finite lexicographically sorted family $\mathcal{F} \subseteq A^*$ if and only if its finite lex-order precedence digraph $\mathcal{D}_\varphi$ is acyclic, equivalently if and only if no 3-word family $\{u <_{\mathrm{lex}} v <_{\mathrm{lex}} w\}$ has $\varphi(u) = \varphi(w) \ne \varphi(v)$. Universal convexity is strictly weaker than head-decidability (Boolean OR) and strictly stronger than equal-length floor convexity (length parity), which is decided by an exact $4|Q|^3$-state synchronous 3-tape automaton.
- **hypotheses:** $(A, <)$ is a finite nonempty ordered alphabet; $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$ is a finite complete deterministic automaton with output colouring $\lambda : Q \to C$ (or $\varphi : A^* \to S$ is a homomorphism into a finite monoid $S = \mathrm{im}\,\varphi$).
- **sources:**
  - `mibz2-p1-p3` (`lmmx/mibz2` @ `6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z P3; `selector_and_alternation_check.py`)
  - Reconciliation with newer `lmmx/mibz2` journal entries @ `d31c941ea9303e04197e76d9b7c568db7e7f44e1` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z, 14:11Z, and 14:43Z)
- **dependencies:** [`ordered-family-fragmentation`](../structures/ordered-family-fragmentation.md).

---

## 1. The lex-order precedence digraph $\mathcal{D}_\varphi$

For any map $\varphi : A^* \to C$, define its **lex-order precedence digraph** $\mathcal{D}_\varphi = (\mathrm{im}\,\varphi, E_\varphi)$ by putting a directed edge $(c_1, c_2) \in E_\varphi$ (with $c_1 \ne c_2$) whenever there exist words $u <_{\mathrm{lex}} v$ in $A^*$ with $\varphi(u) = c_1$ and $\varphi(v) = c_2$.

### Proposition 1 (Finite computation of $\mathcal{D}_\varphi$; *standing: proved, computationally checked*)

1. **General complete coloured DFA** $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$: $(c_1, c_2) \in E_\varphi$ ($c_1 \ne c_2$) if and only if either
   - **(Prefix edge)** there exist $q \in Q_{\mathrm{reach}}$ and $q' \in R^+(q)$ with $\lambda(q) = c_1$ and $\lambda(q') = c_2$, or
   - **(Branch edge)** there exist $q \in Q_{\mathrm{reach}}$, letters $a < b$ in $A$, $q_1 \in R(\delta(q, a))$, and $q_2 \in R(\delta(q, b))$ with $\lambda(q_1) = c_1$ and $\lambda(q_2) = c_2$.
2. **Monoid homomorphism** $\varphi : A^* \to S = \mathrm{im}\,\varphi$ with $h_a = \varphi(a)$: identifying $\mathcal{A}$ with the right Cayley automaton $(S, A, (p, a) \mapsto p h_a, 1, \mathrm{id}_S)$, the edge set is exactly
   $$E_\varphi \;=\; \bigl\{\,(p,\, ps) : p, s \in S,\; p \ne ps\,\bigr\} \;\cup\; \bigl\{\,(p h_a s,\, p h_b t) : p, s, t \in S,\; a < b,\; p h_a s \ne p h_b t\,\bigr\}.$$

**Proof.**
By definition of $<_{\mathrm{lex}}$, two words satisfy $u <_{\mathrm{lex}} v$ if and only if either $v = u w$ for some nonempty $w \in A^+$ (the prefix case, corresponding to $q = \delta(q_0, u) \in Q_{\mathrm{reach}}$ and $q' = \delta(q, w) \in R^+(q)$), or $u = x a y_1$ and $v = x b y_2$ for some $x, y_1, y_2 \in A^*$ and letters $a < b$ (the branch case, corresponding to $q = \delta(q_0, x) \in Q_{\mathrm{reach}}$, $q_1 = \delta(\delta(q, a), y_1) \in R(\delta(q, a))$, and $q_2 = \delta(\delta(q, b), y_2) \in R(\delta(q, b))$). In the monoid specialisation, $R(p) = pS$; for the prefix edge, $p \ne ps$ automatically forces $s \ne 1$, so any preimage $w \in \varphi^{-1}(s)$ is nonempty ($w \in A^+$). $\square$

---

## 2. Universal convexity theorem

### Theorem 1 (Acyclicity criterion for universal convexity; *standing: proved, computationally checked*)

For any evaluation $\varphi : A^* \to C$ (finite or infinite image; finite and decidable via Proposition 1 when $\varphi$ is DFA-realised), the following five conditions are equivalent:
1. $G_\varphi(\mathcal{F}, <_{\mathrm{lex}}) = Q_\varphi(\mathcal{F})$ for every finite nonempty family $\mathcal{F} \subseteq A^*$.
2. Every fibre $\varphi^{-1}(c)$ ($c \in \mathrm{im}\,\varphi$) is convex in $(A^*, <_{\mathrm{lex}})$.
3. There is no 3-word lex interleaving $u <_{\mathrm{lex}} v <_{\mathrm{lex}} w$ with $\varphi(u) = \varphi(w) \ne \varphi(v)$.
4. The precedence digraph $\mathcal{D}_\varphi$ is acyclic.
5. There exists a total order $\prec$ on $\mathrm{im}\,\varphi$ such that $\varphi : (A^*, <_{\mathrm{lex}}) \to (\mathrm{im}\,\varphi, \preceq)$ is monotone nondecreasing.

**Proof.**
- $(5) \Rightarrow (1)$: If $\varphi$ is nondecreasing for a total order $\preceq$, then on any sorted finite list $w_1 <_{\mathrm{lex}} \dots <_{\mathrm{lex}} w_n$ the values $\varphi(w_1) \preceq \dots \preceq \varphi(w_n)$ are nondecreasing, so each distinct value appears in a single contiguous block; hence $G_\varphi = Q_\varphi$.
- $(1) \Rightarrow (3)$: A 3-word family $\{u, v, w\}$ with $u <_{\mathrm{lex}} v <_{\mathrm{lex}} w$ and $\varphi(u) = \varphi(w) \ne \varphi(v)$ has $Q_\varphi = 2$ and $G_\varphi = 3$.
- $(3) \Rightarrow (2)$: Immediate from the definition of convexity in a total order.
- $(2) \Rightarrow (4)$: Suppose every fibre $F_c = \varphi^{-1}(c)$ is convex in $(A^*, <_{\mathrm{lex}})$. Since nonempty disjoint convex subsets of a total order are strictly linearly ordered ($F_{c_1} < F_{c_2}$ iff every element of $F_{c_1}$ precedes every element of $F_{c_2}$), every edge $(c_1, c_2) \in E_\varphi$ (witnessed by $u \in F_{c_1}, v \in F_{c_2}$ with $u <_{\mathrm{lex}} v$) forces $F_{c_1} < F_{c_2}$. A directed cycle in $\mathcal{D}_\varphi$ would contradict irreflexivity of $<$. Thus $\mathcal{D}_\varphi$ is acyclic.
- $(4) \Rightarrow (5)$: Any directed acyclic graph admits a topological linear extension $\prec$ on its vertex set (by Zorn's lemma / Szpilrajn's theorem in general, or Kahn's algorithm for finite $\mathrm{im}\,\varphi$). Whenever $u <_{\mathrm{lex}} v$ and $\varphi(u) \ne \varphi(v)$, we have $(\varphi(u), \varphi(v)) \in E_\varphi$, hence $\varphi(u) \prec \varphi(v)$. Therefore $\varphi$ is monotone nondecreasing. $\square$

*Constructive witness remark.* When $\mathcal{D}_\varphi$ contains a shortest simple cycle $c_0 \to c_1 \to \dots \to c_{r-1} \to c_0$ witnessed by $u_i <_{\mathrm{lex}} v_i$ ($i = 0, \dots, r-1$), the extrema $m_i = \min \{u_i, v_{i-1}\}$ and $M_i = \max \{u_i, v_{i-1}\}$ of the $r$ colours cannot form pairwise disjoint intervals (else the cycle would violate transitivity), so two intervals $[m_i, M_i]$ and $[m_j, M_j]$ overlap, directly yielding a 3-word witness $u <_{\mathrm{lex}} v <_{\mathrm{lex}} w$ with $Q = 2, G = 3$.

---

## 3. Separations: head-decidability and equal-length floors

### Example 3.1 (Universally convex, not head-decided: Boolean OR; *standing: proved, computationally checked*)

Let $A = \{a, b\}$ with $a < b$, $S = (\{\bot, \top\}, \lor)$, and $\varphi(w) = \top$ iff $w$ contains $b$ (so $h_a = \bot$, $h_b = \top$).
- By Proposition 1(2), $E_\varphi = \{(\bot, \top)\}$ (since $\top \lor s = \top$ for all $s$, no edge leaves $\top$).
- $\mathcal{D}_\varphi$ is acyclic, so $\varphi$ is **universally convex**: the fibre $\varphi^{-1}(\bot) = a^*$ is an initial segment of $(A^*, <_{\mathrm{lex}})$, and $\varphi^{-1}(\top) = A^* b A^*$ is its complementary final segment.
- Yet no bounded prefix length $k$ decides $\varphi(w)$: $a^k$ and $a^k b$ share the first $k$ letters while $\varphi(a^k) = \bot \ne \top = \varphi(a^k b)$.

This refutes the conjecture that universal lexicographic convexity requires head-decidability.

### Example 3.2 (Equal-length convex, not universally convex: length parity; *standing: proved, computationally checked*)

Let $A = \{a, b\}$ with $a < b$, $S = (\mathbb{Z}/2\mathbb{Z}, +)$, and $\varphi(w) = |w| \bmod 2$ ($h_a = h_b = 1$).
- On every equal-length family $\mathcal{F} \subseteq A^d$, $\varphi$ is constant, so $Q_\varphi(\mathcal{F}) = G_\varphi(\mathcal{F}) = 1$.
- Across variable-length families, $\mathcal{D}_\varphi$ has the 2-cycle $0 \leftrightarrow 1$ via prefix edges, witnessed by $\varepsilon <_{\mathrm{lex}} a <_{\mathrm{lex}} aa$ (values $0, 1, 0$, so $Q = 2, G = 3$).

### Theorem 2 (Exact synchronous 3-tape test for equal-length convexity; *standing: proved, computationally checked*)

Let $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$ be a complete coloured DFA. Then $G_\varphi(\mathcal{F}, <_{\mathrm{lex}}) = Q_\varphi(\mathcal{F})$ for every equal-length family $\mathcal{F} \subseteq A^d$ (for all $d \ge 0$) if and only if the synchronous 3-tape automaton on state set $Q^3 \times \{0, 1\}^2$ (at most $4|Q|^3$ states), starting at $(q_0, q_0, q_0, 0, 0)$ with transitions
$$(q_1, q_2, q_3, c_{12}, c_{23}) \xrightarrow{(a_1, a_2, a_3)} \bigl(\delta(q_1, a_1),\, \delta(q_2, a_2),\, \delta(q_3, a_3),\, c'_{12},\, c'_{23}\bigr)$$
permitted whenever $(c_{12} = 1 \text{ or } a_1 \le a_2)$ and $(c_{23} = 1 \text{ or } a_2 \le a_3)$ (setting $c'_{ij} = 1$ iff $c_{ij} = 1$ or $a_i < a_j$), cannot reach any state with $c_{12} = c_{23} = 1$ and $\lambda(q_1) = \lambda(q_3) \ne \lambda(q_2)$. Whenever equal-length convexity fails, a shortest 3-word counterexample has length strictly less than $4|Q|^3$.

**Proof.**
By Theorem 1 applied to the total order $(A^d, <_{\mathrm{lex}})$, equal-length convexity at length $d$ fails iff there exist $u, v, w \in A^d$ with $u <_{\mathrm{lex}} v <_{\mathrm{lex}} w$ and $\varphi(u) = \varphi(w) \ne \varphi(v)$. A path of length $d$ in the 3-tape automaton reads $(u_i, v_i, w_i)$ at step $i$, maintains the exact invariant $c_{12} = [u_{1..i} <_{\mathrm{lex}} v_{1..i}]$ and $c_{23} = [v_{1..i} <_{\mathrm{lex}} w_{1..i}]$, and tracks $(\delta(q_0, u_{1..i}), \delta(q_0, v_{1..i}), \delta(q_0, w_{1..i}))$. Thus an accepting path of length $d$ exists iff a 3-word equal-length interleaving of length $d$ exists, and any shortest accepting path visits no state twice, hence has length $< 4|Q|^3$. $\square$

---

## 4. Exhaustive verification and relation to bounded fragmentation

In [`library/constructions/order-vs-fragmentation-check/checker.py`](../constructions/order-vs-fragmentation-check/checker.py), Theorem 1 (Proposition 1's digraph acyclicity vs an exact variable-length 3-tape interleaving search) and Theorem 2 ($4|Q|^3$ equal-length 3-tape test) were exhaustively checked across all 2-state and 3-state complete binary 2-coloured DFAs:

| DFA family | Total DFAs | Universally convex ($\mathcal{D}_\varphi$ DAG) | Equal-length convex (Thm 2) | Strictly equal-length-only | Disagreements (DAG vs 3-word search) |
|---|---:|---:|---:|---:|---:|
| $n = 2$, $|A| = 2$, $|C| = 2$ | 64 | 44 | 48 | 4 | **0** |
| $n = 3$, $|A| = 2$, $|C| = 2$ | 5,832 | 2,696 | 2,992 | 296 | **0** |
| **Combined** | **5,896** | **2,740** | **3,040** | **300** | **0** |

### Placement alongside newer `lmmx/mibz2` results (pinned @ `d31c941e`, 14:01Z–14:43Z)

Universal convexity ($G_\varphi = Q_\varphi$, i.e., $|\chi_\varphi| = Q_\varphi$) is the strictest tier of a four-level hierarchy explored in the subsequent `lmmx/mibz2` journal entries (read at `d31c941ea9303e04197e76d9b7c568db7e7f44e1`):
1. **Universal convexity ($|\chi_\varphi| = Q_\varphi$):** characterised by Theorem 1 above (2,696 of 5,832 three-state binary DFAs).
2. **Bounded fragmentation (finite $|\chi_\varphi|$):** characterised in `mibz2` 14:11Z by a structural SCC condition on the minimal coloured DFA (2,740 of 5,832 three-state binary DFAs; strictly weaker than universal convexity because a finite number of transitions can introduce boundedly many extra convex components).
3. **Polynomial floor fragmentation ($G_\varphi(A^d) = \Theta(d^m)$):** e.g. $\min(2, \#_1)$ has $G(A^d) = 2d - 1$ (`mibz2` 14:01Z) and the RLE1 head coordinate $(b, m \bmod 5)$ has degree $m = 1$ (`mibz2` 14:28Z).
4. **Exponential floor fragmentation ($G_\varphi(A^d) = \Theta(\rho^d)$):** driven by non-simple cyclic SCCs in the productive subgraph (`mibz2` 14:43Z), with growth rate $\log_{|A|} \rho$ invariant under alphabet reordering and witnessed with just two tags by [`order-vs-fragmentation-two-tag-lower-bound`](order-vs-fragmentation-two-tag-lower-bound.md).
