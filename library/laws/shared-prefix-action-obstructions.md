# Shared-prefix weighted transducer actions: minimal payloads, prepend survival, and nesting obstructions

- **id:** `shared-prefix-action-obstructions`
- **kind:** `law`
- **notation:**
  - $\mathcal{T} = (Q, \Sigma, \delta, \lambda, M)$: a deterministic complete weighted sequential transducer with finite state set $Q$, finite input alphabet $\Sigma$, transition function $\delta : Q \times \Sigma \to Q$, weight function $\lambda : Q \times \Sigma \to M$, and associative output monoid $(M, \oplus, 0_M)$ (with $M = (\mathbb{N}, +, 0)$ for exact output length and $M = (B^*, \cdot, \varepsilon)$ for exact output words).
  - $\alpha_W : S \to Q \times M$: the transducer action of a word $W \in \Sigma^*$ restricted to an allowed entering-state set $S \subseteq Q$, defined inductively by $\alpha_\varepsilon(q) = (q, 0_M)$ and $\alpha_{Wa}(q) = (\delta(q', a),\, w \oplus \lambda(q', a))$ where $(q', w) = \alpha_W(q)$. Writing $\delta(q, W)$ and $\lambda(q, W)$ for its two coordinates, concatenation acts by wreath-product composition:
    $$\alpha_{UV}(q) = \bigl(\delta(\delta(q, U), V),\; \lambda(q, U) \oplus \lambda(\delta(q, U), V)\bigr).$$
  - $R_S(U) = \{\delta(q, U) : q \in S\} \subseteq Q$: the reachable exit set of $U$ from $S$.
  - $L_S(U, r) = \{\lambda(q, U) : q \in S,\; \delta(q, U) = r\} \subseteq M$: the set of prefix weights reaching exit state $r \in R_S(U)$ from $S$.
  - $\mathrm{Reach}(S) = \{\delta(q, P) : q \in S,\; P \in \Sigma^*\}$: the forward transition closure of $S$ under arbitrary prepends; $R_S^{\mathrm{pre}}(U) = \delta(\mathrm{Reach}(S), U) = \bigcup_{P \in \Sigma^*} R_S(PU)$: the prepend-stable exit set of $U$.
  - $\langle U; V_1, \dots, V_k \rangle$: a shared-prefix family representing the $k$ composite actions $\alpha_{U V_1}|_S, \dots, \alpha_{U V_k}|_S$ with $\alpha_U|_S$ stored once.
- **standing:** Laws 1–5 are **proved** in full generality below; every theorem, boundary case, and minimal counterexample is additionally **checked exhaustively** within stated finite bounds by `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py` (all 6 suites passing).
- **statement:** Exact characterisation of (1) the minimal per-child payload of a shared-prefix family $\langle U; V_1, \dots, V_k \rangle$ and its dependence on left-cancellativity of $M$, (2) the necessary and sufficient condition for child-payload reductions to survive arbitrary further prepends $P \cdot (U \cdot V_i)$, (3) universal obstructions to per-child savings, (4) the exact behaviour and hop-depth vs payload-size tradeoff when a shared rule becomes a left or right child of another shared rule, and (5) the complete closed-form prefix-rank classification $\{1, 2, 5\}$ for the run-length escape transducer RLE1 over every alphabet size $q \ge 2$.
- **hypotheses:** $\mathcal{T}$ is a deterministic complete weighted sequential transducer over an associative monoid $(M, \oplus, 0_M)$; $S \subseteq Q$ is non-empty. Where left-cancellativity is assumed ($m \oplus x = m \oplus y \implies x = y$ for all $m, x, y \in M$), it is stated explicitly; non-left-cancellative behaviour is treated separately.
- **sources:**
  - `lmmx/mibz2` commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `docs/journal/2026-12-08-exchange/0212-claude.md` (motivating phase-rule $\langle U; V_1, \dots, V_k \rangle$ question).
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`, RLE1 $4q+1$ byte-state and $3q+2$ length-state transducers).
  - `mibz2-cut-cocycle` (`lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`).
- **dependencies:** `library/realisations/shared-prefix-transducer-checker.md` (executable oracle); complementary to `composition-and-summaries--shared-prefix-transducer-actions` (concurrent construction record; disjoint paths and mechanisms).

---

## Law 1: Exact minimal child payload and the left-cancellativity dichotomy

**Statement (Proved).** Fix $\mathcal{T} = (Q, \Sigma, \delta, \lambda, M)$, $S \subseteq Q$, and a shared prefix $U \in \Sigma^*$ whose action $\alpha_U|_S$ is stored once. For any two suffixes $V_1, V_2 \in \Sigma^*$:

1. *(Arbitrary associative monoid $M$.)* Their composite actions on $S$ coincide if and only if they agree in exit state on $R_S(U)$ and lie in the same left-translation fibre of $L_S(U, r)$ at every $r \in R_S(U)$:
   $$\alpha_{U V_1}|_S = \alpha_{U V_2}|_S \iff \forall r \in R_S(U),\;\Bigl(\delta(r, V_1) = \delta(r, V_2)\;\land\;\forall m \in L_S(U, r),\; m \oplus \lambda(r, V_1) = m \oplus \lambda(r, V_2)\Bigr).$$
2. *(Left-cancellative $M$, including $(\mathbb{N}, +, 0)$ and $(B^*, \cdot, \varepsilon)$.)* The equivalence simplifies exactly to restriction onto the reachable exit set $R_S(U)$:
   $$\alpha_{U V_1}|_S = \alpha_{U V_2}|_S \iff \alpha_{V_1}|_{R_S(U)} = \alpha_{V_2}|_{R_S(U)}.$$
   Consequently, the exact minimal child payload for $V_i$ (over an arbitrary suffix alphabet or when all values of $\alpha_{V_i}|_{R_S(U)}$ are realisable) consists of $|R_S(U)|$ entries in $Q \times M$, namely the table $r \mapsto (\delta(r, V_i), \lambda(r, V_i))$ for $r \in R_S(U)$, and recovering $\alpha_{U V_i}(q)$ for any $q \in S$ requires strictly 2 table lookups: $(r, w_U) = \alpha_U(q)$ followed by $(q', w_V) = \tau_i(r)$, returning $(q', w_U \oplus w_V)$.
3. *(Strict collapse when left-cancellativity fails.)* Over a non-left-cancellative monoid $M$, the $R_S(U)$-restriction table is generally *not* minimal: distinct child actions $\alpha_{V_1}|_{R_S(U)} \neq \alpha_{V_2}|_{R_S(U)}$ can yield identical $\alpha_{U V_1}|_S = \alpha_{U V_2}|_S$.

**Proof.**
For (1), by definition $\alpha_{U V_1}|_S = \alpha_{U V_2}|_S$ holds iff for every $q \in S$, writing $r = \delta(q, U)$ and $m = \lambda(q, U)$, we have $\delta(r, V_1) = \delta(r, V_2)$ and $m \oplus \lambda(r, V_1) = m \oplus \lambda(r, V_2)$. Grouping $q \in S$ by its image $r = \delta(q, U)$ ranges over precisely all $r \in R_S(U)$ and, for each such $r$, all $m \in L_S(U, r)$.

For (2), if $M$ is left-cancellative, then since $L_S(U, r) \neq \emptyset$ for every $r \in R_S(U)$, picking any $m \in L_S(U, r)$ gives $m \oplus \lambda(r, V_1) = m \oplus \lambda(r, V_2) \iff \lambda(r, V_1) = \lambda(r, V_2)$. Hence the right-hand side of (1) reduces to $\alpha_{V_1}(r) = \alpha_{V_2}(r)$ for all $r \in R_S(U)$. Any representation distinguishing strictly fewer classes than $\alpha_{V}|_{R_S(U)}$ merges two suffixes with distinct $\alpha_{U V}|_S$ and is therefore unsound; conversely, storing $\alpha_{V_i}|_{R_S(U)}$ suffices via the 2-lookup composition formula.

For (3), take the minimal witness ($|Q| = 1$, $|M| = 2$): $Q = \{0\}$, $\Sigma = \{a, b\}$, $M = (\{0, 1\}, \max, 0)$ (equivalently saturating addition $\min(x+y, 1)$), $\delta(0, a) = \delta(0, b) = 0$, $\lambda(0, a) = 1$, $\lambda(0, b) = 0$. With $S = \{0\}$ and $U = a$, we have $R_S(U) = \{0\}$ and $L_S(U, 0) = \{1\}$. For $V_1 = a$ and $V_2 = b$, $\alpha_{V_1}(0) = (0, 1) \neq (0, 0) = \alpha_{V_2}(0)$, yet $\alpha_{U V_1}(0) = (0, \max(1, 1)) = (0, 1) = (0, \max(1, 0)) = \alpha_{U V_2}(0)$. $\blacksquare$

**Computational verification (Checked).** Suite 1 of `checker.py` verifies (2) exhaustively across 47,250 $(S, U, V_1, V_2)$ instances on 3-state transducers over $(\mathbb{N}, +, 0)$ and $(B^*, \cdot, \varepsilon)$, verifies the 1-state/2-weight witness for (3), and verifies (1) across 10,125 instances on a 2-state saturating-at-2 transducer (observing 1,632 strict fibre collapses below $R_S(U)$-restriction).

---

## Law 2: Exact prepend-survival criterion

**Statement (Proved).** Suppose a child payload reduction identifies two suffixes $V_1, V_2$ under prefix $U$ and entering set $S$. We say this identification *survives arbitrary further prepends* if $\alpha_{P U V_1}|_S = \alpha_{P U V_2}|_S$ for every $P \in \Sigma^*$.

1. *(Left-cancellative $M$.)* Two suffixes $V_1, V_2$ satisfy $\alpha_{P U V_1}|_S = \alpha_{P U V_2}|_S$ for all $P \in \Sigma^*$ **if and only if**
   $$\alpha_{V_1}|_{R_S^{\mathrm{pre}}(U)} = \alpha_{V_2}|_{R_S^{\mathrm{pre}}(U)}, \qquad R_S^{\mathrm{pre}}(U) = \delta(\mathrm{Reach}(S), U).$$
   In particular:
   - **What survives every prepend:** Any reduction depending only on $R_Q(U) = \delta(Q, U)$, or more generally on $R_S(U)$ whenever $S = \mathrm{Reach}(S)$ (a forward-invariant entering set), survives **all** further prepends unconditionally.
   - **What fails under prepends:** Any context-specific reduction exploiting $R_S(U) \subsetneq R_S^{\mathrm{pre}}(U)$ is unsound under prepending: there exists $P \in \Sigma^*$ and exit $r \in R_S^{\mathrm{pre}}(U) \setminus R_S(U)$ such that two child actions agreeing on $R_S(U)$ (hence having equal $\alpha_{UV}|_S$) disagree on $\alpha_{PUV}|_S$.
2. *(Arbitrary associative monoid $M$.)*
   - If $S = \mathrm{Reach}(S)$ (in particular, if $S = Q$), then $\alpha_{U V_1}|_S = \alpha_{U V_2}|_S \implies \alpha_{P U V_1}|_S = \alpha_{P U V_2}|_S$ for all $P \in \Sigma^*$, by associativity of $M$ alone (even without left-cancellativity).
   - If $S \subsetneq \mathrm{Reach}(S)$ and $M$ is not left-cancellative, equality of reachable exits $R_S(U) = R_S^{\mathrm{pre}}(U)$ is **necessary but not sufficient** for prepend survival: a prepend $P$ can move $S$ into $\mathrm{Reach}(S) \setminus S$ and enter the *same* exit state $r \in R_S(U)$ with a non-absorbing prefix weight that separates $\lambda(r, V_1)$ from $\lambda(r, V_2)$.

**Proof.**
For (1), by Law 1(2) applied to the prefix $PU$, $\alpha_{PUV_1}|_S = \alpha_{PUV_2}|_S$ holds for all $P \in \Sigma^*$ iff $\alpha_{V_1}|_{R_S(PU)} = \alpha_{V_2}|_{R_S(PU)}$ for all $P \in \Sigma^*$, iff $\alpha_{V_1}$ and $\alpha_{V_2}$ agree on $\bigcup_{P \in \Sigma^*} R_S(PU) = \delta(\mathrm{Reach}(S), U) = R_S^{\mathrm{pre}}(U)$. When $S = \mathrm{Reach}(S)$, $R_S^{\mathrm{pre}}(U) = R_S(U)$ immediately.

Minimal counterexample for left-cancellative context failure ($|Q| = 2$, $|\Sigma| = 2$, $M = (\mathbb{N}, +, 0)$): let $Q = \{0, 1\}$, $\Sigma = \{a, b\}$, $\delta(q, a) = 1$, $\delta(q, b) = q$, $\lambda(1, b) = 1$, and all other transition weights $0$. Take $S = \{0\}$ and $U = b$. Then $R_S(U) = \{0\}$ whereas $\mathrm{Reach}(S) = \{0, 1\}$ and $R_S^{\mathrm{pre}}(U) = \{0, 1\}$. For $V_1 = \varepsilon$ and $V_2 = b$, we have $\alpha_{UV_1}(0) = (0, 0) = \alpha_{UV_2}(0)$, yet prepending $P = a$ yields $\alpha_{PUV_1}(0) = (1, 1) \neq (1, 2) = \alpha_{PUV_2}(0)$.

For (2a), let $q \in S$ and $P \in \Sigma^*$. Since $S = \mathrm{Reach}(S)$, $q' = \delta(q, P) \in S$. By associativity of $\oplus$ and $\alpha_{UV_1}(q') = \alpha_{UV_2}(q')$:
$$\lambda(q, PUV_1) = \lambda(q, P) \oplus \lambda(q', UV_1) = \lambda(q, P) \oplus \lambda(q', UV_2) = \lambda(q, PUV_2),$$
and $\delta(q, PUV_1) = \delta(q', UV_1) = \delta(q', UV_2) = \delta(q, PUV_2)$.

For (2b), minimal counterexample ($|Q| = 2$, $|M| = 2$, $M = (\{0, 1\}, \max, 0)$): let $Q = \{0, 1\}$, $\Sigma = \{a, b\}$, $\delta(q, a) = 1$, $\delta(q, b) = 0$, $\lambda(0, b) = 1$, and all other weights $0$. With $S = \{0\}$ and $U = b$, we have $R_S(U) = \{0\} = R_S^{\mathrm{pre}}(U)$ (reachable exits do *not* grow!). For $V_1 = \varepsilon$ and $V_2 = b$, $\alpha_{UV_1}(0) = (0, \max(1, 0)) = (0, 1) = (0, \max(1, 1)) = \alpha_{UV_2}(0)$. Yet prepending $P = a$ yields $\alpha_{PUV_1}(0) = (0, 0) \neq (0, 1) = \alpha_{PUV_2}(0)$. $\blacksquare$

**Computational verification (Checked).** Suite 2 of `checker.py` verifies both minimal witnesses, checks (1) exhaustively across 2,401 instances on a 3-state transducer, and checks (2a) across 17,655 $(P, U, V_1, V_2)$ tuples.

---

## Law 3: Universal savings obstructions

### 3.1 Bijective / group-action zero-savings obstruction (Proved)

**Statement.** If $\delta(\cdot, U) : S \to Q$ is injective (in particular, if $U$ acts as a permutation on $Q$, or if the transition monoid of $\mathcal{T}$ is a group), then $|R_S(U)| = |S|$. Over any left-cancellative monoid $M$, storing $\alpha_U|_S$ once yields **zero reduction** in per-child payload size relative to storing $\alpha_{U V_i}|_S$ directly: every child $V_i$ still requires $|S|$ entries in $Q \times M$, and the cardinality of achievable composite actions $\{\alpha_{UV}|_S\}$ equals $|\{\alpha_V|_{R_S(U)}\}| = |\{\alpha_V|_S\}|$ when $R_S(U) = S$.

**Minimal counterexample to hoped-for universal savings.** Take the 2-state parity weighted transducer $Q = \{0, 1\}$, $\Sigma = \{a, b\}$, $M = (\mathbb{N}, +, 0)$, with $\delta(q, a) = 1 - q$, $\delta(q, b) = q$, $\lambda(0, a) = 1$, $\lambda(1, a) = 2$, $\lambda(0, b) = 1$, $\lambda(1, b) = 3$. Every letter permutes $Q$, so $|R_Q(U)| = 2 = |Q|$ for *every* word $U \in \Sigma^*$ (checked exhaustively in Suite 3 of `checker.py` for all 511 words up to length 8, preserving all 25 distinct actions of length $\le 4$).

### 3.2 Rank-1 weight-dependence separation (Proved)

**Statement.** Having minimal exit rank $|R_Q(U)| = 1$ (so every child payload shrinks maximally from $|Q|$ entries to a **single** pair $(\delta(r^*, V_i), \lambda(r^*, V_i))$) does **not** imply that $\lambda(q, U)$ is constant in $q \in Q$. Conversely, constant weight $\lambda(q, U)$ does **not** imply $|R_Q(U)| = 1$.

**Witness (in RLE1, $q = 2$, length transducer, $|Q| = 8$).**
- $U = \texttt{010}$ has $|R_Q(\texttt{010})| = 1$ (every state exits to `(R, 0, 1)`), yet $\lambda(q, \texttt{010}) = 2$ for $q = P$ and $3$ for all other states (2 distinct weights).
- $U = \texttt{1}^n$ ($n \ge 1$) and $U = \texttt{0}^{5m}$ ($m \ge 1$) have constant output length across all 8 states, yet $|R_Q(U)| = 5$ (non-synchronizing).

This asymmetry is the exact mechanism behind the right-child nesting obstruction in Law 4 below.

---

## Law 4: Nested shared-prefix rules (when a shared rule becomes a child of another)

Suppose a shared-prefix rule $X = \langle U; V_1, \dots, V_k \rangle$ defines named children $X_i = U \cdot V_i$ over a forward-invariant entering set $S = \mathrm{Reach}(S)$ (e.g., $S = Q$) and left-cancellative $M$. A later shared-prefix rule $Y$ can reference $X_i$ in two structurally distinct positions.

### 4.1 Left child (new winner): $Y = \langle X_i; W_1, \dots, W_m \rangle$ (Proved)

**Statement.**
1. **Rank monotonicity:** $|R_S(X_i)| = |\delta(R_S(U), V_i)| \le |R_S(U)|$. Extending a winner on the right *never* increases its exit rank, hence never increases per-child payload size.
2. **Amortised 2-hop dispatch:** Materialising the flat header table $\alpha_{X_i}|_S$ once per phase (size $|S|$, computed in $O(|S|)$ time from $X_i$'s 2-hop representation) gives every child $Y_j = X_i \cdot W_j$ a minimal payload $\alpha_{W_j}|_{R_S(X_i)}$ of size $|R_S(X_i)| \le |R_S(U)|$ and **strictly 2-hop $O(1)$ evaluation** from any $q \in S$.

### 4.2 Right child (new loser): $Y = \langle W; \dots, X_i, \dots \rangle$ — the hop-depth vs payload-size Pareto frontier (Proved)

When $X_i = U \cdot V_i$ becomes a *loser* (right child) of a new winner $W$, forming $W \cdot X_i = W \cdot (U \cdot V_i)$, three regimes exhaust the exact design space:

1. **Flattened 2-hop $O(1)$ dispatch (materialising $\alpha_{X_i}|_{R_S(W)}$):**
   - Computing $\alpha_{X_i}|_{R_S(W)}$ from $X_i$'s own factored representation requires $R_S(W) \subseteq S$, which holds unconditionally iff $S$ is forward-invariant (Law 2).
   - **Right-child rank-expansion obstruction:** Even when $X_i$'s inner child payload had size $|R_S(U)| = 1$, its flattened child payload inside $Y$ has size $|R_S(W)|$, which can be strictly larger than $|R_S(U)|$ (up to $|Q|$) — and **cannot** in general be compressed to a single `(exit, weight)` entry! Why: for $r_1 \in R_S(W)$,
     $$\alpha_{X_i}(r_1) = \bigl(\delta(r^*, V_i),\; \lambda(r_1, U) \oplus \lambda(r^*, V_i)\bigr).$$
     Although the exit state $\delta(r^*, V_i)$ is constant in $r_1$, the weight $\lambda(r_1, U) \oplus \lambda(r^*, V_i)$ still varies with $r_1$ whenever $\lambda(\cdot, U)$ is non-constant on $R_S(W)$ (Law 3.2)!
   - *Minimal witness (Suite 4 of `checker.py`):* $Q = \{0, 1\}$, $\Sigma = \{w, u, v\}$, $M = (\mathbb{N}, +, 0)$, where $w$ is the identity on $Q$ with weight $0$ ($|R_Q(w)| = 2$), $u$ resets both states to $0$ ($|R_Q(u)| = 1$) with $\lambda(0, u) = 1 \neq 5 = \lambda(1, u)$, and $v$ flips $0 \leftrightarrow 1$. Then $X_i = u \cdot v^i$ has child payload size $1$ in $u$'s phase, yet $\alpha_{X_i}|_{R_Q(w)}$ takes 2 distinct `(exit, weight)` values on $R_Q(w) = \{0, 1\}$.
   - *RLE1 witness ($q = 2$, length transducer, Suite 5):* $W = \texttt{0}$ has $|R_Q(\texttt{0})| = 5$, $U = \texttt{010}$ has $|R_Q(\texttt{010})| = 1$, yet $\alpha_{\texttt{010} \cdot V_i}|_{R_Q(\texttt{0})}$ takes 2 distinct values across $R_Q(\texttt{0})$ (weight $2 + \lambda((0,1), V_i)$ from $P \in R_Q(\texttt{0})$ vs $3 + \lambda((0,1), V_i)$ from the other 4 states in $R_Q(\texttt{0})$).
2. **Associative prefix fusion (when multiple losers share the same inner prefix $U$):**
   If $m$ children $X_1 = U V_1, \dots, X_m = U V_m$ of $W$ originate from the *same* inner phase $U$, associativity $W \cdot (U \cdot V_i) = (W \cdot U) \cdot V_i$ fuses $\alpha_{W U}|_S$ once, preserving **2-hop $O(1)$ dispatch** while shrinking every child payload to
   $$|R_S(W U)| = |\delta(R_S(W), U)| \le \min\bigl(|R_S(W)|,\; |R_S(U)|\bigr).$$
   When $W$'s losers come from $m$ *distinct* inner phases $U_1, \dots, U_m$, fusion cannot be shared across children; one must either flatten (cost $|R_S(W)|$ per child, 2 hops) or leave unflattened.
3. **Unflattened pointer-only DAG (storing only the child reference `(phase, i)` with 0 extra table entries):**
   Evaluating $W \cdot (U \cdot V_i)$ chains lookups $W \to U \to V_i$ (3 hops). Across a right-nested chain $X_0 = V$, $X_d = P_d \cdot X_{d-1}$ of depth $D$ with distinct prefixes $P_1, \dots, P_D$, evaluating $\alpha_{X_D}(q)$ takes **exactly $D + 1 = \Theta(D)$ lookups** (verified for $D = 1, 2, 4, 8, 16, 32$ in Suite 4 of `checker.py`). Thus pointer-only phase rules cannot simultaneously achieve $O(1)$ child payload storage and $O(1)$ weighted-action dispatch on arbitrary nesting depth without flattening or auxiliary path-compression tables.

---

## Law 5: Complete prefix-rank classification for RLE1 over arbitrary alphabet size $q \ge 2$

**Definition (RLE1 transducers, pinned to `mibz2-rle1-pilot` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`).** Over alphabet $\Sigma_q = \{0, \dots, q-1\}$ ($q \ge 2$), the RLE1 decoding rule emits each non-count byte as itself, counts consecutive equal bytes up to 4, and treats the byte immediately following four equal $c$'s as a count byte $v \in \{0, \dots, q-1\}$ emitting $v$ additional copies of $c$ and resetting the run counter to start state $S$.
- Its minimal byte transducer $\mathcal{T}_{\mathrm{byte}}(q)$ has $4q + 1$ states: $S$, $(c, 1), (c, 2), (c, 3)$, and $P(c)$ for $c \in \Sigma_q$, over $M = (\Sigma_q^*, \cdot, \varepsilon)$.
- Its minimal length transducer $\mathcal{T}_{\mathrm{len}}(q)$ has $3q + 2$ states: $S$, $(c, 1), (c, 2), (c, 3)$, and a single merged pending state $P$, over $M = (\mathbb{N}, +, 0)$.

