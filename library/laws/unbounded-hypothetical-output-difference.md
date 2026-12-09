# Pair-Cycle Criterion for Unbounded Hypothetical Output-Length Differences

- **id:** `unbounded-hypothetical-output-difference`
- **kind:** `law`
- **notation:** Finite deterministic $\mathbb{Z}$-weighted automaton $\mathcal{A} = (Q, A, \delta, w)$ with $w : Q \times A \to \mathbb{Z}$; path weight $W(p, u) := \sum_{i=0}^{|u|-1} w(\delta(p, u_{<i}), u_i)$; admissible entering-state set $R \subseteq Q$ (e.g. states reachable from an initial state $q_0$); admissible exit-pair relation $F_{\mathrm{pairs}} \subseteq Q \times Q$ (covering unrestricted exits $Q \times Q$, valid exits $F \times F$, and same-exit/merged pairs $\Delta_F = \{(q, q) : q \in F\}$); induced pair graph $G_{R, F} = (P, E, \Delta w)$ on the $(R \times R)$-reachable and $F_{\mathrm{pairs}}$-co-reachable pairs $P \subseteq Q \times Q$ with $\Delta w((s, t), a) := w(s, a) - w(t, a)$.
- **standing:** `checked` (`independently-proved` necessary and sufficient SCC-potential pair-cycle criterion, constructive witness-cycle extraction, exact linear-time condensation-DAG supremum formula $B^*$, counting-exit specialisation, and separation from counter rank $\ge 2$; `computational-evidence` verified on $T_{q, k, v}$, necessity counterexamples, and 500 seeded random $\mathbb{Z}$-weighted automata cross-checked against Bellman-Ford and brute-force enumeration in `research/composition-and-summaries/unknown-entry-interval-summary/check.py`, Checks C4–C6; verified by independent second reader on 2026-12-09, tightening Statement 1 to distinguish strictly positive cycles from nonzero cycles under asymmetric $F_{\mathrm{pairs}}$).
- **statement:** For any finite deterministic $\mathbb{Z}$-weighted automaton $\mathcal{A} = (Q, A, \delta, w)$, entering-state set $R \subseteq Q$, and exit-pair relation $F_{\mathrm{pairs}} \subseteq Q \times Q$ with $P \ne \emptyset$, define the hypothetical output-length difference supremum
  $$B^*(R, F_{\mathrm{pairs}}) := \sup \Bigl\{ W(p, u) - W(p', u) : (p, p') \in R \times R,\; u \in A^*,\; \bigl(\delta(p, u), \delta(p', u)\bigr) \in F_{\mathrm{pairs}} \Bigr\}.$$
  Then:
  1. **Exact pair-cycle dichotomy:** $B^*(R, F_{\mathrm{pairs}}) = \infty$ if and only if $G_{R, F}$ contains a strictly positive-weight directed cycle $C$ ($\Delta W(C) > 0$). When $F_{\mathrm{pairs}}$ is swap-symmetric under $(s, t) \mapsto (t, s)$ (including $Q \times Q$, $F \times F$, and $\Delta_F$), this is equivalent to $G_{R, F}$ containing any directed cycle $C$ with $\Delta W(C) \ne 0$ (which in general decides $\sup |W(p, u) - W(p', u)| = \infty$).
  2. **Linear-time SCC-potential test:** Every directed cycle in $G_{R, F}$ has total weight $0$ if and only if each strongly connected component $S$ of $G_{R, F}$ admits an integer potential $\pi : S \to \mathbb{Z}$ satisfying $\pi(y) - \pi(x) = \Delta w(x, y)$ for every intra-SCC edge $(x, y)$. This is decidable in $O(|P| + |E|) = O(|Q|^2 |A|)$ time via Tarjan SCCs plus a spanning-tree BFS per SCC:
     - Any violating edge constructively yields a simple directed cycle $C$ with $\Delta W(C) \ne 0$, a reaching prefix $\alpha$ from $(p, p') \in R \times R$, and an exit suffix $\beta$ into $F_{\mathrm{pairs}}$ whose word family $\alpha u^n \beta$ exhibits exact linear drift $W(p, \alpha u^n \beta) - W(p', \alpha u^n \beta) = \Delta_0 + n \cdot \Delta W(C)$.
     - When every SCC is conservative, $B^*(R, F_{\mathrm{pairs}}) < \infty$ is computed *exactly* in $O(|P| + |E|)$ time by longest-path DP on the condensation DAG with reduced cross-SCC weights $\widetilde{w}(x, y) := \Delta w(x, y) + \pi(x) - \pi(y)$, together with an achieving word $u^*$.
  3. **Counting-exit condition:** If a subset $E_{\mathrm{ce}} \subseteq Q$ of counting-exit states carries all transitions whose weight can differ from a shared baseline $w_0(a)$ (with $w(s, a) = w(t, a)$ whenever $s, t \in E_{\mathrm{ce}}$ or $s, t \notin E_{\mathrm{ce}}$), then every nonzero pair-cycle $C$ must traverse at least one asymmetric counting-exit step where exactly one coordinate lies in $E_{\mathrm{ce}}$ (and, if all weights outside $E_{\mathrm{ce}}$ equal $1$ while weights inside $E_{\mathrm{ce}}$ depend only on $a$ via $v(a)$, at least two counting-exit steps with distinct $v$-values whenever track roles alternate).
  4. **Summary-collapse implication (and strictness):** Whenever $B^*(R, Q \times Q) < \infty$, the weighted state-and-length interval summary over $R$ collapses to **finite tag + 1 integer counter** (base length plus bounded relative offsets in $[-B^*, B^*]^R$). The converse is false in general: unbounded hypothetical difference ($B^* = \infty$) does *not* by itself imply counter rank $\ge 2$.
- **hypotheses:** $Q$ and $A$ finite, $\delta : Q \times A \to Q$ total deterministic, $w : Q \times A \to \mathbb{Z}$, $R \subseteq Q$, $F_{\mathrm{pairs}} \subseteq Q \times Q$. (For asymmetric $F_{\mathrm{pairs}}$, $B^* = \infty$ requires a *positive* cycle; checking $\Delta W(C) \ne 0$ decides finiteness of $\sup |W(p, u) - W(p', u)|$, which agrees with $B^*$ whenever $F_{\mathrm{pairs}}$ is swap-symmetric, including all three canonical regimes $Q \times Q$, $F \times F$, and $\Delta_F$.)
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`) and `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`): motivating RLE1 counter-rank and state/length separation questions.
  - Newer `lmmx/mibz2` journal results checked so answered leads are not treated as open (stated and proved independently here): `lmmx/mibz2@06020bcae7c32400c2308e92e377e575792c9062` (`twinning_holonomy_check.py`, 15:38Z: periodic-context holonomy as a Choffrut twinning violation) and `lmmx/mibz2@476bae0f9fc829fff9e2527001bb1ec4135c9ffa` (`pair_cycle_toehold_check.py`, 15:51Z: comparable-pair cycle criterion for weighted adjacency excess).
  - Choffrut (2003), *Minimizing subsequential transducers: a survey*, TCS 292 (classical twinning property for subsequentiality; the present criterion is its additive unknown-entry interval analogue).
- **dependencies:** `run-length-escape-transducer`, `unknown-entry-interval-summaries`.

---

## 1. Proof of the SCC-potential criterion and exact DAG supremum (`independently-proved`)

Let $G_{R, F} = (P, E, \Delta w)$ be the induced subgraph of $Q \times Q$ on pairs $(s, t)$ that are both reachable from $R \times R$ and co-reachable to $F_{\mathrm{pairs}}$. By construction, a word $u \in A^*$ connects $(p, p') \in R \times R$ to $(\delta(p, u), \delta(p', u)) \in F_{\mathrm{pairs}}$ if and only if the pair walk $x_0 = (p, p'), x_1, \dots, x_{|u|}$ stays entirely inside $P$; its total edge weight in $G_{R, F}$ is precisely $W(p, u) - W(p', u)$.

### Equivalence of zero-weight cycles and intra-SCC potentials
Let $S$ be any strongly connected component of $G_{R, F}$, fix a root $r \in S$, and build a directed spanning tree $T$ rooted at $r$ inside $S$ by BFS, defining $\pi(x)$ as the sum of $\Delta w$ along the tree path $T_{r \to x}$.
- ($\Leftarrow$) If $\Delta w(x, y) = \pi(y) - \pi(x)$ for every edge $(x, y)$ inside $S$, then every directed cycle inside $S$ telescopes to $0$. Because every directed cycle in $G_{R, F}$ lies wholly inside a single SCC, every cycle in $G_{R, F}$ has total weight $0$.
- ($\Rightarrow$) Suppose every directed cycle in $S$ has weight $0$, and let $(x, y)$ be any edge inside $S$. Since $S$ is strongly connected, there exists a directed path $Q_{y \to r}$ in $S$. Both $C_1 := T_{r \to y} \cdot Q_{y \to r}$ and $C_2 := T_{r \to x} \cdot (x, y) \cdot Q_{y \to r}$ are closed walks at $r$ in $S$, so both decompose into directed cycles and have weight $0$:
  $$\pi(y) + W(Q_{y \to r}) = 0, \qquad \pi(x) + \Delta w(x, y) + W(Q_{y \to r}) = 0.$$
  Subtracting gives $\pi(y) - \pi(x) = \Delta w(x, y)$.

### Constructive witness when a potential equation fails
If $\pi(y) - \pi(x) \ne \Delta w(x, y)$ for some intra-SCC edge $(x, y)$, then $W(C_2) - W(C_1) = \pi(x) + \Delta w(x, y) - \pi(y) \ne 0$, so at least one of the closed walks $C_1, C_2$ has nonzero weight. Repeatedly excising any zero-weight simple sub-cycle (or stopping immediately on finding a nonzero simple sub-cycle) extracts a simple directed cycle $C$ at some vertex $(s, t) \in S$ with label $u$ and $\Delta W(C) \ne 0$. Because $(s, t) \in P$, there exist a reaching prefix $\alpha$ from some $(p, p') \in R \times R$ to $(s, t)$ and an exit suffix $\beta$ from $(s, t)$ to $F_{\mathrm{pairs}}$. Then for every $n \ge 0$, $(\delta(p, \alpha u^n \beta), \delta(p', \alpha u^n \beta)) \in F_{\mathrm{pairs}}$ and
$$W(p, \alpha u^n \beta) - W(p', \alpha u^n \beta) = \bigl(W(p, \alpha \beta) - W(p', \alpha \beta)\bigr) + n \cdot \Delta W(C),$$
which is unbounded in magnitude as $n \to \infty$ (and positively unbounded after swapping $(p, p') \mapsto (p', p)$ when $F_{\mathrm{pairs}}$ is swap-symmetric).

### Exact supremum when all SCCs are conservative
Assume every SCC $S$ satisfies $\Delta w(x, y) = \pi(y) - \pi(x)$ on all intra-SCC edges. Then every walk $x_0 \leadsto x_m$ in $G_{R, F}$ has weight
$$\sum_{i=0}^{m-1} \Delta w(x_i, x_{i+1}) = -\pi(x_0) + \pi(x_m) + \sum_{\substack{e = (x_i, x_{i+1}) \\ \mathrm{scc}(x_i) \ne \mathrm{scc}(x_{i+1})}} \widetilde{w}(e), \qquad \widetilde{w}(x, y) := \Delta w(x, y) + \pi(x) - \pi(y),$$
because every intra-SCC edge contributes $\Delta w(x, y) + \pi(x) - \pi(y) = 0$. Since the condensation graph on SCCs is a DAG, every walk visits each SCC at most once, and the exact supremum $B^*(R, F_{\mathrm{pairs}})$ is computed in $O(|P| + |E|)$ time by the topological DP:
$$D(S) = \max\Bigl( \max_{x_0 \in S \cap (R \times R)} (-\pi(x_0)), \;\; \max_{\substack{e = (x, y) : S' \to S \\ S' \ne S}} \bigl(D(S') + \widetilde{w}(e)\bigr) \Bigr), \qquad B^* = \max_{S} \max_{y \in S \cap F_{\mathrm{pairs}}} \bigl(D(S) + \pi(y)\bigr).$$
Because every pair of vertices within an SCC is mutually reachable, backtracking the DP choices and filling intra-SCC hops by BFS reconstructs an achieving pair $(p^*, q^*) \in R \times R$ and word $u^*$ with $W(p^*, u^*) - W(q^*, u^*) = B^*$.

### Summary collapse when $B^*(R, Q \times Q) < \infty$
Fix any reference state $p_0 \in R$. For every $u \in A^*$, record the state-transition map $\delta(\cdot, u)|_R$, the single integer counter $N(u) := W(p_0, u) \in \mathbb{Z}$, and the residual offset vector $\rho(u) := (W(p, u) - N(u))_{p \in R} \in [-B^*, B^*]^R$. Because $[-B^*, B^*]^R$ is finite, $(\delta(\cdot, u)|_R, \rho(u))$ is a finite tag, and $W(p, u) = N(u) + \rho(u)_p$ composes associatively in $O(|R|)$ operations.

---

## 2. Application to the run-length escape transducer $T_{q, k, v}$

Taking $Q = Q_{\mathrm{len}}$, $R = Q_{\mathrm{len}}$ (all states reachable from $\bot$), and $E_{\mathrm{ce}} = \{P\}$ (the unique counting-exit state):
- Every transition out of $Q_{\mathrm{len}} \setminus \{P\}$ has weight $1$; transitions out of $P$ on letter $a$ have weight $v(a)$. Hence $\Delta w((s, t), a) \ne 0$ only when **exactly one** of $s, t$ is $P$ and $v(a) \ne 1$.
- **Non-constant $v$ ($|\operatorname{im} v| \ge 2$):** On the worked binary pilot ($q = 2, k = 4, v = (0, 1)$), the checker finds the witness cycle $u = \mathtt{00001111}$ with $\Delta W = -1$ and counting-exit steps at indices $[0, 4]$ in **all three** exit regimes (unrestricted, valid-exit, and same-valid-exit $\Delta_{F_{\mathrm{valid}}}$), certifying unbounded hypothetical differences even when both entering states merge into the exact same valid exit state!
- **Constant $v$ ($v \equiv m_0$):** For every $(q, k, m_0)$ tested, every SCC of $G_{R, F}$ is conservative, and the condensation-DAG DP returns the exact sharp bound $B^* = |m_0 - 1|$ across all three exit regimes, matching the analytic proof in `unknown-entry-interval-summaries`.

---

## 3. Minimal necessity counterexamples (`independently-proved`, Check C5)

Each hypothesis of the theorem is indispensable, witnessed by a minimal $\mathbb{Z}$-weighted automaton:

1. **Reachability from $R \times R$ is necessary:** A 4-state automaton whose reachable component $R = \{0, 1\}$ has constant weight $1$, while an unreachable component $\{2, 3\}$ has self-loops of weights $2$ and $1$. Over $Q \times Q$ the checker reports unbounded ($\Delta W = 1$); restricted to $R = \{0, 1\}$ it certifies bounded with $B^* = 0$.
2. **Co-reachability to $F_{\mathrm{pairs}}$ is necessary:** A 5-state automaton where $R = \{0, 1\}$ maps on letter $0$ to a valid sink $4$ (weight $1$) and on letter $1$ into invalid trap self-loops $2, 3$ (weights $2$ vs $1$). Unrestricted exits ($Q \times Q$) give unbounded difference, whereas valid exits $F_{\mathrm{valid}} = \{0, 1, 4\}$ exclude the trap from $P$ and yield bounded $B^* = 0$.
3. **Nontrivial zero-weight cycles can produce positive finite spread:** The 2-state swap automaton $0 \xrightarrow{a, 4} 1$, $1 \xrightarrow{a, 1} 0$ has pair cycle $(0, 1) \xrightarrow{+3} (1, 0) \xrightarrow{-3} (0, 1)$ of total weight $0$; every SCC is conservative and the exact bound is $B^* = 3$, achieved on $u^* = a$.
4. **Unbounded hypothetical difference does NOT imply counter rank $\ge 2$:** The 2-state parallel automaton $0 \xrightarrow{a, 2} 0$, $1 \xrightarrow{a, 1} 1$ ($a \in \{0, 1\}$) has a reachable nonzero pair-cycle $(0, 1) \xrightarrow{+1} (0, 1)$ giving unbounded spread $|W(0, u) - W(1, u)| = |u|$, yet its length vector $(W(0, u), W(1, u)) = |u| \cdot (2, 1)$ lies on a $1$-dimensional line and admits an exact **1-counter** summary with non-uniform slope $(2, 1)$.

---

## 4. Verification summary (`computational-evidence`)

Checked in `research/composition-and-summaries/unknown-entry-interval-summary/check.py` (Checks C4–C6, `report.txt`):
- Tested on $T_{q, k, v}$ across 5 non-constant-$v$ and 8 constant-$v$ parameter sets under unrestricted, valid-exit, and same-valid-exit regimes; every witness cycle verified for linear drift ($n = 0..5$) and every exact bound verified against Bellman-Ford.
- All 4 minimal necessity counterexamples verified.
- Cross-checked on **500 seeded random $\mathbb{Z}$-weighted automata** (2–6 states, alphabet 2–3, weights in $[-3, 5]$, rotating across unrestricted, random valid-subset, and same-exit diagonal regimes): 100% agreement between the linear-time SCC algorithm and Bellman-Ford (335 unbounded, 158 bounded, 7 empty), plus brute-force check over all words up to length 5 on 100 bounded instances.
