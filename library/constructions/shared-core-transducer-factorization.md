# Shared-Core Transducer Factorization and Co-Synchronization Decision Construction

- **id:** `shared-core-transducer-factorization`
- **kind:** `construction`
- **notation:** As in `library/laws/shared-prefix-output-core-factorization.md`: $T = (Q, \Sigma, \Gamma, \delta, \omega)$, $S \subseteq Q$, $r_S(U) = |\delta_U(S)|$, $\kappa_S(U) = |\{\omega_U(q) : q \in S\}|$, $c_{U, S} = \mathrm{lcs}(\{\omega_U(q) : q \in S\})$, $H_S(U) = \max_{q \in S} |\omega_U(q)| - |c_{U, S}|$, product automaton $A_2 = (Q \times Q, \Sigma, \delta_2)$, and free group $F(\Gamma)$.
- **standing:** `proved` (constructions proved exact in `library/laws/shared-prefix-output-core-factorization.md` and implemented/verified in `library/realisations/shared-core-transducer-checker/checker.py`).
- **statement:** Four operative constructions for word-valued ($\Gamma^*$) shared-prefix transducer evaluation:
  1. **Factored 3-Part Shared-Core Representation** for a shared-prefix rule $P = \langle U; V_1, \dots, V_k \rangle$ and its nested composition, preserving linear shared-core reuse even when $r_S(U) > 1$.
  2. **Exact Polynomial-Time Co-Synchronization Decision Algorithm** deciding $\sup_{U \in \Sigma^*} H_S(U) < \infty$ with constructive Type I / Type II witness extraction or exact finite witness length bound $|R_2 \setminus \Delta_Q|$.
  3. **Canonical Minimal Binary $(r, \kappa)$ Transducer Family** realizing every pair $(r, \kappa) \in \{1, \dots, n\}^2$ on $n$ states.
  4. **Explicit $\mathrm{RLE1}(q)$ Shared-Core Decomposition** for synchronizing prefixes ($010$, $(2, 0, 0, 1)$) versus monochromatic-break obstructions ($0^{5m}1$, $(0^4 1^5)^2$).
- **hypotheses:** $T$ is a complete deterministic sequential transducer with finite $Q, \Sigma, \Gamma$ and output monoid $\Gamma^*$.
- **sources:**
  - `mibz2-rle1-pilot` (`sources/registry.tsv`): `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`.
  - Motivating provenance: `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`.
- **dependencies:** `library/laws/shared-prefix-output-core-factorization.md`, `library/realisations/shared-core-transducer-checker/checker.py`.

---

## Construction 1: Factored 3-Part Shared-Core Representation for $U \cdot V_i$

When storing the transduced output of a shared-prefix family $W_i = U \cdot V_i$ ($i = 1, \dots, k$) entered from $S \subseteq Q$:

1. **Prefix record (stored once per phase $P = \langle U; V_1, \dots, V_k \rangle$):**
   - Compute $\omega_U(q)$ and $\delta_U(q)$ for $q \in S$, and extract $c_{U, S} = \mathrm{lcs}(\{\omega_U(q) : q \in S\})$ and $h_{U, S}(q)$ with $\omega_U(q) = h_{U, S}(q) \cdot c_{U, S}$.
   - Store:
     - one single shared-core span `core_U` $= c_{U, S}$ (written once in the output buffer, copied by all children and all entering states);
     - the head table $\{ q \mapsto (h_{U, S}(q), \delta_U(q)) : q \in S \}$ (at most $\kappa_S(U)$ distinct head strings, each of length $\le H_S(U)$).
2. **Child record (stored once per child $i \in \{1, \dots, k\}$):**
   - Let $R_S(U) = \delta_U(S)$ (size $r_S(U) \le |S|$).
   - Store only the restricted suffix map $\{ r \mapsto (\delta_{V_i}(r), \omega_{V_i}(r)) : r \in R_S(U) \}$ (with $\omega_{V_i}(r)$ represented as a span reference or recursively factored record).
