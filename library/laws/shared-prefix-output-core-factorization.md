# Shared-Prefix Output-Core Factorization and Co-Synchronization Dichotomy

- **id:** `shared-prefix-output-core-factorization`
- **kind:** `law` (with counterexamples and obstructions)
- **notation:**
  - $T = (Q, \Sigma, \Gamma, \delta, \omega)$: complete deterministic sequential transducer with finite state set $Q$ ($|Q| = n$), finite input alphabet $\Sigma$, finite output alphabet $\Gamma$, transition function $\delta : Q \times \Sigma \to Q$, and word-valued output cocycle $\omega : Q \times \Sigma^* \to \Gamma^*$ satisfying $\omega(q, \varepsilon) = \varepsilon$ and $\omega(q, UV) = \omega(q, U)\,\omega(\delta(q, U), V)$. We write $\delta_U(q) := \delta(q, U)$, $\omega_U(q) := \omega(q, U)$, and $L_{\max} := \max_{q \in Q, a \in \Sigma} |\omega(q, a)|$.
  - $S \subseteq Q$: non-empty set of allowed entering states.
  - $r_S(U) := |\delta_U(S)|$: exit-state rank of $U$ on $S$.
  - $\kappa_S(U) := |\{\omega_U(q) : q \in S\}|$: atomic output-copy multiplicity of $U$ on $S$.
  - $\mathrm{lcs}(W)$: longest common suffix of a non-empty finite set of words $W \subseteq \Gamma^*$.
  - $c_{U, S} := \mathrm{lcs}(\{\omega_U(q) : q \in S\})$ (written $c_U$ when $S = Q$): optimal shared suffix core of $U$ on $S$; $h_{U, S}(q)$ is the unique prefix with $\omega_U(q) = h_{U, S}(q)\,c_{U, S}$.
  - $H_S(U) := \max_{q \in S} |h_{U, S}(q)| = \max_{q \in S} |\omega_U(q)| - |c_{U, S}|$: unshared head width of $U$ on $S$.
  - $A_2 = (Q \times Q, \Sigma, \delta_2)$: product automaton with $\delta_2((q_1, q_2), a) = (\delta(q_1, a), \delta(q_2, a))$, diagonal $\Delta_Q = \{(q, q) : q \in Q\}$, and $R_2 \subseteq Q \times Q$ the set of pairs reachable from $S \times S$.
  - $F(\Gamma)$: free group on $\Gamma$; $\mathrm{prim}(u) \in \Gamma^+$: unique primitive root of a non-empty word $u \in \Gamma^+$; ${}^\omega u$: left-infinite repetition of $u$.
- **standing:** `proved` (every theorem, equivalence, and obstruction proved below; computationally checked across 54 minimal $(r, \kappa)$ constructions, 1,000 pairwise-identity samples, 1,500 random transducers against brute force, 2,035 cycle deletions, 7 adversarial witnesses, and $\mathrm{RLE1}(q)$ for $q = 2, 3, 4$ via `library/realisations/shared-core-transducer-checker/checker.py`).
- **statement:** Six laws governing word-valued ($\Gamma^*$) shared-prefix transducer evaluation $U \cdot V_i$ across an entering-state set $S \subseteq Q$:
  1. **Atomic Output-Copy Multiplicity and Full $(r, \kappa)$ Independence:** Storing $U$'s transduced output atomically across $S$ requires exactly $\kappa_S(U)$ distinct spans while suffixes $V_i$ require only $r_S(U)$ restricted entries; for every $n \ge 2$ and every $(r, \kappa) \in \{1, \dots, n\}^2$, a minimal binary-alphabet $n$-state transducer realizes $(r_Q(U), \kappa_Q(U)) = (r, \kappa)$.
  2. **Optimal Head-Core Suffix Factorization and Pairwise Reduction:** $c_{U, S}$ is the unique longest state-independent shared suffix of $\{\omega_U(q) : q \in S\}$, satisfies $H_S(U) = \max_{q_1, q_2 \in S} H_{\{q_1, q_2\}}(U)$ exactly, and whenever $U = U_1 U_2$ has a synchronizing prefix ($|\delta_{U_1}(S)| = 1$), $H_S(U) \le \max_{q \in S} |\omega_{U_1}(q)|$ independent of $|U_2|$.
  3. **Exact Co-Synchronization Pair-Cycle Dichotomy:** $\sup_{U \in \Sigma^*} H_S(U) = \infty$ if and only if some non-silent reachable SCC of $A_2$ exhibits a **Type I** disagreeing-output cycle or a **Type II** non-aligning tail after an equal nonempty cycle. Both conditions are decidable in polynomial time via SCC free-group potentials and cyclic-phase BFS; when neither holds, $\sup_{U \in \Sigma^*} H_S(U) = \max_{|U| \le |R_2 \setminus \Delta_Q|} H_S(U) \le |R_2 \setminus \Delta_Q| \cdot L_{\max}$.
  4. **Prepend Survival vs. Head Growth and Restricted-$S$ Collapse:** For $S = Q$, $c_{U, Q}$ always survives as a suffix of $c_{PU, Q}$ for every prepend $P \in \Sigma^*$, whereas $H_Q(PU)$ can strictly exceed $H_Q(U)$ when $P$ does not synchronize; for proper subsets $S \subsetneq Q$, prepending $P$ can collapse $c_{U, S}$ from linear length to $\varepsilon$ whenever $\delta_P(S) \not\subseteq S$.
  5. **Interior-Core Nesting Obstruction:** Suffix-only head-core representations $(h, c)$ are not closed under appending non-constant children $V_i$ when $r_S(U) > 1$: $c_{U, S}$ becomes an interior shared factor and $c_{U \cdot V_i, S}$ can collapse from $|U|$ to $\varepsilon$, whereas a factored 3-part span representation preserves linear sharing.
  6. **Instantiation on $\mathrm{RLE1}(q)$ ($q \ge 2$):** The $4q+1$-state byte-output transducer $\mathrm{RLE1}(q)$ is minimal, has exact minimum synchronizing length $3$ (realized by $010$ with $r_Q = 1, \kappa_Q = 3, c = \texttt{0}, H_Q = 2$), attains $r_Q = 1, \kappa_Q = q + 2, H_Q = 3$ on $(2, 0, 0, 1)$ for $q \ge 3$, and satisfies $\sup_U H_Q(U) = \infty$ via both equal-length Type I cycles ($(000011111)^2$, length $17$ vs $17$) and Type II monochromatic-break families ($0^{5m}1$, $c = \varepsilon$, $H_Q = 4m+1$), while $0^{5m}1$ on non-escape states $S_{\mathrm{lit}}$ suffers complete prepend collapse under a single prepended $0$.
