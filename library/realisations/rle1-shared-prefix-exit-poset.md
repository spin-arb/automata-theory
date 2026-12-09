# RLE1 shared-prefix reachable-exit poset, prepend rank-collapse law, and action-congruence separation

- **id:** `rle1-shared-prefix-exit-poset`
- **kind:** `realisation`
- **notation:**
  - $A = \{0, 1, \dots, q - 1\}$ ($q \ge 2$): finite input alphabet of byte values (real bzip2 uses
    $q = 256$).
  - $Q_{4q+1} = \{I\} \cup (A \times \{1, 2, 3, 4\})$: state space of the RLE1 counting automaton.
  - $Q_{3q+2} = \{I, P\} \cup (A \times \{1, 2, 3\})$: state space of the Choffrut-minimal RLE1
    length transducer obtained by collapsing all $q$ pending states $\{(c, 4) : c \in A\}$ to a
    single state $P$.
  - $\Phi_{\mathrm{len}}(w) : Q \to Q \times \mathbb{N}$: weighted action giving `(exit_state,
    emitted_length)` for each entering state; $\Phi_{\mathrm{bytes}}(w) : Q_{4q+1} \to Q_{4q+1}
    \times A^*$ gives exact eager emitted bytes.
  - $\mathcal{R}_{4q+1}(q) := \{\delta_U(Q_{4q+1}) : U \in A^+\}$ and
    $\mathcal{R}_{3q+2}(q) := \{\delta_U(Q_{3q+2}) : U \in A^+\}$: reachable-exit posets ordered by
    inclusion $\subseteq$.
  - $C_b := \{I, (b, 1), (b, 2), (b, 3), (b, 4)\} \subseteq Q_{4q+1}$ and
    $C'_b := \{I, (b, 1), (b, 2), (b, 3), P\} \subseteq Q_{3q+2}$: the 5-cycle of symbol $b \in A$.
  - $\operatorname{cls}_b(s) \in \{0, 1, 2, 3, 4\}$: the five entering cases for a word starting
    with $b$ ($0$ for $I$ or $(c, k)$ with $c \ne b, k < 4$; $k$ for $(b, k)$ with $k \in \{1,2,3\}$;
    $4$ for $P$ or any $(c, 4)$).
- **standing:**
  - `independently-proved` (for all $q \ge 2$): Theorems 1, 2, 3(a)–(c), 4 (exact poset cardinalities
    and Hasse covering counts, $3 \times 3$ prepend rank-collapse law, cross-byte $\{P, I\}$ bridge
    dichotomy, non-trivial separation closure $I \in \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2}\setminus\{I\})$,
    external separation of $C'_b$, and joint image-kernel compression on rank-5 phases).
  - `computational-evidence` (verified exhaustively in
    `research/transducers-and-sequential-functions/shared-prefix-exit-poset-and-rle1/check.py`,
    deterministic output `report.txt`): all 9 checks across $q \in \{2, 3, 4, 5\}$ (exact BFS posets,
    30,276+ prepend pairs, constructive proof of $\operatorname{cl}_{Q_{3q+2}}(R) = R$ for all 19
    sets at $q=2$ and 27 sets at $q=3$, exact cross-phase transfer / separation on all $19^2 = 361$
    pairs at $q=2$, minimal global and local-only collision witnesses, nested phase-rule witnesses,
    and the length-10 witness showing $I \notin \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2}\setminus\{I,P\})$).
