# Shared-prefix weighted transducer actions: minimal child payloads, prepend survival, nesting, and decoder-vs-construction separation

- **id:** `shared-prefix-transducer-actions`
- **kind:** `construction` (with proved characterisations, obstructions, and counterexamples)
- **notation:**
  - $\mathcal{T} = (Q, \Sigma, \delta, \lambda)$: deterministic sequential transducer with finite state set $Q$, finite input alphabet $\Sigma$, transition function $\delta : Q \times \Sigma \to Q$ extended to $Q \times \Sigma^*$, and weight function $\lambda : Q \times \Sigma \to M$ into a monoid $(M, \cdot, 1)$ extended by $\lambda(q, \varepsilon) = 1$ and $\lambda(q, uv) = \lambda(q, u) \cdot \lambda(\delta(q, u), v)$.
  - $\Phi(w) : Q \to Q \times M$, $q \mapsto (\delta(q, w), \lambda(q, w))$: full transducer action of $w \in \Sigma^*$ (a monoid homomorphism $\Sigma^* \to Q^Q \ltimes M^Q$); $\Phi(w)|_E$ denotes its restriction to an allowed entering-state set $E \subseteq Q$.
  - $R_E(U) := \delta(E, U) = \{\delta(q, U) : q \in E\} \subseteq Q$: reachable exit states of $U$ from $E$.
  - $A_E(U, s) := \{\lambda(q, U) : q \in E,\; \delta(q, U) = s\} \subseteq M$: set of prefix left-multipliers reaching exit $s \in R_E(U)$ from $E$.
  - $m_1 \sim_A m_2 \iff \forall a \in A,\; a \cdot m_1 = a \cdot m_2$: left-multiplier equivalence on $M$ induced by $A \subseteq M$.
  - For bzip2 RLE1 over $\{0, \dots, q-1\}$: states $Q = \{I\} \cup \{(c, k) : 0 \le c < q,\; 1 \le k \le 4\}$ ($|Q| = 4q+1$), additive output-length monoid $M = (\mathbb{Z}_{\ge 0}, +, 0)$, eager emission as in `mibz2-cut-cocycle`.
- **standing:** `independently-proved` (Theorems 1–6 and Propositions 1–2 proved below) with `computational-evidence` (`research/composition-and-summaries/shared-prefix-transducer-actions/verify_shared_prefix_actions.py`, `report.txt`); `source-stated` items explicitly marked with commit pins.
- **statement:** Given a shared-prefix family $W_i = U \cdot V_i$ ($i = 1, \dots, k$) evaluated on allowed entering states $E \subseteq Q$ when $U$'s action $\Phi(U)|_E$ is stored once, the exact canonical minimal child payload for $V_i$ is the exit map $\delta(\cdot, V_i)|_{R_E(U)}$ paired with the left-multiplier quotient $[\lambda(s, V_i)]_{\sim_{A_E(U, s)}}$ for each $s \in R_E(U)$ — collapsing to the restricted action $\Phi(V_i)|_{R_E(U)}$ whenever $M$ is left-cancellative (Theorem 1), with tight general counter rank $|R_Q(U)|$ (Theorem 2). Full-$Q$ reachable-exit and left-multiplier reductions survive arbitrary further prepends $P \cdot (U \cdot V_i)$ unconditionally by associativity, whereas entering-state restrictions $E_0 \subsetneq Q$ fail under prepends in two distinct ways (Theorem 3). Under nesting of shared rules, unmaterialised references lose $O(1)$ evaluation ($\Omega(D)$ lookup depth), whereas materialised restricted-action payloads preserve $O(1)$ evaluation and $O(|R_Q(U_{\mathrm{outer}})|)$ child construction, yet an inner synchronising phase re-expands to the outer prefix's reachable-exit rank under a non-synchronising outer prepend (Theorem 4). For RLE1 ($q \ge 2$), $|R_Q(U)| \in \{1, 2, 5\}$, homogeneous prefixes ($|R_Q(U)| = 5$) still collapse to counter rank 2, and a 1-counter-plus-finite-tag child payload exists if and only if $U$ is synchronising ($|R_Q(U)| = 1$) (Theorem 5). Finally, full transducer action equality $\equiv_\Phi$ is a two-sided congruence safe for decoder sharing, strictly coarser than byte-word equality and strictly separate from equality of next construction moves in right-end induction (Theorem 6).
- **hypotheses:** Deterministic total sequential transducer $\mathcal{T} = (Q, \Sigma, \delta, \lambda)$ over a monoid $(M, \cdot, 1)$; left-cancellativity of $M$ assumed explicitly where stated (holds for $(\mathbb{Z}_{\ge 0}, +, 0)$, $\Gamma^*$, and affine CRC groups $\mathrm{AGL}_1(\mathbb{F}_2^{32})$, fails for Boolean OR and tropical max). For Theorem 6, circular right-end BWT induction on primitive strings.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`)
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md`
- **dependencies:** `docs/REMIT.md`, `sources/registry.tsv`

