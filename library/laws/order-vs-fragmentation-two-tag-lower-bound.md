# Order versus fragmentation: two-tag exponential lower bound under every trie order

- **id:** `order-vs-fragmentation-two-tag-lower-bound`
- **kind:** `law`
- **notation:** Complete coloured DFA $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$ evaluating $\varphi(w) = \lambda(\delta(q_0, w))$; equal-length family $\mathcal{F}_k \subseteq A^d$; distinct-value count $Q_\varphi$; contiguous-run count $G_\varphi$; fragmentation ratio $\Gamma_\varphi = G_\varphi / Q_\varphi$; depth-dependent alphabet order $\sigma = (\sigma_1, \dots, \sigma_d)$; per-trie-node child order $\pi = (\pi_v)_{v \in T(\mathcal{F}_k)}$; $L$-threshold run-length transducer $\mathcal{T}_{L,w}$ and its $(L+1)$-case evaluation $\varphi_{L,w}$.
- **standing:** proved (Theorems 1, 2, and Proposition 3) and exhaustively verified for small parameters in [`checker.py`](../constructions/order-vs-fragmentation-check/checker.py) (98,712 exhaustive per-trie-node orders and 12 cyclic-text BWT/LF floors).
- **statement:** Having only two evaluation values ($Q_\varphi = 2$) does not bound contiguous-run fragmentation under any trie-compatible ordering. For any deterministic evaluation admitting a reachable non-monochrome state with two distinct equal-length return words, an explicit equal-length family $\mathcal{F}_k$ of size $2^{k+1}$ has $Q_\varphi = 2$ yet forces $G_\varphi(\mathcal{F}_k, \sigma) = 2^{k+1}$ ($\Gamma_\varphi = 2^k$) under every depth-dependent alphabet order $\sigma$ (including every lexicographic order) and $2^k + 1 \le G_\varphi(\mathcal{F}_k, \pi) \le 2^{k+1}$ under every per-trie-node child order $\pi$, with $G = 2^k + 1$ attained. For the $L$-threshold run-length evaluation $\varphi_{L,w}$ ($L \ge 2$), this holds even with fixed head prefix, fixed trailing run $a^t$, and identical output lengths in all $L+1$ entering cases, and arises verbatim as a cyclic-text BWT/LF floor.
- **hypotheses:** In Theorem 1: $\mathcal{A}$ has a reachable state $q = \delta(q_0, p)$, distinct equal-length return words $w_0, w_1 \in A^\ell$ ($\ell \ge 1$) with $\delta(q, w_0) = \delta(q, w_1) = q$, and equal-length suffixes $Z_0, Z_1 \in A^m$ with $\lambda(\delta(q, Z_0)) \ne \lambda(\delta(q, Z_1))$. In Theorem 2: $L \ge 2$, $|A| \ge 3$ with distinct $a, b, c \in A$ (and $w(a) = 1$ for identical output lengths across both tags).
- **sources:**
  - `mibz2-p1-p3` (`lmmx/mibz2` @ `6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z P2; `selector_and_alternation_check.py`; `docs/journal/2026-12-08-exchange/1345-chatgpt.md`, lines 75–84)
  - `docs/campaigns/2026-12-08.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (lines 29–30; see precision clarification below)
- **dependencies:** [`ordered-family-fragmentation`](../structures/ordered-family-fragmentation.md).

---

## 1. General two-tag exponential fragmentation theorem

### Theorem 1 (General two-tag exponential lower bound; *standing: proved, computationally checked*)

Let $\mathcal{A} = (Q, A, \delta, q_0, \lambda)$ be a complete deterministic finite automaton with output colouring $\lambda : Q \to C$, defining $\varphi(w) = \lambda(\delta(q_0, w))$. Suppose there exist:
- a prefix $p \in A^*$ reaching $q = \delta(q_0, p)$,
- two distinct equal-length return words $w_0, w_1 \in A^\ell$ ($\ell \ge 1$, $w_0 \ne w_1$) with $\delta(q, w_0) = \delta(q, w_1) = q$, and
- two equal-length suffixes $Z_0, Z_1 \in A^m$ ($m \ge 1$) with $\tau_0 = \lambda(\delta(q, Z_0)) \ne \lambda(\delta(q, Z_1)) = \tau_1$.

For every integer $k \ge 1$, define the equal-length family
$$\mathcal{F}_k \;=\; \bigl\{\, p \, u \, Z_j \;:\; u \in \{w_0, w_1\}^k,\; j \in \{0, 1\} \,\bigr\} \;\subseteq\; A^{|p| + k\ell + m}.$$
Then $|\mathcal{F}_k| = 2^{k+1}$, $Q_\varphi(\mathcal{F}_k) = 2$ (with values $\{\tau_0, \tau_1\}$), and:

1. **Depth-dependent (and lexicographic) orders:** For every depth-dependent alphabet order $\sigma = (\sigma_1, \dots, \sigma_d)$ (in particular, every lexicographic order on $A^*$),
   $$G_\varphi(\mathcal{F}_k, \sigma) \;=\; 2^{k+1}, \qquad \Gamma_\varphi(\mathcal{F}_k, \sigma) \;=\; 2^k.$$
2. **Unrestricted per-trie-node child orders:** For every per-trie-node child order $\pi = (\pi_v)_{v \in T(\mathcal{F}_k)}$,
   $$2^k + 1 \;\le\; G_\varphi(\mathcal{F}_k, \pi) \;\le\; 2^{k+1},$$
   and the lower bound $G_\varphi(\mathcal{F}_k, \pi) = 2^k + 1$ ($\Gamma_\varphi = 2^{k-1} + \frac{1}{2}$) is **attained**.

**Proof.**
Since $w_0, w_1$ have equal length $\ell$ and $w_0 \ne w_1$, the $2^k$ words $u \in \{w_0, w_1\}^k$ are pairwise distinct of length $k\ell$. Likewise $Z_0 \ne Z_1$ have equal length $m$, so $|\mathcal{F}_k| = 2^{k+1}$. For every $u \in \{w_0, w_1\}^k$, induction on $k$ gives $\delta(q_0, p u) = \delta(q, u) = q$, hence $\varphi(p u Z_j) = \lambda(\delta(q, Z_j)) = \tau_j$. Thus $\varphi(\mathcal{F}_k) = \{\tau_0, \tau_1\}$ and $Q_\varphi(\mathcal{F}_k) = 2$.

Let $s \in \{0, \dots, m - 1\}$ be the first index where $Z_0$ and $Z_1$ differ, let $Z_{\mathrm{pre}}$ be their common prefix of length $s$, and let $z_0 \ne z_1$ be their letters at position $s + 1$. In the prefix trie $T(\mathcal{F}_k)$, each of the $2^k$ vertices $v_u = p u Z_{\mathrm{pre}}$ (all sitting at the same depth $D = |p| + k\ell + s$) has exactly two children, $z_0$ and $z_1$, leading to two unary chains whose leaves are $p u Z_0$ (tag $\tau_0$) and $p u Z_1$ (tag $\tau_1$).

Let $u^{(1)}, u^{(2)}, \dots, u^{(2^k)}$ be the order in which a given per-trie-node traversal $\pi$ visits the $2^k$ subtrees rooted at $v_u$. Because $v_u$ is an internal vertex of $T(\mathcal{F}_k)$, its two leaves form a contiguous pair in the traversal: either $(\tau_0, \tau_1)$ or $(\tau_1, \tau_0)$, depending solely on whether $\pi_{v_u}$ orders $z_0$ before $z_1$ or $z_1$ before $z_0$.

- *Proof of (1):* Under any depth-dependent alphabet order $\sigma$, every vertex $v_u$ lies at the same depth $D$, so every $\pi_{v_u}$ uses the same permutation $\sigma_{D+1}$ on $\{z_0, z_1\}$. Hence either every pair appears as $(\tau_0, \tau_1)$ or every pair appears as $(\tau_1, \tau_0)$. In both cases the leaf-value sequence strictly alternates across all $2^{k+1}$ leaves: $(\tau_0, \tau_1)^{2^k}$ or $(\tau_1, \tau_0)^{2^k}$. Every adjacent pair differs, giving $G_\varphi(\mathcal{F}_k, \sigma) = 2^{k+1}$.
- *Proof of (2):* Under any per-trie-node order $\pi$, the upper bound $G \le |\mathcal{F}_k| = 2^{k+1}$ is trivial. For the lower bound, each of the $2^k$ disjoint subtrees $v_{u^{(i)}}$ has internal boundary change $[\tau_0 \ne \tau_1] = 1$, so by Proposition 2.1 of [`ordered-family-fragmentation`](../structures/ordered-family-fragmentation.md),
  $$G_\varphi(\mathcal{F}_k, \pi) \;=\; 1 + \sum_{i=1}^{2^k} 1 + \sum_{i=1}^{2^k - 1} [\,\mathrm{last}_\pi(v_{u^{(i)}}) \ne \mathrm{first}_\pi(v_{u^{(i+1)}})\,] \;\ge\; 1 + 2^k.$$
  To attain equality, keep any order on vertices of depth $< D$ (fixing $u^{(1)}, \dots, u^{(2^k)}$), and alternate $\pi_{v_{u^{(i)}}}$: order $z_0$ before $z_1$ for odd $i$, and $z_1$ before $z_0$ for even $i$. Then $\mathrm{last}_\pi(v_{u^{(i)}}) = \mathrm{first}_\pi(v_{u^{(i+1)}})$ for every $i = 1, \dots, 2^k - 1$, yielding $\tau_0, \tau_1, \tau_1, \tau_0, \tau_0, \tau_1, \dots$ with exactly $G_\varphi(\mathcal{F}_k, \pi) = 2^k + 1$ runs. $\square$

### Precision clarification on the commissioning summary

The campaign summary in `docs/campaigns/2026-12-08.md` (line 29) condensed `mibz2-p1-p3` to *"The family `abc(xc)^k Z a^t` has $Q = 2$ and $G = 2^{k+1}$, under every order."* As Theorem 1 proves, the exact statement separates two order classes (matching the finer distinction in `1345-chatgpt.md`, lines 82–84):
- under every **depth-dependent** (or lexicographic) alphabet order, $G = 2^{k+1}$ identically;
- under unrestricted **per-trie-node** child orders, the sharp minimum is $G = 2^k + 1$ (still exponential $\Theta(2^k)$ with $Q = 2$, attained by alternating at the $2^k$ diverging $Z$-nodes).

### Proposition 3 ($r$-ary, $q$-suffix generalisation; *standing: proved*)

If in Theorem 1 there are $r \ge 2$ distinct equal-length return words $w_0, \dots, w_{r-1} \in A^\ell$ at $q$ and $q_{\mathrm{tag}} \ge 2$ equal-length suffixes $Z_0, \dots, Z_{q_{\mathrm{tag}}-1} \in A^m$ realising $q_{\mathrm{tag}}$ pairwise distinct values $\tau_0, \dots, \tau_{q_{\mathrm{tag}}-1}$, then for $\mathcal{F}_k = \{ p u Z_j : u \in \{w_0, \dots, w_{r-1}\}^k,\; 0 \le j < q_{\mathrm{tag}} \}$:
1. $Q_\varphi(\mathcal{F}_k) = q_{\mathrm{tag}}$ and $|\mathcal{F}_k| = q_{\mathrm{tag}} r^k$.
2. Under every depth-dependent alphabet order $\sigma$, $G_\varphi(\mathcal{F}_k, \sigma) = q_{\mathrm{tag}} r^k$ (each subtree lists all $q_{\mathrm{tag}}$ distinct values in the same order, so its first and last values differ, forcing a change at every inter-subtree boundary as well as $q_{\mathrm{tag}} - 1$ internal changes).
3. Under every per-trie-node child order $\pi$, $G_\varphi(\mathcal{F}_k, \pi) \ge (q_{\mathrm{tag}} - 1) r^k + 1$, with equality attained by alternating the original and fully reversed child orderings across the $r^k$ copies of the $Z$-subtree.

**Proof.** Every copy of the $Z$-subtree has $q_{\mathrm{tag}}$ distinct leaf values, hence at least $q_{\mathrm{tag}} - 1$ internal changes; summing over the $r^k$ disjoint copies gives $G \ge 1 + (q_{\mathrm{tag}} - 1) r^k$. Reversing $\pi_v$ at every vertex of the $Z$-subtree reverses the entire leaf list of that copy, swapping its first and last values; alternating the original and reversed copy orders across $u^{(1)}, \dots, u^{(r^k)}$ matches every inter-copy boundary, attaining $(q_{\mathrm{tag}} - 1) r^k + 1$. Under any depth-dependent $\sigma$, every copy has the same leaf sequence $(\tau_{\alpha(0)}, \dots, \tau_{\alpha(q_{\mathrm{tag}}-1)})$ with $\tau_{\alpha(0)} \ne \tau_{\alpha(q_{\mathrm{tag}}-1)}$, so all $r^k - 1$ inter-copy boundaries also change, giving $1 + (q_{\mathrm{tag}} - 1) r^k + (r^k - 1) = q_{\mathrm{tag}} r^k$. $\square$

### Small standalone example (no run-length machinery)

Take the 2-state binary **last-letter automaton** on $A = \{0, 1\}$: $Q = \{q_0, q_1\}$, $\delta(q, 0) = q_0$, $\delta(q, 1) = q_1$, $\lambda(q_i) = i$. State $q_0$ satisfies Theorem 1 with $p = \varepsilon$, $w_0 = 00$, $w_1 = 10$, $Z_0 = 0$, $Z_1 = 1$; even more directly, because $\varphi(uz) = z$ is independent of the prefix $u \in A^k$, the complete floor $A^{k+1}$ ($2^{k+1}$ words, $Q = 2$) already exhibits the exact same bounds:
- For $k = 1$ ($\{00, 01, 10, 11\}$): under every depth-dependent order, values are $(0, 1, 0, 1)$ or $(1, 0, 1, 0)$ ($G = 4 = 2^2$). Flipping the child order at node `1` yields `00, 01, 11, 10` with values $(0, 1, 1, 0)$ ($G = 3 = 2^1 + 1$).
- For $k = 2$: $G = 8$ under all 8 depth-dependent orders; over all $2^7 = 128$ per-trie-node orders, $5 \le G \le 8$ with $G = 5 = 2^2 + 1$ attained.

### Algebraic remark (which automata admit Theorem 1?)

For a minimal complete coloured DFA $\mathcal{A}$, a reachable state $q$ possesses two distinct equal-length return words $w_0, w_1 \in A^\ell$ if and only if the strongly connected component (SCC) of $q$ is **not** a single simple cycle: if an SCC contains two distinct simple cycles $c_0, c_1$ routed through $q$ that are not powers of a common primitive word, then $w_0 = c_0 c_1$ and $w_1 = c_1 c_0$ are distinct equal-length return words at $q$. Thus every minimal DFA having a non-monochrome SCC that is not a single simple cycle admits a two-tag exponential family $\mathcal{F}_k$.

---

## 2. Instantiation on the $L$-threshold run-length transducer $\mathcal{T}_{L, w}$

The last-letter automaton above changes the final letter between tags. The founding RLE1 obstruction is sharper: it exhibits two-tag exponential fragmentation even when the head prefix, the entire trailing run $a^t$ of arbitrary length $t \ge 1$, and all $L + 1$ emitted output lengths are **held completely constant**.

### Theorem 2 ($L$-threshold two-tag obstruction with fixed head, tail, and lengths; *standing: proved, computationally checked*)

Let $L \ge 2$, $M = L + 1$, and let $A$ contain three distinct letters $a, b, c$ with $w(a) = 1$. Define
$$Z_0 \;=\; b^L, \qquad Z_1 \;=\; (bc)^{\lfloor L/2 \rfloor}\, b^{L \bmod 2} \quad (\text{alternating } b, c \text{ of length } L \text{ starting with } b).$$
For any integers $k \ge 1$ and $t \ge 1$, define the equal-length family of length $3 + 2k + L + t$:
$$\mathcal{F}_k(L, t) \;=\; \bigl\{\, a b c \, (x_1 c)(x_2 c)\cdots(x_k c) \, Z \, a^t \;:\; x_i \in \{a, b\},\; Z \in \{Z_0, Z_1\} \,\bigr\}.$$
Under the full $(L+1)$-case state-and-length evaluation $\varphi_{L,w}$ of $\mathcal{T}_{L,w}$:
1. All $2^{k+1}$ words share the same head prefix $abc$, the same trailing run $a^t$, and the **exact same $(L+1)$-tuple of emitted output lengths**.
2. $Q_{\varphi_{L,w}}(\mathcal{F}_k(L, t)) = 2$: the two values differ solely in the exit phase on the trailing run $a^t$, namely $(t - 1) \bmod M$ for $Z_0$ versus $t \bmod M$ for $Z_1$.
3. Under every depth-dependent (including lexicographic) alphabet order $\sigma$, $G_{\varphi_{L,w}}(\mathcal{F}_k(L, t), \sigma) = 2^{k+1}$ ($\Gamma = 2^k$).
4. Under every per-trie-node child order $\pi$, $2^k + 1 \le G_{\varphi_{L,w}}(\mathcal{F}_k(L, t), \pi) \le 2^{k+1}$, with $2^k + 1$ attained.
5. Moreover, for every $k \ge 1$ and $t \ge 1$, adding a fresh delimiter $\# < a, b, c$ and concatenating $\# w_1 \# w_2 \cdots \# w_{2^{k+1}}$ as a cyclic text realises $\mathcal{F}_k(L, t)$ in exact lexicographic order as the $(3 + 2k + L + t)$-th LF floor starting from the $\#$-bucket.

**Proof.**
Trace $\mathcal{T}_{L,w}$ across the four segments of $w = abc \cdot u \cdot Z \cdot a^t$:
- *Synchronisation on $abc$:* From entering case $j \in \{0, \dots, L-2\}$, $a \mapsto (a, j+1)$ (length $+1$), $b \mapsto (b, 1)$ ($+1$), $c \mapsto (c, 1)$ ($+1$). From $j = L - 1$, $a \mapsto (a, L)$ ($+1$), $b$ is consumed as count ($+w(b)$, state $\bot$), $c \mapsto (c, 1)$ ($+1$). From $j = L$, $a$ is consumed as count ($+w(a) = +1$, state $\bot$), $b \mapsto (b, 1)$ ($+1$), $c \mapsto (c, 1)$ ($+1$). Thus every entering case synchronises to state $(c, 1)$ after $abc$, with lengths $(3, \dots, 3, 2 + w(b), 3)$ independent of $u, Z, t$.
- *Prefix-invisible middle $u = (x_1 c)\cdots(x_k c)$:* Starting from $(c, 1)$, each $x_i \in \{a, b\}$ differs from $c$ and transitions to $(x_i, 1)$ (length $+1$), after which $c \ne x_i$ transitions back to $(c, 1)$ (length $+1$). Thus both $w_0 = ac$ and $w_1 = bc$ are equal-length return words at $(c, 1)$ adding exactly $+2$ to every entering case's length.
- *Divergent suffix pair $Z_0 a^t$ vs $Z_1 a^t$:* Starting from $(c, 1)$:
  - $Z_0 = b^L$ emits $L$ literals and ends in the count-expecting state $(b, L)$. The first $a$ of $a^t$ is consumed as a count emitting $w(a) = 1$ and moving to $\bot$; the remaining $t - 1$ copies of $a$ advance from phase $0$ through cycles of $L$ literals ($+L$) and one count $a$ ($+w(a) = +1$), emitting total length $t$ and ending in phase $(t - 1) \bmod M$ (symbol $a$ if nonzero, $\bot$ if $0$).
  - $Z_1$ alternates $b, c$ (never reaching phase $L \ge 2$), emits $L$ literals, and ends in $(b, 1)$ or $(c, 1)$ (neither equals $a$). Hence the entire run $a^t$ starts from a literal $a$ (phase $1$), emits total length $t$ (since every count $a$ also has weight $w(a) = 1$), and ends in phase $t \bmod M$.
  Since $M = L + 1 \ge 3$, $t \bmod M \ne (t - 1) \bmod M$, so $\varphi_{L,w}$ takes exactly two values on $\mathcal{F}_k(L, t)$, with identical length vectors across all $L + 1$ entering cases.

Since $Z_0$ and $Z_1$ agree on their first letter $b$ and differ at their second letter ($b$ vs $c$), claims (3) and (4) follow immediately from Theorem 1 applied to the synchronised state $(c, 1)$ (with the active length-state quotient tracked on the fixed-length words).

For claim (5): in the cyclic text $T = \# w_1 \# w_2 \cdots \# w_N$ ($N = 2^{k+1}$), every word $w_i$ is preceded and followed by $\#$, and all $w_i$ have the same length $d$. Walking $d$ backward LF steps from the $\#$-bucket prepends the $d$ letters immediately preceding each `#`, recovering precisely the multiset $\{w_1, \dots, w_N\}$; because LF preserves lexicographic order of the suffixes starting at the current position and every $w_i$ is immediately followed by the smallest symbol `#`, the rows of the $d$-th floor are sorted strictly by the lexicographic order of $w_i$. $\square$

*Remark (arbitrary $w(a)$).* Even when $w(a) \ne 1$, claims (2)–(5) still hold (the two values then differ in exit phase and, when $w(a) \ne 1$, also in output length on $a^t$), and $Q = 2$ is unchanged because the middle $(x_1 c)\cdots(x_k c)$ remains completely invisible.

---

## 3. Computational verification

All results above are independently verified in [`library/constructions/order-vs-fragmentation-check/checker.py`](../constructions/order-vs-fragmentation-check/checker.py):
- **General 2-state binary last-letter DFA:** $k \in \{1, 2, 3\}$, all $2^{k+1}$ depth-dependent orders ($G = 2^{k+1}$) and all $2^{2^{k+1}-1}$ per-trie-node orders ($\min G = 2^k + 1$, $\max G = 2^{k+1}$).
- **$\mathcal{T}_{L, w}$ $Z$-family:** $L \in \{2, 3, 4\}$, $k \in \{1, \dots, 6\}$, $t \in \{1, M, M+1\}$: verified $Q = 2$, identical $(L+1)$-case length vectors across both tags, $G = 2^{k+1}$ across all depth-dependent orders on the $k + 1$ branching depths, exhaustive enumeration of all **98,712** per-trie-node orders across $L \in \{2, 3, 4\}$ and $k \in \{1, 2, 3\}$ ($\min G = 2^k + 1$, $\max G = 2^{k+1}$), and explicit alternating witnesses attaining $G = 2^k + 1$ through $k = 6$.
- **BWT/LF cyclic-text floors:** verified directly for $L = 4$, $k \in \{1, 2, 3, 4\}$, $t \in \{1, 5, 6\}$ (12 cyclic texts, exact match to sorted $\mathcal{F}_k(4, t)$ with $Q = 2, G = 2^{k+1}$).