- **hypotheses:** $T$ is deterministic and complete with finite $Q, \Sigma, \Gamma$ and output monoid $(\Gamma^*, \cdot, \varepsilon)$ (free monoid, hence cancellative). For Law 1's independence construction, $n \ge 2$ and $|\Sigma|, |\Gamma| \ge 2$.
- **sources:**
  - `mibz2-rle1-pilot` (`sources/registry.tsv`): `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md` (definition of $\mathrm{RLE1}(q)$).
  - Motivating provenance: `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`.
- **dependencies:** `library/constructions/shared-core-transducer-factorization.md`, `library/realisations/shared-core-transducer-checker/checker.py`.

---

## Law 1: Atomic Output-Copy Multiplicity and Full $(r, \kappa)$ Independence

### Statement
Let $W_i = U \cdot V_i$ ($i = 1, \dots, k$) be a shared-prefix family evaluated by $T$ across entering states $S \subseteq Q$.

1. **Exact atomic copy count:** Every occurrence of $U$ entered from $q \in S$ emits $\omega_U(q) \in \Gamma^*$. Two entering states $q_1, q_2 \in S$ can share a single atomic written span of $U$'s transduced output if and only if $\omega_U(q_1) = \omega_U(q_2)$. Hence the minimum number of atomic transduced copies of $U$ is exactly $\kappa_S(U) = |\{\omega_U(q) : q \in S\}|$, while the suffixes $V_i$ only ever enter states in $\delta_U(S)$, of cardinality $r_S(U) = |\delta_U(S)|$.
2. **Full independence on minimal transducers:** For every integer $n \ge 2$ and every pair $(r, \kappa) \in \{1, \dots, n\}^2$, there exists a minimal complete deterministic sequential transducer $T_{n, r, \kappa}$ on $n$ states over binary input alphabet $\Sigma = \{0, 1\}$ and binary output alphabet $\Gamma = \{\texttt{0}, \texttt{1}\}$, and a word $U \in \Sigma^+$ (in fact $|U| = 1$), such that
   $$r_Q(U) = r \quad \text{and} \quad \kappa_Q(U) = \kappa.$$

### Proof
Part 1 is immediate from the equality $\omega_{U V_i}(q) = \omega_U(q)\,\omega_{V_i}(\delta_U(q))$ and left-cancellativity of $\Gamma^*$: $\omega_{U V_i}(q)$ as a function of $q \in S$ depends on $V_i$ solely through $\omega_{V_i}|_{\delta_U(S)}$, while atomic copying of the prefix output $\omega_U(q)$ partitions $S$ by the kernel of $q \mapsto \omega_U(q)$, which has exactly $\kappa_S(U)$ classes.

For Part 2, define $T_{n, r, \kappa}$ on $Q = \{0, \dots, n-1\}$ with $\Sigma = \{0, 1\}$ and $\Gamma = \{\texttt{0}, \texttt{1}\}$ by:
- On input $0$: $\delta(q, 0) = \min(q, r - 1)$ and $\omega(q, 0) = \texttt{0}^{\min(q, \kappa - 1)}$.
- On input $1$: $\delta(q, 1) = 0$ and $\omega(q, 1) = \texttt{1}^{q + 1}$.

Set $U = 0$. The image $\delta_0(Q) = \{0, 1, \dots, r - 1\}$ has cardinality $r$, and the image $\omega_0(Q) = \{\varepsilon, \texttt{0}, \texttt{0}^2, \dots, \texttt{0}^{\kappa - 1}\}$ has cardinality $\kappa$. For any two distinct states $p \neq q$, the length-1 input $1$ separates them since $\omega(p, 1) = \texttt{1}^{p+1} \neq \texttt{1}^{q+1} = \omega(q, 1)$. Thus no two states have the same output function $\Sigma^* \to \Gamma^*$, so $T_{n, r, \kappa}$ is minimal. $\square$

### Consequence (Four-Corner Separation)
Exit-state synchronization ($r_S(U) = 1$) does **not** imply single-copy sharing of $U$'s transduced output: corner $(1, n)$ collapses every child $V_i$ to a single entry while forcing $n$ distinct atomic prefix copies of $U$. Conversely, corner $(n, 1)$ gives a single shared output span for $U$ ($\kappa_Q(U) = 1$) while offering zero rank reduction on the children $V_i$ ($r_Q(U) = n$).

---

## Law 2: Optimal LCS Head-Core Factorization and Exact Pairwise Reduction

### Statement
Let $U \in \Sigma^*$ and $\emptyset \neq S \subseteq Q$.

1. **Unique optimal shared suffix:** A factorization $\omega_U(q) = h(q) \cdot c$ with a single state-independent suffix $c \in \Gamma^*$ exists if and only if $c$ is a suffix of $c_{U, S} = \mathrm{lcs}(\{\omega_U(q) : q \in S\})$. Consequently, $c_{U, S}$ maximizes $|c|$ and uniquely minimizes the worst-case unshared head length $\max_{q \in S} |h(q)|$ to $H_S(U) = \max_{q \in S} |\omega_U(q)| - |c_{U, S}|$.
2. **Exact pairwise reduction:**
   $$H_S(U) = \max_{q_1, q_2 \in S} H_{\{q_1, q_2\}}(U).$$
3. **Synchronizing-prefix upper bound:** If $U = U_1 U_2$ where $|\delta_{U_1}(S)| = 1$ (say $\delta_{U_1}(S) = \{r_0\}$), then $\omega_{U_2}(r_0)$ is a suffix of $c_{U, S}$, and
   $$H_S(U_1 U_2) = H_S(U_1) \le \max_{q \in S} |\omega_{U_1}(q)| \le |U_1| \cdot L_{\max},$$
   completely independent of $U_2$.

