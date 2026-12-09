# Investigation: Shared-prefix restricted action congruence, cross-phase exit poset, and exact RLE1 realisation

- **Investigation ID:** `transducers-and-sequential-functions--shared-prefix-exit-poset-and-rle1`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `weighted-transducer:restricted-right-congruence-and-cross-phase-poset`
  - `rle1:shared-prefix-rank-stratification-and-prepend-collapse`
- **Base commit:** `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- **Checkpoint branch:** `work/rle1-shared-prefix-exit-poset`
- **Owned library targets:**
  - `library/laws/restricted-action-congruence-and-cross-phase-reuse.md`
  - `library/realisations/rle1-shared-prefix-exit-poset.md`

---

## Frozen protocol (written before executing any checker)

### 1. Bounded question

Consider a complete deterministic weighted sequential transducer
$\mathcal{T} = (Q, \Sigma, W, \delta, \omega)$ with weight monoid $(W, \oplus, 0_W)$ acting on a
shared-prefix family $U \cdot V_1, \dots, U \cdot V_k$ over an entering-state set $S \subseteq Q$,
where $U$'s action $\Phi(U)|_S$ is stored once and $R_U(S) = \delta_U(S)$ is its reachable-exit
set (writing $R_U = \delta_U(Q)$ for global full entry).

We settle four concrete mathematical questions and verify them exhaustively on bounded domains:

1. **$R$-restricted action congruence ($\equiv_R$) and cross-phase transfer.**
   Characterise $V_1 \equiv_R V_2 \iff \Phi(V_1)|_R = \Phi(V_2)|_R$: prove it is always a right
   congruence, determine its exact separation-closure condition $\delta_P(S') \subseteq
   \operatorname{cl}_{\mathcal{T}}(R)$ for universal prepend survival, prove that cross-phase child
   payload reuse from winner $U_1$ to a distinct winner $U_2$ is sound by pure projection whenever
   $R_{U_2} \subseteq R_{U_1}$ (and fails via explicit witnesses whenever $R_{U_2} \not\subseteq
   \operatorname{cl}_{\mathcal{T}}(R_{U_1})$), and formalise joint image-kernel compression of
   $\Phi(V_i)|_{R_U(S)}$.
2. **Exact RLE1 reachable-exit poset $\mathcal{R}_{\mathrm{RLE1}}(q)$.**
   Using the pinned RLE1 decoder rule (`mibz2-rle1-pilot` and `mibz2-cut-cocycle`), determine the
   exact cardinality, rank spectrum, and Hasse diagram of the reachable-exit poset
   $\{\delta_U(Q) : U \in A^+\}$ for **both** the $4q+1$-state counting automaton $Q_{4q+1}$ and
   the $3q+2$-state minimal length transducer $Q_{3q+2}$, for every alphabet size $q \ge 2$.
   Test the hypothesis that $|\mathcal{R}_{4q+1}(q)| = 10q + 1$ (ranks $\{1, 2, 5\}$) while
   $|\mathcal{R}_{3q+2}(q)| = 8q + 3$ (ranks $\{1, 2, 5\}$, with all $q$ byte-specific pairs
   $\{(c,4), I\}$ collapsing into a single universal cross-byte pair $\{P, I\}$).
3. **Exact $3 \times 3$ RLE1 prepend rank-collapse law and nested phase-rule behaviour.**
   Prove and exhaustively verify the exact rank $\operatorname{rank}(P \cdot U)$ for every pair
   $(P, U) \in A^+ \times A^+$ as a function of $(R_P, b_U, m_U \bmod 5, \operatorname{rank}(U))$,
   including exact conditions under which prepending $P$ strictly drops rank ($5 \to 2$,
   $5 \to 1$, $2 \to 1$), and instantiate both right-nested $(U V_i) \cdot Y$ and left-nested
   $X \cdot (U V_i)$ shared-prefix rules inside RLE1 (including the rank-5 over rank-2 witness and
   joint image-kernel compression of rank-5 phases).
4. **Strict separation of equivalences in RLE1 and closure check.**
   Compute $\operatorname{cl}_{\mathcal{T}}(R)$ for every $R \in \mathcal{R}_{\mathrm{RLE1}}(q)$
   in both $Q_{4q+1}$ (length weight) and $Q_{3q+2}$, and find minimal verified witnesses for:
   - distinct words $w_1 \ne w_2$ with identical global RLE1 length-and-exit action
     $\Phi_{\mathrm{len}}(w_1) = \Phi_{\mathrm{len}}(w_2)$;
   - distinct suffixes $V_1, V_2$ with $\Phi_{\mathrm{len}}(V_1) \ne \Phi_{\mathrm{len}}(V_2)$
     yet $V_1 \equiv_{R_U} V_2$ (phase-local child collapse that fails under a second winner $U'$
     with $R_{U'} \not\subseteq \operatorname{cl}(R_U)$);
   - cross-byte payload reuse via $\{P, I\}$ in $Q_{3q+2}$ vs its failure in $Q_{4q+1}$ (byte
     output).

### 2. Source pins

- `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`, specifically:
  - `mibz2-rle1-pilot`: `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`,
    `research/synthesis/rle1-boundary-state-pilot/{README.md,pilot.py}` (exact counting automaton
    $Q_{4q+1}$ and minimal length transducer $Q_{3q+2}$).
  - `mibz2-cut-cocycle`: `lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`,
    `research/synthesis/cut-cocycle-decoder/{README.md,cutglue.py}` (five-case entering
    classification and two-track head-run normal form).
- Commissioning context (non-authoritative provenance for the shared-prefix question):
  `lmmx/mibz2` commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`,
  `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`.
