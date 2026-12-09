# Composable Interval Summaries under Unknown Entering State: Streaming State, State-Change Monoid, and Weighted Length Summary

- **id:** `unknown-entry-interval-summaries`
- **kind:** `construction`
- **notation:** $(k, v)$-run-length escape transducer $T_{q, k, v}$ ($q \ge 2$, $k \ge 2$, $p := k + 1$); byte and length state sets $Q_{\mathrm{byte}}$ ($kq+1$) and $Q_{\mathrm{len}}$ ($(k-1)q+2$); interval state-change monoids $M_{\mathrm{byte}}(q, k) \subset Q_{\mathrm{byte}}^{Q_{\mathrm{byte}}}$ and $M_{\mathrm{len}}(q, k) \subset Q_{\mathrm{len}}^{Q_{\mathrm{len}}}$; weighted output-length interval summary homomorphism $\mathrm{nf} : A^+ \to M_{\mathrm{nf}}(q, k, v)$.
- **standing:** `checked` (`independently-proved` exact closed cardinalities, Green's-relation and idempotent structure of $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$, closed-form normal form and composition law of $M_{\mathrm{nf}}$, and the exact counter-rank dichotomy $r = 2$ iff $|\operatorname{im} v| \ge 2$ vs $r = 1$ with sharp spread $|m_0 - 1|$ iff $v \equiv m_0$; `computational-evidence` verified by exact algebraic BFS closure, exhaustive normal-form/split checks, and random associativity tests in `research/composition-and-summaries/unknown-entry-interval-summary/check.py`, Checks C2–C4; verified by independent second reader on 2026-12-09, correcting an arithmetic slip in the $q=256, k=4$ table value of $|M_{\mathrm{len}}|$ from $2{,}101{,}253$ to $2{,}103{,}301$).
- **statement:** Comparing the three exact finite-state representations of $T_{q, k, v}$ ($q \ge 2, k \ge 2$):
  1. **Minimal streaming state (known entering state):** $kq + 1$ byte states (when $|\operatorname{im} v| \ge 2$) and $(k-1)q + 2$ length states; does *not* compose across an interior cut whose entering state is unknown.
  2. **Interval state-change monoids (unknown entering state, exit state only):** Both $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$ are finite regular transformation monoids linked by a surjective non-injective projection $\pi : M_{\mathrm{byte}}(q, k) \twoheadrightarrow M_{\mathrm{len}}(q, k)$ with exact closed cardinalities
     $$|M_{\mathrm{byte}}(q, k)| = 2k(k+1)q^2 + (4k + 3)q + 2, \qquad |M_{\mathrm{len}}(q, k)| = 2k^2 q^2 + 6kq + 5,$$
     exactly $q + 3$ regular $\mathcal{J}$-classes ($= \mathcal{D}$-classes), and exact total idempotent counts $2q^2 + (3k+1)q + 2$ and $q^2 + 3kq + 4$ respectively. Exit state and output length are mutually independent: neither determines the other up to a global constant.
  3. **Weighted output-length interval summary (unknown entering state, exit state and length):** Every nonempty interval word $w \in A^+$ has an exact associative normal form $\mathrm{nf}(w)$ carrying a finite tag plus integer counters, composing in $O(1)$ evaluations. The minimum integer counter rank $r$ obeys an exact dichotomy:
     - If $|\operatorname{im} v| \ge 2$: **$r = 2$** counters $(N, D) \in \mathbb{Z}^2$ are both sufficient and necessary (even among words with a fixed first letter and a single common valid exit state).
     - If $|\operatorname{im} v| = 1$ ($v \equiv m_0$): **$r = 1$** counter suffices, because the hypothetical length spread is uniformly bounded by $|W(s, w) - W(t, w)| \le |m_0 - 1|$ for all $w \in A^*$ and $s, t \in Q_{\mathrm{byte}}$.
- **hypotheses:** $q = |A| \ge 2$, $k \ge 2$, $v : A \to \mathbb{Z}_{\ge 0}$.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`): initial bounded-length state-map counts (154 for $q=2, L\le 12$; 215 for $q=3, L\le 8$, unclosed) and mutual-independence witnesses (`010` vs `0010`, `c^n`).
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`, §§1–3): two-track normal form `(b, m mod 5, A, B; N, D)`, constant-time composition, and rank-2 witness family for $k = 4$.
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/selector_and_alternation_check.py`) and newer journal entries `lmmx/mibz2@a3c01c1c86d5aff964481e08572773cda3fac3ca` (`weighted_selector_check.py`, 15:15Z) and `lmmx/mibz2@06020bcae7c32400c2308e92e377e575792c9062` (`twinning_holonomy_check.py`, 15:38Z): checked for selector update monoid ($\mathbb{Z}_2$ plus two constants) and periodic-context holonomy; all results below are stated and verified independently.
- **dependencies:** `run-length-escape-transducer`, `unbounded-hypothetical-output-difference`.

---

## 1. Side-by-side comparison on $T_{q, k, v}$ (with worked $q = 2, 3$, $k = 4$ table)

| Representation | Enters with | Preserves | Size / algebraic form (general $q, k \ge 2$) | $q=2, k=4$ | $q=3, k=4$ | $q=256, k=4$ |
|---|---|---|---|---|---|---|
| Minimal streaming byte transducer | known state | bytes + validity | $kq + 1$ states ($|\operatorname{im} v| \ge 2$) | $9$ | $13$ | $1{,}025$ |
| Minimal streaming length transducer | known state | length + validity | $(k-1)q + 2$ states | $8$ | $11$ | $770$ |
| Byte state-change monoid $M_{\mathrm{byte}}(q, k)$ | unknown state | exit byte state $\delta_{\mathrm{byte}}(\cdot, w)$ | $2k(k+1)q^2 + (4k+3)q + 2$ maps | $200$ (diam. $18$) | $419$ (diam. $14$) | $2{,}626{,}306$ |
| Length state-change monoid $M_{\mathrm{len}}(q, k)$ | unknown state | exit length state $\delta_{\mathrm{len}}(\cdot, w)$ | $2k^2 q^2 + 6kq + 5$ maps | $181$ (diam. $17$) | $365$ (diam. $14$) | $2{,}103{,}301$ |
| Weighted output-length summary $M_{\mathrm{nf}}(q, k, v)$ | unknown state | exit state + exact emitted length | finite tag + $\mathbb{Z}^2$ if $|\operatorname{im} v| \ge 2$; finite tag + $\mathbb{Z}^1$ if $|\operatorname{im} v| = 1$ | tag + $\mathbb{Z}^2$ | tag + $\mathbb{Z}^2$ | tag + $\mathbb{Z}^2$ |

*(Why the founding pilot's bounded-length counts of `154` at $q=2, L\le 12$ and `215` at $q=3, L\le 8$ were unclosed: exact BFS closure shows the generator diameter of $M_{\mathrm{byte}}(2, 4)$ is $18$ and that of $M_{\mathrm{byte}}(3, 4)$ is $14$.)*

### Mutual independence of exit state and emitted length
On the worked binary example ($q = 2, k = 4, v(0) = 0, v(1) = 1$):
- **State does not determine length (even up to an additive constant):** The words `010` and `0010` induce the *same* constant state map $s \mapsto (0, 1)$ for all $9$ entering states in $Q_{\mathrm{byte}}$, yet their emitted length differences $W(s, \mathtt{0010}) - W(s, \mathtt{010})$ are `0` from $s = (0, 3)$ and `1` from the other $8$ entering states.
- **Length does not determine state:** For every $n \ge 1$, the constant word `1^n` emits length $n$ from *every* entering state (since $v(1) = 1$), yet its state map has image size $5$ (all five phases $\bot, (1,1), (1,2), (1,3), P(1)$), never synchronising.

---

## 2. Exact structure and Green's relations of $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$ (`independently-proved`)

Write $p := k + 1$. Give $\bot$ phase $0$ and $(c, j)$ phase $j \in \{1, \dots, k\}$ on letter $c$'s $p$-cycle. For any nonempty word $w$ starting with letter $b$, every entering state $s \in Q_{\mathrm{byte}}$ falls into one of $p$ entering cases relative to $b$:
- case $0$: $\bot$ or $(c, j)$ with $c \ne b$ and $1 \le j < k$;
- case $j$ ($1 \le j \le k-1$): $(b, j)$;
- case $k$: any pending state $P(c)$ ($c \in A$).

### Two-track invariant
Write $w = b^m$ (a single run) or $w = b^m d u$ with $d \ne b$ (a break word).
1. **Single run ($w = b^m$):** Case $i$ exits at phase $(i + m) \bmod p$ of $b$, so $\delta(\cdot, b^m)$ has rank $p$. Because $k \ge 2$, the $p$ residues $m \bmod p$ for each $b \in A$ produce $(k+1)q$ distinct maps, with $b^p$ idempotent ($b^p$ fixes $\{\bot, (b, 1), \dots, P(b)\}$ and maps every $(c, j)$ with $c \ne b, j < k$ to $\bot$, and $P(c) \mapsto P(b)$).
2. **Break ($w = b^m d u$, $d \ne b$):** After $b^m$, exactly one entering case reaches phase $k$, namely $i^* = (k - m) \bmod p$. Reading $d$ sends case $i^*$ to $\bot$ (track $B$, phase $0$) and every other case to $(d, 1)$ (track $A$, phase $1$). By induction on $|u|$, the pair $(A, B)$ always remains either **equal** (merged: a constant map of rank $1$) or **adjacent** on a single letter's $p$-cycle (rank $2$): reading the pair's own letter advances both phases by $+1 \bmod p$; reading any different letter $e$ merges them to $(e, 1)$ unless one track was at phase $k$, in which case it goes to $\bot$ and the other to $(e, 1)$, staying adjacent (possibly swapping roles).

### Counting the elements and proving exact reachability
For a rank-2 break map, the partition of $Q_{\mathrm{byte}}$ into $\{e^*, Q_{\mathrm{byte}} \setminus e^*\}$ (where $e^*$ is the exceptional set of states in case $i^*$) depends on $(b, r)$ ($r = m \bmod p$) as follows:
- $r = 0$ ($i^* = k$): $e^* = \{P(c) : c \in A\}$ ($1$ class, independent of $b$).
- $1 \le r \le k-1$ ($i^* = k - r$): $e^* = \{(b, k - r)\}$ ($(k-1)q$ classes).
- $r = k$ ($i^* = 0$): $e^* = \{\bot\} \cup \{(c, j) : c \ne b, 1 \le j < k\}$ ($q$ classes).

Hence there are exactly $1 + (k-1)q + q = kq + 1$ distinct exceptional kernel classes $e^*$. In $Q_{\mathrm{byte}}$, each letter $e \in A$ has $p = k + 1$ unordered adjacent pairs on its $p$-cycle (all disjoint across distinct letters because $k \ge 2$ keeps $(e, 1)$ and $P(e)$ letter-tagged), giving $2(k+1)q$ ordered adjacent pairs $(A, B)$. In $Q_{\mathrm{len}}$, the $q$ pairs $\{\bot, P(e)\}$ collapse to the single pair $\{\bot, P\}$, leaving $kq + 1$ unordered adjacent pairs and $2kq + 2$ ordered adjacent pairs.

**Constructive reachability of all elements ($q \ge 2, k \ge 2$):**
- *All constant maps (rank $1$):* For $d \ne b$, the word $b d b$ sends both tracks $(d, 1)$ and $\bot$ to $(b, 1)$ (since $k \ge 2$ ensures $(d, 1)$ is not at phase $k$). From constant $(b, 1)$, reading $b^{k-1} d$ gives constant $\bot$, and appending $e^j$ ($1 \le j \le k$) gives every constant map $(e, j)$.
- *All rank-2 maps:* Choose $e^*$ by starting with $b^r d$ ($r \in \{1, \dots, k+1\}$, $d \ne b$), which realises $(e^*; (d, 1), \bot)$. From any ordered pair $((x, 1), \bot)$:
  - appending $x^s$ ($0 \le s \le k$) visits all $k+1$ positively oriented adjacent pairs of $x$;
  - appending $x^{k-1} y$ ($y \ne x$) switches to $(\bot, (y, 1))$ (with role swap);
  - appending $x^k y$ ($y \ne x$) switches to $((y, 1), \bot)$ (without role swap);
  - choosing any $y \ne x$ (since $q \ge 2$), appending $x^{k-1} y \cdot y^k x$ swaps roles on $x$ itself to $(\bot, (x, 1))$, whence $x^s$ visits all $k+1$ negatively oriented adjacent pairs of $x$.

Thus every pair $(e^*; (A, B))$ is realised! Summing identity + single runs + constant maps + rank-2 maps gives:
$$|M_{\mathrm{byte}}(q, k)| = 1 + (k+1)q + (kq+1) + (kq+1)\cdot 2(k+1)q = 2k(k+1)q^2 + (4k+3)q + 2,$$
$$|M_{\mathrm{len}}(q, k)| = 1 + (k+1)q + \bigl((k-1)q+2\bigr) + (kq+1)\cdot (2kq+2) = 2k^2 q^2 + 6kq + 5.$$

### Complete Green's-relation decomposition (for all $q \ge 2, k \ge 2$)
Because $M_{\mathrm{byte}}$ and $M_{\mathrm{len}}$ are finite, $\mathcal{D} = \mathcal{J}$. Every $\mathcal{J}$-class is **regular** (and coincides with its rank strata except that the $q$ single-run cycles are mutually incomparable because any letter change drops rank to $\le 2$):

| $\mathcal{J}$-class | Rank | Shape ($\mathcal{R} \times \mathcal{L}$) in $M_{\mathrm{byte}}$ | Shape ($\mathcal{R} \times \mathcal{L}$) in $M_{\mathrm{len}}$ | $|\mathcal{H}|$ (group $\mathcal{H}$) | Idempotents in $M_{\mathrm{byte}}$ / $M_{\mathrm{len}}$ |
|---|---|---|---|---|---|
| Identity $\{1\}$ | $|Q|$ | $1 \times 1$ | $1 \times 1$ | $1$ ($1$) | $1$ / $1$ |
| $q$ single-run classes $\{b^m\}$ | $k+1$ | $1 \times 1$ each | $1 \times 1$ each | $k+1$ ($\mathbb{Z}_{k+1}$) | $q$ / $q$ |
| Non-synchronised breaks | $2$ | $(kq+1) \times (k+1)q$ | $(kq+1) \times (kq+1)$ | $2$ ($\mathbb{Z}_2$) | $2q(q+k)$ / $q^2 + 2kq + 1$ |
| Minimal ideal (constant maps) | $1$ | $1 \times (kq+1)$ | $1 \times ((k-1)q+2)$ | $1$ ($1$) | $kq+1$ / $(k-1)q + 2$ |

*Idempotent count in the rank-2 $\mathcal{J}$-class:* A rank-2 map with kernel $\{e^*, Q \setminus e^*\}$ and image $\{A, B\}$ belongs to a group $\mathcal{H}$-class ($\cong \mathbb{Z}_2$, containing $1$ idempotent) iff $|\{A, B\} \cap e^*| = 1$ (otherwise both $A, B$ lie on the same side of the kernel and $f^2$ drops to rank $1$, corresponding to the two-element constant ideal in the selector monoid $\mathbb{Z}_2 \cup \{c_0, c_1\}$). Counting pairs $(e^*, \{A, B\})$ with $|\{A, B\} \cap e^*| = 1$ over the three types of $e^*$ gives:
- In $M_{\mathrm{byte}}$: $2q + 2(k-1)q + q \cdot 2q = 2q(q+k)$, total idempotents $2q^2 + (3k+1)q + 2$.
- In $M_{\mathrm{len}}$: $(q+1) + 2(k-1)q + q(q+1) = q^2 + 2kq + 1$, total idempotents $q^2 + 3kq + 4$.

The projection $\pi : Q_{\mathrm{byte}} \to Q_{\mathrm{len}}$ induces a surjective monoid homomorphism $M_{\mathrm{byte}}(q, k) \twoheadrightarrow M_{\mathrm{len}}(q, k)$ that is non-injective for every $q \ge 2$ (collapsing the $q$ constant maps $s \mapsto P(c)$ to $s \mapsto P$ and collapsing the $q$ unordered pairs $\{\bot, P(c)\}$ to $\{\bot, P\}$).

---

## 3. Weighted output-length interval summary $M_{\mathrm{nf}}(q, k, v)$ and counter-rank dichotomy (`independently-proved`)

### Normal form and constant-time composition
For a nonempty word $w \in A^+$, define $\mathrm{nf}(w)$ as:
- **Single run** $w = b^m$: $\mathrm{nf}(w) = (\mathrm{run}, b, m \bmod p, m)$, encoding for case $i \in \{0, \dots, k\}$:
  $$\mathrm{exit}_i = (b, (i + m) \bmod p), \qquad L_i = m + (v(b) - 1)\left\lfloor \frac{m + i}{p} \right\rfloor.$$
  *(Here phase $0$ denotes $\bot$. Because $k + v(b) > 0$, $m$ can equivalently be replaced by the single base length $N = L_0(b^m)$ together with $m \bmod p$.)*
- **Break word** $w = b^m d u$ ($d \ne b$): let $(A, l_A)$ and $(B, l_B)$ be the exit state and emitted length of running $u$ from $(d, 1)$ and $\bot$ respectively. Set
  $$N := m + (v(b) - 1)\lfloor m/p \rfloor + 1 + l_A, \qquad D := (v(d) - 1) + l_B - l_A.$$
  Then $\mathrm{nf}(w) = (\mathrm{break}, b, r, A, B; N, D)$ (with $r = m \bmod p$) reproduces all $p$ entering cases exactly via $i^* = (k - r) \bmod p$:
  $$\mathrm{exit}_i = \begin{cases} B & i = i^*, \\ A & i \ne i^*, \end{cases} \qquad L_i = N + (v(b) - 1)\mathbf{1}[r + i \ge p] + D \cdot \mathbf{1}[i = i^*].$$

**Associative composition ($\mathrm{nf}(w_1 w_2) = \mathrm{nf}(w_1) \cdot \mathrm{nf}(w_2)$ in $O(1)$ evaluations):**
1. $(\mathrm{run}, b_1, r_1, m_1) \cdot (\mathrm{run}, b_2, r_2, m_2)$: if $b_1 = b_2$, return $(\mathrm{run}, b_1, (m_1+m_2)\bmod p, m_1+m_2)$; if $b_1 \ne b_2$, evaluate $\mathrm{nf}_2$ at $\bot$ to get $(A, l_A)$ and at $P(b_1)$ to get $(B, l_B)$, returning $(\mathrm{break}, b_1, r_1, A, B; m_1 + (v(b_1)-1)\lfloor m_1/p \rfloor + l_A, l_B - l_A)$.
2. $(\mathrm{run}, b_1, r_1, m_1) \cdot (\mathrm{break}, b_2, r_2, A_2, B_2; N_2, D_2)$: if $b_1 = b_2$, extend the head run with carry: $r = (r_1 + r_2) \bmod p$, $N = N_2 + m_1 + (v(b_1) - 1)(\lfloor m_1/p \rfloor + \mathbf{1}[r_1 + r_2 \ge p])$, returning $(\mathrm{break}, b_1, r, A_2, B_2; N, D_2)$; if $b_1 \ne b_2$, use the same cross-letter break evaluation at $\bot$ and $P(b_1)$ as above.
3. $(\mathrm{break}, b_1, r_1, A_1, B_1; N_1, D_1) \cdot \mathrm{nf}_2$: evaluate $\mathrm{nf}_2$ at $A_1 \mapsto (A', l_A)$ and at $B_1 \mapsto (B', l_B)$, returning $(\mathrm{break}, b_1, r_1, A', B'; N_1 + l_A, D_1 + l_B - l_A)$.

### Theorem (Exact counter-rank dichotomy for $T_{q, k, v}$)
Let $q \ge 2$, $k \ge 2$, $v : A \to \mathbb{Z}_{\ge 0}$.
1. **Case $|\operatorname{im} v| \ge 2$ (rank $r = 2$ necessary and sufficient):** Pick $b, d \in A$ with $v(b) \ne v(d)$. Consider the two-parameter family
   $$w(x, y) := b d \bigl(d^{k-1} b^k d\bigr)^x \bigl(d^{k+1}\bigr)^y \qquad (x, y \in \mathbb{Z}_{\ge 0}),$$
   and its merged-exit extension $w_{\mathrm{merged}}(x, y) := w(x, y) b$. For every $x, y \ge 0$, every $w(x, y)$ starts with $b$ and has the identical exit-state tuple (case $i^* = k - 1$ exits at $\bot$, all others at $(d, 1)$), while every $w_{\mathrm{merged}}(x, y)$ exits in the **single common valid state** $(b, 1)$ for all $k + 1$ entering cases. In both families the $(k+1)$-entry length vector is strictly affine:
   $$L(x, y) = L_0 + x W_1 + y W_2,$$
   where $W_1 = (2k - 1 + v(b))\mathbf{1} + (v(d) - v(b)) e_{k-1}$ and $W_2 = (k + v(d))\mathbf{1}$. Since $k + v(d) \ge 2 > 0$ and $v(d) - v(b) \ne 0$, the vectors $W_1, W_2 \in \mathbb{Z}^{k+1}$ are linearly independent. On $0 \le x, y \le K$, the $(K+1)^2$ distinct length vectors form a rank-2 lattice grid; any one-counter affine encoding $L = c_{\mathrm{tag}} + n v_{\mathrm{tag}}$ covers at most $K + 1$ points of this grid per tag, forcing $\ge K + 1$ tags for every $K$. Hence no finite-tag + 1-counter exact summary exists, even conditioned on a single merged valid exit state.
2. **Case $|\operatorname{im} v| = 1$ ($v \equiv m_0$, rank $r = 1$ suffices with exact bound $|m_0 - 1|$):** Let $c_A, c_B$ be the counting-exit counts taken by tracks $A$ and $B$ on $d u$ in a break word $w = b^m d u$ (initially $c_A = 0, c_B = 1$, so $\Delta c := c_B - c_A = 1$). Maintaining the adjacent-phase invariant along $u$:
   - While track $A$ leads by $+1 \bmod p$: $\Delta c = 1$ on $((e, j), (e, j-1))$ ($1 \le j \le k$), drops to $0$ when $A$ wraps $(e, k) \to \bot$, returns to $1$ if $B$ follows on $e$, and stays $0$ with roles swapped to $(\bot, (f, 1))$ if a break $f \ne e$ hits $((e, k), (e, k-1))$.
   - Symmetrically, while track $B$ leads by $+1 \bmod p$: $\Delta c = 0$ on $((e, j-1), (e, j))$ ($1 \le j \le k$), rises to $1$ when $B$ wraps $(e, k) \to \bot$, and returns to $1$ with roles swapped to $((f, 1), \bot)$ on a break $f \ne e$ at $((e, k-1), (e, k))$.
   - Upon merging, $\Delta c$ freezes at $0$ or $1$.
   Thus $\Delta c \in \{0, 1\}$ unconditionally. Because $r + i^* \le k < p$ for every $r \in \{0, \dots, k\}$, the indicator $\mathbf{1}[r + i^* \ge p] = 0$, so every case $i \in \{0, \dots, k\}$ has counting-exit excess $\eta_i := \mathbf{1}[r + i \ge p] + \Delta c \cdot \mathbf{1}[i = i^*] \in \{0, 1\}$. Therefore $L_i(w) = |w| + (m_0 - 1)(\text{base} + \eta_i)$ satisfies
   $$\bigl|L_i(w) - L_j(w)\bigr| \le |m_0 - 1| \qquad \text{for all } w \in A^*, \; i, j \in \{0, \dots, k\}$$
   (and the same holds for single runs $b^m$ since $\lfloor (m+i)/p \rfloor$ takes at most two consecutive values). Equality $|m_0 - 1|$ is achieved with common valid exit $(1, 1)$ by $w = 01$ from entering states $P$ vs $\bot$ (lengths $m_0 + 1$ vs $2$). Consequently, $D \in \{0, m_0 - 1\}$ lies in a finite set of size $\le 2$ and can be folded into the finite tag, collapsing the exact summary to **finite tag + 1 counter** $N$.

---

## 4. Verification summary (`computational-evidence`)

Checked in `research/composition-and-summaries/unknown-entry-interval-summary/check.py` (Checks C2–C4, `report.txt`):
- Exact BFS closure of $M_{\mathrm{byte}}(q, k)$ and $M_{\mathrm{len}}(q, k)$ across 10 pairs $(q, k)$ confirms both closed-form cardinality polynomials, surjective homomorphism $\pi$, all $q+3$ Green's $\mathcal{J}$-classes, and exact total and rank-2 idempotent counts.
- Exhaustive normal-form and split composition verified on 4 parameter sets (1,022–1,092 words and 1,284–4,923 splits each) plus 10,000 random associativity triples over $q = 8, k = 4$ with random $v(c) \in \{0, \dots, 255\}$.
- Rank-2 witness family (both unmerged and merged valid exit $(b, 1)$) verified for $k \in \{2, 3, 4, 5\}$; constant-$v$ exact bound $B^* = |m_0 - 1|$ verified across 8 triples $(q, k, m_0)$ in all three exit regimes.
