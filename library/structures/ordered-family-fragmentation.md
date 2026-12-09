# Ordered-family fragmentation, coarsest convex factor, and the $L$-threshold run-length transducer

- **id:** `ordered-family-fragmentation`
- **kind:** `structure`
- **notation:** Finite alphabet $A$ with total order $<$; free monoid $A^*$ with lexicographic order $<_{\mathrm{lex}}$; finite nonempty family $\mathcal{F} \subseteq A^*$ with linear order $\preceq$; evaluation $\varphi : A^* \to C$ (often a monoid homomorphism $\varphi : A^* \to S$ or complete coloured DFA $(Q, A, \delta, q_0, \lambda)$); distinct-value count $Q_\varphi(\mathcal{F}, \preceq)$; contiguous equal-value run count $G_\varphi(\mathcal{F}, \preceq)$; fragmentation ratio $\Gamma_\varphi(\mathcal{F}, \preceq) = G_\varphi / Q_\varphi$; prefix trie $T(\mathcal{F})$; coarsest convex factor $\chi_\varphi$; $L$-threshold run-length transducer $\mathcal{T}_{L,w}$ ($L \ge 2$, modulus $M = L + 1$, weight map $w : A \to \mathbb{N}$).
- **standing:** definitions with proved structural laws (trie boundary formula, bucket boundary formula, universal property and left-prepend compatibility of $\chi_\varphi$), computationally cross-checked in [`checker.py`](../constructions/order-vs-fragmentation-check/checker.py).
- **statement:** Formalises fragmentation of a word evaluation across ordered families and prefix-trie orders, establishes the exact trie and bucket boundary formulas and the coarsest convex factor $\chi_\varphi$, and defines the standalone $L$-threshold run-length transducer $\mathcal{T}_{L,w}$ independently of any compression format.
- **hypotheses:** $A$ is a finite nonempty alphabet; $\mathcal{F} \subseteq A^*$ is finite and nonempty; $L \ge 2$ is an integer and $w : A \to \mathbb{N}$ is any weight function.
- **sources:**
  - `mibz2-routing-spelling` (`lmmx/mibz2` @ `a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:19Z and 13:30Z)
  - `mibz2-p1-p3` (`lmmx/mibz2` @ `6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z)
  - `mibz2-rle1-pilot` (`lmmx/mibz2` @ `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2` @ `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
- **dependencies:** none (foundational record).

---

## 1. Ordered families and fragmentation metrics

Let $A$ be a finite alphabet, $\mathcal{F} \subseteq A^*$ a finite nonempty set of words, $\preceq$ a linear order listing $\mathcal{F}$ as $w_1 \prec w_2 \prec \dots \prec w_n$, and $\varphi : A^* \to C$ any evaluation map into a set $C$ of values (tags/colours).

- **Distinct-value count:** $Q_\varphi(\mathcal{F}) = |\{\varphi(w) : w \in \mathcal{F}\}|$.
- **Contiguous-run count:**
  $$G_\varphi(\mathcal{F}, \preceq) \;=\; 1 + \sum_{i=1}^{n-1} [\,\varphi(w_i) \ne \varphi(w_{i+1})\,],$$
  the number of maximal contiguous equal-value runs in $(\varphi(w_1), \dots, \varphi(w_n))$.
- **Fragmentation ratio:** $\Gamma_\varphi(\mathcal{F}, \preceq) = G_\varphi(\mathcal{F}, \preceq) / Q_\varphi(\mathcal{F}) \ge 1$.

We say $\varphi$ is **convex on $(\mathcal{F}, \preceq)$** if $G_\varphi(\mathcal{F}, \preceq) = Q_\varphi(\mathcal{F})$ (equivalently $\Gamma_\varphi = 1$): every fibre $\varphi^{-1}(c) \cap \mathcal{F}$ is a contiguous interval of $(\mathcal{F}, \preceq)$.

### Hierarchy of trie-compatible orders

Let $T(\mathcal{F})$ be the prefix trie of $\mathcal{F}$, whose vertices are all prefixes of words in $\mathcal{F}$. At each vertex $v \in T(\mathcal{F})$, its ordered children consist of:
- a terminal sentinel leaf $\bot_v$ if $v \in \mathcal{F}$ (placed first, so every proper prefix precedes its extensions, matching $<_{\mathrm{lex}}$), followed by
- one child subtree $T_a(v)$ for each letter $a \in A$ such that $va$ is a vertex of $T(\mathcal{F})$.

A **per-trie-node child order** $\pi = (\pi_v)_{v \in T(\mathcal{F})}$ assigns an independent linear order $\pi_v$ to the outgoing letters at each vertex $v$ and orders $\mathcal{F}$ by the resulting depth-first leaf traversal. Within this class sit two natural subclasses:

1. **Depth-dependent (level-uniform) alphabet orders** $\sigma = (\sigma_1, \sigma_2, \dots)$: $\pi_v$ depends only on the depth $|v| + 1$ (every node at depth $j$ compares the $(j+1)$-st letter using the same permutation $\sigma_{j+1}$ of $A$).
2. **Lexicographic orders** $<_{\mathrm{lex}}$: $\sigma_1 = \sigma_2 = \dots = \sigma$ is a single fixed total order on $A$.

Thus $\text{lexicographic} \subsetneq \text{depth-dependent} \subsetneq \text{per-trie-node} \subsetneq \text{all permutations of }\mathcal{F}$.

---

## 2. Exact prefix-trie and bucket boundary formulas

### Proposition 2.1 (Prefix-trie boundary formula; *standing: proved, computationally checked*)

For any finite nonempty family $\mathcal{F} \subseteq A^*$, evaluation $\varphi : A^* \to C$, and per-trie-node child order $\pi$:
$$G_\varphi(\mathcal{F}, \pi) \;=\; 1 + \sum_{v \in T(\mathcal{F})} \sum_{i=1}^{\deg(v)-1} [\,\mathrm{last}_\pi(v_i) \ne \mathrm{first}_\pi(v_{i+1})\,],$$
where $v_1, \dots, v_{\deg(v)}$ are the children of $v$ in order $\pi_v$ (with $\bot_v$ first if $v \in \mathcal{F}$), and $\mathrm{first}_\pi(u), \mathrm{last}_\pi(u)$ denote the values of $\varphi$ at the first and last words of the subtree rooted at $u$ in the traversal $\pi$.

**Proof.** Every pair $(w_r, w_{r+1})$ of adjacent words in the depth-first traversal $\pi$ has a unique lowest common ancestor $v = \mathrm{lca}(w_r, w_{r+1})$ in $T(\mathcal{F})$. Since the traversal visits each child subtree of $v$ contiguously in order $v_1, \dots, v_{\deg(v)}$, the pair $(w_r, w_{r+1})$ crosses between two consecutive children $v_i$ and $v_{i+1}$ of $v$, with $w_r$ the last word in $v_i$ and $w_{r+1}$ the first word in $v_{i+1}$. Conversely, each adjacent child boundary $(v_i, v_{i+1})$ at any vertex $v$ produces a unique adjacent word pair $(w_r, w_{r+1})$ whose lowest common ancestor is $v$. Hence the indicator sum over $r \in \{1, \dots, |\mathcal{F}| - 1\}$ partitions bijectively across the internal child boundaries of $T(\mathcal{F})$. $\square$

### Proposition 2.2 (Bucket-reordering boundary formula; *standing: proved, computationally checked*)

Suppose $\mathcal{F}$ is partitioned into $m$ nonempty contiguous buckets $B_1, \dots, B_m$, each retaining its internal order with internal change count $g_i = G_\varphi(B_i) - 1$, first value $f_i$, and last value $\ell_i$. For any permutation $\pi \in S_m$ concatenating the buckets as $B_{\pi(1)} \cdots B_{\pi(m)}$:
$$G_\varphi(B_{\pi(1)} \cdots B_{\pi(m)}) \;=\; 1 + \sum_{i=1}^m g_i + \sum_{k=1}^{m-1} [\,\ell_{\pi(k)} \ne f_{\pi(k+1)}\,].$$
In particular, reordering $m$ whole buckets changes $G_\varphi$ by at most $m - 1$; internal changes $\sum_{i=1}^m g_i$ are invariant under bucket permutation.

**Proof.** Adjacent pairs inside each $B_i$ contribute $g_i$ changes regardless of $\pi$, and the $m - 1$ inter-bucket joins contribute $[\ell_{\pi(k)} \ne f_{\pi(k+1)}] \in \{0, 1\}$. $\square$

---

## 3. Coarsest convex factor $\chi_\varphi$

Fix a total order $<$ on $A$ and the induced lexicographic order $<_{\mathrm{lex}}$ on $A^*$. Define an equivalence relation $\sim_\chi$ on $A^*$ by:
$$u \sim_\chi v \;\iff\; \forall w \in A^*,\; \bigl(\min(u, v) \le_{\mathrm{lex}} w \le_{\mathrm{lex}} \max(u, v) \implies \varphi(w) = \varphi(u)\bigr).$$
Let $\chi_\varphi : A^* \to A^*/{\sim_\chi}$ be the quotient map sending each word to its maximal lexicographically convex component inside its $\varphi$-fibre.

### Proposition 3.1 (Universal property and left-prepend compatibility of $\chi_\varphi$; *standing: proved*)

1. **Reflexivity, symmetry, transitivity, and convexity:** $\sim_\chi$ is an equivalence relation refining $\ker\varphi$, so $\varphi = \psi \circ \chi_\varphi$ for a unique map $\psi$, and every $\chi_\varphi$-class is convex in $(A^*, <_{\mathrm{lex}})$.
2. **Coarsest convex factor:** If $\theta : A^* \to D$ has convex fibres in $(A^*, <_{\mathrm{lex}})$ and $\varphi$ factors through $\theta$, then $\theta$ refines $\chi_\varphi$ (i.e., $\chi_\varphi$ factors through $\theta$).
3. **Compatibility with left-prepending (left congruence):** For every letter $c \in A$ and words $u, v \in A^*$,
   $$u \sim_\chi v \;\implies\; c u \sim_\chi c v$$
   whenever $\ker\varphi$ is left-compatible with prepending (in particular, for every monoid homomorphism $\varphi : A^* \to S$ and for the full boundary-case evaluation $\varphi_{L,w}$ below).

**Proof.**
(1) Clearly $\sim_\chi$ is reflexive and symmetric. If $u \sim_\chi v$ and $v \sim_\chi w$, then $\varphi(u) = \varphi(v) = \varphi(w)$ and every word between $\min(u, w)$ and $\max(u, w)$ lies either between $u$ and $v$ or between $v$ and $w$, so its $\varphi$-value equals $\varphi(u)$. Each equivalence class is an interval by definition.
(2) If $\theta(u) = \theta(v)$, convexity of $\theta^{-1}(\theta(u))$ implies $\theta(w) = \theta(u)$ for every $w$ between $u$ and $v$; since $\varphi$ factors through $\theta$, $\varphi(w) = \varphi(u)$ for every such $w$, so $u \sim_\chi v$.
(3) Suppose $u \le_{\mathrm{lex}} v$ and $u \sim_\chi v$. Any word $z \in A^*$ with $cu \le_{\mathrm{lex}} z \le_{\mathrm{lex}} cv$ must begin with $c$ (since $cu$ and $cv$ both begin with $c$), so $z = cw$ for some $w \in A^*$ satisfying $u \le_{\mathrm{lex}} w \le_{\mathrm{lex}} v$. Since $u \sim_\chi v$, $\varphi(w) = \varphi(u)$. By left-compatibility of $\ker\varphi$, $\varphi(cw) = \varphi(cu)$. Hence $cu \sim_\chi cv$. $\square$

*Remark (relativised to a floor).* The same argument holds when $\sim_\chi$ is restricted to a finite family $\mathcal{F}$ closed under the observed predecessor map: if every surviving $cw \in c\mathcal{F}$ comes from $w \in \mathcal{F}$, the number of $\chi_\varphi$-classes on $\mathcal{F}$ is exactly $G_\varphi(\mathcal{F}, <_{\mathrm{lex}})$.

---

## 4. The abstract $L$-threshold run-length transducer $\mathcal{T}_{L, w}$

To state the founding run-length examples without reference to any compression format, fix an integer threshold $L \ge 2$, modulus $M = L + 1$, a finite alphabet $A$, and a weight map $w : A \to \mathbb{N}$.

### Definition 4.1 ($\mathcal{T}_{L, w}$ state machine and length output)

The deterministic length-emitting transducer $\mathcal{T}_{L, w}$ has state set
$$Q_L \;=\; \{\bot\} \;\cup\; \bigl(A \times \{1, \dots, L\}\bigr),$$
where $\bot = (\text{none}, 0)$ is the idle state (phase $0$), $(b, r)$ for $1 \le r < L$ records an active run of $r$ copies of $b$, and $(b, L)$ is the count-expecting state after $L$ consecutive copies of $b$. On reading $x \in A$, the transition and emitted length $\Delta \in \mathbb{N}$ are:
$$\bigl((b, r),\, x\bigr) \;\longmapsto\; \begin{cases} \bigl(\bot,\; w(x)\bigr) & \text{if } r = L \quad\text{(count consumed, reset to idle)}, \\ \bigl((b, r + 1),\; 1\bigr) & \text{if } 1 \le r < L \text{ and } x = b, \\ \bigl((x, 1),\; 1\bigr) & \text{otherwise (idle or } x \ne b\text{)}. \end{cases}$$

### Definition 4.2 (Representative entering cases and full evaluation $\varphi_{L, w}$)

When a nonempty word $u \in A^+$ with first letter $h = u_1$ is entered in an unknown state, its output length and exit state depend on the entering state only through $M = L + 1$ boundary cases $j \in \{0, 1, \dots, L\}$:
- $j = 0$: fresh or non-$h$ literal entry, starting from $\bot$;
- $1 \le j \le L - 1$: continuing a run of $j$ copies of $h$, starting from $(h, j)$;
- $j = L$: pending-count entry, starting from $(b', L)$ (for output length and exit state, $b'$ is immaterial: $u_1$ is consumed as count $w(u_1)$ and the machine moves immediately to $\bot$).

Let $\mathrm{run}_{L,w}(u, j) = (\mathrm{len}_j(u),\, \mathrm{exit}_j(u)) \in \mathbb{N} \times Q_L$ be the emitted output length and exit state from entering case $j$. The **full state-and-length evaluation** of $u \in A^+$ is the $(L+1)$-tuple
$$\varphi_{L,w}(u) \;=\; \bigl(\mathrm{run}_{L,w}(u, 0),\; \dots,\; \mathrm{run}_{L,w}(u, L)\bigr).$$
Because $\varphi_{L,w}(u)$ records the complete input-state-to-output-state-and-length map of $u$ on every relevant entering class, $\ker\varphi_{L,w}$ is a congruence under word concatenation (and in particular left-compatible with prepending).

*Instantiation note (bzip2 RLE1).* Setting $L = 4$ ($M = 5$), $A = \{0, \dots, 255\}$, and $w(a) = a$ recovers the bzip2 RLE1 decoding transducer of `mibz2-rle1-pilot` and `mibz2-cut-cocycle`. All theorems in this record family hold for general $L \ge 2$ and require no bzip2-specific knowledge.

### Small worked example ($L = 2$, $M = 3$, $A = \{a, b\}$, $w(a) = 1$, $w(b) = 2$)

For $u = aab$ (head $a$, length $3$), the $M = 3$ entering cases produce:
- $j = 0$ (idle): $a \to (a,1)$ (+1), $a \to (a,2)$ (+1), $b \to \bot$ (+2); total $(4, \bot)$.
- $j = 1$ (from $(a,1)$): $a \to (a,2)$ (+1), $a \to \bot$ (+1), $b \to (b,1)$ (+1); total $(3, (b,1))$.
- $j = 2$ (pending count): $a \to \bot$ (+1), $a \to (a,1)$ (+1), $b \to (b,1)$ (+1); total $(3, (b,1))$.

---

## 5. Verification

Verified by [`library/constructions/order-vs-fragmentation-check/checker.py`](../constructions/order-vs-fragmentation-check/checker.py):
- Proposition 2.1 checked on 500 random equal-length and non-prefix-free families under both standard lexicographic and random per-trie-node orders (0 discrepancies).
- Proposition 2.2 checked across 50 random multi-bucket instances over all bucket permutations (0 discrepancies).
