# Coloured Finite Convex Refinement of Lexicographic Order

- **id:** `coloured-finite-convex-refinement`
- **kind:** `law`
- **notation:**
  - $(A, <)$: a finite totally ordered alphabet $A = \{a_0 < a_1 < \dots < a_{k-1}\}$ ($k = |A| \ge 2$).
  - $\le_{\mathrm{lex}}$: prefix-first lexicographic order on $A^*$ ($u <_{\mathrm{lex}} v$ iff $u$ is a proper prefix of $v$, or $u = w a_i x$ and $v = w a_j y$ with $a_i < a_j$).
  - $\mathcal{A} = (Q, A, \delta, q_0, c)$: a complete deterministic finite automaton equipped with a state colouring $c : Q \to C$ (a Moore machine); $\varphi(w) = c(\delta(q_0, w))$ is the induced evaluation on $A^*$.
  - $G_\varphi(F)$: the number of maximal contiguous monochromatic runs when a finite family $F \subset A^*$ is listed in $\le_{\mathrm{lex}}$ order; $Q_\varphi(F) = |\varphi(F)|$; $\Gamma_\varphi(F) = G_\varphi(F) / Q_\varphi(F)$.
  - $\chi_\varphi$: the coarsest partition of $(A^*, \le_{\mathrm{lex}})$ into convex (interval) classes refining the fibres of $\varphi$; $|\chi_\varphi| \in \mathbb{N}_{\ge 1} \cup \{\infty\}$.
- **standing:** `independently-proved`, `computational-evidence` (exhaustive over all deterministic coloured automata with $(|Q|, |A|, |C|) \in \{(2,3,2), (3,2,3), (3,3,2)\}$ and 22,000 random larger automata up to 6 states; 0 disagreements against the mixed-length adjacent-pair graph and direct sorting).
- **statement:** Let $\mathcal{A}_{\min} = (Q, A, \delta, q_0, c)$ be the minimal reachable deterministic coloured automaton realising $\varphi : A^* \to C$ over $(A, <)$. Then the following are equivalent:
  1. $|\chi_\varphi| < \infty$ (equivalently $\sup_{F \subset A^* \text{ finite}} G_\varphi(F) < \infty$).
  2. Every non-absorbing strongly connected component $S \subseteq Q$ of $\mathcal{A}_{\min}$ that contains at least one cycle satisfies all three of:
     - **(Simple monochromatic cycle)** $S$ is a single directed simple cycle $p_0 \xrightarrow{y_0} p_1 \xrightarrow{y_1} \dots \xrightarrow{y_{\ell-1}} p_0$ (every $p \in S$ has exactly one letter $y(p) \in A$ with $\delta(p, y(p)) \in S$) and all states in $S$ share a single colour $c_S$.
     - **(Invisible below-cycle exits)** For every $p \in S$ and every letter $a < y(p)$, $\delta(p, a)$ is the unique absorbing state of colour $c_S$.
     - **(Uniform absorbing above-cycle exit)** The set $U_S = \{\delta(p, b) : p \in S,\; b > y(p)\}$ consists of a single absorbing state $s_{\mathrm{above}}$ (necessarily with $c(s_{\mathrm{above}}) \ne c_S$).
  When these conditions hold, $|\chi_\varphi|$ is computed exactly in $O(|Q|\cdot|A|)$ time by a bottom-up dynamic programme on the acyclic DAG of transient states, where every absorbing state contributes $1$ run and every non-absorbing cycle state contributes $2$ runs $[c_S, c(s_{\mathrm{above}})]$; in particular, with $T$ transient states, $|\chi_\varphi| \le \sum_{j=0}^{T-1} k^j + 2k^T$.