---

## 1. Exact minimal child payload for a shared-prefix family

Consider a single shared prefix $U \in \Sigma^*$ concatenated with $k$ suffixes $V_1, \dots, V_k \in \Sigma^*$, forming $W_i = U \cdot V_i$, where the entering state is guaranteed to lie in $E \subseteq Q$. Store the shared header
$$H_E(U) := \Phi(U)|_E : E \to R_E(U) \times M, \qquad q \mapsto (\delta(q, U), \lambda(q, U))$$
once for the entire family.

### Theorem 1 (Canonical child quotient — `independently-proved`; Check 1)

Fix $U \in \Sigma^*$ and $E \subseteq Q$. For each $s \in R_E(U)$, let $A_s := A_E(U, s) = \{\lambda(q, U) : q \in E,\; \delta(q, U) = s\}$, and define the canonical child payload of a suffix $V \in \Sigma^*$ to be
$$\Pi_{E, U}(V) := \Big(\big(\delta(s, V),\; [\lambda(s, V)]_{\sim_{A_s}}\big)\Big)_{s \in R_E(U)}.$$
Then:
1. **Exactness and minimality (arbitrary monoid $M$):** For all $V_1, V_2 \in \Sigma^*$,
   $$\Phi(U \cdot V_1)|_E = \Phi(U \cdot V_2)|_E \iff \Pi_{E, U}(V_1) = \Pi_{E, U}(V_2).$$
   Hence $\Pi_{E, U}(V_i)$ is the minimal sufficient statistic of $V_i$ for reconstructing $\Phi(U \cdot V_i)|_E$ given $H_E(U)$: any valid child encoding must assign distinct codes to suffixes with distinct $\Pi_{E, U}(V_i)$.
2. **Left-cancellative specialisation:** If $M$ is left-cancellative (e.g., output length $(\mathbb{Z}_{\ge 0}, +, 0)$, output strings $\Gamma^*$, or the invertible affine CRC group $\mathrm{AGL}_1(\mathbb{F}_2^{32})$), then every $\sim_{A_s}$ is equality on $M$ (since $A_s \neq \emptyset$ for $s \in R_E(U)$), so
   $$\Pi_{E, U}(V) = \Phi(V)|_{R_E(U)} : R_E(U) \to Q \times M.$$
   Reconstruction at any $q \in E$ takes strictly $O(1)$ work (two lookups and one monoid multiplication): look up $(s, a) = H_E(U)(q)$, look up $(t, b) = \Phi(V_i)|_{R_E(U)}(s)$, return $(t, a \cdot b)$.
3. **Strictness when $M$ is not left-cancellative:** When $M$ fails left-cancellativity, $\Pi_{E, U}(V)$ can be strictly smaller than $\Phi(V)|_{R_E(U)}$.

**Proof.**
($\Leftarrow$) For any $q \in E$, put $s = \delta(q, U) \in R_E(U)$ and $a = \lambda(q, U) \in A_s$. If $\Pi_{E, U}(V_1) = \Pi_{E, U}(V_2)$, then $\delta(q, U V_1) = \delta(s, V_1) = \delta(s, V_2) = \delta(q, U V_2)$ and $a \cdot \lambda(s, V_1) = a \cdot \lambda(s, V_2)$ since $a \in A_s$.

($\Rightarrow$) Fix $s \in R_E(U)$ and $a \in A_s$. By definition of $A_s$, there exists $q \in E$ with $\delta(q, U) = s$ and $\lambda(q, U) = a$. Equating $\Phi(U V_1)(q) = \Phi(U V_2)(q)$ gives $\delta(s, V_1) = \delta(s, V_2)$ and $a \cdot \lambda(s, V_1) = a \cdot \lambda(s, V_2)$. As $a \in A_s$ is arbitrary, $\lambda(s, V_1) \sim_{A_s} \lambda(s, V_2)$.

