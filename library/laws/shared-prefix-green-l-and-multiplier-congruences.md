# Green's $\mathcal{L}$-preorder, multiplier-profile right congruences, and prepend closure for shared-prefix weighted transducers

- **id:** `shared-prefix-green-l-and-multiplier-congruences`
- **kind:** `law`
- **notation:** $\mathcal{T} = (Q, A, \delta, \lambda)$ complete deterministic weighted sequential transducer over finite nonempty state set $Q$, finite alphabet $A$, and monoid $(W, \cdot, 1)$; right-acting transformation monoid $\mathcal{T}_Q$ with $(q \cdot f) \cdot g = q \cdot (f g)$; wreath product $W \wr \mathcal{T}_Q = W^Q \rtimes \mathcal{T}_Q$ with product $(f, \mu) \cdot (g, \nu) = (f g,\ q \mapsto \mu(q) \cdot \nu(q \cdot f))$; action homomorphism $\alpha : A^* \to W \wr \mathcal{T}_Q$; transition monoid $M = \delta(A^*) \le \mathcal{T}_Q$; entry set $S \subseteq Q$; reachable exit set $R_u(S) = S \cdot f_u$; left-multiplier set $\Lambda_u(S, p) = \{\lambda_u(q) : q \in S,\ q \cdot f_u = p\}$; multiplier equivalence $w_1 \equiv_\Lambda w_2 \iff \forall \ell \in \Lambda,\ \ell w_1 = \ell w_2$; prefix-conditioned suffix equivalence $v_1 \equiv_{u, S} v_2 \iff (u v_1)|_S = (u v_2)|_S$; forward-reachability closure $\operatorname{Reach}_{\mathcal{T}}(S) = \{q \cdot \delta_P : q \in S,\ P \in A^*\}$.
- **standing:** proved; checked exhaustively on $|W \wr \mathcal{T}_2| = 36$ for non-cancellative $M_3 = \{0, 1, a : a^2 = 0\}$ (3,888 prefix pairs across all nonempty $S$), exhaustively on all $27 \times 27 = 729$ transformation pairs in $\mathcal{T}_3$, exhaustively on all 351 two-generator submonoids of $\mathcal{T}_3$ plus 98 sampled submonoids of $\mathcal{T}_4$, and on explicit minimal witnesses in `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`.
- **statement:**
  1. **Multiplier-profile right-congruence law:** For every $u = (f_u, \lambda_u) \in W \wr \mathcal{T}_Q$ and nonempty $S \subseteq Q$, $\equiv_{u, S}$ is a right congruence on $W \wr \mathcal{T}_Q$ (not in general a left congruence), and the exact minimal child payload for a shared-prefix family $\{u v_1, \dots, u v_k\}$ restricted to $S$ is the map $p \mapsto (p \cdot f_{v_i}, [\lambda_{v_i}(p)]_{\Lambda_u(S, p)})$ on $R_u(S)$. Moreover, for all $u_1, u_2 \in W \wr \mathcal{T}_Q$ and nonempty $S \subseteq Q$:
     $$\equiv_{u_2, S} \;\subseteq\; \equiv_{u_1, S} \iff R_{u_1}(S) \subseteq R_{u_2}(S) \;\text{ and }\; \forall p \in R_{u_1}(S),\ \equiv_{\Lambda_{u_2}(S, p)} \;\subseteq\; \equiv_{\Lambda_{u_1}(S, p)}.$$
  2. **Left-cancellative collapse to Green's $\mathcal{L}$-preorder:** When $W$ is left-cancellative (such as $(\mathbb{Z}_{\ge 0}, +, 0)$ for output lengths or $(B^*, \cdot, \varepsilon)$ for exact outputs) and $S = Q$, the prefix comparison collapses identically to Green's $\mathcal{L}$-preorder in $\mathcal{T}_Q$:
     $$\equiv_{u_2, Q} \;\subseteq\; \equiv_{u_1, Q} \iff \operatorname{im}(f_{u_1}) \subseteq \operatorname{im}(f_{u_2}) \iff f_{u_1} \le_{\mathcal{L}}^{\mathcal{T}_Q} f_{u_2}.$$
     For *every* monoid $W$ (cancellative or not), left-prepending is monotone on full entry: $\equiv_{u, Q} \subseteq \equiv_{p u, Q}$. When $W$ is not left-cancellative, two prefixes with $f_{u_1} = f_{u_2}$ can induce strictly different suffix congruences, and an identity-state prepend $f_p = \mathrm{id}_Q$ can strictly coarsen $\equiv_{p u, Q}$.
  3. **Minimal-ideal rank floor:** In every finite transformation submonoid $M \le \mathcal{T}_Q$ (with no regularity or fullness assumption), the unique minimal two-sided ideal (Suschkewitsch kernel) $K(M)$ coincides exactly with the set of minimum-rank elements:
     $$K(M) = \bigl\{f \in M : |\operatorname{im}(f)| = r_{\min}(M)\bigr\}, \qquad r_{\min}(M) := \min_{m \in M} |\operatorname{im}(m)|.$$
     Hence the sharpest achievable left-cancellative child payload rank $r_{\min}(\mathcal{T})$ is attained precisely by prefixes whose state action lies in $K(\delta(A^*))$ (rank $1$ iff $\mathcal{T}$ is synchronising; rank $|Q|$ iff every letter acts as a permutation).
  4. **Forward-reachability prepend closure:** For a restricted entry set $S \subseteq Q$, define $V_1 \equiv_{U, S}^{\mathrm{pre}} V_2 \iff \forall P \in A^*,\ \alpha(P U V_1)|_S = \alpha(P U V_2)|_S$. Then $\equiv_{U, Q} \subseteq \equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)} \subseteq \equiv_{U, S}^{\mathrm{pre}} \subseteq \equiv_{U, S}$. Whenever $W$ is left-cancellative, $\equiv_{U, S}^{\mathrm{pre}} = \equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)}$, so the exact minimal prepend-invariant domain on $V_i$ is $R_U^{\mathrm{pre}}(S) = \delta_U(\operatorname{Reach}_{\mathcal{T}}(S))$, which can sit strictly between $R_U(S)$ and $R_U(Q)$ ($|R_U(S)| < |R_U^{\mathrm{pre}}(S)| < |R_U(Q)|$ on a 3-state witness). When $W$ is not left-cancellative, $\equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)} \subsetneq \equiv_{U, S}^{\mathrm{pre}}$ can be strict (2-state $M_3$ witness).