### Proof
Part 1 follows directly from the definition of longest common suffix: $c$ is a common suffix of all $\omega_U(q)$ ($q \in S$) iff $c$ is a suffix of $c_{U, S}$, and $|h(q)| = |\omega_U(q)| - |c|$ is minimized uniformly across $q \in S$ when $|c|$ is maximized.

For Part 2, let $w_q := \omega_U(q)$ and pick $q_* \in S$ maximizing $|w_q|$. For any $p, q \in S$, $c_{U, S}$ is a common suffix of $w_p, w_q$, so $|\mathrm{lcs}(w_p, w_q)| \ge |c_{U, S}|$ and therefore
$$H_{\{p, q\}}(U) = \max(|w_p|, |w_q|) - |\mathrm{lcs}(w_p, w_q)| \le |w_{q_*}| - |c_{U, S}| = H_S(U).$$
Conversely, let $k := \min_{q \in S} |\mathrm{lcs}(w_{q_*}, w_q)|$, attained at some $q_0 \in S$. Every $w_q$ ($q \in S$) agrees with $w_{q_*}$ on its last $k$ symbols, so all $w_q$ share that length-$k$ suffix, giving $|c_{U, S}| \ge k$. Since $|c_{U, S}| \le |\mathrm{lcs}(w_{q_*}, w_{q_0})| = k$, we have $|c_{U, S}| = k$, and thus
$$H_{\{q_*, q_0\}}(U) = |w_{q_*}| - |\mathrm{lcs}(w_{q_*}, w_{q_0})| = |w_{q_*}| - |c_{U, S}| = H_S(U).$$

For Part 3, $\omega_{U_1 U_2}(q) = \omega_{U_1}(q) \cdot \omega_{U_2}(r_0)$ for every $q \in S$. For any finite set of strings $W$ and any string $t$, $\mathrm{lcs}(\{w t : w \in W\}) = \mathrm{lcs}(W) \cdot t$, so $c_{U_1 U_2, S} = c_{U_1, S} \cdot \omega_{U_2}(r_0)$ and $H_S(U_1 U_2) = H_S(U_1) \le \max_{q \in S} |\omega_{U_1}(q)|$. $\square$