3. **Evaluation and Nesting Composition (Avoiding Interior-Core Collapse):**
   - Evaluating $W_i = U \cdot V_i$ from $q \in S$ emits the 3-part concatenation
     $$[h_{U, S}(q)] \;\cdot\; [\mathrm{core}_U] \;\cdot\; [\omega_{V_i}(\delta_U(q))].$$
   - **Prepend $P' \cdot U$:** If $S = Q$ (or $\delta_{P'}(S) \subseteq S$), `core_U` remains a valid suffix of $c_{P' U, S}$ (Law 4(1)). If $|\delta_{P'}(S)| = 1$ (say $\{q_0\}$), the entire output $h_{U, S}(q_0) \cdot \mathrm{core}_U$ is fixed and merges directly into the shared core.
   - **Child of another phase $P_2 = \langle U_2; \dots, W_i, \dots \rangle$:**
     - If $r_S(U) = 1$ ($\delta_U(S) = \{r_0\}$), $\omega_{V_i}(r_0)$ is state-independent, so `core_U` $\cdot\; \omega_{V_i}(r_0)$ remains a suffix core and suffix-only $(h, c)$ form is preserved with $H_S(W_i) = H_S(U)$.
     - If $r_S(U) > 1$, **do not** flatten $W_i$ back into a single suffix-only pair $(h_{W_i}, c_{W_i})$: by Law 5(2) that can erase all $|c_{U, S}|$ shared bytes. Keeping the 3-part factored span reference preserves `core_U` as an interior shared span shared across all entering states in $R_S(U_2)$ while incurring only $O(1)$ per-part dispatch.

---

## Construction 2: Polynomial-Time Co-Synchronization Decision Procedure

Given $(T, S)$, decide whether $\sup_{U \in \Sigma^*} H_S(U) < \infty$ and return either a verified unbounded witness $(P, C, Z)$ (with $H_S(P C^m Z) = \Omega(m)$) or the exact finite length bound $|R_2 \setminus \Delta_Q|$:

1. **Reachable product graph:** BFS from $S \times S$ in $A_2 = (Q \times Q, \Sigma, \delta_2)$ to compute $R_2$, recording for each $p \in R_2$ a shortest prefix $(p_{\mathrm{start}}, P)$ reaching $p$ from $S \times S$. Compute strongly connected components (Tarjan) of $R_2$.
2. **Per-SCC Type I test (free-group potential):** For each non-trivial off-diagonal SCC $K$ with arbitrary root $p_0 \in K$:
   - Build a BFS spanning tree $T_K$ rooted at $p_0$, computing $w_1(p), w_2(p) \in F(\Gamma)$ and $\Delta(p) = w_1(p)^{-1} w_2(p)$ for all $p \in K$.
   - Verify $\Delta(u)\,\omega_2(e) = \omega_1(e)\,\Delta(v)$ in $F(\Gamma)$ on every edge $e = (u \to v)$ inside $K$. Any failure immediately yields a Type I witness cycle at $p_0$ from $\{T_K(u)\,a\,Q_v,\; T_K(v)\,Q_v\}$ (where $Q_v : v \to p_0$ is a return path in $K$).
   - If every edge inside $K$ has $\omega_1(e) = \varepsilon$, then $K$ is silent (by potential consistency $\omega_2(C) = \varepsilon$ on all cycles too); skip $K$.
   - Otherwise pick an edge $e_0 = (u_0 \xrightarrow{a_0} v_0)$ in $K$ with $\omega_1(e_0) \neq \varepsilon$, form the positive directed cycle $C_{\mathrm{pos}} = T_K(u_0)\,a_0\,Q_{v_0}$ at $p_0$, and compute the primitive root $\rho = \mathrm{prim}(\omega_1(C_{\mathrm{pos}})) \in \Gamma^+$.
   - For every edge $e = (u \to v)$ in $K$, test whether the fundamental cycle element $f_e = w_1(u)\omega_1(e)w_1(v)^{-1} \in F(\Gamma)$ commutes with $\rho$. If all commute, $H_0 \le \langle \rho \rangle$ is cyclic; otherwise extract a directed cycle $C_{\mathrm{nc}}$ at $p_0$ not commuting with $\rho$ (guaranteed to be one of $T_K(u) a Q_v$ or $T_K(v) Q_v$).
   - For every $p \in K$, compute $\widetilde{\Delta}(p) = w_2(p) w_1(p)^{-1}$ and test $\widetilde{\Delta}(p) = 1$ (if non-cyclic) or $\widetilde{\Delta}(p)\,\rho = \rho\,\widetilde{\Delta}(p)$ (if cyclic). Any failure yields a Type I witness cycle at $p$ among $\{Q_p T_K(p),\; Q_p C_{\mathrm{pos}} T_K(p),\; Q_p C_{\mathrm{nc}} T_K(p)\}$.