- **hypotheses:** $Q$ is finite and nonempty; $(W, \cdot, 1)$ is an associative monoid with identity $1$; $S \subseteq Q$ is nonempty (for $S = \emptyset$, $\equiv_{u, \emptyset}$ is trivially the universal relation on all suffixes and $R_u(\emptyset) = \emptyset$).
- **sources:**
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md` (shared-prefix phase families $U \cdot V_1, \dots, U \cdot V_k$)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
- **dependencies:** `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`.

---

## 1. Local setup

Let $\mathcal{T} = (Q, A, \delta, \lambda)$ be a complete deterministic weighted sequential transducer with finite nonempty state set $Q$, input alphabet $A$, transition function $\delta : Q \times A \to Q$, and step-weight map $\lambda : Q \times A \to W$ into a monoid $(W, \cdot, 1)$. Write state transitions as a **right action** $q \cdot \delta_X = \delta_X(q)$, extended inductively by $q \cdot \delta_\varepsilon = q$ and $q \cdot \delta_{Xa} = (q \cdot \delta_X) \cdot \delta_a$, so that $X \mapsto \delta_X$ is a monoid homomorphism $A^* \to \mathcal{T}_Q$ with composition $(f g)(q) := (q \cdot f) \cdot g$. The step weights satisfy the cocycle law $\lambda_\varepsilon(q) = 1$, $\lambda_{XY}(q) = \lambda_X(q) \cdot \lambda_Y(q \cdot \delta_X)$, making
$$\alpha : A^* \to W \wr \mathcal{T}_Q = W^Q \rtimes \mathcal{T}_Q, \qquad \alpha(X) = (\delta_X, \lambda_X),$$
a monoid homomorphism.

For a fixed prefix action $u = (f_u, \lambda_u) \in W \wr \mathcal{T}_Q$ and an allowed entering-state set $S \subseteq Q$, define the **prefix-conditioned suffix equivalence** on $W \wr \mathcal{T}_Q$:
$$v_1 \equiv_{u, S} v_2 \iff \forall q \in S,\ (u v_1)(q) = (u v_2)(q),$$
and pull it back along $\alpha$ to $A^*$ by $V_1 \equiv_{U, S} V_2 \iff \alpha(V_1) \equiv_{\alpha(U), S} \alpha(V_2)$.

---

## 2. Theorem 1: Multiplier-profile right congruence and Green's $\mathcal{L}$-preorder

### Proof of Statement 1 (Right congruence & exact multiplier-profile iff)

1. **Right congruence, not left congruence.** Suppose $v_1 \equiv_{u, S} v_2$ and $t = (f_t, \lambda_t) \in W \wr \mathcal{T}_Q$. For every $q \in S$, $(u v_1)(q) = (u v_2)(q)$ gives $q \cdot f_u f_{v_1} = q \cdot f_u f_{v_2} =: r$ and $\lambda_{u v_1}(q) = \lambda_{u v_2}(q) =: w$. Hence
   $$(u (v_1 t))(q) = \bigl(r \cdot f_t,\ w \cdot \lambda_t(r)\bigr) = (u (v_2 t))(q),$$
   so $v_1 t \equiv_{u, S} v_2 t$. Thus $\equiv_{u, S}$ is a right congruence on $W \wr \mathcal{T}_Q$ (and $\equiv_{U, S}$ is a right congruence on $A^*$).
   *Minimal counterexample to left congruence ($|Q| = 2$, $W = \mathbb{Z}_2$):* Let $u = ((0, 0), (0, 0))$ reset both states to $0$, let $v_1 = ((0, 0), (0, 0))$ and $v_2 = ((0, 1), (0, 0))$ agree at $0$ and differ at $1$, and let $p = ((1, 0), (0, 0))$ swap $0 \leftrightarrow 1$. Then $u v_1 = u v_2$ on all of $Q = \{0, 1\}$, yet $(u (p v_1))(0) = (0, 0) \ne (1, 0) = (u (p v_2))(0)$, so $p v_1 \not\equiv_{u, Q} p v_2$.

2. **Exact minimal child payload.** For $v_i = (g_i, \mu_i)$, we have $(u v_1)(q) = (u v_2)(q)$ for all $q \in S$ iff for every $p \in R_u(S) = S \cdot f_u$ and every $q \in S$ with $q \cdot f_u = p$, both $p \cdot g_1 = p \cdot g_2$ and $\lambda_u(q) \cdot \mu_1(p) = \lambda_u(q) \cdot \mu_2(p)$. Grouping the second condition over all $q \in S \cap f_u^{-1}(p)$ yields precisely $\mu_1(p) \equiv_{\Lambda_u(S, p)} \mu_2(p)$. Therefore the canonical quotient map
   $$\pi_{u, S}(v) : R_u(S) \to Q \times \bigl(W / \equiv_{\Lambda_u(S, \cdot)}\bigr), \qquad p \mapsto \bigl(p \cdot g,\ [\mu(p)]_{\Lambda_u(S, p)}\bigr),$$
   has kernel equal to $\equiv_{u, S}$ and reconstructs $(u v)|_S$ uniquely from $u|_S$ via $(q \cdot f_u \cdot g,\ \lambda_u(q) \cdot \mu(q \cdot f_u))$ (well-defined because $\lambda_u(q) \in \Lambda_u(S, q \cdot f_u)$). No strictly coarser payload can reconstruct $(u v)|_S$.

3. **Exact comparison preorder.** Let $S \ne \emptyset$.
   - *($\Leftarrow$):* If $R_{u_1}(S) \subseteq R_{u_2}(S)$ and $\equiv_{\Lambda_{u_2}(S, p)} \subseteq \equiv_{\Lambda_{u_1}(S, p)}$ for every $p \in R_{u_1}(S)$, then $v_1 \equiv_{u_2, S} v_2$ implies that for all $p \in R_{u_1}(S) \subseteq R_{u_2}(S)$, $p \cdot g_1 = p \cdot g_2$ and $\mu_1(p) \equiv_{\Lambda_{u_2}(S, p)} \mu_2(p)$, hence $\mu_1(p) \equiv_{\Lambda_{u_1}(S, p)} \mu_2(p)$, so $v_1 \equiv_{u_1, S} v_2$.
   - *($\Rightarrow$):* Suppose $\equiv_{u_2, S} \subseteq \equiv_{u_1, S}$.
     - *Image inclusion:* If $|Q| = 1$, then $R_{u_1}(S) = Q = R_{u_2}(S)$ automatically (since $S \ne \emptyset$). If $|Q| \ge 2$ and some $p \in R_{u_1}(S) \setminus R_{u_2}(S)$, pick distinct states $q_a \ne q_b \in Q$ and define $v_1, v_2$ with identical weights $(1, \dots, 1)$ and state maps agreeing everywhere except $p \cdot g_1 = q_a \ne q_b = p \cdot g_2$. Then $v_1 \equiv_{u_2, S} v_2$ (since $p \notin R_{u_2}(S)$) while $v_1 \not\equiv_{u_1, S} v_2$, contradiction. Hence $R_{u_1}(S) \subseteq R_{u_2}(S)$.
     - *Multiplier-congruence inclusion:* Fix $p \in R_{u_1}(S) \subseteq R_{u_2}(S)$ and suppose $w_1 \equiv_{\Lambda_{u_2}(S, p)} w_2$. Define $v_1, v_2$ with identical state maps and identical weights everywhere except $\mu_1(p) = w_1$, $\mu_2(p) = w_2$. Then $v_1 \equiv_{u_2, S} v_2$, so by hypothesis $v_1 \equiv_{u_1, S} v_2$, which forces $w_1 \equiv_{\Lambda_{u_1}(S, p)} w_2$. $\square$

### Proof of Statement 2 (Left-cancellative Green's $\mathcal{L}$-preorder & non-cancellative counterexample)

1. In $(\mathcal{T}_Q, \circ_{\mathrm{right}})$, the left ideal $\mathcal{T}_Q f = \{g f : g \in \mathcal{T}_Q\}$ satisfies $h \in \mathcal{T}_Q f \iff \operatorname{im}(h) \subseteq \operatorname{im}(f)$: indeed $\operatorname{im}(g f) = (Q \cdot g) \cdot f \subseteq \operatorname{im}(f)$, and conversely if $\operatorname{im}(h) \subseteq \operatorname{im}(f)$, choosing a preimage $q' \in f^{-1}(q \cdot h)$ for each $q \in Q$ and setting $q \cdot g := q'$ yields $h = g f$. Thus $f_{u_1} \le_{\mathcal{L}}^{\mathcal{T}_Q} f_{u_2} \iff \operatorname{im}(f_{u_1}) \subseteq \operatorname{im}(f_{u_2})$.
2. If $W$ is left-cancellative, then for every nonempty $\Lambda \subseteq W$, $\equiv_\Lambda$ is equality ($=$), so the multiplier-congruence clause in Statement 1 is vacuous and $\equiv_{u_2, Q} \subseteq \equiv_{u_1, Q} \iff f_{u_1} \le_{\mathcal{L}}^{\mathcal{T}_Q} f_{u_2}$.
3. **Universal left-prepend monotonicity on $S = Q$:** For *any* monoid $W$ and any $p, u, v_1, v_2 \in W \wr \mathcal{T}_Q$, $v_1 \equiv_{u, Q} v_2 \iff u v_1 = u v_2 \implies (p u) v_1 = p (u v_1) = p (u v_2) = (p u) v_2 \iff v_1 \equiv_{p u, Q} v_2$. Thus $\equiv_{u, Q} \subseteq \equiv_{p u, Q}$ holds unconditionally.
4. **Minimal non-cancellative counterexamples ($|Q| = 2$, $W = M_3 = \{0, 1, a : a^2 = 0\}$):**
   - *Same transformation, strictly different suffix congruences:* Take $u_1 = ((0, 0), (0, 0))$ and $u_2 = ((0, 0), (0, 1))$. Both have the exact same state map $f_{u_1} = f_{u_2} = (0, 0)$ (so $f_{u_1} \mathrel{\mathcal{L}} f_{u_2}$), yet $\Lambda_{u_1}(Q, 0) = \{0\}$ (collapsing all suffix weights at state $0$) whereas $\Lambda_{u_2}(Q, 0) = \{0, 1\}$ (preserving all suffix weights at state $0$), so $\equiv_{u_2, Q} \subsetneq \equiv_{u_1, Q}$.
   - *Identity-state prepend strictly coarsening suffix congruence:* Prepending $p = ((0, 1), (0, 0))$ (with $f_p = \mathrm{id}_Q$ and absorbing-zero weights) to $u_2 = ((0, 0), (0, 1))$ yields $p u_2 = ((0, 0), (0, 0)) = u_1$, strictly coarsening $\equiv_{u_2, Q}$ without shrinking $\operatorname{im}(f_{u_2})$. $\square$

---

## 3. Theorem 2: Minimal ideal $K(M)$ equals the minimum-rank set

*Proof.* Let $M \le \mathcal{T}_Q$ be any finite submonoid acting on the right on finite $Q$, let $r_{\min} := \min_{m \in M} |\operatorname{im}(m)|$, and let $K(M)$ be the unique minimal two-sided ideal of $M$ (the intersection of all two-sided ideals, non-empty because $M$ is finite).

- **($K(M) \subseteq \{f \in M : |\operatorname{im}(f)| = r_{\min}\}$):** Pick $f \in M$ with $|\operatorname{im}(f)| = r_{\min}$ and any $k \in K(M)$. Then $k f \in K(M)$ and $|\operatorname{im}(k f)| \le |\operatorname{im}(f)| = r_{\min}$, so $|\operatorname{im}(k f)| = r_{\min}$. Because $K(M)$ is a single two-sided $\mathcal{J}$-class, every $k' \in K(M)$ satisfies $k' = x (k f) y$ for some $x, y \in M$, whence $r_{\min} \le |\operatorname{im}(k')| \le |\operatorname{im}(k f)| = r_{\min}$.
- **($\{f \in M : |\operatorname{im}(f)| = r_{\min}\} \subseteq K(M)$):** Let $f \in M$ have $|\operatorname{im}(f)| = r_{\min}$, set $I := \operatorname{im}(f)$, and choose any $k \in K(M)$. Then $f k f \in K(M) \subseteq M$, so $|\operatorname{im}(f k f)| \ge r_{\min} = |I|$. On the other hand,
  $$\operatorname{im}(f k f) = (Q \cdot f) \cdot (k f) = I \cdot (k f) \subseteq Q \cdot f = I.$$
  Since $I$ is finite and $|I \cdot (k f)| = |I|$, the restriction $(k f)|_I : I \to I$ is a bijection. Let $t \ge 1$ be its order in the symmetric group $\mathrm{Sym}(I)$, so $(k f)^t|_I = \mathrm{id}_I$. Then for every $q \in Q$, since $q \cdot f \in I$,
  $$q \cdot \bigl(f (k f)^t\bigr) = (q \cdot f) \cdot (k f)^t = q \cdot f,$$
  hence $f = f (k f)^t \in M \cdot K(M) \cdot M = K(M)$ (as $t \ge 1$ and $K(M)$ is a two-sided ideal). $\square$

*Consequence.* For left-cancellative $W$ and full entry $Q$, the absolute floor on child-payload table size over all prefixes $U \in A^*$ is $r_{\min}(\delta(A^*))$, and a prefix $U$ achieves this floor if and only if $\delta_U \in K(\delta(A^*))$. In particular, $1$-entry scalar child payloads exist iff $\mathcal{T}$ admits a synchronising word ($r_{\min} = 1$), and *no* shared-prefix reduction is ever possible iff $K(\delta(A^*)) = \delta(A^*)$ is a permutation group ($r_{\min} = |Q|$).

---

## 4. Theorem 3: Forward-reachability prepend closure $\operatorname{Reach}_{\mathcal{T}}(S)$

Let $S \subseteq Q$ be a restricted entry set, and define the **prepend-invariant suffix equivalence**
$$V_1 \equiv_{U, S}^{\mathrm{pre}} V_2 \iff \forall P \in A^*,\ \alpha(P U V_1)|_S = \alpha(P U V_2)|_S.$$

### Proof of Statement 4

1. **Chain of inclusions:** Taking $P = \varepsilon$ gives $\equiv_{U, S}^{\mathrm{pre}} \subseteq \equiv_{U, S}$. Conversely, for every $P \in A^*$ and $q \in S$, we have $r := q \cdot \delta_P \in \operatorname{Reach}_{\mathcal{T}}(S) \subseteq Q$ and $\alpha(P U V)(q) = (\delta_{UV}(r), \lambda_P(q) \cdot \lambda_{UV}(r))$. Thus if $\alpha(U V_1)|_{\operatorname{Reach}(S)} = \alpha(U V_2)|_{\operatorname{Reach}(S)}$, then $\alpha(P U V_1)|_S = \alpha(P U V_2)|_S$ for all $P \in A^*$. Hence $\equiv_{U, Q} \subseteq \equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)} \subseteq \equiv_{U, S}^{\mathrm{pre}} \subseteq \equiv_{U, S}$.
2. **Exact equality for left-cancellative $W$:** Suppose $W$ is left-cancellative and $V_1 \equiv_{U, S}^{\mathrm{pre}} V_2$. Pick any $r \in \operatorname{Reach}_{\mathcal{T}}(S)$; by definition there exist $q \in S$ and $P \in A^*$ with $q \cdot \delta_P = r$. Equality of $\alpha(P U V_1)(q)$ and $\alpha(P U V_2)(q)$ yields both $r \cdot \delta_{UV_1} = r \cdot \delta_{UV_2}$ and $\lambda_P(q) \cdot \lambda_{UV_1}(r) = \lambda_P(q) \cdot \lambda_{UV_2}(r)$. Cancelling $\lambda_P(q)$ on the left gives $\lambda_{UV_1}(r) = \lambda_{UV_2}(r)$. Since $r \in \operatorname{Reach}_{\mathcal{T}}(S)$ was arbitrary, $V_1 \equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)} V_2$. Thus $\equiv_{U, S}^{\mathrm{pre}} = \equiv_{U, \operatorname{Reach}_{\mathcal{T}}(S)}$, and by Theorem 1 the exact minimal prepend-invariant domain on $V_i$ is $R_U^{\mathrm{pre}}(S) = \delta_U(\operatorname{Reach}_{\mathcal{T}}(S))$.
3. **Minimal 3-state witness of strict 3-way separation ($R_U(S) \subsetneq R_U^{\mathrm{pre}}(S) \subsetneq R_U(Q)$):** Take $Q = \{0, 1, 2\}$, $A = \{a, b\}$, $W = \mathbb{Z}_3$, $S = \{0\}$, $\delta(\cdot, a) = (1, 1, 2)$, $\delta(\cdot, b) = (0, 1, 2)$, and $U = b$. Then $\operatorname{Reach}_{\mathcal{T}}(\{0\}) = \{0, 1\}$, so $|R_U(S)| = |\{0\}| = 1 < |R_U^{\mathrm{pre}}(S)| = |\{0, 1\}| = 2 < |R_U(Q)| = |\{0, 1, 2\}| = 3$. Dropping state $1$ fails immediately under $P = a$, while dropping unreachable state $2$ survives every $P \in \{a, b\}^*$.
4. **Minimal 2-state non-cancellative witness of strict inclusion ($\equiv_{U, \operatorname{Reach}(S)} \subsetneq \equiv_{U, S}^{\mathrm{pre}}$):** Take $Q = \{0, 1\}$, $A = \{a, b\}$, $W = M_3 = \{0, 1, a : a^2 = 0\}$, $S = \{0\}$, $\delta(\cdot, a) = (1, 1)$ with weights $(0, 0)$ (absorbing zero), and $\delta(\cdot, b) = (0, 1)$ with weights $(1, 1)$, and $U = b$. Then $\operatorname{Reach}_{\mathcal{T}}(\{0\}) = \{0, 1\}$, so entering $U$ directly at state $1$ preserves suffix weights (distinguishing $v_1 = ((0, 1), (1, 1))$ from $v_2 = ((0, 1), (1, a))$). Yet every $P \in \{a, b\}^*$ reaching state $1$ from $0$ contains at least one `$a$`, so $\lambda_P(0) = 0$ annihilates suffix weights at state $1$: hence $v_1 \equiv_{U, \{0\}}^{\mathrm{pre}} v_2$ despite $v_1 \not\equiv_{U, \operatorname{Reach}(\{0\})} v_2$. $\square$

---

## 5. Computational verification summary

Executed via `python3 library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`:

- **Suite 1:** Exhaustive verification of Theorem 1(a–c) on all $3 \times 36 \times 36 = 3{,}888$ triples $(S, u_1, u_2)$ in $M_3 \wr \mathcal{T}_2$ (100% match); exhaustive verification of Green's $\mathcal{L}$-preorder on all $27 \times 27 = 729$ transformation pairs in $\mathcal{T}_3$; exhaustive verification of $K(M) = \{f \in M : |\operatorname{im}(f)| = r_{\min}(M)\}$ across all $\binom{27}{2} = 351$ two-generator submonoids of $\mathcal{T}_3$ and 98 sampled two-generator submonoids of $\mathcal{T}_4$ ($|M| \le 120$).
- **Suite 2:** Verified the 3-state strict 3-way separation ($R_U(S) = \{0\}$, $R_U^{\mathrm{pre}}(S) = \{0, 1\}$, $R_U(Q) = \{0, 1, 2\}$) over all prepends $P \in \{a, b\}^{\le 5}$ and the 2-state $M_3$ strict prepend-closure witness over all $P \in \{a, b\}^{\le 6}$.