- Concurrent peer investigations (provenance only via `--draws-on`, no shared write surfaces):
  - `composition-and-summaries--shared-prefix-transducer-actions`
  - `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`

### 3. Frozen completeness, accuracy, and verification rules

`check.py` (Python 3 standard library only, deterministic output saved to `report.txt`) must pass
all eight checks without exception:

1. **Transducer agreement ($Q_{4q+1}$ vs $Q_{3q+2}$ vs scalar RLE1):** Verify exact length and
   validity agreement between the scalar RLE1 decoder, $Q_{4q+1}$, and $Q_{3q+2}$ on every word
   over $q=2$ up to length $10$ and $q=3$ up to length $6$.
2. **Exact reachable-exit poset census (BFS closure over all words in $A^+$):** Compute the exact
   set $\mathcal{R}(q) = \{\delta_U(Q) : U \in A^+\}$ by full finite-state BFS over subset
   transitions (so **every** word in $A^+$ of arbitrary length is covered, not merely bounded
   lengths!) for $q \in \{2, 3, 4, 5\}$ on both $Q_{4q+1}$ and $Q_{3q+2}$, verifying
   $|\mathcal{R}_{4q+1}(q)| = 10q + 1$, $|\mathcal{R}_{3q+2}(q)| = 8q + 3$, exact rank counts,
   exact Hasse covering counts, and exact witness word lengths.
3. **Exact $3 \times 3$ prepend rank-collapse law:** Verify the closed-form formula for
   $\operatorname{rank}(P \cdot U)$ against direct composition $\delta_U(\delta_P(Q))$ on **every**
   pair $(P, U)$ of words of length $1..6$ for $q=2$ (exhaustive: $126 \times 126 = 15,876$ pairs)
   and length $1..4$ for $q=3$ (exhaustive: $120 \times 120 = 14,400$ pairs), plus all pairs of
   BFS-minimal representatives spanning the entire transition monoid for $q \in \{2, 3, 4\}$.
4. **Restricted right-congruence $\equiv_R$, separation closure $\operatorname{cl}_{\mathcal{T}}(R)$,
   and cross-phase transfer:** Exhaustively check right-congruence closure, verify
   $\operatorname{cl}_{3q+2}(R) = R$ vs $\operatorname{cl}_{4q+1,\mathrm{len}}(R)$ (exact pending-state
   closure when `(c,4)` states merge in length semantics) for every $R \in \mathcal{R}(q)$ ($q=2,3$),
   verify projection soundness for every pair $(R_{U_2} \subseteq R_{U_1})$, and verify concrete
   counterexample pairs $(V_1, V_2)$ for cross-phase non-inclusion $R_{U_2} \not\subseteq
   \operatorname{cl}(R_{U_1})$.
5. **Cross-byte $\{P, I\}$ bridge dichotomy ($Q_{3q+2}$ length vs $Q_{4q+1}$ bytes):** Explicitly
   construct $U_1 = d_1 b_1^5$ and $U_2 = d_2 b_2^5$ ($b_1 \ne b_2$) and verify that $R_{U_1} =
   R_{U_2} = \{P, I\}$ in $Q_{3q+2}$ (so every child length payload transfers with zero
   recomputation), whereas $R_{U_1} = \{(b_1, 4), I\} \ne \{(b_2, 4), I\} = R_{U_2}$ in $Q_{4q+1}$
   with byte output (and explicit child $V$ where emitted bytes disagree between $(b_1, 4)$ and
   $(b_2, 4)$).
