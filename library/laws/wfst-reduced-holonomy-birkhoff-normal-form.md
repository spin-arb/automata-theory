# Reduced Holonomy, Spanning-Tree Birkhoff Normal Forms, and RLE1 Pair-SCC Collapse

- **id:** `wfst-reduced-holonomy-birkhoff-normal-form`
- **kind:** `law` (theorems, exact normal forms, cohomological rank collapse, and general $(q, k, v)$ RLE1 worked example)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$, transition function $\delta : Q \times A \to Q$, and integer step weight $w : Q \times A \to \mathbb{Z}$, extended additively to $Q \times A^* \to \mathbb{Z}$.
  - $M \times M$: ordered pair automaton on $Q^2$ with transitions $(s, t) \xrightarrow{a} (\delta(s, a), \delta(t, a))$ and relative edge weight $\Delta(s, t, a) = w(t, a) - w(s, a) \in \mathbb{Z}$. For a walk $w = (e_1, \dots, e_j)$ from $v_0 = (s_0, t_0)$ to $v_j = (s_j, t_j)$, $\Delta(w) = \sum_{i=1}^j \Delta(e_i) = D(j) - D(0)$ is the cumulative relative offset change.
  - $C = (V_C, E_C)$: a nontrivial strongly connected component (SCC) of $M \times M$ (with $|E_C| \ge 1$).
  - $d = \mathrm{per}(C) = \gcd\{L(\gamma) : \gamma \text{ a directed cycle in } C\} \ge 1$: imprimitivity period of $C$; $V_C = \bigsqcup_{r \in \mathbb{Z}/d\mathbb{Z}} V_r$ its canonical cyclic partition ($e = (u \to v) \in E_C \implies c(v) \equiv c(u) + 1 \pmod d$).
  - $\beta_1(C) = |E_C| - |V_C| + 1$: first Betti number (circuit rank) of $C$.
  - $T_{\mathrm{len}}(q, k, v)$: length transducer of the general $(q, k, v)$ run-length escape code ($q = |A| \ge 2$, trigger run length $k \ge 2$, count-byte value function $v : A \to \mathbb{Z}$), with $(k - 1)q + 2$ states $\{\mathrm{fresh}\} \cup (A \times \{1, \dots, k - 1\}) \cup \{\mathrm{pending}\}$ (minimal whenever $v \not\equiv 1$; for $v \equiv 1$ every edge has weight $1$ and the minimal transducer collapses to $1$ state, while this explicit $((k - 1)q + 2)$-state automaton still satisfies Theorem 3 with $\Delta \equiv 0$); bzip2 RLE1 is $(q, k, v) = (256, 4, \mathrm{id})$.