### Strict-Gap Witness (Output Synchronization Without State Synchronization)
State synchronization is sufficient but **not** necessary for linear shared-core length on a specific word $U$. Take the minimal 2-state transducer $T_{\mathrm{out}}$ on $Q = \{0, 1\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{\texttt{0}, \texttt{1}\}$ with $\delta(q, 0) = q$, $\omega(q, 0) = \texttt{0}$, and $\delta(q, 1) = 0$, $\omega(0, 1) = \texttt{0}$, $\omega(1, 1) = \texttt{1}$. For every $m \ge 1$ and $U = 0^m$: $r_Q(U) = 2$ (no prefix of $U$ synchronizes states), yet $\kappa_Q(U) = 1$, $c_U = \texttt{0}^m$, and $H_Q(U) = 0$.

---

## Law 3: Exact Co-Synchronization Pair-Cycle Dichotomy

### Statement
Let $T = (Q, \Sigma, \Gamma, \delta, \omega)$ be a complete deterministic sequential transducer, $\emptyset \neq S \subseteq Q$, and $R_2 \subseteq Q \times Q$ the set of pairs reachable from $S \times S$ in the product automaton $A_2$. Then
$$\sup_{U \in \Sigma^*} H_S(U) = \infty$$
if and only if there exist a reachable pair $(r_1, r_2) \in R_2$ and a directed cycle $C \in \Sigma^+$ from $(r_1, r_2)$ to $(r_1, r_2)$ in $A_2$ with $|\omega(r_1, C)| + |\omega(r_2, C)| > 0$ such that at least one of the following holds:
- **(Type I — Disagreeing-Output Cycle):** $\omega(r_1, C) \neq \omega(r_2, C)$; or
- **(Type II — Non-Aligning Tail After Equal Nonempty Cycle):** $\omega(r_1, C) = \omega(r_2, C) = u \neq \varepsilon$ and there exists a suffix $Z \in \Sigma^*$ such that
  $${}^\omega u \cdot \omega(r_1, Z) \neq {}^\omega u \cdot \omega(r_2, Z)$$
  (equivalently, letting $\rho = \mathrm{prim}(u)$, $\omega(r_1, Z)\,\omega(r_2, Z)^{-1} \notin \langle \rho \rangle$ in $F(\Gamma)$).

Moreover:
1. **Exact Cycle-Deletion Invariance (Bounded Regime):** When neither Type I nor Type II occurs, for every $(q_1, q_2) \in S \times S$ and every word $U = P C Z$ whose run in $A_2$ traverses a cycle $C$ at $(r_1, r_2) = \delta_2((q_1, q_2), P)$,
   $$H_{\{q_1, q_2\}}(P C Z) = H_{\{q_1, q_2\}}(P Z).$$
2. **Exact Finite-Length Realization Bound (Bounded Regime):** When neither Type I nor Type II occurs,
   $$\sup_{U \in \Sigma^*} H_S(U) = \max_{|U| \le |R_2 \setminus \Delta_Q|} H_S(U) \le |R_2 \setminus \Delta_Q| \cdot L_{\max} \le |Q|(|Q|-1)\,L_{\max}.$$
3. **SCC Characterization and Polynomial-Time Decidability:** On each non-trivial, off-diagonal SCC $K$ of $R_2$ with arbitrary root $p_0 \in K$, spanning-tree paths $T(p) : p_0 \to p$, free-group outputs $w_i(p) = \omega_i(T(p))$, potential $\Delta(p) = w_1(p)^{-1} w_2(p)$, conjugated potential $\widetilde{\Delta}(p) = w_2(p) w_1(p)^{-1}$, and fundamental-cycle subgroup $H_0 = \langle w_1(u)\omega_1(e)w_1(v)^{-1} : e = (u \to v) \in E(K) \rangle \le F(\Gamma)$:
   - Type I is absent on $K$ iff $\Delta(u)\,\omega_2(e) = \omega_1(e)\,\Delta(v)$ for every edge $e = (u \to v)$ in $K$ AND either (a) $H_0 = \{1\}$ (silent SCC), (b) $H_0$ is non-cyclic and $\widetilde{\Delta}(p) = 1$ for all $p \in K$, or (c) $H_0 \le \langle \rho \rangle$ is nontrivial cyclic (with $\rho = \mathrm{prim}(\omega_1(C_{\mathrm{pos}})) \in \Gamma^+$ for any nonempty directed cycle $C_{\mathrm{pos}}$ at $p_0$) and $\widetilde{\Delta}(p) \in \langle \rho \rangle$ for all $p \in K$.
   - Assuming Type I is absent on a non-silent SCC $K$, Type II is an SCC invariant (testing a single representative $p_0 \in K$ suffices): in the non-cyclic case it holds iff $p_0 = (r_1, r_2)$ is distinguishable ($r_1 \not\equiv_T r_2$); in the cyclic case $H_0 \le \langle \rho \rangle$ it is decided by BFS over the finite product graph $(Q \times Q) \times (\{0, \dots, |\rho|-1\} \cup \{\perp\})$ of size $|Q|^2(|\rho|+1)$.

### Proof
By Law 2(2), $\sup_U H_S(U) = \max_{q_1, q_2 \in S} \sup_U H_{\{q_1, q_2\}}(U)$, so it suffices to consider pairs $(q_1, q_2) \in S \times S$.

**($\Leftarrow$, Sufficiency of Type I and Type II for unboundedness):**
Let $P \in \Sigma^*$ reach $(r_1, r_2)$ from $(q_1, q_2) \in S \times S$, with $x = \omega(q_1, P)$ and $y = \omega(q_2, P)$.

- *Case Type I:* Let $u = \omega(r_1, C)$ and $v = \omega(r_2, C)$ with $u \neq v$ and $|u| + |v| > 0$. Consider $U_m = P C^m$ ($m \ge 1$), giving outputs $X_m = x u^m$ and $Y_m = y v^m$.
  - If $|u| \neq |v|$, then since $|\mathrm{lcs}(X_m, Y_m)| \le \min(|X_m|, |Y_m|)$,
    $$H_{\{q_1, q_2\}}(P C^m) \ge \big||X_m| - |Y_m|\big| = \big|(|x| - |y|) + m(|u| - |v|)\big| = \Omega(m) \to \infty.$$
  - If $|u| = |v| > 0$ and $u \neq v$, then $u$ and $v$ disagree at some index $j \in \{0, \dots, |u|-1\}$ from the right end, so $X_m$ and $Y_m$ disagree within $|u|$ symbols of their right ends for every $m \ge 1$. Hence $|\mathrm{lcs}(X_m, Y_m)| < |u|$, and
    $$H_{\{q_1, q_2\}}(P C^m) \ge \max(|x|, |y|) + m|u| - (|u| - 1) = \Omega(m) \to \infty.$$

- *Case Type II:* Let $u = \omega(r_1, C) = \omega(r_2, C) \neq \varepsilon$, $\rho = \mathrm{prim}(u)$, and let $Z \in \Sigma^*$ satisfy ${}^\omega u \cdot z_1 \neq {}^\omega u \cdot z_2$ where $z_i = \omega(r_i, Z)$. Since the two left-infinite words ${}^\omega u \cdot z_1$ and ${}^\omega u \cdot z_2$ are distinct, they differ at some finite distance $d \ge 1$ from the right end. For all $m$ sufficiently large that $m|u| + \min(|z_1|, |z_2|) \ge d$, the finite words $X_m = x u^m z_1$ and $Y_m = y u^m z_2$ agree with ${}^\omega u \cdot z_1$ and ${}^\omega u \cdot z_2$ on their last $d$ symbols, hence also disagree at distance $d$ from the right end. Therefore $|\mathrm{lcs}(X_m, Y_m)| < d$ for all sufficiently large $m$, so
  $$H_{\{q_1, q_2\}}(P C^m Z) \ge m|u| - (d - 1) = \Omega(m) \to \infty.$$

Note also the free-group equivalence for ${}^\omega u \cdot z_1 = {}^\omega u \cdot z_2$: write $z_1 = w_1 s$ and $z_2 = w_2 s$ where $s = \mathrm{lcs}(z_1, z_2)$ (so $w_1, w_2$ do not share a last letter). Then ${}^\omega \rho \cdot z_1 = {}^\omega \rho \cdot z_2$ iff one of $w_1, w_2$ is $\varepsilon$ and the other is a power $\rho^k$ ($k \ge 0$). In $F(\Gamma)$, $z_1 z_2^{-1} = w_1 w_2^{-1}$ is already freely reduced; since $\rho^k$ ($k > 0$) has only positive letters and $\rho^{-k}$ only negative letters, $w_1 w_2^{-1} \in \langle \rho \rangle$ iff either $w_2 = \varepsilon, w_1 = \rho^k$ or $w_1 = \varepsilon, w_2 = \rho^k$.

**($\Rightarrow$, Exact Cycle-Deletion Invariance and Finite-Length Bound):**
Suppose neither Type I nor Type II holds for $(T, S)$. Let $(q_1, q_2) \in S \times S$ and $U = P C Z$ where $\delta_2((q_1, q_2), P) = (r_1, r_2) = \delta_2((r_1, r_2), C)$. Set $x = \omega(q_1, P)$, $y = \omega(q_2, P)$, $z_i = \omega(r_i, Z)$.
- If $C$ is silent ($\omega(r_1, C) = \omega(r_2, C) = \varepsilon$), then $\omega(q_i, PCZ) = \omega(q_i, PZ)$ for $i = 1, 2$, so $H_{\{q_1, q_2\}}(PCZ) = H_{\{q_1, q_2\}}(PZ)$.
- If $C$ is non-silent, absence of Type I forces $\omega(r_1, C) = \omega(r_2, C) = u = \rho^t$ ($\rho = \mathrm{prim}(u), t \ge 1$). Absence of Type II forces $z_1 z_2^{-1} \in \langle \rho \rangle$, so without loss of generality (swapping $1 \leftrightarrow 2$ if needed) $z_1 = \rho^k z_2$ for some $k \ge 0$. Since $\rho^t$ and $\rho^k$ commute, $u z_1 = \rho^t \rho^k z_2 = \rho^k u z_2$. Therefore
  $$\omega(q_1, PCZ) = (x \rho^k)(u z_2), \qquad \omega(q_2, PCZ) = y (u z_2),$$
  while
  $$\omega(q_1, PZ) = (x \rho^k) z_2, \qquad \omega(q_2, PZ) = y z_2.$$
  By right-invariance of $H$ ($H(AW, BW) = H(A, B)$ for all $A, B, W \in \Gamma^*$),
  $$H_{\{q_1, q_2\}}(PCZ) = H(x \rho^k, y) = H_{\{q_1, q_2\}}(PZ).$$

This proves (1). For (2), take any word $U \in \Sigma^*$ and pair $(q_1, q_2) \in S \times S$. If the run of $U$ in $A_2$ enters the diagonal $\Delta_Q$ at some prefix $U'$, all subsequent transitions emit identical outputs on both tracks, so by right-invariance $H_{\{q_1, q_2\}}(U) = H_{\{q_1, q_2\}}(U')$. Truncating at the first diagonal entry (if any) leaves a prefix whose strictly preceding vertices all lie in $R_2 \setminus \Delta_Q$. Repeatedly deleting cycles using (1) preserves $H_{\{q_1, q_2\}}$ identically until no vertex in $R_2 \setminus \Delta_Q$ repeats, yielding a word $U_0$ of length $|U_0| \le |R_2 \setminus \Delta_Q|$ with $H_{\{q_1, q_2\}}(U_0) = H_{\{q_1, q_2\}}(U)$. Since each transition emits at most $L_{\max}$ symbols, $H_S(U_0) \le |U_0| \cdot L_{\max} \le |R_2 \setminus \Delta_Q| \cdot L_{\max}$.