- **hypotheses:** Complete deterministic automaton over a finite totally ordered alphabet $(A, <)$ ($|A| \ge 2$) under prefix-first lexicographic order on $A^*$ (mixed-length families allowed).
- **sources:**
  - `mibz2-p1-p3` (`lmmx/mibz2` commit `6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z: coarsest convex factor $\chi$ and acyclicity test).
  - Newer `lmmx/mibz2` journal snapshot (commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z & 14:11Z, and `coloured_convexity_check.py`: uncoloured theorem and coloured generalisation; independently proved and extended here with exact $O(|Q||A|)$ DP and $A^{\le d}$ bijection).
- **dependencies:** None (self-contained).

---

## 1. Exact Bijection with Adjacent Pairs on $A^{\le d}$

For every $d \ge 0$, let $A^{\le d}$ be the finite set of all words of length $\le d$ listed in prefix-first lexicographic order $\le_{\mathrm{lex}}$. Since $A^{\le d} \subset A^{\le d+1}$, the run count $G_\varphi(A^{\le d})$ is nondecreasing in $d$, and every finite $F \subset A^*$ is contained in $A^{\le d}$ for $d = \max_{w \in F} |w|$. Hence:
$$|\chi_\varphi| = \sup_{F \subset A^* \text{ finite}} G_\varphi(F) = \lim_{d \to \infty} G_\varphi(A^{\le d}).$$

In $(A^{\le d}, \le_{\mathrm{lex}})$, every word $u$ except the maximum $a_{k-1}^d$ has a unique immediate successor $v$:
1. **Prefix step ($|u| < d$):** $v = u a_0$ (appending the minimum letter $a_0$).
2. **Branch-jump step ($|u| = d$):** write $u = w a_j a_{k-1}^t$ with $0 \le j < k - 1$ and $t \ge 0$; then $v = w a_{j+1}$.

Consequently, $G_\varphi(A^{\le d}) - 1$ is the exact sum of:
- **Type-1 mismatches:** words $u$ with $|u| \le d - 1$ and $\varphi(u) \ne \varphi(u a_0)$;
- **Type-2 mismatches:** triples $(w, j, t)$ with $|w| + 1 + t = d$, $0 \le j < k - 1$, and $\varphi(w a_j a_{k-1}^t) \ne \varphi(w a_{j+1})$.

This defines the mixed-length adjacent-pair graph $\mathcal{G}_{\mathrm{mix}}$ (used as an independent oracle in `library/constructions/floor-fragmentation-trichotomy-checker/check_all.py`).

---

## 2. Independent Proof of the Coloured Structural Theorem

Work in the minimal reachable coloured automaton $\mathcal{A}_{\min} = (Q, A, \delta, q_0, c)$. Recall that a state $q \in Q$ is **absorbing** iff $\delta(q, a) = q$ for all $a \in A$. By minimality, a state $p \in Q$ has constant colour on its entire cone ($c(\delta(p, w)) = c(p)$ for all $w \in A^*$) **if and only if** $p$ is absorbing; thus every non-absorbing state $p$ admits a word $w_p \in A^*$ with $c(\delta(p, w_p)) \ne c(p)$, and there is at most one absorbing state of each colour.

### Necessity ($1 \Rightarrow 2$)

Assume $|\chi_\varphi| < \infty$, and let $S \subseteq Q$ be a non-absorbing SCC containing at least one cycle. Pick any $p \in S$ and a word $u \in A^*$ reaching $p$ from $q_0$.

1. **Simple cycle:** Suppose some $p \in S$ has two distinct letters $a < b$ with $\delta(p, a) \in S$ and $\delta(p, b) \in S$. By strong connectivity there exist words $x, y \in A^*$ such that $r_0 = a x$ and $r_1 = b y$ both return $p$ to $p$. Since $p$ is non-absorbing, pick $w_0, w_1 \in A^*$ with $w_0 <_{\mathrm{lex}} w_1$ and $c(\delta(p, w_0)) \ne c(\delta(p, w_1))$ (for instance $\varepsilon$ and $w_p$). Because $r_0$ starts with $a < b$ while $r_1$ starts with $b$, for every $n \ge 1$ we have:
   $$u r_0^{n} r_1 w_0 <_{\mathrm{lex}} u r_0^{n} r_1 w_1 <_{\mathrm{lex}} u r_0^{n-1} r_1 w_0 <_{\mathrm{lex}} u r_0^{n-1} r_1 w_1.$$
   The colours alternate between $c(\delta(p, w_0))$ and $c(\delta(p, w_1))$ arbitrarily many times, contradicting $|\chi_\varphi| < \infty$. Thus every $p \in S$ has exactly one letter $y(p) \in A$ staying in $S$, so $S$ is a directed simple cycle $p_0 \xrightarrow{y_0} p_1 \xrightarrow{y_1} \dots \xrightarrow{y_{\ell-1}} p_0$.
2. **Monochromatic cycle:** Let $z = y_0 y_1 \cdots y_{\ell-1}$ be the cycle word from $p_0$ and $z_i = y_0 \cdots y_{i-1}$ reach $p_i$. If $c(p_i) \ne c(p_j)$ for $0 \le i < j < \ell$, the strictly increasing chain of prefixes $u z^n z_i <_{\mathrm{lex}} u z^n z_j <_{\mathrm{lex}} u z^{n+1} z_i$ ($n \ge 0$) alternates between $c(p_i)$ and $c(p_j)$ infinitely often, contradiction. Hence all states in $S$ share a single colour $c_S$.
3. **Below-cycle exits:** Suppose $p_i \in S$ and $a < y_i$ satisfy $q = \delta(p_i, a)$ not equal to the absorbing state of colour $c_S$. By minimality there exists $w \in A^*$ with $c(\delta(q, w)) \ne c_S$. Let $z^{(i)}$ be the cycle word starting at $p_i$ (beginning with $y_i$). For every $n \ge 0$, $u z_i (z^{(i)})^n$ is a proper prefix of $u z_i (z^{(i)})^n a w$, while $u z_i (z^{(i)})^n a w$ and $u z_i (z^{(i)})^{n+1}$ first differ at $a < y_i$. Hence:
   $$u z_i (z^{(i)})^n <_{\mathrm{lex}} u z_i (z^{(i)})^n a w <_{\mathrm{lex}} u z_i (z^{(i)})^{n+1},$$
   alternating between $c_S$ and $c(\delta(q, w)) \ne c_S$ infinitely often, contradiction.
4. **Above-cycle exits:** Let $v_t$ ($t \ge 0$) be the length-$t$ prefix of $z^\omega$, reaching $p_{t \bmod \ell}$ with cycle letter $y_{t \bmod \ell}$. Suppose $U_S = \{\delta(p_i, b) : p_i \in S, b > y_i\}$ is either empty, contains a non-absorbing state, or contains two distinct states.
   - If $U_S = \emptyset$ (or $U_S = \{s\}$ with $s$ absorbing of colour $c_S$), then every word from $p_0$ either stays on $z^\omega$ or enters the absorbing state of colour $c_S$, so every word from $p_0$ has colour $c_S$, contradicting that $S$ is non-absorbing in $\mathcal{A}_{\min}$.
   - Otherwise, if $U_S$ does not consist of a single absorbing state, then by minimality there exist two (possibly equal) exits $q = \delta(p_i, b)$ ($b > y_i$) and $q' = \delta(p_j, b')$ ($b' > y_j$) and words $w, w' \in A^*$ such that $c(\delta(q, w)) \ne c(\delta(q', w'))$. For any $0 \le t < t'$, the words $u v_t b w$ and $u v_{t'} b' w'$ share prefix $u v_t$, after which the first has $b > y_{t \bmod \ell}$ while the second continues with $y_{t \bmod \ell}$; therefore $u v_{t'} b' w' <_{\mathrm{lex}} u v_t b w$. Choosing $t_1 < t_2 < t_3 < \dots$ alternating between $t \equiv i \pmod \ell$ and $t \equiv j \pmod \ell$ produces a strictly decreasing sequence whose colours alternate infinitely often between $c(\delta(q, w))$ and $c(\delta(q', w'))$, contradiction.

### Sufficiency ($2 \Rightarrow 1$) and Exact $O(|Q|\cdot|A|)$ Formula for $|\chi_\varphi|$

Assume (2) holds. Observe first that **no non-absorbing cycle $S$ can reach any other non-absorbing state**: its cycle letter stays in $S$, every smaller letter enters an absorbing state of colour $c_S$, and every larger letter enters the absorbing state $s_{\mathrm{above}}$. Consequently, every state of $\mathcal{A}_{\min}$ is one of three types:
1. **Absorbing:** the entire cone $A^*$ from $u$ is monochromatic of colour $c(u)$, forming $1$ convex run $[c(u)]$.
2. **On a non-absorbing simple cycle $S$:** start at $p_i \in S$ with infinite cycle ray $z^{(i)\omega}$. Partition $A^*$ into:
   - $L$: prefixes of $z^{(i)\omega}$ and words that first diverge from $z^{(i)\omega}$ at some step $t$ via a letter $a < y_{(i+t) \bmod \ell}$; every word in $L$ has colour $c_S$.
   - $R$: words that first diverge from $z^{(i)\omega}$ at some step $t$ via a letter $b > y_{(i+t) \bmod \ell}$; every word in $R$ has colour $c(s_{\mathrm{above}}) \ne c_S$ (and $R \ne \emptyset$ because $U_S = \{s_{\mathrm{above}}\}$ is nonempty).
   Take any $u_1 \in L$ and $u_2 \in R$ (diverging upward at step $t_2$ with $b > y$). If $u_1$ is a prefix of $z^{(i)\omega}$ of length $\le t_2$, then $u_1$ is a proper prefix of $u_2$, so $u_1 <_{\mathrm{lex}} u_2$; if $|u_1| > t_2$, they first differ at $t_2$ where $(u_1)_{t_2} = y < b = (u_2)_{t_2}$, so $u_1 <_{\mathrm{lex}} u_2$. If $u_1$ diverges downward at step $t_1$ with $a < y$, compare at $\min(t_1, t_2)$: if $t_1 \le t_2$ then $(u_1)_{t_1} = a < y \le (u_2)_{t_1}$; if $t_1 > t_2$ then $(u_1)_{t_2} = y < b = (u_2)_{t_2}$. In every case $u_1 <_{\mathrm{lex}} u_2$. Thus the entire cone $A^*$ from $p_i$ decomposes into **exactly two** maximal convex runs: $L$ (colour $c_S$) followed by $R$ (colour $c(s_{\mathrm{above}})$).
3. **Transient:** the transient states form a finite DAG (no cycles). In prefix-first lexicographic order, the cone from a transient state $u$ is the ordered concatenation
   $$\{\varepsilon\} \prec a_0 A^* \prec a_1 A^* \prec \dots \prec a_{k-1} A^*.$$
   By bottom-up induction on the transient DAG, each state $u$ yields a finite sequence of maximal colour runs summarised completely by $(\mathrm{first}(u), \mathrm{last}(u), R(u))$:
   - absorbing $u$: $(c(u), c(u), 1)$;
   - cycle state $u \in S$: $(c_S, c(s_{\mathrm{above}}), 2)$;
   - transient $u$: start with $\mathrm{cur} = c(u)$, $R = 1$; for $j = 0, \dots, k - 1$ with child $q_j = \delta(u, a_j)$, set $R \leftarrow R + R(q_j) - \mathbf{1}[\mathrm{cur} = \mathrm{first}(q_j)]$ and $\mathrm{cur} \leftarrow \mathrm{last}(q_j)$.

Thus $|\chi_\varphi| = R(q_0) < \infty$, computed in $O(|Q|\cdot|A|)$ time. If there are $T$ transient states, the longest path in the transient DAG has length $\le T - 1$, giving $R(q_0) \le \sum_{j=0}^{T-1} k^j + 2 k^T$. $\square$

---

## 3. Small Examples and Minimal Counterexamples

### Example 1: Boolean OR (order sensitivity of $|\chi_\varphi|$)
Over $A = \{0, 1\}$, let $\varphi(w) = 1$ iff $w$ contains a $1$ (minimal 2-state automaton: $q_0$ of colour $0$ with $0 \mapsto q_0, 1 \mapsto q_1$; $q_1$ absorbing of colour $1$).
- Under $0 < 1$: $q_0$ is a 1-cycle on $y = 0$, no below-cycle letters, above-cycle letter $1$ goes to absorbing $q_1$. Condition (2) holds and $|\chi_\varphi| = 2$.
- Under $1 < 0$: $q_0$ loops on $y = 0$, and the below-cycle letter $1 < 0$ goes to $q_1$ (colour $1 \ne 0$). Condition (2) fails; the chain $\varepsilon < 0 < 01 < 00 < 001 < \dots$ forces $|\chi_\varphi| = \infty$.

### Counterexample 1: 4-state failure of the naive 3-state binary criterion
Take $A = \{0 < 1\}$, states $\{0, 1, 2, 3\}$ with $\delta(0, 0) = 0$, $\delta(0, 1) = 1$, $\delta(1, 0) = 2$, $\delta(1, 1) = 3$, states $2, 3$ absorbing, and colours $c = (0, 1, 0, 1)$ (minimal).
- State $0$ loops on the minimum letter $0$ and exits on $1$ to state $1$, which is **non-absorbing** (its $0$-child has colour $0$ while its $1$-child has colour $1$).
- By Condition (2), $|\chi_\varphi| = \infty$. Indeed, $0^n 1 0 <_{\mathrm{lex}} 0^n 1 1 <_{\mathrm{lex}} 0^{n-1} 1 0$ produces $G(A^{\le d}) = 2d$ for all $d \ge 1$. This refutes the 3-state heuristic (`mibz2` 14:01Z) that only checked the colour of the $1$-successor against its $1$-ray.

### Witness 2: Colours strictly weaken the uncoloured self-loop condition
In the uncoloured (distinct state colours) case, condition (2) forces every non-absorbing cycle to have length $1$ (a self-loop on the minimum letter). With a coarser colouring, genuine multi-state cycles can still be bounded:
Take $A = \{0 < 1\}$, minimal 4-state automaton $\delta(0,0)=1$, $\delta(0,1)=2$, $\delta(1,0)=3$, $\delta(1,1)=0$, states $2, 3$ absorbing, colours $c = (0, 0, 1, 0)$.
- The non-absorbing SCC $\{0, 1\}$ is a **2-cycle** $0 \xrightarrow{0} 1 \xrightarrow{1} 0$ of constant colour $0$.
- At state $0$ ($y = 0$): no letter below $0$; above-cycle letter $1$ goes to absorbing state $2$ (colour $1$).
- At state $1$ ($y = 1$): below-cycle letter $0$ goes to absorbing state $3$ (colour $0$, matching $c_S$); no letter above $1$.
- Condition (2) holds and the DP gives $|\chi_\varphi| = 2$ (verified directly on $A^{\le d}$ for $d = 1, \dots, 9$).

### Consequence for $m$-run escape evaluations ($\mathrm{RLE}_m$)
Any finite-state evaluation whose minimal coloured automaton contains a non-absorbing SCC with a nontrivial group action of period $\ge 2$ on distinct colours, or a branching cyclic SCC, violates Condition (2) under **every** alphabet order. For $\mathrm{RLE}_4$, both the full evaluation and the exit-only evaluation contain non-absorbing cycles with distinct colours (from $C_5$ on homogeneous runs and $C_2$ on exit selectors), so $|\chi| = \infty$ under every alphabet order.

---

## 4. Computational Evidence

Verified by `library/constructions/floor-fragmentation-trichotomy-checker/check_all.py` (Part 1):
- Exhaustive agreement between Condition (2) and $\mathcal{G}_{\mathrm{mix}}$ (0 disagreements) across all deterministic coloured automata of sizes $(s, k, |C|) \in \{(2,3,2), (3,2,3), (3,3,2)\}$.
- Exact agreement between the $O(|Q||A|)$ DP for $|\chi_\varphi|$ and direct prefix-first lex sorting of $A^{\le d}$ on all bounded automata in $(2,3,2)$ and $(3,2,3)$, plus 22,000 random automata up to $s = 6$.
- Direct verification of Example 1, Counterexample 1, and Witness 2.