3. **Per-SCC Type II test (from single representative $p_0 \in K$):**
   - If $H_0$ is non-cyclic: run BFS in $A_2$ from $p_0$ to find a shortest word $Z$ with $\omega_1(p_0, Z) \neq \omega_2(p_0, Z)$. If found, at least one of $(C_{\mathrm{pos}}, Z)$ and $(C_{\mathrm{nc}}, Z)$ is a Type II witness.
   - If $H_0 \le \langle \rho \rangle$ ($L = |\rho|$): run BFS from $(p_0, 0)$ over $(Q \times Q) \times (\{0, \dots, L-1\} \cup \{\perp\})$.
     - From $(s, \perp)$ on $a$: fail (Type II witness $(P, C_{\mathrm{pos}}, Z a)$) if $\omega_1(s, a) \neq \omega_2(s, a)$; else transition to $(\delta_2(s, a), \perp)$.
     - From $(s, \varphi)$ on $a$: let $\rho_\varphi = \mathrm{rot}_\varphi(\rho)$, $x_i = \omega_i(s, a)$. Fail (Type II witness) unless $x_1 = \rho_\varphi^k x_2$ or $x_2 = \rho_\varphi^k x_1$ for some $k \ge 0$. Otherwise, if $x_2$ is a prefix of $\rho_\varphi^\omega$, transition to $(\delta_2(s, a), (\varphi + |x_2|) \bmod L)$; else transition to $(\delta_2(s, a), \perp)$.
4. **Termination:** If all non-trivial off-diagonal SCCs pass Steps 2 and 3, return `bounded = True` with exact length bound $|R_2 \setminus \Delta_Q|$: $\sup_U H_S(U) = \max_{|U| \le |R_2 \setminus \Delta_Q|} H_S(U)$.

**Complexity:** $O(|Q|^2 |\Sigma|)$ graph reachability and Tarjan SCCs; $O(|K|\,|\Sigma|\,|K| L_{\max})$ free-group potential and commutation checks per SCC; $O(|Q|^2 |\Sigma| (|K| L_{\max} + 1))$ states for cyclic-phase BFS per cyclic SCC. All steps are deterministic and polynomial in $|Q|, |\Sigma|, L_{\max}$.

---

## Construction 3: Minimal Binary $(r, \kappa)$ Transducer Family

For any $n \ge 2$ and $1 \le r, \kappa \le n$:
- $Q = \{0, \dots, n-1\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{\texttt{0}, \texttt{1}\}$;
- $\delta(q, 0) = \min(q, r-1)$, $\omega(q, 0) = \texttt{0}^{\min(q, \kappa-1)}$;
- $\delta(q, 1) = 0$, $\omega(q, 1) = \texttt{1}^{q+1}$.

Every pair of states is separated by the length-1 word $1$, and $U = 0$ achieves $r_Q(0) = r$, $\kappa_Q(0) = \kappa$.

---

## Construction 4: Operative Summary for $\mathrm{RLE1}(q)$ ($q \ge 2$)

| Regime on $\mathrm{RLE1}(q)$ | Word family $U$ | $r_Q(U)$ | $\kappa_Q(U)$ | Shared core $c_U$ | Unshared head $H_Q(U)$ | Operative takeaway |
|---|---|---:|---:|---|---:|---|
| Shortest universal sync | $010 \cdot W$ | $1$ | $3$ | $\texttt{0}\cdot\omega_{(0,1)}(W)$ | $\le 2$ | 3 atomic copies collapse to 1 shared core + $\le 2$ B head |
| High-multiplicity sync ($q \ge 3$) | $(2, 0, 0, 1) \cdot W$ | $1$ | $q + 2$ | $\texttt{01}\cdot\omega_{(1,1)}(W)$ | $\le 3$ | $q+2$ atomic copies collapse to 1 shared core + $\le 3$ B head |
| Type I equal-length obstruction | $(0^4 1^5)^{2m}$ | $\ge 2$ | $\ge 2$ | bounded | $\Omega(m)$ | Same-length outputs ($\Delta\ell = 0$) yet zero suffix sharing |
| Type II monochromatic-break | $0^{5m} 1$ | $\ge 2$ | $\ge 2$ | $\varepsilon$ | $4m + 1$ | Equal cycle output $\texttt{0}^4$, destroyed by trailing $1$ |
| Restricted-$S_{\mathrm{lit}}$ prepend collapse | $0^{5m} 1 \mapsto 0^{5m+1} 1$ | — | $1 \to \ge 2$ | $\texttt{0}^{4m}\texttt{1} \to \varepsilon$ | $0 \to 4m + 2$ | Non-invariant entering restriction $S_{\mathrm{lit}}$ fails under prepend $0$ |