**Proof of (3) (SCC Characterization and Decision Procedure):**
Let $K$ be a non-trivial off-diagonal SCC of $R_2$ with root $p_0 \in K$.
- *Type I:* Suppose every directed cycle $D$ at every $p \in K$ satisfies $\omega_1(D) = \omega_2(D)$. For any $p \in K$, any two paths $P, P' : p_0 \to p$, and any return path $Q : p \to p_0$ in $K$, both $PQ$ and $P'Q$ are cycles at $p_0$, giving $\omega_1(P)\omega_1(Q) = \omega_2(P)\omega_2(Q)$ and $\omega_1(P')\omega_1(Q) = \omega_2(P')\omega_2(Q)$; thus $\omega_1(P)^{-1}\omega_2(P) = \omega_1(Q)\omega_2(Q)^{-1} = \omega_1(P')^{-1}\omega_2(P')$, so $\Delta(p) := w_1(p)^{-1} w_2(p)$ satisfies $\Delta(u)\omega_2(e) = \omega_1(e)\Delta(v)$ on every edge $e = (u \to v)$ in $K$. For any directed cycle $C$ at $p_0$, both $Q T(p)$ and $Q C T(p)$ are directed cycles at $p$. Using $\omega_2(Q) = \Delta(p)^{-1} \omega_1(Q)$ and $\omega_2(T(p)) = \omega_1(T(p))\Delta(p)$, equality $\omega_1 = \omega_2$ on $Q T(p)$ and $Q C T(p)$ forces $\Delta(p)$ to commute with both $\omega_1(Q)\omega_1(T(p))$ and $\omega_1(Q)\omega_1(C)\omega_1(T(p))$, hence with their quotient $\omega_1(T(p))^{-1}\omega_1(C)\omega_1(T(p))$; conjugating by $w_1(p) = \omega_1(T(p))$ shows $\widetilde{\Delta}(p) = w_1(p)\Delta(p)w_1(p)^{-1} = w_2(p)w_1(p)^{-1}$ commutes with $\omega_1(C)$. For every edge $e = (u \to v)$ in $K$ and return path $Q_v : v \to p_0$, the fundamental cycle output $f_e = w_1(u)\omega_1(e)w_1(v)^{-1}$ equals $\omega_1(T(u) e Q_v)\,\omega_1(T(v) Q_v)^{-1}$, so $H_0$ is generated by directed-cycle outputs at $p_0$, and $\widetilde{\Delta}(p)$ lies in the centralizer $C_{F(\Gamma)}(H_0)$. In a free group, the centralizer of a non-cyclic subgroup is $\{1\}$ (case b), while the centralizer of a nontrivial cyclic subgroup containing a positive word $u = \omega_1(C_{\mathrm{pos}}) \in \Gamma^+$ is $\langle \rho \rangle$ where $\rho = \mathrm{prim}(u) \in \Gamma^+$ (case c; note $\rho$ is cyclically reduced as a positive word, hence primitive in $F(\Gamma)$). Conversely, if $\Delta$ is consistent across $E(K)$, then $\omega_1(D) = \Delta(p)\omega_2(D)\Delta(p)^{-1}$ for every directed cycle $D$ at $p \in K$, and conjugating by $w_1(p)$ gives $w_1(p)\omega_1(D)w_1(p)^{-1} \in H_0$; if $\widetilde{\Delta}(p) \in C_{F(\Gamma)}(H_0)$ (cases a, b, c), then $\widetilde{\Delta}(p)$ commutes with $w_1(p)\omega_1(D)w_1(p)^{-1}$, so $\Delta(p)$ commutes with $\omega_1(D)$ and therefore $\omega_1(D) = \omega_2(D)$.
- *Type II:* Assume Type I is absent on a non-silent SCC $K$. For any $p \in K$, path $P : p_0 \to p$ in $K$, and suffix $Z \in \Sigma^*$, $\omega_2(P) = \omega_1(P)\Delta(p)$, so
  $$\omega_1(PZ)\,\omega_2(PZ)^{-1} = \big(w_1(p)\,\omega_1(Z)\omega_2(Z)^{-1}\,w_1(p)^{-1}\big)\,\widetilde{\Delta}(p)^{-1}.$$
  If $H_0$ is non-cyclic, $\widetilde{\Delta}(p) = 1$, and no $z_1 \neq z_2$ can satisfy $z_1 z_2^{-1} \in \langle \rho_1 \rangle \cap \langle \rho_2 \rangle = \{1\}$ for two non-commuting cycle roots $\rho_1, \rho_2$; hence Type II fails at $p_0$ iff $p_0 = (r_1, r_2)$ has $\omega(r_1, Z) = \omega(r_2, Z)$ for all $Z \in \Sigma^*$ ($r_1 \equiv_T r_2$). If $H_0 \le \langle \rho \rangle$, then $\widetilde{\Delta}(p) \in \langle \rho \rangle$ and $w_1(p)\rho_p w_1(p)^{-1} = \rho$ (where $\rho_p$ is the cycle root at $p$), so $\omega_1(PZ)\omega_2(PZ)^{-1} \in \langle \rho \rangle \iff \omega_1(Z)\omega_2(Z)^{-1} \in \langle \rho_p \rangle$; thus testing $p_0$ alone suffices. Finally, inductively along $Z \mapsto Z a$ with $\omega_1(Z) = \rho^{k(Z)} \omega_2(Z)$ and edge outputs $x_1, x_2$:
  $$\omega_1(Za)\omega_2(Za)^{-1} = \rho^{k(Z)}\,\big[\omega_2(Z)\,(x_1 x_2^{-1})\,\omega_2(Z)^{-1}\big] \in \langle \rho \rangle \iff \omega_2(Z)(x_1 x_2^{-1})\omega_2(Z)^{-1} \in \langle \rho \rangle.$$
  - If $\omega_2(Z)$ is a prefix of $\rho^\omega$ with phase $\varphi = |\omega_2(Z)| \bmod |\rho|$ (writing $\omega_2(Z) = \rho^q r_\varphi$, $r_\varphi$ the length-$\varphi$ prefix of $\rho$), then $\omega_2(Z)(x_1 x_2^{-1})\omega_2(Z)^{-1} \in \langle \rho \rangle \iff x_1 x_2^{-1} \in \langle r_\varphi^{-1}\rho r_\varphi \rangle = \langle \mathrm{rot}_\varphi(\rho) \rangle$. When this holds, $\omega_2(Za)$ remains a prefix of $\rho^\omega$ iff $x_2$ is a prefix of $\mathrm{rot}_\varphi(\rho)^\omega$ (equivalently $x_1$ is, since left-multiplying by $\mathrm{rot}_\varphi(\rho)^k$ preserves periodicity), updating $\varphi' = (\varphi + |x_2|) \bmod |\rho|$; otherwise $\omega_2(Za)$ breaks $\rho^\omega$ and transitions to $\perp$.
  - Once $\omega_2(Z)$ is not a prefix of $\rho^\omega$ (mode $\perp$), $\omega_2(Z) x_1 = \rho^m \omega_2(Z) x_2$ with $m \neq 0$ would force $\omega_2(Z)$ to be a prefix of $\rho^{|m|}\omega_2(Z)$ and hence of $\rho^\omega$, a contradiction; thus $m = 0$, i.e. $x_1 = x_2$, is necessary and sufficient on every subsequent step.
  This finite transition system on $(Q \times Q) \times (\{0, \dots, |\rho|-1\} \cup \{\perp\})$ decides Type II exactly. $\square$

