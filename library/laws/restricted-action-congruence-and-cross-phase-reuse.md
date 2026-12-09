# Restricted action right-congruence, separation closure, and cross-phase child-payload reuse

- **id:** `restricted-action-congruence-and-cross-phase-reuse`
- **kind:** `law`
- **notation:**
  - $\mathcal{T} = (Q, \Sigma, W, \delta, \omega)$: complete deterministic weighted sequential
    transducer with finite state set $Q$, finite input alphabet $\Sigma$, weight monoid
    $(W, \oplus, 0_W)$, transition function $\delta : Q \times \Sigma \to Q$, and emission map
    $\omega : Q \times \Sigma \to W$.
  - $\Phi(w) : Q \to Q \times W$, $q \mapsto (\delta_w(q), \omega_w(q))$: total weighted action
    of $w \in \Sigma^*$, composing left-to-right via
    $(\Phi(u) \triangleright \Phi(v))(q) = (\delta_v(\delta_u(q)), \omega_u(q) \oplus \omega_v(\delta_u(q)))$.
  - $R_U(S) := \delta_U(S)$ and $R_U := \delta_U(Q)$: reachable-exit set of prefix $U \in \Sigma^*$
    from entering set $S \subseteq Q$ (respectively from all states $Q$).
  - $\mathcal{R}(\mathcal{T}) := \{\delta_U(Q) : U \in \Sigma^+\}$ ordered by inclusion $\subseteq$:
    the reachable-exit poset of $\mathcal{T}$.
  - $\equiv_R$: the $R$-restricted action equivalence on $\Sigma^*$, defined by
    $V_1 \equiv_R V_2 \iff \Phi(V_1)|_R = \Phi(V_2)|_R$.
  - $\operatorname{cl}_{\mathcal{T}}(R) := \{q \in Q : \forall V_1, V_2 \in \Sigma^*,\;
    \Phi(V_1)|_R = \Phi(V_2)|_R \implies \Phi(V_1)(q) = \Phi(V_2)(q)\}$: the separation closure of
    $R \subseteq Q$.
  - $\kappa_{U,S}(V) := \ker(\Phi(V)|_{R_U(S)})$: the restricted action kernel partition of
    $R_U(S)$ induced by child $V$.
- **standing:** `independently-proved` (general algebraic laws 1–4); `computational-evidence`
  (non-left-cancellative contrast and RLE1 instantiations verified in
  `research/transducers-and-sequential-functions/shared-prefix-exit-poset-and-rle1/check.py`,
  reproduced in `report.txt`).