When $M$ is left-cancellative and $s \in R_E(U)$, pick any $a \in A_s \neq \emptyset$; then $a \cdot m_1 = a \cdot m_2 \implies m_1 = m_2$, so $\sim_{A_s}$ is identity. For part 3, take the 2-state Boolean-OR transducer ($Q = \{0, 1\}$, $\Sigma = \{a, b\}$, $M = (\{0, 1\}, \lor, 0)$) with $\delta(q, a) = 0, \lambda(q, a) = 1$ and $\delta(q, b) = 1, \lambda(q, b) = q$. On $U = a$ and $E = Q$, we have $R_Q(a) = \{0\}$ and $A_Q(a, 0) = \{1\}$, which is absorbing for $\lor$. Thus $V_1 = \varepsilon$ and $V_2 = a$ satisfy $\Phi(V_1)(0) = (0, 0) \neq (0, 1) = \Phi(V_2)(0)$, yet $\Phi(a V_1) = \Phi(a V_2) = \{0 \mapsto (0, 1), 1 \mapsto (0, 1)\}$ and $\Pi_{Q, a}(V_1) = \Pi_{Q, a}(V_2)$ (the weight coordinate is completely erased). $\square$

### Theorem 2 (General full-rank-$r$ tightness — `independently-proved`; Check 2)

For every integer $r \ge 1$, there exists an $r$-state deterministic additive transducer $\mathcal{T}_r$ over $\Sigma = \{0, 1\}$ with weights in $(\mathbb{Z}_{\ge 0}, +, 0)$ and a prefix $U$ with $|R_Q(U)| = r$ such that the realised child payloads $\{\Phi(V)|_{R_Q(U)} : V \in \Sigma^*\}$ contain a full rank-$r$ integer lattice $\mathbb{Z}_{\ge 0}^r$ of weight vectors all sharing the identical exit-state map. Consequently, no general transducer representation of the form (finite tag $+$ fewer than $|R_Q(U)|$ unbounded integer counters) can exist.

**Proof.**
Set $Q = \mathbb{Z}/r\mathbb{Z}$, $\Sigma = \{0, 1\}$, $\delta(q, 0) = q + 1 \pmod r$ with $\lambda(q, 0) = 0$, and $\delta(q, 1) = q$ with $\lambda(q, 1) = \mathbf{1}_{q = 0}$. Take $U = 0$ (a bijection on $Q$, so $R_Q(U) = Q$ and $|R_Q(U)| = r$). For each $j \in \{0, \dots, r-1\}$, define the basis word
$$g_j := 0^{(r - j) \bmod r} \cdot 1 \cdot 0^j.$$
Starting from any state $q \in Q$, reading $0^{(r-j)\bmod r}$ lands at $(q - j) \bmod r$ with weight $0$; reading $1$ leaves the state unchanged and emits $1$ iff $q = j$; reading $0^j$ returns to $q$ with weight $0$. Hence $\delta(q, g_j) = q$ and $\lambda(q, g_j) = \mathbf{1}_{q = j}$ (the $j$-th standard basis vector $e_j$). For every $(c_0, \dots, c_{r-1}) \in \mathbb{Z}_{\ge 0}^r$, the word $V(c) := g_0^{c_0} \cdots g_{r-1}^{c_{r-1}}$ has identity exit map and exact weight vector $c \in \mathbb{Z}_{\ge 0}^r$. For any $K \ge 1$, $(K+1)^r$ distinct lattice points lie in $\{0, \dots, K\}^r$; a $(r-1)$-parameter linear family with $T$ finite tags meets this grid in at most $T (K+1)^{r-1}$ points, contradiction for $K \ge T$. $\square$

*(Remark: Theorem 2 shows why $|R_E(U)|$ is the universal lower bound, while Theorem 5 below shows that transducer-specific structure can compress the realisable image $\{\Phi(V)|_{R_E(U)} : V \in \Sigma^*\}$ strictly below $|R_E(U)|$, as occurs for homogeneous prefixes in RLE1 where $|R_Q(b^m)| = 5$ collapses to counter rank 2.)*

---

## 2. Which reductions depend on $U$'s reachable exits, and which survive further prepends?

Suppose a shared-prefix rule $W_i = U \cdot V_i$ was built with entering-state assumption $E_0 \subseteq Q$, and later receives a further prepend $P \in \Sigma^*$ on the left, forming $P \cdot U \cdot V_i$, evaluated on entering states $E' \subseteq Q$.

### Theorem 3 (Prepend survival and two failure modes — `independently-proved`; Check 4)