### Sharpness and Subtle Witnesses (Verified in `checker.py`)
- **Simple cycles at $p_0$ do not suffice for Type I:** The 4-state transducer $T_{\mathrm{rot}}$ with $(0, 1) \xrightarrow{a} (2, 3)$ emitting $(\texttt{0}, \texttt{01})$ and $(2, 3) \xrightarrow{b} (0, 1)$ emitting $(\texttt{10}, \texttt{0})$ satisfies $\omega(0, ab) = \texttt{010} = \omega(1, ab)$ at $p_0 = (0, 1)$, yet the rotated cycle $ba$ at $(2, 3)$ emits $\texttt{100} \neq \texttt{001}$, giving $H_{\{0,1\}}(a (ba)^m) = 3m + 2 \to \infty$. The conjugated-potential check $\widetilde{\Delta}(2, 3) \notin \langle \texttt{010} \rangle$ catches it immediately.
- **Ordered pairs $|R_2 \setminus \Delta_Q|$ (not unordered pairs) are needed for the length bound:** On $Q = \{0, 1\}$ with $a$ swapping $0 \leftrightarrow 1$ ($\omega(0, a) = \texttt{00}$, $\omega(1, a) = \texttt{0}$) and $b$ resetting to $0$ ($\omega(q, b) = \texttt{1}$), $T$ is bounded ($\sup_U H_Q(U) = 1$, since $a^2$ emits $\texttt{000}$ on both states), $|R_2 \setminus \Delta_Q| = 2$ while unordered off-diagonal pairs $= 1$, and $H = 1$ is only achieved at length $1$ (not length $0$).

---

## Law 4: Prepend Monotonicity vs. Head Growth and Restricted-$S$ Collapse

### Statement
Let $U, P \in \Sigma^*$ and $\emptyset \neq S \subseteq Q$.