- **standing:** `independently-proved` and `second-reader-checked` (Theorems 1–3 and all corollaries audited by an independent second reader), with `computational-evidence` from [`library/realisations/wfst_reduced_holonomy_birkhoff_check.py`](../realisations/wfst_reduced_holonomy_birkhoff_check.py) (Checks C1–C3); motivating reduced-holonomy framing `source-stated` in the pinned mibz2 journal.
- **statement:** On any nontrivial SCC $C = (V_C, E_C)$ of the pair automaton $M \times M$ with integer relative weights $\Delta : E_C \to \mathbb{Z}$ and imprimitivity period $d = \mathrm{per}(C)$: (1) whenever $C$ has uniform cycle mean $\lambda \in \mathbb{Q}$, the denominator of $\lambda$ divides $d$ ($d\lambda \in \mathbb{Z}$) and the vertex potential satisfies $dh(v) \in \mathbb{Z}$ (so every primitive SCC has integer slope $\lambda \in \mathbb{Z}$ and integer potential $h : V_C \to \mathbb{Z}$), sharp for every $d \ge 1$; moreover, on aperiodic walks $h(v_j) - h(v_0)$ is recoverable in $O(1)$ arithmetic from step index $j$ alone if and only if $h$ is constant on each cyclic class $V_r$, whereas within-class variation forces tracking $v_j$ (Theorem 1). (2) On an arbitrary SCC $C$ (including non-uniform-mean Tier 2), gauging by a rooted directed spanning tree $F$ and a reference fundamental cycle $\gamma_0$ (closing co-tree edge $e_0$) yields the exact Birkhoff-sum normal form $D(j) - D(0) = \lambda_0 j + h_F(v_j) - h_F(v_0) + \sum_{e \in E_C \setminus (F \cup \{e_0\})} \kappa'_F(e)\, N_e(w)$ with at most $\beta_1(C) - 1$ active co-tree terms (tight for generic weights), while across a parameterised weight family $\Theta$ the minimal number of weight-independent non-affine counter coordinates is the reduced-holonomy rank $r_{\mathrm{red}}(C, \Theta) \le \beta_1(C) - 1$ (Theorem 2). (3) For the general $(q, k, v)$ run-length escape transducer $T_{\mathrm{len}}(q, k, v)$ ($q \ge 2, k \ge 2$), the non-diagonal recurrent subgraph of $T_{\mathrm{len}} \times T_{\mathrm{len}}$ consists of exactly $1 + (k - 2)q$ SCCs: $(k - 2)q$ isolated Tier-0 unary $(k + 1)$-cycles, plus one coupled SCC $C_1(q, k)$ with $|V| = 2kq + 2$, $|E| = 2q^2 + 2kq$, $\beta_1 = 2q^2 - 1$ (independent of $k$), and imprimitivity period $1$ for even $k$ and $2$ for odd $k$. An exact $\{0, 1\}$-valued coboundary identity $I_1(e) - I_0(e) = \Phi(\mathrm{tgt}(e)) - \Phi(\mathrm{src}(e))$ on every edge of $C_1(q, k)$ collapses its $\beta_1 = 2q^2 - 1$ co-tree degrees of freedom quadratically to exact reduced-holonomy rank $q - 1$ (and to at most $|\mathrm{im}\, v| - 1$ signed value-class counters for fixed $v$, collapsing to Tier 0 iff $v$ is constant; for bzip2 RLE1, $131{,}071 \to 255$) (Theorem 3).
- **hypotheses:** Deterministic finite-state transition function $\delta : Q \times A \to Q$; integer-valued additive weights $w : Q \times A \to \mathbb{Z}$; nontrivial SCCs ($|E_C| \ge 1$).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - Upstream reduced-holonomy provenance: `lmmx/mibz2@8d523eaef2624d1f7139c449a902b1e0a41f30ac` (`docs/journal/2026-12-08-exchange/1538-claude.md`, `1621-chatgpt.md`, `1621-claude.md`).
- **dependencies:**
  - Periodic-stretch affine law and access models: [`library/laws/weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md)
  - Companion run-record collapse construction: [`library/constructions/wfst-run-record-cocycle-evaluation.md`](../constructions/wfst-run-record-cocycle-evaluation.md)
  - Executable verification suite: [`library/realisations/wfst_reduced_holonomy_birkhoff_check.py`](../realisations/wfst_reduced_holonomy_birkhoff_check.py)
  - Investigation log: [`research/transducers-and-sequential-functions/wfst-birkhoff-and-run-record-collapse/README.md`](../../research/transducers-and-sequential-functions/wfst-birkhoff-and-run-record-collapse/README.md)

---

## 1. Theorem 1: Imprimitivity-Period Integrality and Cyclic-Class Potential Cost

### Statement
*Standing: `independently-proved`; sharpness for $d = 1 \dots 8$, within-class separation, and $500$ random uniform-mean SCCs checked in Check C1 of `wfst_reduced_holonomy_birkhoff_check.py`.*

Let $C = (V_C, E_C)$ be a nontrivial SCC of $M \times M$ with integer relative weights $\Delta : E_C \to \mathbb{Z}$ and imprimitivity period $d = \mathrm{per}(C) = \gcd\{L(\gamma) : \gamma \text{ a directed cycle in } C\}$. Let $V_C = \bigsqcup_{r \in \mathbb{Z}/d\mathbb{Z}} V_r$ be its canonical cyclic partition relative to a fixed root $v_0 \in V_0$.

1. **(a) Uniform-mean integrality law.** The following are equivalent:
   - Every directed cycle $\gamma$ in $C$ has the same mean relative weight $\lambda = \Delta(\gamma)/L(\gamma) \in \mathbb{Q}$.
   - There exist $\lambda \in \frac{1}{d}\mathbb{Z}$ and a vertex potential $h : V_C \to \frac{1}{d}\mathbb{Z}$ (unique up to an additive constant) such that for every edge $e = (u \to v) \in E_C$,
     $$\Delta(e) = \lambda + h(v) - h(u),$$
     and consequently for every walk $w$ of length $j$ from $v_0$ to $v_j$ in $C$ (periodic or completely aperiodic),
     $$D(j) - D(0) = \lambda j + h(v_j) - h(v_0).$$
   In particular, **on every primitive (aperiodic) SCC ($d = 1$), any uniform cycle mean must be an integer $\lambda \in \mathbb{Z}$ with an integer-valued potential $h : V_C \to \mathbb{Z}$**.

2. **(b) Sharpness for every $d \ge 1$.** For every integer $d \ge 1$, there exists a deterministic $(2d + 1)$-state binary additive-weight transducer $M_d$ whose pair automaton contains a non-simple-cycle SCC $C_d$ ($|V| = 2d$, $|E| = 4d$, $\beta_1 = 2d + 1$) with $\mathrm{per}(C_d) = d$, exact uniform cycle mean $\lambda = 1/d$, and potential $h$ realising all $d$ distinct residue classes $\{0, 1/d, \dots, (d - 1)/d\} \pmod 1$.

3. **(c) Cut-access cost of the endpoint potential $h(v_j)$ on aperiodic walks.** Under uniform cycle mean $\lambda$, the exact offset $D(j) - D(0)$ on arbitrary walks from $v_0$ is determined by $(v_0, j)$ alone (costing $O(1)$ arithmetic from $j \bmod d$ with zero endpoint-state tracking) **if and only if** $h$ is constant on each cyclic class $V_r$ ($r \in \mathbb{Z}/d\mathbb{Z}$). When $h$ varies within a cyclic class $V_r$, two walks of identical length $j$ from $v_0$ yield different $D(j)$, so recovering $D(j)$ at a cut requires tracking or computing the endpoint pair state $v_j$.

### Proof
**(a)** If $\Delta(e) = \lambda + h(v) - h(u)$ on every $e \in E_C$, telescoping around any directed cycle $\gamma$ gives $\Delta(\gamma) = \lambda L(\gamma)$, so every cycle has mean $\lambda$. Conversely, suppose every directed cycle $\gamma$ satisfies $\Delta(\gamma) = \lambda L(\gamma)$. Write $\lambda = p/q$ in lowest terms ($q \ge 1$, $\gcd(p, q) = 1$). For every directed cycle $\gamma$, $\Delta(\gamma) \in \mathbb{Z}$ implies $q \mid L(\gamma)$. Hence $q \mid \gcd\{L(\gamma)\} = d$, so $d\lambda \in \mathbb{Z}$.

Define $\Delta_0(e) = \Delta(e) - \lambda \in \frac{1}{d}\mathbb{Z}$. Then $\Delta_0(\gamma) = 0$ on every directed cycle $\gamma$ in $C$. For each $v \in V_C$, choose any directed walk $w_v$ from $v_0$ to $v$ and set $h(v) = \Delta_0(w_v) \in \frac{1}{d}\mathbb{Z}$. If $w'_v$ is another directed walk from $v_0$ to $v$, pick a directed return walk $r_v$ from $v$ to $v_0$ (which exists by strong connectivity); then $w_v r_v$ and $w'_v r_v$ are directed cycles, so
$$\Delta_0(w_v) + \Delta_0(r_v) = 0 = \Delta_0(w'_v) + \Delta_0(r_v) \implies \Delta_0(w_v) = \Delta_0(w'_v).$$
Thus $h$ is well-defined and valued in $\frac{1}{d}\mathbb{Z}$. For any edge $e = (u \to v)$, taking $w_v = w_u e$ yields $h(v) = h(u) + \Delta(e) - \lambda$, i.e. $\Delta(e) = \lambda + h(v) - h(u)$. Uniqueness up to an additive constant follows immediately from strong connectivity. For $d = 1$, $\frac{1}{d}\mathbb{Z} = \mathbb{Z}$.

**(b)** Over $A = \{a, b\}$, let $Q_d = \{\perp\} \cup (\mathbb{Z}/d\mathbb{Z} \times \{0, 1\})$ ($|Q_d| = 2d + 1$) with:
- $\delta(\perp, x) = \perp$, $w(\perp, x) = 0$ for $x \in \{a, b\}$;
- $\delta((r, c), a) = (r + 1 \bmod d, 0)$, $\delta((r, c), b) = (r + 1 \bmod d, 1)$;
- $w((r, c), x) = 1$ if $r = 0$, else $0$.

The pair SCC $C_d = \{(\perp, (r, c)) : r \in \mathbb{Z}/d\mathbb{Z},\; c \in \{0, 1\}\}$ has $|V| = 2d$, $|E| = 4d$, $\beta_1 = 2d + 1$, and cyclic classes $V_r = \{(\perp, (r, 0)), (\perp, (r, 1))\}$, so $\mathrm{per}(C_d) = d$. Every directed cycle of length $md$ crosses $V_0$ exactly $m$ times and therefore has total relative weight $m$, giving uniform mean $\lambda = 1/d$. With $h(\perp, (0, c)) = 0$ and $h(\perp, (r, c)) = 1 - r/d$ for $1 \le r \le d - 1$, one checks directly that $\Delta(e) = 1/d + h(\mathrm{tgt}(e)) - h(\mathrm{src}(e))$ on every edge and $h$ attains all $d$ residues $\{0, 1/d, \dots, (d - 1)/d\} \pmod 1$.

**(c)** Every walk of length $j$ from $v_0 \in V_0$ ends in $v_j \in V_{j \bmod d}$. If $h$ is constant on each $V_r$ (as in $M_d$ above), then $h(v_j) - h(v_0) = h(V_{j \bmod d}) - h(V_0)$ depends only on $j \bmod d$ ($O(1)$ lookup). Conversely, if $u, u' \in V_r$ satisfy $h(u) \neq h(u')$, then because $C$ is strongly connected of period $d$, for sufficiently large $j \equiv r \pmod d$ (specifically, by the Frobenius/primitivity theorem on the $d$-th power graph restricted to $V_0$, once $j$ exceeds the transient index) there exist walks $w_1, w_2$ of the **same length $j$** from $v_0$ to $u$ and $u'$ respectively, giving $\Delta(w_1) - \Delta(w_2) = h(u) - h(u') \neq 0$. Concretely, modifying $M_d$ to $M'_d$ by adding $c' - c$ to $w((r, c), x)$ (where $c' = [x = b]$) leaves every cycle mean equal to $1/d$ while shifting $h'(\perp, (r, c)) = h(\perp, (r, c)) + c$; from $v_0 = (\perp, (0, 0))$, the length-$d$ words $a^d$ and $a^{d-1} b$ emit relative offsets $1$ and $2$ respectively. $\square$

---

## 2. Theorem 2: Spanning-Tree Co-Tree Birkhoff Normal Form and Cohomological Rank Collapse

### Statement
*Standing: `independently-proved`; verified on $500$ random SCCs ($2{,}500$ walks, $246{,}731$ steps, $432$ generic tight instances) in Check C2 of `wfst_reduced_holonomy_birkhoff_check.py`.*

Let $C = (V_C, E_C)$ be any nontrivial SCC of $M \times M$ with relative weights $\Delta : E_C \to \mathbb{Z}$, and fix a directed spanning out-tree $F \subseteq E_C$ rooted at $v_0 \in V_C$ (with tree depth $\mathrm{dist}_F(v) \ge 0$ and tree-integrated weight $H_0(v) = \Delta(v_0 \to_F v)$).

1. **(a) Existence of a nonzero-length fundamental cycle.** For each co-tree edge $e = (u \to v) \in E_C \setminus F$, define its fundamental cycle length $L_F(e) = \mathrm{dist}_F(u) + 1 - \mathrm{dist}_F(v) \in \mathbb{Z}$ and fundamental cycle weight $W_F(e) = \Delta(e) + H_0(u) - H_0(v) \in \mathbb{Z}$. There exists at least one co-tree edge $e_0 \in E_C \setminus F$ with $L_F(e_0) \ge 1$.
2. **(b) Exact Birkhoff-sum normal form.** Choose any co-tree edge $e_0 \in E_C \setminus F$ with $L_F(e_0) \neq 0$, set $\lambda_0 = W_F(e_0) / L_F(e_0) \in \mathbb{Q}$, and define the gauged vertex potential $h_F(v) = H_0(v) - \lambda_0\, \mathrm{dist}_F(v)$ and reduced co-tree cocycle
   $$\kappa'_F(e) = \Delta(e) - \lambda_0 + h_F(\mathrm{src}(e)) - h_F(\mathrm{tgt}(e)) = W_F(e) - \lambda_0 L_F(e).$$
   Then $\kappa'_F(e) = 0$ for every $e \in F \cup \{e_0\}$, and for **every** directed walk $w = (e_1, \dots, e_j)$ in $C$ from any $u_0 \in V_C$ to $u_j \in V_C$,
   $$D(j) - D(0) = \lambda_0 j + h_F(u_j) - h_F(u_0) + \sum_{e \in E_C \setminus (F \cup \{e_0\})} \kappa'_F(e)\, N_e(w),$$
   where $N_e(w) = |\{i \in \{1, \dots, j\} : e_i = e\}|$ is the traversal count of co-tree edge $e$. Thus at most $\beta_1(C) - 1 = |E_C| - |V_C|$ co-tree terms are nonzero.
3. **(c) Generic tightness vs parameterised cohomological rank collapse.**
   - For generic edge weights on $C$ (specifically, whenever $W_F(e) / L_F(e)$ or $W_F(e)$ avoids the $\beta_1(C) - 1$ hyperplanes $\kappa'_F(e) = 0$), all $\beta_1(C) - 1$ co-tree coefficients $\kappa'_F(e)$ are nonzero.
   - However, across any parameterised family of weight assignments $\{\Delta_\theta : \theta \in \Theta\}$ on the same underlying pair graph $C$, define the cycle-space map $\Phi_C(\theta) = \big(W_F(e; \theta)\big)_{e \in E_C \setminus F} \in \mathbb{Q}^{\beta_1(C)}$ and length vector $L_F = \big(L_F(e)\big)_{e \in E_C \setminus F}$. The minimal number of weight-independent linear edge-count functionals (Birkhoff coordinates) required to recover the non-affine residual for all $\theta \in \Theta$ simultaneously is the **reduced-holonomy rank**
     $$r_{\mathrm{red}}(C, \Theta) = \dim_{\mathbb{Q}}\!\Big(\big(\mathrm{span}_{\mathbb{Q}}\{\Phi_C(\theta) : \theta \in \Theta\} + \mathbb{Q} L_F\big) \big/ \mathbb{Q} L_F\Big) \le \beta_1(C) - 1.$$
   In particular, $r_{\mathrm{red}}(C, \Theta) = 0$ if and only if every $\theta \in \Theta$ is uniform-mean (Tier 0 or Tier 1), and structured transducer families can exhibit strict quadratic collapse $r_{\mathrm{red}}(C, \Theta) \ll \beta_1(C) - 1$ (Theorem 3).

### Proof
**(a)** Since $C$ is strongly connected and $|E_C| \ge 1$, the root $v_0$ has at least one incoming edge $e_0 = (u \to v_0) \in E_C$. Because $v_0$ has in-degree $0$ in the out-tree $F$, $e_0 \notin F$, and $L_F(e_0) = \mathrm{dist}_F(u) + 1 - 0 \ge 1$.

**(b)** For any tree edge $e = (u \to v) \in F$, $H_0(v) = H_0(u) + \Delta(e)$ and $\mathrm{dist}_F(v) = \mathrm{dist}_F(u) + 1$, so $h_F(v) - h_F(u) = \Delta(e) - \lambda_0$ and hence $\kappa'_F(e) = 0$. For any edge $e = (u \to v) \in E_C$, substituting $h_F(x) = H_0(x) - \lambda_0 \mathrm{dist}_F(x)$ gives
$$\kappa'_F(e) = \Delta(e) - \lambda_0 + (H_0(u) - \lambda_0 \mathrm{dist}_F(u)) - (H_0(v) - \lambda_0 \mathrm{dist}_F(v)) = W_F(e) - \lambda_0 L_F(e).$$
In particular, $\kappa'_F(e_0) = W_F(e_0) - (W_F(e_0)/L_F(e_0)) L_F(e_0) = 0$. Rearranging gives the edgewise identity $\Delta(e) = \lambda_0 + h_F(\mathrm{tgt}(e)) - h_F(\mathrm{src}(e)) + \kappa'_F(e)$. Summing over $e_1, \dots, e_j$ along any walk $w$ telescopes $h_F$, yielding the displayed Birkhoff-sum formula with support contained in $E_C \setminus (F \cup \{e_0\})$, which has size $(|E_C| - (|V_C| - 1)) - 1 = \beta_1(C) - 1$.

**(c)** Notice that any assignment of arbitrary integers to the co-tree edges $E_C \setminus F$ (with weight $0$ on $F$) directly sets $W_F(e) = \Delta(e)$, so choosing $\Delta(e_0) = 0$ and $\Delta(e) = 1$ for all $e \in E_C \setminus (F \cup \{e_0\})$ gives $\lambda_0 = 0$ and $\kappa'_F(e) = 1 \neq 0$ on all $\beta_1(C) - 1$ remaining co-tree edges. For a parameterised family $\Theta$, a walk's cycle projection modulo coboundaries and the length functional $L_F$ pairs canonically with the quotient vector space $(\mathrm{span}\{\Phi_C(\theta)\} + \mathbb{Q} L_F)/\mathbb{Q} L_F$, whose dimension $r_{\mathrm{red}}(C, \Theta)$ is the exact minimum number of linear combinations of co-tree edge counts needed to represent $\sum_e \kappa'_F(e; \theta) N_e(w)$ for all $\theta \in \Theta$. $\square$

---

## 3. Theorem 3 (Worked Example): General $(q, k, v)$ RLE1 Pair-SCC Topology, Imprimitivity Parity, and Quadratic Holonomy Collapse

Consider the $((k - 1)q + 2)$-state length transducer $T_{\mathrm{len}}(q, k, v)$ of the $(q, k, v)$ run-length escape code ($q = |A| \ge 2$, trigger length $k \ge 2$, count-byte value function $v : A \to \mathbb{Z}$; minimal whenever $v \not\equiv 1$):
- **State set $Q$** ($|Q| = (k - 1)q + 2$): `fresh` (no active literal streak), $(x, s)$ for $x \in A, 1 \le s \le k - 1$ (streak of $s$ copies of $x$), and `pending` (streak $k$ completed; next byte is a repeat count).
- **Transitions & weights** on input $a \in A$:
  - from `pending`: transition to `fresh`, weight $v(a)$ (count event);
  - from `fresh`: transition to $(a, 1)$, weight $1$;
  - from $(x, s)$ ($1 \le s \le k - 1$): if $a = x$ and $s + 1 = k$, transition to `pending` (weight $1$); if $a = x$ and $s + 1 < k$, transition to $(x, s + 1)$ (weight $1$); if $a \neq x$, transition to $(a, 1)$ (weight $1$).

### Statement
*Standing: `independently-proved` and `second-reader-checked`; exhaustively verified on all $20$ parameter pairs $(q, k) \in \{2, 3, 4, 5\} \times \{2, 3, 4, 5, 6\}$ in Check C3 of `wfst_reduced_holonomy_birkhoff_check.py`.*

For every $q \ge 2$ and $k \ge 2$, the nontrivial SCCs of the non-diagonal pair automaton $(T_{\mathrm{len}} \times T_{\mathrm{len}}) \setminus \{(s, s) : s \in Q\}$ are **completely classified** as follows:

1. **Exact SCC count:** There are **exactly $1 + (k - 2)q$** nontrivial non-diagonal SCCs.
2. **The $(k - 2)q$ isolated Tier-0 unary cycles $U_{x, \delta}$:** For each letter $x \in A$ and each non-adjacent phase offset $\delta \in \{2, \dots, k - 1\}$, the $(k + 1)$ pairs of states along the cyclic unary orbit $\mathrm{fresh} \to (x, 1) \to \dots \to (x, k - 1) \to \mathrm{pending} \to \mathrm{fresh}$ whose second coordinate leads the first by $\delta \pmod{k + 1}$ form an isolated directed $(k + 1)$-cycle ($|V| = |E| = k + 1$, $\beta_1 = 1$, $\mathrm{per} = k + 1$). Every $U_{x, \delta}$ has total cycle relative weight $(v(x) - 1) - (v(x) - 1) = 0$ (**Tier 0**), and reading any letter $y \neq x$ permanently exits $U_{x, \delta}$ either to the diagonal (synchronisation) or into $C_1(q, k)$.
3. **The unique coupled SCC $C_1(q, k)$ (adjacent-phase pairs):** The remaining nontrivial SCC consists of the adjacent-phase pairs ($\delta \equiv \pm 1 \pmod{k + 1}$), partitioned into two symmetric orientations $\sigma \in \{+1, -1\}$:
   - $\sigma = +1$: $(\mathrm{pending}, \mathrm{fresh})$, plus for each $x \in A$ the $k$ pairs $(\mathrm{fresh}, (x, 1))$, $((x, 1), (x, 2))$, $\dots$, $((x, k - 2), (x, k - 1))$, $((x, k - 1), \mathrm{pending})$;
   - $\sigma = -1$: the reversed pairs $(t, s)$ of $\sigma = +1$.
   Its exact graph invariants are:
   $$|V(C_1)| = 2kq + 2, \qquad |E(C_1)| = 2q^2 + 2kq, \qquad \beta_1(C_1) = 2q^2 - 1 \quad (\text{independent of } k!),$$
   and its imprimitivity period obeys the exact parity law
   $$\mathrm{per}(C_1(q, k)) = \gcd(k + 1, 2k) = \begin{cases} 1 & \text{if } k \text{ is even (primitive)}, \\ 2 & \text{if } k \text{ is odd (bipartite)}. \end{cases}$$
4. **Exact $\{0, 1\}$-coboundary identity and quadratic holonomy collapse:** Let $I_r(e) \in \{0, 1\}$ indicate whether track $r \in \{0, 1\}$ is in state `pending` at $\mathrm{src}(e)$ (so $\Delta(e) = (v(a) - 1)(I_1(e) - I_0(e))$ on an $a$-labelled edge). Define $\Phi : V(C_1) \to \{0, 1\}$ by:
   - $\Phi = 0$ on $(\mathrm{fresh}, \mathrm{pending})$ and on the $kq$ interior $\sigma = +1$ pairs $(\mathrm{fresh}, (x, 1)), \dots, ((x, k - 1), \mathrm{pending})$;
   - $\Phi = 1$ on $(\mathrm{pending}, \mathrm{fresh})$ and on the $kq$ interior $\sigma = -1$ pairs $((x, 1), \mathrm{fresh}), \dots, (\mathrm{pending}, (x, k - 1))$.
   Then **on every edge $e \in E(C_1)$**:
   $$I_1(e) - I_0(e) = \Phi(\mathrm{tgt}(e)) - \Phi(\mathrm{src}(e)).$$
   Consequently:
   - **Exact signed letter-count normal form:** Fixing any reference letter $a_0 \in A$, for every walk $w$ of length $j$ from $v_0$ to $v_j$ in $C_1(q, k)$,
     $$\Delta(w) = (v(a_0) - 1)\big(\Phi(v_j) - \Phi(v_0)\big) + \sum_{a \in A \setminus \{a_0\}} \big(v(a) - v(a_0)\big)\big(N_1(w, a) - N_0(w, a)\big),$$
     where $N_r(w, a)$ counts count-byte events on letter $a$ by track $r$.
   - **Quadratic cohomological rank collapse:** As $v : A \to \mathbb{Z}$ varies over all $\mathbb{Z}^A$, the reduced-holonomy rank is **exactly $r_{\mathrm{red}}(C_1, \mathbb{Z}^A) = q - 1$** (not $\beta_1 - 1 = 2q^2 - 2$). For any fixed $v$, grouping letters with equal $v(a)$ reduces the non-affine support to at most $|\mathrm{im}\, v| - 1$ signed value-class counters, collapsing completely to **Tier 0** (exact coboundary with amplitude $|m_0 - 1|$) if and only if $v \equiv m_0$ is constant.
   - **bzip2 RLE1 instantiation ($q = 256, k = 4, v = \mathrm{id}$):** $T_{\mathrm{len}}(256, 4)$ has $770$ states; $C_1(256, 4)$ is primitive ($\mathrm{per} = 1$) with $|V| = 2{,}050$, $|E| = 133{,}120$, and $\beta_1 = 131{,}071$, yet its reduced holonomy collapses by a factor of $> 514\times$ to exact rank $255$ (plus $512$ isolated Tier-0 unary 5-cycles $U_{x, 2}, U_{x, 3}$).

### Proof
**Step 1 (Classification of recurrent non-diagonal pairs).**
Consider any non-diagonal pair $(s, t)$ ($s \neq t$). Whenever a letter $a$ is read and neither $s$ nor $t$ is `pending`, each coordinate either extends an $a$-streak (if it was $(a, r)$) or resets to $(a, 1)$ (otherwise). Thus on any distinct-letter step $a$ where neither state is `pending` and at least one is not $(a, \cdot)$, two states of the form $(x, r_1), (y, r_2)$ with $x \neq a, y \neq a$ immediately synchronise to $((a, 1), (a, 1))$. Even if one state is $(a, r)$ and the other is not $(a, \cdot)$ (and not `pending`), after reading $a$ they become $((a, r + 1), (a, 1))$, which lies on the **same** letter-$a$ unary orbit $\mathcal{O}_a = (\mathrm{fresh}, (a, 1), \dots, (a, k - 1), \mathrm{pending})$ of length $k + 1$! If one state is `pending`, reading $a$ sends `pending` $\to$ `fresh` and the other state to either `(a, 1)` (giving $(\mathrm{fresh}, (a, 1)) \in C_1$) or `(a, r + 1)` (on $\mathcal{O}_a$). Therefore every non-diagonal recurrent state pair MUST have both coordinates on some common unary orbit $\mathcal{O}_x$ (with phase difference $\delta \in \{1, \dots, k\} \pmod{k + 1}$).

Now split by phase difference $\delta \pmod{k + 1}$:
- If $\delta \in \{2, \dots, k - 1\}$, then along $x^*$ the pair cycles rigidly around the $(k + 1)$-cycle $U_{x, \delta}$. On any letter $y \neq x$, since $\delta \not\equiv \pm 1 \pmod{k + 1}$, the two states cannot simultaneously be `(x, k-1)` and `pending` (nor `pending` and `fresh`): if neither is `pending`, both map to $(y, 1)$ (diagonal); if one is `pending`, the other is $(x, s)$ with $1 \le s \le k - 2$ (not `fresh` and not `(x, k-1)`), so on $y \neq x$ they map to $(\mathrm{fresh}, (y, 1))$ or $((y, 1), \mathrm{fresh})$ — which has phase difference $\pm 1$, entering $C_1(q, k)$! Moreover, from any pair in $C_1(q, k)$, every transition stays either in $C_1(q, k)$ or enters the diagonal (checked explicitly in Step 2 below), so $C_1(q, k)$ has no path back to $U_{x, \delta}$. Thus the $(k - 2)q$ cycles $U_{x, \delta}$ are isolated SCCs, and each traverses both `pending` coordinates once per $(k + 1)$-cycle, giving cycle relative weight $(v(x) - 1) - (v(x) - 1) = 0$.

**Step 2 (Exact vertices, edges, strong connectivity, and period of $C_1(q, k)$).**
In orientation $\sigma = +1$, count outgoing non-diagonal transitions:
- From $(\mathrm{fresh}, (x, 1))$ and $((x, s), (x, s + 1))$ ($1 \le s \le k - 2$): reading $x$ advances along the chain to $((x, s + 1), (x, s + 2))$ (or $((x, k - 1), \mathrm{pending})$); reading $y \neq x$ sends both states to $(y, 1)$ (diagonal). This gives $(k - 1)q$ edges.
- From $((x, k - 1), \mathrm{pending})$: reading $x$ gives $(\mathrm{pending}, \mathrm{fresh})$ ($\sigma = +1$); reading any $y \neq x$ gives $((y, 1), \mathrm{fresh})$ ($\sigma = -1$). All $q$ letters stay in $C_1$, giving $q^2$ edges.
- From $(\mathrm{pending}, \mathrm{fresh})$: reading any $y \in A$ gives $(\mathrm{fresh}, (y, 1))$ ($\sigma = +1$). All $q$ letters stay in $C_1$, giving $q$ edges.

By symmetry for $\sigma = -1$, $C_1(q, k)$ is closed under non-diagonal transitions, has $|V(C_1)| = 2(kq + 1) = 2kq + 2$ vertices, $|E(C_1)| = 2((k - 1)q + q^2 + q) = 2q^2 + 2kq$ edges, and $\beta_1(C_1) = (2q^2 + 2kq) - (2kq + 2) + 1 = 2q^2 - 1$. Strong connectivity follows since every state in $\sigma = +1$ reaches $((x, k - 1), \mathrm{pending})$ along $x^*$, which reaches $(\mathrm{pending}, \mathrm{fresh})$ (on $x$, hence every $(\mathrm{fresh}, (y, 1))$) and every $((y, 1), \mathrm{fresh})$ in $\sigma = -1$ (on $y \neq x$, since $q \ge 2$).

For the imprimitivity period: for distinct $x \neq y$, the word $x^{k+1}$ induces a $(k + 1)$-cycle from $(\mathrm{pending}, \mathrm{fresh})$, and $x^{k-1} y^k x$ induces a $2k$-cycle from $(\mathrm{fresh}, (x, 1))$ (via $(\mathrm{fresh}, (x, 1)) \xrightarrow{x^{k-1}} ((x, k - 1), \mathrm{pending}) \xrightarrow{y} ((y, 1), \mathrm{fresh}) \xrightarrow{y^{k-1}} (\mathrm{pending}, (y, k - 1)) \xrightarrow{x} (\mathrm{fresh}, (x, 1))$; equivalently $x^k y^k$ from $(\mathrm{pending}, (y, k - 1))$). Thus $\mathrm{per}(C_1) \mid \gcd(k + 1, 2k) = \gcd(k + 1, 2)$. For even $k$, $\gcd(k + 1, 2) = 1$, so $\mathrm{per}(C_1) = 1$. For odd $k$, assign $c : V(C_1) \to \mathbb{Z}/2\mathbb{Z}$ by:
- on $\sigma = +1$: $c(\mathrm{pending}, \mathrm{fresh}) = 0$, $c(\mathrm{fresh}, (x, 1)) = 1$, $c((x, s), (x, s + 1)) = (s + 1) \bmod 2$ ($1 \le s \le k - 2$), $c((x, k - 1), \mathrm{pending}) = k \bmod 2 = 1$;
- on $\sigma = -1$: $c(\mathrm{fresh}, \mathrm{pending}) = 1$, $c((x, 1), \mathrm{fresh}) = 0$, $c((x, s + 1), (x, s)) = s \bmod 2$ ($1 \le s \le k - 2$), $c(\mathrm{pending}, (x, k - 1)) = (k - 1) \bmod 2 = 0$.
Direct inspection of all four transition types confirms $c(\mathrm{tgt}(e)) \equiv c(\mathrm{src}(e)) + 1 \pmod 2$ on every edge of $C_1$, proving $\mathrm{per}(C_1) = 2$ for odd $k$.

**Step 3 (Coboundary identity and exact reduced-holonomy rank $q - 1$).**
Check $I_1(e) - I_0(e) = \Phi(\mathrm{tgt}(e)) - \Phi(\mathrm{src}(e))$ on all eight edge types of $C_1$:
- Interior $\sigma = +1$ chain edges: $I_1 - I_0 = 0$, $\Phi$ stays $0 \to 0$ (diff $0$).
- $((x, k - 1), \mathrm{pending}) \xrightarrow{x} (\mathrm{pending}, \mathrm{fresh})$: $I_1 - I_0 = +1$, $\Phi : 0 \to 1$ (diff $+1$).
- $((x, k - 1), \mathrm{pending}) \xrightarrow{y} ((y, 1), \mathrm{fresh})$ ($y \neq x$): $I_1 - I_0 = +1$, $\Phi : 0 \to 1$ (diff $+1$).
- $(\mathrm{pending}, \mathrm{fresh}) \xrightarrow{y} (\mathrm{fresh}, (y, 1))$: $I_1 - I_0 = -1$, $\Phi : 1 \to 0$ (diff $-1$).
- Interior $\sigma = -1$ chain edges: $I_1 - I_0 = 0$, $\Phi$ stays $1 \to 1$ (diff $0$).
- $(\mathrm{pending}, (x, k - 1)) \xrightarrow{x} (\mathrm{fresh}, \mathrm{pending})$: $I_1 - I_0 = -1$, $\Phi : 1 \to 0$ (diff $-1$).
- $(\mathrm{pending}, (x, k - 1)) \xrightarrow{y} (\mathrm{fresh}, (y, 1))$ ($y \neq x$): $I_1 - I_0 = -1$, $\Phi : 1 \to 0$ (diff $-1$).
- $(\mathrm{fresh}, \mathrm{pending}) \xrightarrow{y} ((y, 1), \mathrm{fresh})$: $I_1 - I_0 = +1$, $\Phi : 0 \to 1$ (diff $+1$).

Summing along any walk $w$ from $v_0$ to $v_j$ gives $\sum_{a \in A} (N_1(w, a) - N_0(w, a)) = \Phi(v_j) - \Phi(v_0)$. Substituting $N_1(w, a_0) - N_0(w, a_0) = \Phi(v_j) - \Phi(v_0) - \sum_{a \neq a_0} (N_1(w, a) - N_0(w, a))$ into $\Delta(w) = \sum_{a \in A} (v(a) - 1)(N_1(w, a) - N_0(w, a))$ immediately produces the displayed signed letter-count normal form.

Therefore every cohomology class $[\Delta_v] \in H^1(C_1; \mathbb{Q})$ lies in the $(q - 1)$-dimensional subspace spanned by the $q - 1$ functionals $\eta_a(\gamma) = N_1(\gamma, a) - N_0(\gamma, a)$ ($a \in A \setminus \{a_0\}$), so $r_{\mathrm{red}}(C_1, \mathbb{Z}^A) \le q - 1$. Conversely, evaluate on the $q$ cycles $\gamma_0 = a_0^{k+1}$ (length $k + 1$, starting at $(\mathrm{pending}, \mathrm{fresh})$) and $\gamma_b = a_0^{k-1} b^k a_0$ ($b \in A \setminus \{a_0\}$, length $2k$, starting at $(\mathrm{fresh}, (a_0, 1))$; equivalently $a_0^k b^k$ starting at $(\mathrm{pending}, (b, k - 1))$): on $\gamma_0$ every $\eta_a(\gamma_0) = 0$ while $L(\gamma_0) = k + 1 > 0$; on $\gamma_b$, track 1 hits `pending` once on $b$ (entering `((b,1), fresh)` from `((a_0,k-1), pending)`) and track 0 hits `pending` once on $a_0$ (returning to `(fresh, (a_0,1))` from `(pending, (b,k-1))`), so $\eta_a(\gamma_b) = \delta_{a, b}$ for all $a, b \in A \setminus \{a_0\}$. Thus $\{L, \eta_a : a \neq a_0\}$ are linearly independent over $\mathbb{Q}$, proving $r_{\mathrm{red}}(C_1, \mathbb{Z}^A) = q - 1$ exactly. If $v \equiv m_0$, every coefficient $v(a) - v(a_0) = 0$, leaving the pure coboundary $(m_0 - 1)(\Phi(v_j) - \Phi(v_0))$ (Tier 0); if $v(a_1) \neq v(a_0)$, then $\Delta(\gamma_{a_1}) = v(a_1) - v(a_0) \neq 0$ while $\Delta(\gamma_0) = 0$, placing $C_1$ strictly in Tier 2. $\square$