**Theorem (Proved for all $q \ge 2$ and all $U \in \Sigma_q^+$).** Write any non-empty word $U \in \Sigma_q^+$ in run-length decomposition $U = c_1^{e_1} c_2^{e_2} \cdots c_t^{e_t}$ with $t \ge 1$, $c_i \neq c_{i+1}$, and $e_i \ge 1$. In **both** $\mathcal{T}_{\mathrm{byte}}(q)$ and $\mathcal{T}_{\mathrm{len}}(q)$, the reachable exit rank $|R_Q(U)|$ lies exclusively in $\{1, 2, 5\}$ (independent of $q$) and is determined exactly by:
1. $|R_Q(U)| = 5 \iff t = 1$ ($U$ is monochromatic);
2. $|R_Q(U)| = 2 \iff t \ge 2$ and every interior run length $e_2, \dots, e_{t-1}$ satisfies $e_i \equiv 0 \text{ or } 4 \pmod 5$ (vacuously satisfied when $t = 2$);
3. $|R_Q(U)| = 1 \iff t \ge 3$ and at least one interior run length $e_i$ ($2 \le i \le t-1$) satisfies $e_i \equiv 1, 2, \text{ or } 3 \pmod 5$.

**Proof.**
Write $P^*$ for $P(a)$ in $\mathcal{T}_{\mathrm{byte}}(q)$ and $P$ in $\mathcal{T}_{\mathrm{len}}(q)$.
- *After one letter $c_1$:* every pending state maps to $S$; $(c_1, 3) \mapsto P^*$; $(c_1, 2) \mapsto (c_1, 3)$; $(c_1, 1) \mapsto (c_1, 2)$; and $S$ together with every $(b, k)$ ($b \neq c_1$) maps to $(c_1, 1)$. Thus $R_Q(c_1) = \{S, (c_1, 1), (c_1, 2), (c_1, 3), P^*\}$ has size 5.
- *Within the first run $c_1^{e_1}$:* reading $c_1$ cyclically permutes these 5 states $S \mapsto (c_1, 1) \mapsto (c_1, 2) \mapsto (c_1, 3) \mapsto P^* \mapsto S$. Hence $|R_Q(c_1^{e_1})| = 5$, proving (1).
- *At the first letter change $c_2 \neq c_1$:* $P^* \xrightarrow{c_2} S$ while the other four states of $R_Q(c_1^{e_1})$ all map to $(c_2, 1)$. Hence $R_Q(c_1^{e_1} c_2) = \{S, (c_2, 1)\}$ has size 2.
- *Along any subsequent run $c_i^{e_i}$ ($i \ge 2$) entered in $\{S, (c_i, 1)\}$:* reading $e_i - 1$ further copies of $c_i$ shifts this adjacent pair along the 5-cycle of $c_i$ to phase $(e_i - 1) \bmod 5$:
  - $e_i \equiv 1 \pmod 5 \implies \{S, (c_i, 1)\}$;
  - $e_i \equiv 2 \pmod 5 \implies \{(c_i, 1), (c_i, 2)\}$;
  - $e_i \equiv 3 \pmod 5 \implies \{(c_i, 2), (c_i, 3)\}$;
  - $e_i \equiv 4 \pmod 5 \implies \{(c_i, 3), P^*\}$;
  - $e_i \equiv 0 \pmod 5 \implies \{P^*, S\}$.