- **statement:** Instantiating the shared-prefix weighted-transducer framework of
  `library/laws/restricted-action-congruence-and-cross-phase-reuse.md` on the RLE1 decoder yields:
  1. **Three-tier rank spectrum and exact exit posets:** Every nonempty winner $U \in A^+$ has
     global rank $|R_U| \in \{1, 2, 5\}$ (no other nonempty ranks exist for any $q \ge 2$). In
     $Q_{4q+1}$, $|\mathcal{R}_{4q+1}(q)| = 10q + 1$ with $15q$ Hasse covering edges; in
     $Q_{3q+2}$, all $q$ byte-specific pairs $\{(c, 4), I\}$ collapse into a single universal
     cross-byte pair $\{P, I\}$, giving $|\mathcal{R}_{3q+2}(q)| = 8q + 3$ and $13q + 2$ Hasse
     edges. Consequently, length payloads of children under distinct-final-byte winners
     $d_1 b_1^5$ and $d_2 b_2^5$ ($b_1 \ne b_2$) transfer identically via $\{P, I\}$ in $Q_{3q+2}$,
     whereas exact byte payloads do not transfer in $Q_{4q+1}$.
  2. **Exact $3 \times 3$ prepend rank-collapse law:** For every $P, U \in A^+$,
     $\operatorname{rank}(P \cdot U)$ is determined exactly by $(R_P, b_U, m_U \bmod 5,
     \operatorname{rank}(U))$, with strict rank drops $5 \to 2$, $5 \to 1$, and $2 \to 1$
     completely classified.
  3. **Separation-closure dichotomy:** On the reachable-exit poset $\mathcal{R}_{3q+2}(q)$,
     $\operatorname{cl}_{Q_{3q+2}}(R) = R$ (constructively checked for all $q = 2, 3$; external
     states separated for all $q \ge 2$), so poset inclusion $R_{U_2} \subseteq R_{U_1}$ is both
     necessary and sufficient for universal cross-phase equivalence transfer. On non-reachable
     subsets of the same minimal transducer $Q_{3q+2}$, however, $\operatorname{cl}_{Q_{3q+2}}$
     is **non-trivial**: $I \in \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I\})$ for all
     $q \ge 2$ (and $I \in \operatorname{cl}_{Q_{3q+2}}(\{(c_1, k_1), (c_2, k_2), (c_3, k_3)\})$
     for all $q \ge 3$), while $I \notin \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I, P\})$
     at $q = 2$ (witness `0001111101` vs `1111010101`).
  4. **Joint kernel compression and nested RLE1 phases:** Even for a rank-5 winner $U = b^m$,
     every non-$b$-starting child $V_i$ takes at most $2$ distinct `(exit, len)` values on $C'_b$
     with fixed $(4, 1)$ kernel $\{\{I, (b,1), (b,2), (b,3)\}, \{P\}\}$, and every multi-letter
     child $V_i = b^r d v$ compresses to $2$ integers $(N, D)$ plus $(r \bmod 5, A, B)$. Nesting a
     rank-5 outer prefix $X = 0$ over distinct rank-2 inner shared rules $U_i V_i$ concretely
     realises the 2-hop flattened ($\ge 3$ distinct values, distinct kernels) vs 3-hop factored
     ($2$ tight entries per child) trade-off inside RLE1.
  5. **Minimal separation witnesses:** Exact shortest witnesses separate word equality, global
     $\Phi_{\mathrm{len}}$ equality (`01001` vs `01101` at $q=2$; `0102` vs `0112` at $q=3$), and
     phase-local $\equiv_{R_U}$ equality (`1001` vs `1101` on $C'_0$ and `0001` vs `0101` on
     $\{I, (1,1)\}$ at $q=2$; `102` vs `112` on $C'_0$ at $q=3$).
- **hypotheses:** Alphabet $A = \{0, \dots, q-1\}$ with $q \ge 2$, where a symbol $x \in A$ read
  in a pending state emits $x$ additional copies of the active run symbol (modelling bzip2's
  RLE1 rule with count values $0..255$ as in `mibz2-rle1-pilot` and `mibz2-cut-cocycle`).
- **sources:**
  - `mibz2-rle1-pilot`: `lmmx/mibz2` @ `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`,
    `research/synthesis/rle1-boundary-state-pilot/{README.md,pilot.py}` (source-stated rule and
    minimal state counts $4q+1$, $3q+2$).
  - `mibz2-cut-cocycle`: `lmmx/mibz2` @ `0f095e397fbddd94cd295439a6784f917b0d9dd8`,
    `research/synthesis/cut-cocycle-decoder/{README.md,cutglue.py}` (source-stated five-case
    entering classification and two-track head-run normal form).
  - `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`.
  - `lmmx/mibz2` @ `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`,
    `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md` (commissioning context).
- **dependencies:** `library/laws/restricted-action-congruence-and-cross-phase-reuse.md`.

---

## Standalone definition of the RLE1 transducers

Over $A = \{0, \dots, q-1\}$ ($q \ge 2$), the RLE1 decoding rule replaces every maximal
four-symbol run $c c c c$ followed by a count symbol $x \in A$ by $4 + x$ copies of $c$ and resets
the run counter; a block ending immediately after $c c c c$ with no count symbol is rejected
(`RunUnfinished`).

The eager **counting automaton** $Q_{4q+1} = \{I\} \cup (A \times \{1, 2, 3, 4\})$ has transitions
and emitted lengths:
- $I \xrightarrow{x / 1} (x, 1)$,
- $(c, k) \xrightarrow{c / 1} (c, k+1)$ for $k \in \{1, 2, 3\}$,
- $(c, k) \xrightarrow{x / 1} (x, 1)$ for $k \in \{1, 2, 3\}$ and $x \ne c$,
- $(c, 4) \xrightarrow{x / x} I$ (emits $x$ copies of $c$ in exact byte semantics, length $x$ in
  length semantics).

For length semantics alone (and exit-state tracking up to validity), all $q$ states $(c, 4)$ have
identical outgoing transitions $(c, 4) \xrightarrow{x / x} I$. Merging them into a single pending
state $P$ gives the Choffrut-minimal length transducer $Q_{3q+2} = \{I, P\} \cup (A \times
\{1, 2, 3\})$ (`mibz2-rle1-pilot`, Check 1 verified exhaustively up to length $10$ for $q=2$ and
length $6$ for $q=3$).

---

## Theorems and proofs

### Theorem 1: Exact reachable-exit posets $\mathcal{R}_{4q+1}(q)$ and $\mathcal{R}_{3q+2}(q)$ (`independently-proved`; Check 2)

For every alphabet size $q \ge 2$:
1. Every nonempty word $U \in A^+$ has global rank $|R_U| \in \{1, 2, 5\}$ in both $Q_{4q+1}$ and
   $Q_{3q+2}$ (so the rank spectrum over $A^*$ is $\{1, 2, 5, 4q+1\}$, resp. $\{1, 2, 5, 3q+2\}$,
   with no intermediate ranks).
2. In $Q_{4q+1}$, $\mathcal{R}_{4q+1}(q)$ consists of exactly **$10q + 1$** nonempty sets:
   - **$q$ rank-5 sets:** the 5-cycles $C_b = \{I, (b, 1), (b, 2), (b, 3), (b, 4)\}$ ($b \in A$),
     realised by $U = b^m$ ($m \ge 1$).
   - **$5q$ rank-2 sets:** the $5$ adjacent pairs in each $C_b$ ($\{I, (b,1)\}$, $\{(b,1), (b,2)\}$,
     $\{(b,2), (b,3)\}$, $\{(b,3), (b,4)\}$, $\{(b,4), I\}$), realised by $U = d b^r$ ($d \ne b$,
     $r \in \{1, 2, 3, 4, 5\}$).
   - **$4q + 1$ rank-1 sets:** every singleton $\{s\}$ ($s \in Q_{4q+1}$), realised by $d b d^r$
     ($d \ne b$, $r \in \{1, 2, 3, 4, 5\}$).
   Its Hasse diagram has height $3$ and exactly **$15q$** covering edges ($5q$ from rank $2$ to
   rank $5$; $10q$ from rank $1$ to rank $2$).
3. In $Q_{3q+2}$, $\mathcal{R}_{3q+2}(q)$ consists of exactly **$8q + 3$** nonempty sets:
   - **$q$ rank-5 sets:** $C'_b = \{I, (b,1), (b,2), (b,3), P\}$ ($b \in A$).
   - **$4q + 1$ rank-2 sets:** the $4q$ byte-specific adjacent pairs $\{I, (b,1)\}, \{(b,1),(b,2)\},
     \{(b,2),(b,3)\}, \{(b,3), P\}$ plus the **single universal cross-byte pair $\{P, I\}$**
     realised by $d b^5$ for *every* $b \in A$ ($d \ne b$).
   - **$3q + 2$ rank-1 sets:** every singleton $\{s\}$ ($s \in Q_{3q+2}$).
   Its Hasse diagram has height $3$ and exactly **$13q + 2$** covering edges ($4q + q = 5q$ from
   rank $2$ to rank $5$, since $\{P, I\}$ is covered by all $q$ cycles $C'_b$; and $2(4q + 1) =
   8q + 2$ from rank $1$ to rank $2$).

*Proof.* Write any $U \in A^+$ as either $U = b^m$ ($m \ge 1$) or $U = b^m d v$ ($m \ge 1, d \ne b$).
- On a single symbol $b$, all $4q + 1$ (resp. $3q + 2$) states collapse onto the five entering
  cases $\operatorname{cls}_b(s) \in \{0, 1, 2, 3, 4\}$, which map bijectively onto $C_b$ (resp.
  $C'_b$). Subsequent $b$'s rotate $C_b$ (resp. $C'_b$) cyclically, so $\delta_{b^m}(Q) = C_b$
  (resp. $C'_b$) of size $5$.
- On the first break $d \ne b$, the pending state in $C_b$ (resp. $C'_b$) maps to $I$ and the
  other four states map to $(d, 1)$, collapsing the image immediately to $\{I, (d, 1)\}$ of size
  $2$. By the two-track invariant of `mibz2-cut-cocycle` Section 1, every subsequent letter maps
  an adjacent pair in a 5-cycle either to an adjacent pair in a 5-cycle (size $2$) or to a single
  state (size $1$). Hence no nonempty word has rank outside $\{1, 2, 5\}$, and every rank-2 image
  is an adjacent pair in some $C_b$ (resp. $C'_b$).
- Explicit witnesses realise every listed set: $b$ gives $C_b$; for $d \ne b$, $d$ gives $C_d$,
  $d b$ gives $\{I, (b, 1)\}$, and $b^{r-1}$ ($r = 1..5$) rotates $\{I, (b, 1)\}$ through all 5
  adjacent pairs of $C_b$ (with $r = 5$ yielding $\{(b,4), I\}$ in $Q_{4q+1}$ and $\{P, I\}$ in
  $Q_{3q+2}$); $d b d$ maps $\{I, (b,1)\} \xrightarrow{d} \{(d, 1)\}$ (rank 1), and $d^{r-1}$
  ($r = 1..5$) rotates $\{(d, 1)\}$ through all 5 states of $C_d$, covering every state in $Q$ as
  $d$ ranges over $A$.
- Distinctness of all listed sets and the exact Hasse edge counts follow immediately since each
  byte-specific pair contains a state $(b, k)$ ($k \in \{1, 2, 3\}$ or $k = 4$ in $Q_{4q+1}$)
  identifying its unique containing 5-cycle, whereas $\{P, I\} \subseteq C'_b$ for every $b \in A$.
  $\square$

**Corollary 1.1 (Cross-byte $\{P, I\}$ bridge dichotomy; Check 5).**
Let $U_1 = d_1 b_1^5$ and $U_2 = d_2 b_2^5$ with $b_1 \ne b_2$, $d_1 \ne b_1$, $d_2 \ne b_2$
(for $q = 2$: $U_1 = \mathtt{100000}$ and $U_2 = \mathtt{011111}$).
- In $Q_{3q+2}$ (length semantics), $R_{U_1} = R_{U_2} = \{P, I\}$, so every child's 2-entry
  length payload transfers verbatim between phases $U_1$ and $U_2$ with zero recomputation.
- In $Q_{4q+1}$ (byte semantics), $R_{U_1} = \{(b_1, 4), I\} \ne \{(b_2, 4), I\} = R_{U_2}$: for
  $V = \mathtt{1}$ at $q = 2$, $(0, 4)$ emits byte `(0,)` while $(1, 4)$ emits byte `(1,)`, so
  byte payloads cannot transfer across these two winners.

### Theorem 2: Exact $3 \times 3$ prepend rank-collapse law (`independently-proved`; Check 3)

Let $P, U \in A^+$ with global ranks $r_P = |R_P| \in \{1, 2, 5\}$ and $r_U = |R_U| \in \{1, 2, 5\}$.
Write $U = b^m$ if $r_U = 5$, and $U = b^m d v$ ($d \ne b$) with exceptional entering case
$i^* = (4 - m) \bmod 5$ if $r_U = 2$. Then $\operatorname{rank}(P \cdot U) = |\delta_U(R_P)|$ is
given exactly by the table:

| $r_P$ | $r_U$ | Exact condition | $\operatorname{rank}(P \cdot U)$ |
|---:|---:|---|---:|
| $1$ | $1, 2, 5$ | always | $1$ |
| $2, 5$ | $1$ | always | $1$ |
| $5$ ($R_P = C_c$) | $5$ ($U = b^m$) | $c = b$ | $5$ |
| $5$ ($R_P = C_c$) | $5$ ($U = b^m$) | $c \ne b$ | $2$ |
| $5$ ($R_P = C_c$) | $2$ ($i^* = (4-m)\bmod 5$) | $c = b$, or ($c \ne b$ and $i^* \in \{0, 4\}$) | $2$ |
| $5$ ($R_P = C_c$) | $2$ ($i^* = (4-m)\bmod 5$) | $c \ne b$ and $i^* \in \{1, 2, 3\}$ | $1$ |
| $2$ ($R_P = \{x, y\}$) | $5$ ($U = b^m$) | $R_P$ contains $(b, k)$ ($k \in \{1,2,3\}$) or a pending state ($P$ / $(c,4)$) | $2$ |
| $2$ ($R_P = \{x, y\}$) | $5$ ($U = b^m$) | otherwise ($R_P \subseteq \{I\} \cup \{(c,k) : c \ne b, k \le 3\}$) | $1$ |
| $2$ ($R_P = \{x, y\}$) | $2$ ($i^* = (4-m)\bmod 5$) | $|\{s \in R_P : \operatorname{cls}_b(s) = i^*\}| = 1$ | $2$ |
| $2$ ($R_P = \{x, y\}$) | $2$ ($i^* = (4-m)\bmod 5$) | $|\{s \in R_P : \operatorname{cls}_b(s) = i^*\}| \in \{0, 2\}$ | $1$ |

*Proof.* Since $\delta_{PU}(Q) = \delta_U(R_P)$, $\operatorname{rank}(P \cdot U) \le \min(r_P, r_U)$,
handling all rows with $r_P = 1$ or $r_U = 1$.
- When $r_U = 5$ ($U = b^m$), $\delta_{b^m}$ maps the five entering classes $\operatorname{cls}_b(s)
  \in \{0, 1, 2, 3, 4\}$ bijectively onto $C_b$ (resp. $C'_b$), so $\operatorname{rank}(P \cdot U)
  = |\{\operatorname{cls}_b(s) : s \in R_P\}|$. If $R_P = C_c$, this set is $\{0,1,2,3,4\}$ for
  $c = b$ (size $5$) and $\{0, 4\}$ for $c \ne b$ (size $2$). If $R_P = \{x, y\}$ is an adjacent
  pair, $\operatorname{cls}_b(x) = \operatorname{cls}_b(y)$ iff both lie in class $0$ (neither is
  $(b, k)$ with $k \le 3$ and neither is pending), giving rank $1$; otherwise they have distinct
  classes, giving rank $2$.
- When $r_U = 2$, $U = b^m d v$ maps entering class $i^* = (4 - m) \bmod 5$ to track $B$ and all
  other four classes to track $A \ne B$. Thus $|\delta_U(R_P)| = 2$ iff $R_P$ contains at least
  one state in class $i^*$ and at least one state outside class $i^*$. For $R_P = C_c$: if $c = b$,
  all five classes appear (rank $2$); if $c \ne b$, only classes $\{0, 4\}$ appear, so both tracks
  are hit iff $i^* \in \{0, 4\}$. For $R_P = \{x, y\}$ (size $2$), one state hits $i^*$ and the
  other misses $i^*$ iff $|\{s \in R_P : \operatorname{cls}_b(s) = i^*\}| = 1$ (note the subtle
  case where *both* $x$ and $y$ have $\operatorname{cls}_b = 0 = i^*$, e.g. $R_P = \{(c,1), (c,2)\}$
  with $c \ne b$ and $m \equiv 4 \pmod 5$, where both enter track $B$ and rank drops to $1$).
  $\square$

*Computational check (Check 3):* Zero discrepancies across all $15,876$ word pairs of lengths
$1..6$ ($q=2$), all $14,400$ word pairs of lengths $1..4$ ($q=3$), and all poset-representative
pairs for $q \in \{2, 3, 4\}$, on both $Q_{4q+1}$ and $Q_{3q+2}$.

### Theorem 3: Separation closure $\operatorname{cl}$ on RLE1 (reachable sets vs non-reachable sets)

1. **External separation of every 5-cycle in $Q_{3q+2}$ (`independently-proved`, all $q \ge 2$):**
   For every $b \in A$ and every state $s = (c, k)$ with $c \ne b$ and $k \in \{1, 2, 3\}$,
   $s \notin \operatorname{cl}_{Q_{3q+2}}(C'_b)$ (hence $s \notin \operatorname{cl}_{Q_{3q+2}}(R)$
   for every $R \subseteq C'_b$):
   - $k = 1$: $V_1 = c^3 b$, $V_2 = c b c b$ agree on all of $C'_b$ (exit $(b,1)$, length $4$ on
     $C'_b \setminus \{P\}$ and $c + 3$ on $P$), while from $(c, 1)$, $V_1$ exits $I$ and $V_2$
     exits $(b, 1)$.
   - $k = 2$: $V_1 = c^3 b c$, $V_2 = c^2 b^2 c$ agree on all of $C'_b$ (exit $(c,1)$, length $5$ on
     $C'_b \setminus \{P\}$ and $c + 4$ on $P$), while from $(c, 2)$, $V_1$ hits $P$ after $c^2$
     and reads $c$ as count (length $c + 4$) vs $V_2$ reading $b$ as count (length $b + 4 \ne c + 4$).
   - $k = 3$: $V_1 = c^2 b c$, $V_2 = c b^2 c$ agree on all of $C'_b$ (exit $(c,1)$, length $4$ on
     $C'_b \setminus \{P\}$ and $c + 3$ on $P$), while from $(c, 3)$, $V_1$ hits $P$ after $c$ and
     reads $c$ as count (length $c + 3$) vs $V_2$ reading $b$ as count (length $b + 3 \ne c + 3$).
2. **Exact closure on reachable exit sets (`computational-evidence`, Check 4):**
   - In $Q_{3q+2}$, $\operatorname{cl}_{Q_{3q+2}}(R) = R$ constructively for all $19$ reachable exit
     sets at $q = 2$ and all $27$ at $q = 3$. Consequently, on $\mathcal{R}_{3q+2}(q)$ ($q = 2, 3$),
     poset inclusion $R_{U_2} \subseteq R_{U_1}$ is **both necessary and sufficient** for universal
     cross-phase transfer of local child equivalences (57 inclusion pairs sound; 304 non-inclusion
     pairs explicitly separated at $q = 2$).
   - In $Q_{4q+1}$ under length semantics, $\operatorname{cl}_{Q_{4q+1},\mathrm{len}}(R) =
     R \cup \{(c, 4) : c \in A\}$ whenever $R$ contains a pending state $(b, 4)$, and
     $\operatorname{cl}_{Q_{4q+1},\mathrm{len}}(R) = R$ otherwise (the inclusion $\supseteq$ is
     `independently-proved` for all $q \ge 2$ since all $(c, 4)$ have identical length transitions;
     equality is checked for all $21$ sets at $q = 2$ and $31$ sets at $q = 3$).
3. **Non-trivial separation closure on non-reachable subsets of minimal $Q_{3q+2}$
   (`independently-proved` + Check 9):**
   - For every $q \ge 3$ and any $R \subseteq Q_{3q+2}$ containing states $(c_1, k_1), (c_2, k_2),
     (c_3, k_3)$ ($k_j \in \{1,2,3\}$) for three distinct symbols $c_1, c_2, c_3$,
     **$I \in \operatorname{cl}_{Q_{3q+2}}(R)$**. *Proof:* For any two words $V_1, V_2 \in A^*$,
     their first symbols (when nonempty) occupy at most two values in $A$, so some $c_j$ differs
     from both; then $(c_j, k_j) \in R$ takes the exact same transitions as $I$ on both $V_1$ and
     $V_2$, so $\Phi(V_1)|_R = \Phi(V_2)|_R \implies \Phi(V_1)(I) = \Phi(V_2)(I)$. $\square$
   - For $q = 2$, **$I \in \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I\})$**. *Proof:*
     Suppose $\Phi_{\mathrm{len}}(V_1)$ and $\Phi_{\mathrm{len}}(V_2)$ agree on $Q_{3q+2} \setminus
     \{I\}$. If $V_1, V_2$ start with the same symbol $b \in \{0, 1\}$, then $(1-b, 1) \in R$ acts
     identically to $I$ on both, giving $\Phi(V_1)(I) = \Phi(V_2)(I)$. If one is empty ($\varepsilon$),
     the other cannot fix both $(0, 1)$ and $(1, 1)$ since every nonempty image lies inside a single
     symbol's 5-cycle. Otherwise WLOG $V_1$ starts with $0$ and $V_2$ starts with $1$. Then
     $\Phi(V_1)$ takes one value $y_1 = \Phi(V_1)(I)$ on $\{(1,1),(1,2),(1,3)\}$ and hence so does
     $\Phi(V_2)$; symmetrically $\Phi(V_2)$ takes one value $y_2 = \Phi(V_2)(I)$ on
     $\{(0,1),(0,2),(0,3)\}$ and hence so does $\Phi(V_1)$. Neither word can be a pure run (pure
     runs act injectively on their 5-cycle). Write $V_1 = 0^r 1 v$ and $V_2 = 1^{r'} 0 v'$
     ($r, r' \ge 1$). For $V_2$ (with $b = 1$, so $b - 1 = 0$ and all carries $\varepsilon_i = 0$) to
     be constant ($= y_1$) on cases $\{1, 2, 3\}$ while taking $y_2 \ne y_1$ on case $0$, its
     exceptional index must be $i^{*\prime} = 0$ ($r' \equiv 4 \pmod 5$), which puts case $4$ ($P$)
     on track $A'$ with value $y_1$: thus $\Phi(V_2)(P) = y_1$. For $V_1$ (with $b = 0$, so
     $b - 1 = -1$) to be constant ($= y_2$) on cases $\{1, 2, 3\}$ with $y_2 \ne y_1$, checking
     $r \bmod 5 \in \{0, 1, 2, 3, 4\}$ rules out $r \equiv 0, 1$ (which force $y_2 = y_1$) and
     $r \equiv 2$ (where $\varepsilon_1 = 0 \ne -1 = \varepsilon_3$), leaving only $r \equiv 3$ or
     $4 \pmod 5$; in both cases $4 \ne i^*$ and $(r \bmod 5) + 4 \ge 5$, so $\Phi(V_1)(P) =
     (A, N - 1) = y_2$. Since $P \in Q_{3q+2} \setminus \{I\}$, $\Phi(V_1)(P) = \Phi(V_2)(P)$
     forces $y_2 = y_1$, hence $\Phi(V_1)(I) = y_1 = y_2 = \Phi(V_2)(I)$. $\square$
   - **Sharpness when $P$ is omitted (`computational-evidence`, Check 9a):** For $q = 2$,
     $I \notin \operatorname{cl}_{Q_{3q+2}}(Q_{3q+2} \setminus \{I, P\})$, witnessed by
     $V_1 = \mathtt{0001111101}$ and $V_2 = \mathtt{1111010101}$: both give `((1,1), 9)` on
     $(0,1), (0,2), (0,3)$ and `((1,1), 10)` on $(1,1), (1,2), (1,3)$, while on $I$ they give
     `((1,1), 10)` vs `((1,1), 9)` (and on $P$, `((1,1), 9)` vs `((1,1), 10)`).

### Theorem 4: Joint image-kernel compression and nested RLE1 phases (`independently-proved`; Checks 6, 8)

1. **Rank-5 joint image-kernel compression:** Let $U = b^m$ (rank $5$, $R_U = C'_b$).
   - Every child $V_i$ starting with $c \ne b$ induces $\Phi_{\mathrm{len}}(V_i)|_{C'_b}$ constant
     on $\{I, (b,1), (b,2), (b,3)\}$, so $|\operatorname{im}(\Phi_{\mathrm{len}}(V_i)|_{C'_b})|
     \le 2$ with fixed $(4, 1)$ kernel.
   - Every multi-letter child $V_i = b^r d v$ ($r \ge 0, d \ne b$) has all $5$ values on $C'_b$
     determined by `mibz2-cut-cocycle`'s two-integer normal form $(r \bmod 5, A, B; N, D)$ using
     $U$'s already-known byte $b$:
     $$\Phi_{\mathrm{len}}(V_i)(\text{case } i) = \bigl(\text{if } i = i^* \text{ then } B \text{ else } A,\;\; N + (b-1)\mathbf{1}[(r\bmod 5)+i \ge 5] + D\,\mathbf{1}[i=i^*]\bigr),$$
     with $i^* = (4 - r) \bmod 5$ (verified on $228$ multi-letter children at $q=2$ and $1,044$ at
     $q=3$, Check 6).
2. **Nested RLE1 phase rules (Check 8):**
   - *Right-extension:* $U = \mathtt{01}$ (rank $2$, $R_U = \{I, (1,1)\}$), children
     $\mathtt{1}, \mathtt{11}, \mathtt{111}, \mathtt{0}$, right suffix $Y = \mathtt{011}$:
     re-associating $(U V_i) Y = U (V_i Y)$ keeps $2$-hop dispatch and $2$ entries per child.
   - *Same-inner-prefix left-extension with rank drop:* $X = \mathtt{1}$ (rank $5$) prepended to
     $U = \mathtt{01}$ (rank $2$, $m = 1 \implies i^* = 3 \notin \{0, 4\}$) drops $\operatorname{rank}(XU)$
     to $1$ at $(1, 1)$, collapsing every child payload to $1$ scalar entry at $2$ hops.
   - *Rank-5 outer over distinct rank-2 inner prefixes:* $X = \mathtt{0}$ ($R_X = C'_0$, size $5$)
     over inner shared rules $(U_1, V_1) = (\mathtt{01}, \mathtt{1110})$,
     $(U_2, V_2) = (\mathtt{001}, \mathtt{1110})$, $(U_3, V_3) = (\mathtt{0001}, \mathtt{1110})$:
     each $U_i$ has rank $2$ and each $V_i$ needs $2$ tight entries at $3$ hops ($X \to U_i \to V_i$),
     whereas flattening $\Phi_{\mathrm{len}}(U_i V_i)|_{C'_0}$ to $2$ hops yields $\ge 3$ distinct
     values and $3$ distinct kernel partitions of $C'_0$ across $i = 1, 2, 3$.

### Theorem 5: Minimal action-vs-word and local-vs-global collision witnesses (`computational-evidence`; Check 7)

Exhaustive length-ordered search on $Q_{3q+2}$ establishes the strict chain
`word equality` $\subsetneq$ `global Phi_len` $\subsetneq$ `local Phi_len|_{R_U}`:

| Alphabet | Collision kind | Minimal witness pair | Lengths | Separating cross-phase winner |
|---:|---|---|---:|---|
| $q = 2$ | Global $\Phi_{\mathrm{len}}(w_1) = \Phi_{\mathrm{len}}(w_2)$, $w_1 \ne w_2$ | `01001` vs `01101` | $5, 5$ | none (globally equal on all $Q_{3q+2}$) |
| $q = 2$ | Local-only on rank-5 $C'_0$ ($U = \mathtt{0}$) | `1001` vs `1101` | $4, 4$ | $U' = \mathtt{1}$ ($R_{U'} = C'_1 \not\subseteq C'_0$) |
| $q = 2$ | Local-only on rank-2 $\{I, (1,1)\}$ ($U = \mathtt{01}$) | `0001` vs `0101` | $4, 4$ | $U' = \mathtt{10}$ ($R_{U'} = \{I, (0,1)\} \not\subseteq \{I, (1,1)\}$) |
| $q = 3$ | Global $\Phi_{\mathrm{len}}(w_1) = \Phi_{\mathrm{len}}(w_2)$, $w_1 \ne w_2$ | `0102` vs `0112` | $4, 4$ | none (globally equal on all $Q_{3q+2}$) |
| $q = 3$ | Local-only on rank-5 $C'_0$ ($U = \mathtt{0}$) | `102` vs `112` | $3, 3$ | $U' = \mathtt{1}$ ($R_{U'} = C'_1 \not\subseteq C'_0$) |
| $q = 3$ | Local-only on rank-2 $\{I, (1,1)\}$ ($U = \mathtt{01}$) | `0002` vs `0012` | $4, 4$ | $U' = \mathtt{10}$ ($R_{U'} = \{I, (0,1)\} \not\subseteq \{I, (1,1)\}$) |

---

## Consequences

- **Constant-size child payloads for real RLE1 ($q = 256$):** Although $Q_{4q+1}$ has $1,025$ states
  and $Q_{3q+2}$ has $770$ states at $q = 256$, **every** nonempty shared-prefix winner $U \in A^+$
  reduces per-child action payloads from $O(q)$ to at most $5$ entries (rank 5), $2$ entries
  (rank 2), or $1$ scalar entry (rank 1) — globally prepend-safe across all $256$ bytes — and the
  entire reachable-exit poset has only $2,561$ (resp. $2,051$) domains out of $2^{1025}$ (resp.
  $2^{770}$) subsets.
- **Cross-phase sharing in length vs byte decoders:** In length-only decoding ($Q_{3q+2}$), the
  universal bridge $\{P, I\}$ lets phases ending in $d b^5$ share child payloads across all $256$
  final bytes; byte-output decoding ($Q_{4q+1}$) breaks this bridge because $(b, 4)$ retains $b$.
- **Exact boundary between decoder actions and grammar construction:** Global and phase-local
  action equalities collapse distinct words (`01001` vs `01101`, `1001` vs `1101`) that represent
  different byte strings and different future induction moves; conversely, equal words with equal
  band widths in right-end induction can still have different next parents (`0212-chatgpt.md`).
  Shared-prefix payload compression should therefore key child summaries on $(R_U, \Phi(V)|_{R_U})$
  within $\mathcal{R}(\mathcal{T})$, kept strictly separate from grammar-construction identities.