- **statement:** For a shared-prefix family $U \cdot V_1, \dots, U \cdot V_k$ evaluated by a
  weighted sequential transducer $\mathcal{T}$ with $\Phi(U)|_S$ stored once:
  1. **Restricted right-congruence:** $\equiv_R$ is always a right congruence on $\Sigma^*$,
     anti-monotone in $R$ ($R' \subseteq R \implies \equiv_R \,\subseteq\, \equiv_{R'}$). When
     $(W, \oplus)$ is left-cancellative, $\equiv_{R_U(S)}$ is the exact coarsest child equivalence
     preserving $\Phi(U V_i)|_S$; when $W$ is not left-cancellative, $\equiv_{R_U(S)}$ is
     sufficient but can be strictly finer than combined-action equality.
  2. **Exact prepend-survival and cross-phase transfer via separation closure:** Under left-cancellative
     $W$, universal transfer of local child equivalence ($V_1 \equiv_R V_2 \implies \Phi(P V_1)|_{S'}
     = \Phi(P V_2)|_{S'}$) holds **if and only if** $\delta_P(S') \subseteq \operatorname{cl}_{\mathcal{T}}(R)$.
     In particular, for two distinct phases with winners $U_1, U_2$ on full entry $Q$, child
     payloads $\Phi(V)|_{R_{U_1}}$ transfer to $U_2$ by pure projection whenever $R_{U_2} \subseteq
     R_{U_1}$, while local child equivalences transfer universally iff $R_{U_2} \subseteq
     \operatorname{cl}_{\mathcal{T}}(R_{U_1})$.
  3. **Non-triviality of $\operatorname{cl}_{\mathcal{T}}$:** Even for a Choffrut-minimal
     weighted transducer, $\operatorname{cl}_{\mathcal{T}}(R)$ can strictly contain $R$ for
     non-reachable subsets $R \subsetneq Q$; hence the exact transfer boundary is
     $\operatorname{cl}_{\mathcal{T}}(R)$, not $R$, unless $\operatorname{cl}_{\mathcal{T}}(R) = R$
     is proved for the relevant class of sets.
  4. **Joint image-kernel compression and nested rule asymmetry:** A child payload
     $\Phi(V_i)|_{R_U(S)}$ compresses below $|R_U(S)|$ entries to $t = |\operatorname{im}(\Phi(V_i)|_{R_U(S)})|$
     values plus a kernel index for $\kappa_{U,S}(V_i)$; this reduces total storage when
     $\kappa_{U,S}(V_i)$ lies in a small fixed partition family $\mathcal{K}_U$. Under nesting,
     right-extensions $(U V_i) \cdot Y = U \cdot (V_i Y)$ preserve 2-hop evaluation and domain
     size $|R_U(S)|$, and same-inner-prefix left-extensions $X \cdot (U V_i) = (XU) \cdot V_i$
     preserve 2-hop evaluation with tightened domain $\delta_U(\delta_X(S)) \subseteq R_U$;
     by contrast, distinct inner prefixes $X \cdot (U_i V_i)$ with $|R_{U_i}| < |R_X|$ separate
     2-hop flattened payload size ($|R_X|$) from 3-hop unflattened payload size ($|R_{U_i}|$).
  5. **Strict separation from word and construction-move equivalence:**
     Global decoder-action equality $\equiv_Q$ is strictly coarser than word equality ($w_1 = w_2$),
     and $R$-restricted action equality $\equiv_R$ is strictly coarser than $\equiv_Q$ whenever
     $\operatorname{cl}_{\mathcal{T}}(R) \subsetneq Q$. None of these determines future
     construction-move equivalence in an induction grammar (where equal words of equal band width
     can still take different next parents).
- **hypotheses:** Complete deterministic transitions $\delta : Q \times \Sigma \to Q$; associative
  weight monoid $(W, \oplus, 0_W)$ with $\omega_\varepsilon(q) = 0_W$ and cocycle law
  $\omega_{uv}(q) = \omega_u(q) \oplus \omega_v(\delta_u(q))$. Left-cancellativity of $(W, \oplus)$
  ($a \oplus b = a \oplus c \implies b = c$) is required for the necessity directions in Parts 1–2
  and explicitly contrasted when omitted.
- **sources:**
  - `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
  - `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (`mibz2-rle1-pilot` @
    `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `mibz2-cut-cocycle` @
    `0f095e397fbddd94cd295439a6784f917b0d9dd8`)
  - Commissioning provenance: `lmmx/mibz2` @ `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`,
    `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`
- **dependencies:** None (self-contained); instantiated on RLE1 in
  `library/realisations/rle1-shared-prefix-exit-poset.md`.

---

## Definitions

Let $\mathcal{T} = (Q, \Sigma, W, \delta, \omega)$ be as above. Extending $\delta$ and $\omega$
inductively to $\Sigma^*$ by
$$\delta_\varepsilon(q) = q, \qquad \delta_{wa}(q) = \delta(\delta_w(q), a),$$
$$\omega_\varepsilon(q) = 0_W, \qquad \omega_{wa}(q) = \omega_w(q) \oplus \omega(\delta_w(q), a),$$
yields a monoid homomorphism $\Phi : \Sigma^* \to \mathcal{A}(\mathcal{T})$ into the action monoid
$\mathcal{A}(\mathcal{T}) = (Q \times W)^Q$ under left-to-right composition
$$(f \triangleright g)(q) := \bigl(g_1(f_1(q)),\; f_2(q) \oplus g_2(f_1(q))\bigr),$$
where $f(q) = (f_1(q), f_2(q))$.

For any subset $R \subseteq Q$, define:
- the **$R$-restricted action equivalence** on $\Sigma^*$:
  $$V_1 \equiv_R V_2 \iff \forall r \in R,\; \Phi(V_1)(r) = \Phi(V_2)(r);$$
- the **separation closure** of $R$ in $\mathcal{T}$:
  $$\operatorname{cl}_{\mathcal{T}}(R) := \bigl\{ q \in Q : \forall V_1, V_2 \in \Sigma^*,\; V_1 \equiv_R V_2 \implies \Phi(V_1)(q) = \Phi(V_2)(q) \bigr\}.$$

Clearly $\operatorname{cl}_{\mathcal{T}}$ is a Moore closure operator on $\mathcal{P}(Q)$:
$R \subseteq \operatorname{cl}_{\mathcal{T}}(R)$, $R_1 \subseteq R_2 \implies
\operatorname{cl}_{\mathcal{T}}(R_1) \subseteq \operatorname{cl}_{\mathcal{T}}(R_2)$, and
$\operatorname{cl}_{\mathcal{T}}(\operatorname{cl}_{\mathcal{T}}(R)) = \operatorname{cl}_{\mathcal{T}}(R)$.

---

## Arguments

### 1. Right-congruence property and the left-cancellative dichotomy (`independently-proved`)

**Proposition 1.1.** *For every $R \subseteq Q$, $\equiv_R$ is a right congruence on $\Sigma^*$. If
$R' \subseteq R$, then $\equiv_R \,\subseteq\, \equiv_{R'}$.*

*Proof.* Suppose $V_1 \equiv_R V_2$ and $Y \in \Sigma^*$. For every $r \in R$,
$(\delta_{V_1}(r), \omega_{V_1}(r)) = (\delta_{V_2}(r), \omega_{V_2}(r)) =: (r', w)$. By the
homomorphism property,
$$\Phi(V_1 Y)(r) = (\delta_Y(r'),\, w \oplus \omega_Y(r')) = \Phi(V_2 Y)(r).$$
Thus $V_1 Y \equiv_R V_2 Y$. Anti-monotonicity in $R$ is immediate from restricting the quantifier
$\forall r \in R$ to $R' \subseteq R$. $\square$

**Proposition 1.2 (Local child-equivalence criterion).** *Fix $S \subseteq Q$ and $U \in \Sigma^*$,
and write $R = R_U(S) = \delta_U(S)$.*
1. *For every monoid $W$, $V_1 \equiv_R V_2 \implies \Phi(U V_1)|_S = \Phi(U V_2)|_S$.*
2. *If $(W, \oplus)$ is left-cancellative, the converse holds:
   $\Phi(U V_1)|_S = \Phi(U V_2)|_S \iff V_1 \equiv_R V_2$.*
3. *If $(W, \oplus)$ is not left-cancellative, the converse can fail.*

*Proof.* For any $q \in S$, write $r = \delta_U(q) \in R$. Then
$$\Phi(U V_i)(q) = \bigl(\delta_{V_i}(r),\; \omega_U(q) \oplus \omega_{V_i}(r)\bigr).$$
If $V_1 \equiv_R V_2$, equality for all $q \in S$ is immediate. Conversely, if
$\Phi(U V_1)(q) = \Phi(U V_2)(q)$ for all $q \in S$ and $W$ is left-cancellative, then for each
$r \in R$ choose $q \in S$ with $\delta_U(q) = r$; equating first components gives
$\delta_{V_1}(r) = \delta_{V_2}(r)$, and left-cancelling $\omega_U(q)$ from
$\omega_U(q) \oplus \omega_{V_1}(r) = \omega_U(q) \oplus \omega_{V_2}(r)$ gives
$\omega_{V_1}(r) = \omega_{V_2}(r)$, hence $V_1 \equiv_R V_2$.

*Counterexample for non-left-cancellative $W$ (`computational-evidence`, Check 8d):* Let $Q = \{0, 1\}$,
$\Sigma = \{a, b, c\}$, $W = (\{0, 1\}, \max, 0)$, with $\Phi(a)(q) = (0, 1)$, $\Phi(b)(q) = (q, 0)$,
$\Phi(c)(q) = (q, 1)$. For $U = a$ on $S = Q$, $R_a = \{0\}$ and $\Phi(b)(0) = (0, 0) \ne (0, 1) =
\Phi(c)(0)$, so $b \not\equiv_{R_a} c$; yet $\Phi(ab)(q) = (0, \max(1, 0)) = (0, 1) = \Phi(ac)(q)$
for every $q \in Q$. $\square$

### 2. Universal prepend survival and cross-phase transfer (`independently-proved`)

**Theorem 2.1 (Separation-closure transfer criterion).** *Assume $(W, \oplus)$ is left-cancellative.
Let $R, S' \subseteq Q$ and $P \in \Sigma^*$. The following are equivalent:*
1. *For all $V_1, V_2 \in \Sigma^*$, $V_1 \equiv_R V_2 \implies \Phi(P V_1)|_{S'} = \Phi(P V_2)|_{S'}$.*
2. *$\delta_P(S') \subseteq \operatorname{cl}_{\mathcal{T}}(R)$.*

*Proof.* By Proposition 1.2(2), (1) is equivalent to: for all $V_1, V_2 \in \Sigma^*$,
$V_1 \equiv_R V_2 \implies V_1 \equiv_{\delta_P(S')} V_2$. By the definition of
$\operatorname{cl}_{\mathcal{T}}(R)$, this holds iff every $q \in \delta_P(S')$ satisfies
$q \in \operatorname{cl}_{\mathcal{T}}(R)$, i.e. $\delta_P(S') \subseteq \operatorname{cl}_{\mathcal{T}}(R)$.
$\square$

**Corollary 2.2 (Cross-phase reuse in the reachable-exit poset $\mathcal{R}(\mathcal{T})$).**
*Consider two phases with winners $U_1, U_2 \in \Sigma^+$ evaluated on full entry $Q$, with
reachable-exit sets $R_{U_1}, R_{U_2} \in \mathcal{R}(\mathcal{T})$:*
1. *(Payload projection, arbitrary $W$.)* If $R_{U_2} \subseteq R_{U_1}$, then for every child
   $V \in \Sigma^*$ the restricted payload $\Phi(V)|_{R_{U_2}}$ is obtained by projecting
   $\Phi(V)|_{R_{U_1}}$ onto $R_{U_2}$, with zero re-evaluation of $V$.
2. *(Equivalence transfer, left-cancellative $W$.)* Every phase-$U_1$ local child equivalence
   $V_1 \equiv_{R_{U_1}} V_2$ remains valid in phase $U_2$ ($\Phi(U_2 V_1) = \Phi(U_2 V_2)$) iff
   $R_{U_2} \subseteq \operatorname{cl}_{\mathcal{T}}(R_{U_1})$.
3. *(Universal prepend survival on full entry.)* For $R = R_U = \delta_U(Q)$ and any prepend
   $P \in \Sigma^*$, $\delta_{PU}(Q) = \delta_U(\delta_P(Q)) \subseteq \delta_U(Q) = R_U$, so
   global-image child payloads $\Phi(V)|_{R_U}$ and equivalences $\equiv_{R_U}$ survive **every**
   left prepend $P$ to $U \cdot V$.
4. *(Non-trivial closure warning.)* When $Q$ is minimal (no two states share the same global
   action), one can still have $\operatorname{cl}_{\mathcal{T}}(R) \supsetneq R$ for non-reachable
   subsets $R \subsetneq Q$ (witnessed in `library/realisations/rle1-shared-prefix-exit-poset.md`,
   where $I \in \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I\})$ for all $q \ge 2$). Thus
   checking $\delta_P(S') \subseteq R$ is always sufficient for transfer, and is also necessary
   whenever $\operatorname{cl}_{\mathcal{T}}(R) = R$.

### 3. Joint image-kernel compression (`independently-proved`)

Given $R = R_U(S)$ and a child $V_i \in \Sigma^*$, the restricted map
$\Phi(V_i)|_R : R \to Q \times W$ factors uniquely through its kernel partition
$\kappa_{U,S}(V_i) = \ker(\Phi(V_i)|_R)$:
$$R \xrightarrow{\;\pi_i\;} R / \kappa_{U,S}(V_i) \xrightarrow{\;\bar{\phi}_i\;} Q \times W,$$
where $\bar{\phi}_i$ is injective and stores $t_i = |\operatorname{im}(\Phi(V_i)|_R)| \le |R|$
distinct `(exit, weight)` entries.

- **Prefix-only reduction** depends solely on $U$ (and $S$), reducing table arity from $|S|$ to
  $|R_U(S)|$ uniformly across all $V_i$.
- **Joint $(U, V_i)$ reduction** compresses further from $|R_U(S)|$ to $t_i$ entries, at the price
  of identifying the partition $\pi_i$. If $\kappa_{U,S}(V_i)$ ranges over arbitrary partitions of
  $R$, encoding $\pi_i$ costs $\lceil \log_2 B_{|R|} \rceil$ bits (or $|R| \lceil \log_2 t_i \rceil$
  bits); if the transducer guarantees $\kappa_{U,S}(V_i)$ refines or lies in a small fixed family
  $\mathcal{K}_U$ (as in RLE1 rank-5 phases, where a single bit separating $V_i[0] = b$ from
  $V_i[0] \ne b$ fixes a $(4, 1)$ partition), the partition overhead is $O(1)$ bits while the value
  table drops from $|R|$ to $t_i$.

### 4. Nested shared-prefix rules: right- vs left-extension asymmetry (`independently-proved`)

Suppose a shared-prefix rule $C_i = (U, V_i)$ represents $U \cdot V_i$ over entering set $S$ by
storing $\Phi(U)|_S$ once and $\Phi(V_i)|_{R_U(S)}$ per child (2-hop evaluation: $q \mapsto
\delta_U(q) \mapsto \Phi(V_i)(\delta_U(q))$).

1. **Right-extension $(U V_i) \cdot Y$:** By associativity of $\triangleright$,
   $$\Phi((U V_i) Y)|_S = \Phi(U)|_S \triangleright \bigl(\Phi(V_i)|_{R_U(S)} \triangleright \Phi(Y)|_{\delta_{V_i}(R_U(S))}\bigr).$$
   Keeping the original prefix $U$ and composing the tail $\Phi(V_i Y)|_{R_U(S)}$ preserves **both**
   2-hop dispatch and payload size $|R_U(S)|$ under arbitrary iterated right-extensions. If
   $U V_i$ later serves as the prefix of a new $m$-child phase $\langle U V_i; Y_1, \dots, Y_m \rangle$
   with strictly smaller rank $r' = |\delta_{U V_i}(S)| < r = |R_U(S)|$, flattening $\Phi(U V_i)|_S$
   once (cost $|S|$ entries) reduces total child entries from $m r$ to $m r'$ while restoring 2-hop
   dispatch, paying off whenever $m(r - r') > |S|$.
2. **Same-inner-prefix left-extension $X \cdot (U V_i)$:** If $k$ losers share the **same** inner
   prefix $U$, then $X \cdot (U V_i) = (XU) \cdot V_i$ re-associates into one shared prefix $XU$
   with reachable-exit set $R_{XU}(S) = \delta_U(\delta_X(S))$. When $R_U = \delta_U(Q)$ was stored
   globally, $R_{XU}(S) \subseteq R_U$, so each child's existing payload projects directly to
   $R_{XU}(S)$ (strictly shrinking if $X$ collapses $U$'s rank) at **2 hops**.
3. **Distinct-inner-prefix left-extension $X \cdot (U_i V_i)$:** When an outer winner $X$ absorbs
   shared rules $U_i V_i$ with distinct inner prefixes $U_i$ satisfying $|R_{U_i}| < |R_X(S)|$,
   there is an unavoidable structural choice:
   - **2-hop flattened:** materialize $\Phi(U_i V_i)|_{R_X(S)}$, costing up to $|R_X(S)|$ entries
     per child (erasing the inner rank reduction $|R_{U_i}| < |R_X(S)|$ unless joint kernel
     compression applies);
   - **3-hop factored:** keep the inner split $(U_i, V_i)$, paying $|R_{U_i}|$ entries per child
     plus $U_i$'s table, at the cost of incrementing dispatch depth by $1$ (and by $d$ along a
     length-$d$ chain of nested phases).
   - **Rank-1 exception:** if $|R_{U_i}| = 1$ with unique exit state $q_{U_i}$, then
     $\Phi(U_i V_i)(r) = (\delta_{V_i}(q_{U_i}),\, \omega_{U_i}(r) \oplus \omega_{V_i}(q_{U_i}))$,
     so $V_i$'s entire contribution is a single scalar $(\delta_{V_i}(q_{U_i}), \omega_{V_i}(q_{U_i}))$
     independent of $r \in R_X(S)$.

---

## Consequences

- **Phase-local vs cross-phase deduplication:** Deduplicating children modulo $\equiv_{R_U}$
  captures strictly more collisions than global action deduplication $\equiv_Q$ whenever
  $\operatorname{cl}_{\mathcal{T}}(R_U) \subsetneq Q$, but those extra identifications are only
  reusable in other phases $U'$ satisfying $R_{U'} \subseteq \operatorname{cl}_{\mathcal{T}}(R_U)$.
- **Separation of equivalences:** Even when $\Phi(w_1) = \Phi(w_2)$ globally (or locally on $R_U$),
  $w_1$ and $w_2$ need not be equal words; and even when two grammar bands spell the exact same
  word with the same band width, their next construction moves in right-end induction can differ
  (e.g. `0212-chatgpt.md`'s $W = \mathtt{a}(\mathtt{bc})^8$ inside $T = \mathtt{a}WW\mathtt{a}$).
  Action-level sharing therefore operates cleanly on the **decoder action** $\Phi$ and its exit
  poset $\mathcal{R}(\mathcal{T})$, without conflating it with induction-move equivalence.
- **Concrete realisation:** See `library/realisations/rle1-shared-prefix-exit-poset.md` for the
  complete computation of $\mathcal{R}(\mathcal{T})$, $\operatorname{cl}_{\mathcal{T}}$, the
  $3 \times 3$ prepend rank-collapse matrix, and minimal collision witnesses on RLE1.