1. **Unconditional core survival ($S = Q$):** Because $\delta_P(Q) \subseteq Q$, every string $\omega_{PU}(q) = \omega_P(q)\,\omega_U(\delta_P(q))$ ends with $c_{U, Q}$. Thus $c_{U, Q}$ is always a suffix of $c_{PU, Q}$ (so $|c_{PU, Q}| \ge |c_{U, Q}|$). More generally, for any $S \subseteq Q$ satisfying $\delta_P(S) \subseteq S$, $c_{U, S}$ is a suffix of $c_{PU, S}$.
2. **Prepend head-growth obstruction:** Even for $S = Q$ and a synchronizing $U$ ($r_Q(U) = 1$), prepending a non-synchronizing $P$ can strictly increase $H_Q$: $H_Q(PU) \le H_Q(U) + \max_{q \in Q} |\omega_P(q)|$, and strict increase $H_Q(PU) > H_Q(U)$ occurs on a minimal 2-state transducer. (Conversely, if $|\delta_P(Q)| = 1$, then $c_{PU, Q} = c_{P, Q} \cdot \omega_U(q_0)$ and $H_Q(PU) = H_Q(P)$.)
3. **Restricted-$S$ prepend collapse:** If $S \subsetneq Q$ and $\delta_P(S) \not\subseteq S$, $c_{U, S}$ need not survive as a suffix of $c_{PU, S}$; a single prepended letter can collapse $|c_{U, S}|$ from $\Theta(|U|)$ to $0$.

### Proof and Minimal Witnesses
For (1), $\omega_{PU}(q) = \omega_P(q)\,h_{U, Q}(\delta_P(q))\,c_{U, Q}$ for every $q \in Q$, so $c_{U, Q}$ is a common suffix of $\{\omega_{PU}(q) : q \in Q\}$, hence a suffix of $c_{PU, Q}$ by Law 2(1). The same holds whenever $\delta_P(S) \subseteq S$.

For (2), let $Q = \{0, 1\}$, $\delta(q, 0) = q$ with $\omega(0, 0) = \texttt{0}$, $\omega(1, 0) = \texttt{1}$, and $\delta(q, 1) = 0$ with $\omega(0, 1) = \texttt{a}$, $\omega(1, 1) = \texttt{ba}$. For $U = 1$: $c_{U, Q} = \texttt{a}$, $H_Q(U) = 1$. For $P = 0$: $\omega(0, 01) = \texttt{0a}$ and $\omega(1, 01) = \texttt{1ba}$, so $c_{PU, Q} = \texttt{a}$ (survives) while $H_Q(PU) = 2 > 1 = H_Q(U)$.

For (3), in $\mathrm{RLE1}(q)$ ($q \ge 2$) on the non-escape state set $S_{\mathrm{lit}} = Q \setminus \{P(c) : c \in \Sigma\}$, for every $m \ge 1$ the word $U_m = 0^{5m} 1$ satisfies $\omega(q, U_m) = \texttt{0}^{4m}\texttt{1}$ for all $q \in S_{\mathrm{lit}}$, so $c_{U_m, S_{\mathrm{lit}}} = \texttt{0}^{4m}\texttt{1}$ (length $4m+1$) and $H_{S_{\mathrm{lit}}}(U_m) = 0$. Prepending a single letter $P = 0$ sends $(0, 3) \in S_{\mathrm{lit}}$ to $P(0) \notin S_{\mathrm{lit}}$, yielding $\omega(S, 0 U_m) = \texttt{0}^{4m+1}\texttt{1}$ versus $\omega((0, 3), 0 U_m) = \texttt{0}^{4m+2}$; thus $c_{0 U_m, S_{\mathrm{lit}}} = \varepsilon$ and $H_{S_{\mathrm{lit}}}(0 U_m) = 4m + 2$. $\square$

---

## Law 5: Interior-Core Nesting Obstruction (When a Shared Rule Becomes a Child of Another)

### Statement
Consider a shared-prefix rule $P_1 = \langle U; V_1, \dots, V_k \rangle$ producing children $W_i = U \cdot V_i$ whose prefix $U$ is factored as $\omega_U(q) = h_{U, S}(q) \cdot c_{U, S}$.

1. **Synchronizing closure ($r_S(U) = 1$):** If $\delta_U(S) = \{r_0\}$, then for every child $V_i$, $\omega_{U V_i}(q) = h_{U, S}(q) \cdot (c_{U, S} \cdot \omega_{V_i}(r_0))$, so suffix-only head-core factorization is **closed**: $c_{U, S} \cdot \omega_{V_i}(r_0)$ is a suffix of $c_{U V_i, S}$ and $H_S(U V_i) = H_S(U)$. Furthermore, if $W_i$ becomes a **winner** of a subsequent phase $P_2 = \langle W_i; Z_1, \dots, Z_m \rangle$, $P_2$ inherits $r_S(W_i) = 1$ and $H_S(W_i) = H_S(U)$; if $W_i$ becomes a **loser** of $P_2 = \langle U_2; \dots, W_i, \dots \rangle$, then $U_2$ enters $W_i$ on $R_S(U_2) = \delta_{U_2}(S)$, and if $r_S(U_2) = 1$ (exit $r_2$), $W_i$ contributes a single state-independent span $\omega_{W_i}(r_2) = h_{U, S}(r_2) \cdot c_{U, S} \cdot \omega_{V_i}(r_0)$ reusing $c_{U, S}$.
2. **Non-synchronizing interior-core obstruction ($r_S(U) > 1$):** Suffix-only $(h, c)$ representations are **not** closed under appending non-constant children $V_i$: in $\omega_{U V_i}(q) = h_{U, S}(q) \cdot c_{U, S} \cdot \omega_{V_i}(\delta_U(q))$, the shared core $c_{U, S}$ becomes an **interior shared factor** sandwiched between $h_{U, S}(q)$ and the state-dependent tail $\omega_{V_i}(\delta_U(q))$. Collapsing $W_i$ back into a single suffix-only pair $(h_{W_i}, c_{W_i})$ can destroy the entire $\Theta(|U|)$ shared core.

### Proof and Minimal Witness
Part 1 follows directly from Law 2(3). For Part 2, take the minimal 2-state transducer $T_{\mathrm{out}}$ from Law 2 ($U = 0^m$, $V = 1$). On $U = 0^m$, $c_{U, Q} = \texttt{0}^m$ and $H_Q(U) = 0$ (100% shared). On $W = U \cdot V = 0^m 1$, $\omega(0, W) = \texttt{0}^m \texttt{0}$ and $\omega(1, W) = \texttt{0}^m \texttt{1}$, so $c_{W, Q} = \varepsilon$ and $H_Q(W) = m + 1$: suffix-only factorization loses all $m$ shared bytes of $c_U$, whereas the factored 3-part span $[h_U(q)] \cdot [c_U] \cdot [\omega_V(\delta_U(q))]$ keeps all $m$ bytes of $c_U$ shared across both entering states with $O(1)$ unshared boundary bytes (`0` vs `1`). $\square$

