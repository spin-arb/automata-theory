# Complete-Floor Fragmentation Growth Trichotomy and Order-Invariance

- **id:** `floor-fragmentation-trichotomy`
- **kind:** `law`
- **notation:**
  - $(A, <)$: finite totally ordered alphabet $A = \{a_0 < a_1 < \dots < a_{k-1}\}$ ($k = |A| \ge 2$).
  - $\mathcal{A} = (Q, A, \delta, q_0, c)$: complete deterministic coloured automaton; $M$ is its $|Q| \times |Q|$ transition adjacency matrix ($M_{p,q} = |\{a \in A : \delta(p, a) = q\}|$).
  - $A^d$: complete length-$d$ floor in lexicographic order; $G_p(d)$ is the number of maximal contiguous monochromatic runs of $w \mapsto c(\delta(p, w))$ on $A^d$, and $g_p(d) = G_p(d) - 1$ is the number of adjacent colour changes (with $g(d) = g_{q_0}(d)$).
  - $\Phi(x, y) = (\delta(x, a_{k-1}), \delta(y, a_0))$: the boundary-pair map tracking the right extreme of one child block against the left extreme of the next.
  - $D_{\mathrm{ever}}$ (resp. $D_{\mathrm{rec}}$): states $p \in Q$ whose adjacent-child boundary change count $b_p(d) = \sum_{j=0}^{k-2} \mathbf{1}[c(\delta(\delta(p, a_j), a_{k-1}^{d-1})) \ne c(\delta(\delta(p, a_{j+1}), a_0^{d-1}))]$ is positive for at least one $d \ge 1$ (resp. infinitely many $d \ge 1$).
  - $V_{\mathrm{prod}} = \{p \text{ reachable from } q_0 : p \text{ can reach } D_{\mathrm{ever}}\}$, $G_{\mathrm{prod}}$ the induced directed multigraph on $V_{\mathrm{prod}}$, $M_{\mathrm{prod}}$ its adjacency matrix, and $h(p)$ the maximum number of distinct cyclic strongly connected components of $G_{\mathrm{prod}}$ visited on a directed path from $q_0$ to $p$; $H_{\max} = \max_{p \in V_{\mathrm{prod}}} h(p)$ (or $0$ if $V_{\mathrm{prod}} = \emptyset$).
- **standing:** `independently-proved`, `computational-evidence` (exhaustive over all deterministic coloured automata with $(|Q|, |A|, |C|) \in \{(2,3,2), (3,2,2), (3,2,3)\}$ plus 1,300 random and structured 3- and 4-letter automata checked across all $|A|!$ alphabet orders; 0 disagreements).
- **statement:**
  1. **Exact recurrence:** For every $p \in Q$ and $d \ge 1$,
     $$g_p(d) = \sum_{j=0}^{k-1} g_{\delta(p, a_j)}(d - 1) + b_p(d), \qquad g(d) = \sum_{j=0}^{d-1} \bigl(M^j b(d - j)\bigr)_{q_0},$$
     where $g_p(0) = 0$ and each sequence $d \mapsto b_p(d)$ is eventually periodic.
  2. **Growth trichotomy (on the maximal / periodic envelope $\overline{g}(d) = \max_{1 \le r \le d} g(r)$):**
     - **Exponential ($\Theta(\rho^d)$):** If some cyclic SCC $C$ of $G_{\mathrm{prod}}$ contains a vertex $u \in C$ with at least two transitions staying in $C$ ($\sum_{v \in C} M_{u,v} \ge 2$), then the spectral radius $\rho = \rho(M_{\mathrm{prod}}) > 1$, and $\limsup_{d \to \infty} g(d)^{1/d} = \rho$ (moreover $\overline{g}(d) = \Theta(d^{r} \rho^d)$ for a nonnegative integer $r$, and $g(d) = \Omega(\rho^d)$ along an infinite arithmetic progression of depths $d$).
     - **Polynomial ($\Theta(d^m)$) or bounded ($\Theta(1)$):** Otherwise every cyclic SCC of $G_{\mathrm{prod}}$ is a directed simple cycle (every vertex in $C$ has out-degree $1$ inside $C$), and with
       $$m = \max\Bigl(\{0\} \cup \{h(p) - 1 : p \in D_{\mathrm{ever}} \cap V_{\mathrm{prod}}\} \cup \{h(p) : p \in D_{\mathrm{rec}} \cap V_{\mathrm{prod}}\}\Bigr),$$
       we have $\overline{g}(d) = \Theta(d^m)$ (and $g(d) = \Theta(d^m)$ along an infinite arithmetic progression of depths $d$). In particular, complete-floor fragmentation $G(A^d)$ is **bounded** ($O(1)$) if and only if $m = 0$, i.e., every cyclic SCC of $G_{\mathrm{prod}}$ is a simple cycle, no directed path in $G_{\mathrm{prod}}$ visits two distinct cyclic SCCs, and no state of $D_{\mathrm{rec}}$ is reachable from any cyclic SCC of $G_{\mathrm{prod}}$.
  3. **Exact order-invariance:** As the total order $<$ ranges over all $k!$ permutations of $A$:
     - $V_{\mathrm{prod}}$, the induced multigraph $G_{\mathrm{prod}}$, the spectral radius $\rho(M_{\mathrm{prod}})$, and $H_{\max}$ are **strictly invariant**.
     - Consequently, exponential growth and its exact exponent $\log_k \rho(M_{\mathrm{prod}})$ cannot be altered by reordering $A$.
     - In the non-exponential regime, if $H_{\max} = 0$ then $m = 0$ under every order; if $H_{\max} \ge 1$ then $m \in \{H_{\max} - 1, H_{\max}\}$ under every order, so reordering $A$ changes the polynomial degree $m$ by **at most $1$** (and $1$ is attained on a 3-state ternary automaton).