6. **Joint image-kernel compression of rank-5 RLE1 phases:** Verify that for every rank-5 winner
   $U = b^m$ and every word $V \in A^+$ up to length $6$ ($q=2$) and $5$ ($q=3$):
   - if $V$ starts with $c \ne b$, $|\operatorname{im}(\Phi_{\mathrm{len}}(V)|_{C_b})| \le 2$ with
     fixed kernel coarsening $\{\{I,(b,1),(b,2),(b,3)\}, \{P\}\}$;
   - for every multi-letter $V = b^r d v$, the 5 lengths on $C_b$ are reproduced identically by the
     2-integer formula $(r \bmod 5, A, B; N, D)$ with $b$ supplied once by $U$.
7. **Minimal action-vs-word and local-vs-global collision witnesses:** Exhaustively search by
   length over $q \in \{2, 3\}$ for shortest pairs:
   - $w_1 \ne w_2$ with $\Phi_{\mathrm{len}}(w_1) = \Phi_{\mathrm{len}}(w_2)$ on all of $Q_{3q+2}$;
   - $V_1 \ne V_2$ with $\Phi_{\mathrm{len}}(V_1) \ne \Phi_{\mathrm{len}}(V_2)$ yet
     $V_1 \equiv_{R_U} V_2$ for rank-5 ($C_0$) and rank-2 ($\{I, (1,1)\}$) winners, together with
     a cross-phase winner $U'$ witnessing $\Phi(U' V_1) \ne \Phi(U' V_2)$.
8. **Nested RLE1 phase-rule witnesses:** Verify concrete RLE1 instances of:
   - right-extension collapse $(U V_i) \cdot Y = U \cdot (V_i Y)$ keeping rank $\le |R_U|$ and
     2-hop evaluation;
   - left-extension with same inner prefix $X \cdot (U V_i) = (XU) \cdot V_i$ preserving 2-hop
     evaluation and tightening rank to $\operatorname{rank}(XU) \le \min(\operatorname{rank}(X),
     \operatorname{rank}(U))$;
   - left-extension with distinct inner rank-2 prefixes $X \cdot (U_i V_i)$ under a rank-5 outer
     prefix $X = b^m$, witnessing 5-entry flattening vs 2-entry 3-hop evaluation inside RLE1;
   - non-left-cancellative weight monoid contrast ($W = (\{0,1\}, \max, 0)$) where
     $\Phi(U V_1)|_S = \Phi(U V_2)|_S$ holds strictly more often than $V_1 \equiv_{R_U(S)} V_2$.

### 4. Finite budget

One bounded session; checker runtime under 60 seconds using Python 3 standard library only; no
external dependencies; no modification of vendored sources or another peer's paths. If any
hypothesis fails a check, record the failure in the append-only log below before revising.

---

## Investigation log (append-only)

- **2026-12-09 (freeze):** Protocol frozen prior to running `check.py`. Hold acquired on
  `transducers-and-sequential-functions--shared-prefix-exit-poset-and-rle1` (session
  `3f3cbacc53fb`).
- **2026-12-09 (run 1, Check 4 search bound for $q=3$):** Checks 1–3 passed on the first run
  (`|R_{4q+1}| = 10q+1`, `|R_{3q+2}| = 8q+3`, 100% agreement on all 30,276+ prepend pairs).
  Check 4 passed for all $19$ sets at $q=2$ (`max_len=6`) but failed at $q=3$ (`max_len=4`) on
  $R = \{(0,1)\}$ (missing `I`), and at `max_len=5` on $R = \{(2,1),(2,2)\}$ (missing `I`).
  Inspecting the shortest separating pair for $R = \{(2,1),(2,2)\}$ vs $I$ revealed
  `22220` vs `000010` (length $6 = b + 4$ for $b = 2$, because count byte $2$ emits $2$ bytes).
  Extending the $q=3$ witness search bound to `max_len=6` (no rule relaxed) closed all $27$ sets
  at $q=3$ and passed all 8 frozen checks.
- **2026-12-09 (stricter post-freeze addition, Check 9):** Testing whether
  $\operatorname{cl}_{Q_{3q+2}}(R) = R$ extends to arbitrary non-reachable subsets revealed a
  sharp algebraic theorem: $I \in \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I\})$ for
  every $q \ge 2$ (and $I \in \operatorname{cl}_{Q_{3q+2}}(\{(c_1,k_1),(c_2,k_2),(c_3,k_3)\})$
  for every $q \ge 3$), whereas omitting $P$ breaks the closure at $q=2$, witnessed by
  `0001111101` vs `1111010101` (identical on all $6$ states $Q_{3q+2} \setminus \{I, P\}$,
  differing on $I$: `10` vs `9`, and on $P$: `9` vs `10`). Added as separately identified Check 9.
- **2026-12-09 (final verification):** `python3 check.py > report.txt` passed all 9 checks
  deterministically (byte-for-byte reproducible in ~3 s). Library records written at
  `library/laws/restricted-action-congruence-and-cross-phase-reuse.md` and
  `library/realisations/rle1-shared-prefix-exit-poset.md`.