1. **Unconditional survival of full-$Q$ reachable-exit and left-multiplier reductions:** For every $P \in \Sigma^*$ and every $E' \subseteq Q$:
   - $R_{E'}(P \cdot U) = \delta(\delta(E', P), U) \subseteq \delta(Q, U) = R_Q(U)$; and
   - for every $s \in R_{E'}(P \cdot U)$, every left multiplier reaching $s$ under $P \cdot U$ has the form $b \cdot a$ with $b \in M$ and $a \in A_Q(U, s)$.
   By associativity of $M$, if $\lambda(s, V_1) \sim_{A_Q(U, s)} \lambda(s, V_2)$, then $(b \cdot a) \cdot \lambda(s, V_1) = b \cdot (a \cdot \lambda(s, V_1)) = b \cdot (a \cdot \lambda(s, V_2)) = (b \cdot a) \cdot \lambda(s, V_2)$.
   Therefore, **every reduction obtained from full-$Q$ reachable exits $R_Q(U)$ and full-$Q$ left-multiplier classes $\sim_{A_Q(U, s)}$ survives arbitrary further prepends $P \in \Sigma^*$ unconditionally**, provided $H_Q(U) = \Phi(U)|_Q$ is kept for all $Q$.
2. **Exact survival criterion for a restricted entering set $E_0 \subsetneq Q$:** A child payload pruned to $\Pi_{E_0, U}(V_i)$ survives all prepends $P \in \mathcal{P}$ from entering states $E'$ if $\delta(E', \mathcal{P}) \subseteq E_0$ (sufficient; for left-cancellative $M$, the exact exit-set condition is $\delta(\delta(E', \mathcal{P}), U) \subseteq R_{E_0}(U)$). For arbitrary prepends $\mathcal{P} = \Sigma^*$ starting from a fixed initial state $q_0$, the minimal safe entering set is the reachable sub-automaton $Q_{\mathrm{reach}}(q_0) = \delta(q_0, \Sigma^*)$ (which equals all of $Q$ for RLE1).
3. **Failure of $E_0 \subsetneq Q$ under prepends — two minimal obstructions:**
   - **Mode A (new exit state outside $R_{E_0}(U)$; RLE1 binary witness, $q = 2$, $E_0 = \{I\}$):** Let $U = 01$, $V_1 = 11100$, $V_2 = 0110$, and $P = 000$. From $I$, $R_{\{I\}}(01) = \{(1, 1)\}$ and $\Phi(U V_1)(I) = \Phi(U V_2)(I) = ((0, 1), 6)$. Yet $R_Q(01) = \{I, (1, 1)\}$: prepending $P = 000$ sends $I \xrightarrow{000} (0, 3) \xrightarrow{01} I$, exposing the pruned exit $I \notin R_{\{I\}}(01)$ and separating
     $$\Phi(P U V_1)(I) = ((0, 2), 10) \neq ((0, 1), 9) = \Phi(P U V_2)(I).$$
   - **Mode B (new left multiplier with identical exit set; 2-state Boolean-OR witness):** Let $Q = \{0, 1\}$, $\Sigma = \{0, 1\}$, $M = (\{0, 1\}, \lor, 0)$, with $\delta(q, 0) = 0$, $\lambda(0, 0) = 1$, $\lambda(1, 0) = 0$, and $\delta(q, 1) = 1$, $\lambda(q, 1) = 0$. Take $E_0 = \{0\}$, $U = 0$, $P = 1$, $V_1 = \varepsilon$, $V_2 = 0$. Here $R_{E_0}(U) = R_Q(U) = \{0\}$ (NO new exit state!), yet $A_{E_0}(U, 0) = \{1\} \subsetneq \{0, 1\} = A_Q(U, 0)$. From state $0$, $\Phi(U V_1)(0) = \Phi(U V_2)(0) = (0, 1)$, but prepending $P = 1$ yields $\Phi(P U V_1)(0) = (0, 0) \neq (0, 1) = \Phi(P U V_2)(0)$.

**Proof.**
Part 1 follows directly from $\delta(E', P) \subseteq Q$, hence $\delta(\delta(E', P), U) \subseteq \delta(Q, U) = R_Q(U)$, and $(b \cdot a) \cdot m = b \cdot (a \cdot m)$ by associativity. Part 2 follows immediately from Theorem 1 applied to the induced entering set $\delta(E', \mathcal{P})$. Part 3 is verified directly by tracing the transitions above (and exhaustively checked in Check 4). $\square$

---

## 3. What happens when a shared rule becomes a child (or winner) of another?

Consider a depth-$D$ hierarchy of shared-prefix rules where a rule $W^{(t-1)}_i = U_{t-1} \cdot V^{(t-1)}_i$ from phase $t-1$ becomes a child of phase $t$ with outer winner $U_t$: $W^{(t)}_j = U_t \cdot W^{(t-1)}_i$ (or becomes the new winner $U_t = W^{(t-1)}_i$).

### Theorem 4 (Nesting trade-off, materialised closure, and re-expansion — `independently-proved`; Check 5)

1. **Obstruction for reference-only (unmaterialised) nesting:** If a nested shared-prefix rule stores only a pointer `(phase, i)` to $W^{(t-1)}_i$ without materialising $\Phi(W^{(t-1)}_i)|_{R_Q(U_t)}$, then evaluating $\Phi(W^{(D)})(q)$ takes $\Omega(D)$ sequential lookups in the worst case — losing $O(1)$ dispatch. *Witness:* in the 2-state XOR transducer ($Q = \{0, 1\}$, $M = (\mathbb{Z}/2\mathbb{Z}, \oplus, 0)$, $\delta(q, 0) = q \oplus 1, \lambda(q, 0) = 0$; $\delta(q, 1) = q, \lambda(q, 1) = q$), for $W_D = U_D \cdots U_1 \cdot 1$ with each $U_t \in \{\varepsilon, 0\}$, toggling any single $U_t$ flips the output bit at state $0$; thus any pointer-following evaluator without precomputed summaries must inspect all $D$ levels. (Even for $|Q| = 1$ plain word length, adding $D$ unmaterialised prefix lengths requires $\Omega(D)$ additions.)
2. **Exact construction — materialised nesting:** Store $H_Q(U_t) = \Phi(U_t)|_Q$ once per phase and materialise each child payload $\pi^{(t)}_j := \Phi(V^{(t)}_j)|_{R_Q(U_t)}$ at phase creation (for left-cancellative $M$; or $\Pi_{Q, U_t}(V^{(t)}_j)$ in general). Then:
   - **Query time is strictly $O(1)$ at every depth $D$:** 2 table lookups and 1 monoid product.
   - **Child nesting ($V^{(t)}_j = W^{(t-1)}_i$) costs $O(|R_Q(U_t)|)$:** evaluate the existing $O(1)$-query object $W^{(t-1)}_i$ at each $s \in R_Q(U_t)$ (valid by Theorem 3(1) because $s \in Q$), independent of $D$ and of $|R_Q(U_{t-1})|$.
   - **Winner nesting ($U_t = W^{(t-1)}_i$) costs $O(|Q|)$ once per phase** (amortised $O(|Q|/k)$ per child; $O(1)$ in RLE1 via `nf_compose`), and satisfies **exit-set monotonicity**: $|R_Q(U_t)| = |\delta(R_Q(U_{t-1}), V^{(t-1)}_i)| \le |R_Q(U_{t-1})|$.
3. **Obstruction — re-expansion of synchronised inner phases under non-synchronising outer prefixes:** Inner-phase synchronisation ($|R_Q(U_{\mathrm{inner}})| = 1$) does **not** preserve 1-entry child payloads when nested under a non-synchronising outer prefix $U_{\mathrm{outer}}$ ($|R_Q(U_{\mathrm{outer}})| > 1$). Specifically:
   - Exit states still synchronise because synchronising words form a **two-sided ideal** ($|\delta(Q, U_{\mathrm{outer}} U_{\mathrm{inner}} V)| \le |\delta(Q, U_{\mathrm{inner}})| = 1$).
   - Weights do **not** collapse: $\lambda(s, U_{\mathrm{inner}} V) = \lambda(s, U_{\mathrm{inner}}) \cdot \lambda(s^*, V)$ still depends on $s \in R_Q(U_{\mathrm{outer}})$ through $\lambda(s, U_{\mathrm{inner}})$ *before* synchronisation occurs inside $U_{\mathrm{inner}}$.
   - **RLE1 re-expansion witness ($q = 2$):** For $x \ge 1, y \ge 0$, every $U_{\mathrm{inner}}^{(x, y)} = (11100001)^x (1^5)^y 0$ is globally synchronising ($R_Q(U_{\mathrm{inner}}^{(x, y)}) = \{(0, 1)\}$), so every inner child $W^{(x, y)} = U_{\mathrm{inner}}^{(x, y)} \cdot 01$ has a **1-entry (rank-1)** inner child payload. Yet nested as children of $U_{\mathrm{outer}} = 01$ ($R_Q(01) = \{I, (1, 1)\}$), all $W^{(x, y)}$ share the single constant exit state $(1, 1)$ while their length pairs on $\{I, (1, 1)\}$ are
     $$\big(\ell(I, W^{(x, y)}),\; \ell((1, 1), W^{(x, y)})\big) = (8x + 5y + 3,\; 7x + 5y + 3),$$
     spanning a **rank-2 lattice**. Conversely, if $U_{\mathrm{outer}}$ IS synchronising, any non-synchronising inner rule collapses immediately to a 1-entry outer child payload.

**Proof.**
Part 1 follows from standard Boolean sensitivity (all $D$ prefix bits have influence 1 on the output bit at state $0$). Part 2 follows inductively from Theorem 1 and Theorem 3(1): each constructed rule supports $O(1)$ evaluation on all of $Q$, so building the next level's header takes $|Q|$ $O(1)$-calls and building each child takes $|R_Q(U_t)|$ $O(1)$-calls. For Part 3, from $I$ vs $(1, 1)$, each copy of $11100001$ maps $I \to I$ (length $8$) and $(1, 1) \to (1, 1)$ (length $7$); each copy of $1^5$ fixes both states (length $5$); the trailing $0$ merges both to $(0, 1)$ (length $1$), and any state in $Q$ merges onto $\{I, (1, 1)\}$ during the first $11100001$ (since $x \ge 1$), so $R_Q(U_{\mathrm{inner}}^{(x, y)}) = \{(0, 1)\}$; finally $01$ from $(0, 1)$ emits length $2$ and exits at $(1, 1)$. The determinant $\det\binom{8\ 5}{7\ 5} = 5 \neq 0$ establishes rank 2. $\square$

---

## 4. Sharp specialisation to RLE1: three regimes and the rank-1 vs rank-2 dichotomy

Specialise to the eager RLE1 length-and-exit transducer over alphabet $\{0, \dots, q-1\}$ ($q \ge 2$, $|Q| = 4q+1$, $M = (\mathbb{Z}_{\ge 0}, +, 0)$; pinned in `mibz2-rle1-pilot` and `mibz2-cut-cocycle`).

### Theorem 5 (RLE1 three-regime classification and sharp rank dichotomy — `independently-proved`; Check 3)

For every nonempty prefix $U \in \Sigma^+$ in RLE1 ($q \ge 2$):

1. **Exact three-regime partition:** $|R_Q(U)| \in \{1, 2, 5\}$:
   - $|R_Q(U)| = 5 \iff U = b^m$ is homogeneous (single byte $b$), with $R_Q(b^m) = \{I, (b, 1), (b, 2), (b, 3), (b, 4)\}$.
   - $|R_Q(U)| = 2 \iff U$ contains a break (at least two distinct bytes) and its two tracks have not merged; $R_Q(U)$ is one of the $5q$ unordered cyclic-adjacent pairs on a single byte's 5-cycle: $\{I, (c, 1)\}$, $\{(c, 1), (c, 2)\}$, $\{(c, 2), (c, 3)\}$, $\{(c, 3), (c, 4)\}$, or $\{(c, 4), I\}$.
   - $|R_Q(U)| = 1 \iff U$ is synchronising (has a break and its two tracks have merged).
2. **Realisable-image collapse of homogeneous prefixes ($5 \to 2$):** Even when $|R_Q(b^m)| = 5$, every suffix $V \in \Sigma^*$ has $\Phi(V)|_{R_Q(b^m)}$ determined exactly by a finite tag and **at most 2** integer counters:
   - if $V = \varepsilon$: trivial identity tag;
   - if $V = c V'$ with $c \neq b$: on $c$, phases $0, 1, 2, 3$ all transition to $(c, 1)$ with $+1$ while phase $4$ transitions to $I$ with $+c$; hence $\Phi(V)|_{R_Q(b^m)}$ is determined by $(A', B'; \ell_0, \ell_4) = (\delta((c, 1), V'), \delta(I, V'); 1 + \ell((c, 1), V'), c + \ell(I, V'))$;
   - if $V = b^{m'}$: 1 integer $m'$ suffices;
   - if $V = b^{m'} d V'$ with $d \neq b$: the `mibz2-cut-cocycle` break normal form $(m' \bmod 5, A', B'; N', D')$ (finite tag + 2 integers, with $b$ already fixed by $U$).
3. **Sharp rank-1 vs rank-2 dichotomy:** A shared prefix $U \in \Sigma^*$ admits an exact full-$Q$ (prepend-surviving) child payload of the form (finite tag $+$ 1 integer counter) **if and only if** $U$ is synchronising ($|R_Q(U)| = 1$). Every non-synchronising prefix $U$ ($|R_Q(U)| \in \{2, 5\}$) requires **exactly 2** unbounded integer counters per child — even when suffixes are restricted to globally synchronising words $V$.

| Prefix $U$ regime (RLE1) | $|R_Q(U)|$ | Universal payload $\Phi(V_i)\rvert_{R_Q(U)}$ | Realisable-image minimal child payload | Exact counter rank |
|---|---:|---|---|---:|
| Empty $U = \varepsilon$ | $4q+1$ | $(4q+1)$ exits & lengths | full RLE1 normal form `(b, m mod 5, A', B'; N', D')` | 2 |
| Homogeneous $U = b^m$ ($m \ge 1$) | $5$ | $5$ exits & lengths | tag + `(A', B')` + 2 integers | 2 |
| Broken, non-synchronising $U$ | $2$ | $2$ exits & lengths | equal/cyclic-adjacent `(A', B')` + 2 integers | 2 |
| Synchronising $U$ | $1$ | $1$ exit & length | single exit `s'` + **1** integer | **1** |

**Proof.**
Part 1 follows from the head-run / break / two-tracks theorem of `mibz2-cut-cocycle` (§1, committed at `0f095e397fbddd94cd295439a6784f917b0d9dd8`): a single run preserves all 5 distinct phases of $b$, whereas at the first break byte $d \neq b$, phase 4 goes to $I$ and the other four phases merge at $(d, 1)$, and an equal or cyclic-adjacent pair on a 5-cycle remains equal or cyclic-adjacent under every subsequent byte (including the wrap-around step $\{(c, 3), (c, 4)\} \xrightarrow{c} \{(c, 4), I\}$).

Part 2 is direct evaluation of the three cases of $V$ on $\{I, (b, 1), (b, 2), (b, 3), (b, 4)\}$.

For Part 3: when $|R_Q(U)| = 1$, say $R_Q(U) = \{s^*\}$, Theorem 1 gives exact child payload $(\delta(s^*, V), \ell(s^*, V))$ (1 exit state + 1 integer counter). Conversely, suppose $|R_Q(U)| \in \{2, 5\}$. Then $R_Q(U)$ contains a cyclic-adjacent pair $\{s_{\mathrm{lo}}, s_{\mathrm{hi}}\} = \{(c, k), (c, (k+1) \bmod 5)\}$ for some byte $c$ and $k \in \{0, 1, 2, 3, 4\}$ (identifying $(c, 0) = I$). Pick any byte $d \neq c$ (exists since $q \ge 2$) and consider, for $x, y \in \mathbb{Z}_{\ge 0}$,
$$V(x, y) := c^{(3 - k) \bmod 5} \cdot d \cdot (d^3 c^4 d)^x \cdot (d^5)^y \cdot c.$$
Reading $c^{(3-k)\bmod 5}$ shifts $(s_{\mathrm{lo}}, s_{\mathrm{hi}})$ around the $c$-cycle to $((c, 3), (c, 4))$. Reading $d$ sends $(c, 3) \to (d, 1)$ and $(c, 4) \to I$. On each loop $d^3 c^4 d$, track $(d, 1)$ reads the first $c$ as a count and returns to $(d, 1)$ with length $7 + c$, while track $I$ reads the last $d$ as a count and returns to $I$ with length $7 + d$. On each $d^5$, both tracks return to their own states with length $4 + d$. Finally, the trailing $c$ sends both $(d, 1)$ and $I$ to the **same** exit state $(c, 1)$ (and for $x \ge 1$ synchronises all of $Q$). Thus for all $x, y \ge 0$, both tracks exit at $(c, 1)$ with lengths
$$\big(\ell(s_{\mathrm{lo}}, V(x, y)),\; \ell(s_{\mathrm{hi}}, V(x, y))\big) = L_0 + x (7 + c,\; 7 + d) + y (4 + d,\; 4 + d).$$
Since $\det \begin{pmatrix} 7+c & 4+d \\ 7+d & 4+d \end{pmatrix} = (c - d)(4 + d) \neq 0$ (as $c \neq d$ and $4 + d > 0$), this is a rank-2 integer lattice with identical exit states. By the same grid-counting argument as Theorem 2, no finite-tag + 1-counter child payload can separate it. $\square$

---

## 5. Separating equality of decoder actions from equality of future construction moves

A recurring source of error in phase-native / shared-prefix grammar design is conflating **algebraic equivalence of decoder actions** with **dynamical equivalence of live bands during induction**.

### Theorem 6 (Strict congruence chain and non-implication of next construction moves — `independently-proved` / `source-stated` witness; Check 6)

1. **Decoder-action equivalence hierarchy:** On words $w \in \Sigma^*$ (and live bands $b$ carrying formal run-itinerary $\mathrm{form}(b)$, byte spelling $\mathrm{spell}(b)$, and full transducer action $\Phi(\mathrm{spell}(b))$), we have the strict chain of equivalence relations:
   $$\mathrm{form}(b_1) = \mathrm{form}(b_2) \;\subsetneq\; \mathrm{spell}(b_1) = \mathrm{spell}(b_2) \;\subsetneq\; \Phi(\mathrm{spell}(b_1)) = \Phi(\mathrm{spell}(b_2)) \;\subsetneq\; \Phi(\mathrm{spell}(b_1))|_E = \Phi(\mathrm{spell}(b_2))|_E$$
   (the last strict for $E \subsetneq Q$ on non-trivial transducers such as RLE1 with $E = \{I\}$).
   - **Congruence properties:** $\equiv_\Phi$ (full action equality) is a **two-sided congruence** on $\Sigma^*$: $\Phi(w_1) = \Phi(w_2) \implies \forall P, S \in \Sigma^*,\; \Phi(P w_1 S) = \Phi(P w_2 S)$. Hence merging/sharing decoder-action payloads across $\equiv_\Phi$-equivalent words (including across different phases or different suffixes with the same $\Pi_{Q, U}(V)$) is algebraically exact under all future prepends, appends, and nestings.
   - By contrast, restricted action equality $\Phi(w_1)|_E = \Phi(w_2)|_E$ ($E \subsetneq Q$) is only a **right congruence** (survives suffixing $S$, fails prepending $P$ by Theorem 3(3)).
   - *RLE1 ($q=2$) strictness witnesses:*
     - Distinct byte spelling, identical full 9-state RLE1 action $\Phi$: $w_1 = 01001$, $w_2 = 01101$ (both exit at $(1, 1)$ from all 9 states, emitting length $4$ from $(0, 4)$ and $5$ from all other 8 states).
     - Distinct full $\Phi$, identical $\Phi|_{\{I\}}$: $0111100$ vs $010110$ (from Theorem 3(3)).
2. **Non-implication for future construction moves:** Even equality of byte spelling, canonical split, full transducer action $\Phi$ (for *every* transducer simultaneously), and band width does **not** determine the next parent in marked right-end BWT induction:
   - *Source-stated witness (`0212-chatgpt.md` at `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, independently verified in Check 6):* $W = \texttt{a}(\texttt{bc})^8$, $T = \texttt{a}WW\texttt{a}$ ($|T| = 36$), yielding two simultaneous unmarked width-1 bands spelling $W$ whose next parents are $\texttt{a}W$ and $\texttt{a}WW$.
   - *Minimal ternary & binary witnesses (`independently-proved`, Check 6):* Dropping the W16 length constraint, $W = \texttt{abc}$ in $T = \texttt{aabcabca}$ ($|T| = 8$) and even binary $W = \texttt{01}$ in $T = \texttt{001010}$ ($|T| = 6$) already produce two simultaneous unmarked width-1 bands spelling $W$ with distinct next parents ($\texttt{aabc}$ vs $\texttt{aabcabc}$, and $\texttt{001}$ vs $\texttt{00101}$ respectively).
3. **Consequence for shared-prefix constructions:**
   - **Decoder-side sharing** (deduplicating $\Pi_{Q, U}(V_i)$ within a phase or sharing full actions $\Phi(W)$ globally) depends only on algebraic action equality and commutes with all future word compositions.
   - **Construction-side batching** (splicing $k$ losers $V_1, \dots, V_k$ in one same-winner phase) depends on the **geometric** phase condition (winner strictly wider than the total width of the rightmost image suffix) and preserves each loser band's distinct physical source/image position and width; equal decoder actions never justify merging physical bands in the induction state.

**Proof.**
That $\equiv_\Phi$ is a two-sided congruence is immediate from $\Phi : \Sigma^* \to Q^Q \ltimes M^Q$ being a monoid homomorphism. Right-congruence of $\equiv_{\Phi|_E}$ follows from $\Phi(w S)|_E(q) = \big(\delta(\delta(q, w), S), \lambda(q, w) \cdot \lambda(\delta(q, w), S)\big)$, which depends on $w$ only through $\Phi(w)(q)$. The strict inclusions and right-end induction next-parent separations are established by the explicit witnesses above and verified in Check 6. $\square$