---

## Law 6: Instantiation on the Pinned $\mathrm{RLE1}(q)$ Byte-Output Transducer

### Statement
Let $\mathrm{RLE1}(q)$ ($q \ge 2$) be the $4q+1$-state deterministic sequential transducer on $\Sigma = \Gamma = \{0, \dots, q-1\}$ with states $S$, $(c, 1..3)$, and $P(c)$ pinned in `mibz2-rle1-pilot` (`a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`).

1. **Exact minimum synchronizing length $= 3$:** No word of length $1$ or $2$ synchronizes $\mathrm{RLE1}(q)$, while $U = (0, 1, 0)$ (and any $xyz$ with $x \neq y$) synchronizes all $4q+1$ states to $(0, 1)$ with $r_Q(010) = 1$, $\kappa_Q(010) = 3$ (outputs $\texttt{010}, \texttt{000}, \texttt{10}$), $c_{010} = \texttt{0}$, and $H_Q(010) = 2$. Hence for every continuation $W \in \Sigma^*$, $H_Q(010 \cdot W) \le 2$ and $|c_{010 \cdot W}| \ge 1 + |\omega((0, 1), W)|$.
2. **Linear-in-$q$ multiplicity at rank $1$:** For every $q \ge 3$, $U = (2, 0, 0, 1)$ synchronizes all $4q+1$ states to $(1, 1)$ ($r_Q(U) = 1$), yet attains $\kappa_Q(U) = q + 2$ distinct atomic outputs ($\texttt{2001}$, $\texttt{201}$, and $c^2 \texttt{001}$ for each $c \in \{0, \dots, q-1\}$), while head-core factorization extracts $c_U = \texttt{01}$ with $H_Q(U) = 3$ independent of $q$.
3. **Unbounded unshared head via both Type I and Type II:** For every $q \ge 2$, $\sup_{U \in \Sigma^*} H_Q(U) = \infty$ (and likewise $\sup_{U \in \Sigma^*} H_{S_{\mathrm{lit}}}(U) = \infty$):
   - *Type I equal-length witness:* At pair $(S, P(1))$, the length-9 word $B = 0^4 1^5$ swaps $S \leftrightarrow P(1)$ with $\omega(S, B) = \texttt{000001111}$ (length $9$) and $\omega(P(1), B) = \texttt{00011111}$ (length $8$). Hence $C = B^2$ (length $18$) is a cycle at $(S, P(1))$ emitting two **equal-length, distinct** length-17 strings $\texttt{00000111100011111} \neq \texttt{00011111000001111}$, giving $H_Q(C^m) = \Omega(m)$.
   - *Type II monochromatic-break witness:* At pair $(S, P(0))$, the cycle $0^5$ emits the **identical** string $\texttt{0000}$ from both $S$ and $P(0)$, while the single-byte tail $Z = 1$ emits $\texttt{1}$ from $S$ and $\texttt{0}$ from $P(0)$, violating ${}^\omega \texttt{0} \cdot \texttt{1} = {}^\omega \texttt{0} \cdot \texttt{0}$. Thus $U_m = 0^{5m} 1$ has $c_{U_m, Q} = \varepsilon$ and $H_Q(U_m) = 4m + 1$.

### Proof
For (1), on any length-1 word $x$, $\delta(S, x) = (x, 1) \neq S = \delta(P(x), x)$, so $r_Q(x) \ge 2$. On any length-2 word $xy$: if $x = y$, then $\delta(S, xx) = (x, 2) \neq (x, 3) = \delta((x, 1), xx)$; if $x \neq y$, then $\delta(S, xy) = (y, 1)$ whereas $\delta((x, 3), xy) = \delta(P(x), y) = S \neq (y, 1)$, so $r_Q(xy) \ge 2$. On $(0, 1, 0)$: every state outside $\{(0, 3)\} \cup \{P(c)\}$ runs $\xrightarrow{0} (0, k) \xrightarrow{1} (1, 1) \xrightarrow{0} (0, 1)$ emitting $\texttt{010}$; state $(0, 3)$ runs $\xrightarrow{0} P(0) \xrightarrow{1} S \xrightarrow{0} (0, 1)$ emitting $\texttt{000}$; each $P(c)$ runs $\xrightarrow{0} S \xrightarrow{1} (1, 1) \xrightarrow{0} (0, 1)$ emitting $\texttt{10}$ (since count $0$ emits $\varepsilon$). All $4q+1$ states exit at $(0, 1)$, giving $r_Q = 1$, $\kappa_Q = 3$, $c_{010} = \texttt{0}$, $H_Q = 2$.

For (2) ($q \ge 3$), on $U = (2, 0, 0, 1)$: each $P(c)$ emits $c^2$ on $2$ to $S$, then $\texttt{001}$ to $(1, 1)$ ($q$ distinct strings $c^2 \texttt{001}$ of length $5$); $(2, 3)$ runs $\xrightarrow{2} P(2) \xrightarrow{0} S \xrightarrow{0} (0, 1) \xrightarrow{1} (1, 1)$ emitting $\texttt{201}$ (length $3$); all remaining states emit $\texttt{2001}$ (length $4$) and exit at $(1, 1)$. All $q + 2$ outputs are distinct (differing in length or first two symbols), their longest common suffix is $\texttt{01}$, and $H_Q = 5 - 2 = 3$.

For (3), direct transition tracing verifies $\delta(S, 0^4 1^5) = P(1)$ ($\omega = \texttt{0}^5 \texttt{1}^4$), $\delta(P(1), 0^4 1^5) = S$ ($\omega = \texttt{0}^3 \texttt{1}^5$), $\delta(S, 0^5) = S$ and $\delta(P(0), 0^5) = P(0)$ (both emitting $\texttt{0}^4$), and $\omega(S, 1) = \texttt{1} \neq \texttt{0} = \omega(P(0), 1)$, so Law 3 applies directly. $\square$