- **hypotheses:** Complete deterministic coloured automaton over a finite totally ordered alphabet $(A, <)$ ($k = |A| \ge 2$), evaluated on complete equal-length floors $A^d$.
- **sources:**
  - `mibz2-p1-p3` (`lmmx/mibz2` commit `6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z: open growth-dichotomy question).
  - Newer `lmmx/mibz2` journal snapshot (commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z & 14:43Z, and `floor_fragmentation_structure.py`: floor recurrence, boundedness theorem, degree formula, and order-invariance; independently proved here with an explicit periodic-vanishing caveat and the $H_{\max}-1 \le m \le H_{\max}$ proof).
- **dependencies:** `library/laws/coloured-finite-convex-refinement.md` (contrasts equal-length floor boundedness against mixed-length $|\chi| < \infty$).

---

## 1. Independent Proof

### Proof of (1): Floor Recurrence and Eventual Periodicity
Write $A^d = a_0 A^{d-1} \prec a_1 A^{d-1} \prec \dots \prec a_{k-1} A^{d-1}$ in lexicographic order. Every adjacent pair in $A^d$ either lies inside a single child block $a_j A^{d-1}$ (contributing $g_{\delta(p, a_j)}(d - 1)$ mismatches from state $p$) or crosses the boundary between $a_j A^{d-1}$ and $a_{j+1} A^{d-1}$ ($0 \le j \le k - 2$). The last word of $a_j A^{d-1}$ is $a_j a_{k-1}^{d-1}$ and the first word of $a_{j+1} A^{d-1}$ is $a_{j+1} a_0^{d-1}$, so their states from $p$ are $\Phi^{d-1}(\delta(p, a_j), \delta(p, a_{j+1}))$. Summing over $j$ gives $g_p(d) = \sum_{j=0}^{k-1} g_{\delta(p, a_j)}(d - 1) + b_p(d)$, and unrolling from $g(0) = 0$ yields $g(d) = \sum_{j=0}^{d-1} (M^j b(d - j))_{q_0}$. Since $Q \times Q$ is finite, every $\Phi$-orbit enters a cycle within $|Q|^2$ steps, so each $b_p(d)$ is eventually periodic.

### Proof of (2): Trichotomy and Exact Degree Formula
Observe that $b_q(r) = 0$ for all $r \ge 1$ whenever $q \notin D_{\mathrm{ever}}$, so only walks staying inside $V_{\mathrm{prod}}$ contribute to $g(d)$:
$$g(d) = \sum_{p \in D_{\mathrm{ever}} \cap V_{\mathrm{prod}}} \sum_{j=0}^{d-1} \bigl(M_{\mathrm{prod}}^j\bigr)_{q_0, p}\, b_p(d - j).$$

- **Exponential case:** Suppose a cyclic SCC $C$ of $G_{\mathrm{prod}}$ has a vertex $u \in C$ with two distinct outgoing edges staying in $C$. By strong connectivity of $C$, $u$ has two distinct closed walks in $C$ starting with different edges, say of lengths $L_1, L_2 \ge 1$. Their free concatenations yield $\sum_{n \ge 0} (M_C^n)_{u,u} z^n \ge (1 - z^{L_1} - z^{L_2})^{-1}$, whose dominant pole $z_0 \in (0, 1)$ satisfies $z_0^{L_1} + z_0^{L_2} = 1$, hence $\rho(M_{\mathrm{prod}}) \ge \rho(M_C) \ge 1/z_0 > 1$. Conversely, because every $p \in V_{\mathrm{prod}}$ is reachable from $q_0$ and reaches some $r \in D_{\mathrm{ever}}$ (where $b_r(d_0) \ge 1$ for some $d_0 \ge 1$), standard Perron–Frobenius / nonnegative-matrix asymptotics on the strongly connected component $C^*$ attaining $\rho = \rho(M_{\mathrm{prod}})$ gives $(M_{\mathrm{prod}}^j)_{q_0, r} = \Omega(\rho^j)$ along an infinite arithmetic progression of $j$ (spaced by the period of $C^*$), hence $g(j + d_0) \ge (M_{\mathrm{prod}}^j)_{q_0, r} b_r(d_0) = \Omega(\rho^{j + d_0})$, while $g(d) \le k \sum_{j=0}^{d-1} \|M_{\mathrm{prod}}^j\|_\infty = O(d^{|Q|} \rho^d)$, establishing $\limsup_{d \to \infty} g(d)^{1/d} = \rho$.
- **Non-exponential case:** Suppose every cyclic SCC of $G_{\mathrm{prod}}$ is a directed simple cycle (out-degree $1$ inside the SCC). Every path in $G_{\mathrm{prod}}$ from $q_0$ to $p$ traverses some sequence of $h \le h(p)$ distinct simple cycles of lengths $L_1, \dots, L_h$ connected by finitely many DAG edges of fixed total length $s_0$.
  - If $p \in D_{\mathrm{ever}} \setminus D_{\mathrm{rec}}$ (transient defect only: $b_p(r) > 0$ only for finitely many $r \in R_p$), then for a fixed $r \in R_p$, the number of walks of length $j = d - r$ following that cycle template equals the number of nonnegative integer solutions to $\sum_{i=1}^h t_i L_i = d - r - s_0$, which is $O(d^{h-1})$ for all $d$ and $\Theta(d^{h-1})$ along the arithmetic progression $d \equiv r + s_0 \pmod{\mathrm{lcm}(L_1, \dots, L_h)}$ (when $h \ge 1$, or $O(1)$ when $h = 0$).
  - If $p \in D_{\mathrm{rec}}$ (persistent defect: $b_p(r) \ge 1$ along an arithmetic progression $r = r_0 + t_0 P$ for all $t_0 \ge 0$), then $t_0$ is an additional free nonnegative integer variable in $t_0 P + \sum_{i=1}^h t_i L_i = d - r_0 - s_0$, yielding $O(d^h)$ solutions for all $d$ and $\Theta(d^h)$ along $d \equiv r_0 + s_0 \pmod{\mathrm{lcm}(P, L_1, \dots, L_h)}$.
  Summing over the finitely many templates and target states $p \in D_{\mathrm{ever}} \cap V_{\mathrm{prod}}$ yields $\overline{g}(d) = \Theta(d^m)$ with $m = \max(\{0\} \cup \{h(p) - 1 : p \in D_{\mathrm{ever}} \cap V_{\mathrm{prod}}\} \cup \{h(p) : p \in D_{\mathrm{rec}} \cap V_{\mathrm{prod}}\})$. Setting $m = 0$ recovers the exact boundedness conditions.

### Proof of (3): Exact Order-Invariance and Degree-Within-1
For any state $p \in Q$, $p$ can reach $D_{\mathrm{ever}}$ **if and only if** $g_p(d) > 0$ for some $d \ge 1$. On any finite linearly ordered sequence $A^d$, the number of adjacent colour changes $g_p(d)$ is positive **if and only if** the set of colours $\{c(\delta(p, w)) : w \in A^d\}$ has cardinality at least $2$. Therefore:
$$V_{\mathrm{prod}} = \bigl\{p \text{ reachable from } q_0 : \exists d \ge 1,\; |\{c(\delta(p, w)) : w \in A^d\}| \ge 2\bigr\}.$$
The right-hand side depends only on the unordered sets $A^d$, so $V_{\mathrm{prod}}$, the induced multigraph $G_{\mathrm{prod}}$, $M_{\mathrm{prod}}$, $\rho(M_{\mathrm{prod}})$, and $h(p)$ for every $p \in V_{\mathrm{prod}}$ are **strictly independent of the total order on $A$**.

Now consider the non-exponential regime. Every sink SCC $S$ of $G_{\mathrm{prod}}$ (having no outgoing edges to any other vertex of $V_{\mathrm{prod}}$) must contain at least one state of $D_{\mathrm{ever}}$ under every alphabet order, because every $u \in S \subseteq V_{\mathrm{prod}}$ can reach $D_{\mathrm{ever}}$ inside $G_{\mathrm{prod}}$, hence inside $S$. Since $h$ is nondecreasing along directed paths in $G_{\mathrm{prod}}$, its maximum $H_{\max} = \max_{p \in V_{\mathrm{prod}}} h(p)$ is attained on a sink SCC, so $\max_{p \in D_{\mathrm{ever}} \cap V_{\mathrm{prod}}} h(p) = H_{\max}$ under every order. Because $D_{\mathrm{rec}} \subseteq D_{\mathrm{ever}} \subseteq V_{\mathrm{prod}}$, the degree formula immediately implies:
- if $H_{\max} = 0$, then $m = 0$ under every order;
- if $H_{\max} \ge 1$, then $H_{\max} - 1 \le m \le H_{\max}$ under every order.

Hence alphabet reordering changes $m$ by at most $1$. $\square$

---

## 2. Small Examples and Cautionary Witnesses

### Witness A: Periodic vanishing inside exponential growth (4-state binary automaton)
Take $A = \{0 < 1\}$, states $\{0, 1, 2, 3\}$ with $\delta(0, \cdot) = (1, 1)$, $\delta(1, \cdot) = (2, 3)$, $\delta(2, \cdot) = (0, 0)$, $\delta(3, \cdot) = (0, 0)$, and colours $c = (0, 0, 0, 1)$.
- Every state lies in $V_{\mathrm{prod}}$ and $G_{\mathrm{prod}}$ is strongly connected with $\rho(M_{\mathrm{prod}}) = 2$.
- Yet direct evaluation gives $g(d) = 0$ for all $d \equiv 0, 1 \pmod 3$, and $g(d) = 2^d - 1$ for all $d \equiv 2 \pmod 3$: $g(0..9) = [0, 0, 3, 0, 0, 31, 0, 0, 255, 0]$.
- This proves why the trichotomy must be stated for the envelope $\overline{g}(d)$ and periodic residue classes rather than claiming $g(d) = \Theta(\rho^d)$ along every $d$.

### Witness B: Equal-length floors vs mixed-length $|\chi|$ (Boolean OR)
For Boolean OR on $\{0, 1\}$ ($\delta(0, 0) = 0, \delta(0, 1) = 1, \delta(1, \cdot) = (1, 1)$, $c = (0, 1)$):
- Under $0 < 1$: $|\chi| = 2$ and $G(A^d) = 2$ for all $d \ge 1$.
- Under $1 < 0$: $|\chi| = \infty$ (mixed-length), **yet** on equal-length floors $A^d$ the unique all-$0$ word $0^d$ sits at the very end, so $G(A^d) = 2$ ($g(d) = 1$, degree $m = 0$) under **both** orders.

### Witness C: Attaining the maximum degree shift of $1$ (3-state ternary automaton)
Take $A = \{0, 1, 2\}$, states $\{0, 1, 2\}$ with $\delta(0, \cdot) = (1, 0, 2)$, states $1, 2$ absorbing, and colours $c = (0, 0, 1)$. Here $V_{\mathrm{prod}} = \{0\}$ (a single self-loop on letter $1$), so $H_{\max} = 1$ under every order:
- Under $0 < 1 < 2$: both boundaries $(0, 1) \mapsto (1, 0)$ and $(1, 2) \mapsto (0, 2)$ map under $\Phi$ into monochromatic absorbing pairs $(1, 1)$ and $(2, 2)$ from step $1$ onward, so $0 \notin D_{\mathrm{rec}}$, $m = 0$, and $g(d) = 1$ ($G(A^d) = 2$) for all $d \ge 1$.
- Under $0 < 2 < 1$: letter $1$ is now maximal, so both boundaries $(0, 2) \mapsto (1, 2)$ and $(2, 1) \mapsto (2, 0) \xrightarrow{\Phi} (2, 1)$ remain mismatched forever; $0 \in D_{\mathrm{rec}}$, $m = 1$, and $g(d) = 2d$ ($G(A^d) = 2d + 1$) for all $d \ge 1$.

---

## 3. Computational Evidence

Verified by `library/constructions/floor-fragmentation-trichotomy-checker/check_all.py` (Part 2):
- Exhaustive agreement (0 disagreements) between $m = 0$ and the equal-length boundary-pair graph across all `256` `(2,3,2)`, `5,832` `(3,2,2)`, and `19,683` `(3,2,3)` deterministic coloured automata.
- Exact agreement between the recurrence $g_p(d) = \sum_a g_{\delta(p,a)}(d-1) + b_p(d)$ and direct floor sorting through depth $6$ (ternary) / $5$ (quaternary) on 400 automata.
- Exact order-invariance of $V_{\mathrm{prod}}$, $H_{\max}$, exponentiality, and $m \in \{H_{\max}-1, H_{\max}\}$ across 1,300 random and structured 3- and 4-letter automata over all $k!$ alphabet permutations (0 violations).
- Direct verification of Witnesses A, B, and C.