- *At the next letter change $c_{i+1} \neq c_i$ (if $i < t$):*
  - In the first three phases ($e_i \equiv 1, 2, 3 \pmod 5$), neither state is pending, so **both** map to $(c_{i+1}, 1)$, collapsing the exit set to size 1 (which remains size 1 under all further extensions by Law 4.1).
  - In the last two phases ($e_i \equiv 4, 0 \pmod 5$), one state is $P^*$ (mapping to $S$) and the other is non-pending (mapping to $(c_{i+1}, 1)$), resetting the exit set to $\{S, (c_{i+1}, 1)\}$ of size 2.

By induction on $i = 2, \dots, t$, $|R_Q(U)| = 2$ iff no interior run triggers the rank-1 collapse, and $|R_Q(U)| = 1$ otherwise. $\blacksquare$

**Operative consequence.** Even at full byte alphabet $q = 256$ ($|Q| = 1{,}025$ byte states, $770$ length states), storing $\alpha_U|_Q$ once compresses *every* shared-prefix child payload $V_i$ (prepend-invariantly, by Law 2) from $1{,}025$ or $770$ entries to **at most 5 entries** (monochromatic $U$), **at most 2 entries** (2-run $U$ or interior runs $\equiv 0, 4 \pmod 5$), and **1 single `(exit_state, output)` entry** for all words with any interior run $\not\equiv 0, 4 \pmod 5$ (e.g., $984/1024 = 96.1\%$ of binary words of length 10 and $684/729 = 93.8\%$ of ternary words of length 6).

**Computational verification (Checked).** Suite 5 of `checker.py` cross-checks both transducers against the scalar `unrle` rule on all words up to length 10 ($q = 2$) and length 6 ($q = 3$), exhaustively verifies the closed-form rank theorem on every non-empty word in that range (2,046 words for $q = 2$, 1,092 words for $q = 3$), and checks 7 concrete witnesses at $q = 256$ ($|Q| = 1{,}025$ and $770$).
