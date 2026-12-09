# Green's relations of the threshold run-length summary monoids

- **id:** `rle1-summary-monoid-greens-relations`
- **kind:** `law`
- **notation:** As in `threshold-rle-summary-monoid`: $q \ge 2$, $L \ge 2$, $A = \{0, \dots, q-1\}$, literal finite tag monoid $T_{q,L}$, byte state-transition monoid $M^{\mathrm{state}}_{q,L}$, length/validity transition monoid $M^{\mathrm{len}}_{q,L}$, and weighted two-counter monoid $\widehat{M}_{q,L}$. Green's equivalences $\mathcal{R}, \mathcal{L}, \mathcal{H}, \mathcal{D}, \mathcal{J}$ and idempotent set $E(M)$. Cyclic group of order $n$ is denoted $C_n$; the 4-element full transformation monoid on $\{0, 1\}$ is $T_2 = \mathbb{Z}_2 \cup \{c_0, c_1\}$.
- **standing:** `independently-proved` (all closed-form cardinalities, Green's decompositions, idempotent counts, maximal subgroups, $\mathcal{J}$-order, constructive reachability, Cayley diameters, and $\mathcal{J}$-triviality of $\widehat{M}_{q,L}$ proved for all $q \ge 2, L \ge 2$); `computational-evidence` (full Green's decomposition directly from BFS multiplication tables verified with 0 failures across all 9 pairs $(q, L) \in \{2, 3, 4\}^2$ by `check_rle1_monoid.py`).
- **statement:**
  1. For every $q \ge 2$ and $L \ge 2$, each of the three finite monoids $T_{q,L}$, $M^{\mathrm{state}}_{q,L}$, and $M^{\mathrm{len}}_{q,L}$ is **completely regular** (every $\mathcal{D}$-class is regular, $\mathcal{D} = \mathcal{J}$) with **exact height-4 $\mathcal{J}$-poset** consisting of $q + 3$ $\mathcal{D}$-classes: the trivial group $\{1\}$ at the top, $q$ incomparable cyclic groups $C_{L+1}$ (single-letter runs) below $\{1\}$, a single rank-2 regular $\mathcal{D}$-class $D_2$ with maximal subgroup $C_2$ below all $q$ single-letter groups, and a band minimal ideal $K$ at the bottom (rectangular band in $T_{q,L}$; right-zero band in $M^{\mathrm{state}}_{q,L}$ and $M^{\mathrm{len}}_{q,L}$).
  2. Every formal tag in $T_{q,L}$ is realised by a word in $A^*$, with exact Cayley diameter $4L + 3$ for $q = 2$ and $3L + 3$ for $q \ge 3$ (resolving the bounded-horizon discrepancy between 154 state maps, 228 break tags, and 301 literal tags at $q = 2, L = 4$).
  3. On the rank-2 layer $D_2$, both the Rees sandwich matrix and the left/right action on the two active tracks are governed by the 4-element full transformation monoid $T_2 = \mathbb{Z}_2 \cup \{c_0, c_1\}$; an $\mathcal{H}$-cell is a group iff the head bipartition cuts the unordered exit edge.
  4. In sharp contrast, every counter- or word-carrying monoid ($\widehat{M}_{q,L}$, $E_{q,L}$, $M^{\mathrm{syn,len}}_{q,L}$, $M^{\mathrm{syn,word}}_{q,L}$) is **$\mathcal{J}$-trivial** ($\mathcal{J} = \mathcal{D} = \mathcal{R} = \mathcal{L} = \mathcal{H} = {=}$, with $1$ as the unique idempotent).
- **hypotheses:** $q \ge 2$ and $L \ge 2$.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`, 154 state maps for $q=2, \le 12$ and 215 for $q=3, \le 8$).
  - `mibz2-cut-cocycle` (`lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md` §1, tag upper bound and 228 / 354 observed break tags).
  - `mibz2-p1-p3` (`lmmx/mibz2` commit `6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/selector_and_alternation_check.py`, $\mathbb{Z}_2 \cup \{c_0, c_1\}$ selector monoid).
  - `lmmx/mibz2` commit `359249af85b8947b2a70a04a8d3347087455234a` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z, $70q^2 + 10q + 1$ and $4q^2 + 6q$ stated at $L = 4$; independently proved and generalised here to all $(q, L)$ alongside $M^{\mathrm{state}}_{q,L}$ and $M^{\mathrm{len}}_{q,L}$).
- **dependencies:** `threshold-rle-summary-monoid`.

---

## 1. Closed-form Green's-relation table for all $q \ge 2, L \ge 2$

In all three finite monoids, $\mathcal{J} = \mathcal{D}$ (as in every finite monoid), and the $\mathcal{J}$-poset has $q + 3$ classes in 4 levels:
$$\{1\} \;>\; C_{L+1}^{(0)}, \dots, C_{L+1}^{(q-1)} \;>\; D_2 \;>\; K.$$

| Monoid | $\mathcal{D}$-class | $|\mathcal{R}|$ | $|\mathcal{L}|$ | $|\mathcal{H}|$ (group) | Class size | Idempotents (group $\mathcal{H}$-cells) |
|---|---|---:|---:|---:|---:|---:|
| **$T_{q,L}$** | $\{1\}$ | $1$ | $1$ | $1$ ($1$) | $1$ | $1$ |
| | $C_{L+1}^{(b)}$ ($\times q$) | $1$ | $1$ | $L+1$ ($C_{L+1}$) | $L+1$ | $1$ (each) |
| | $D_2$ | $q(L+1)$ | $q(L+1)$ | $2$ ($C_2$) | $2q^2(L+1)^2$ | $4q^2 + 2(L-1)q$ |
| | $K$ (rect. band) | $q(L+1)$ | $Lq+1$ | $1$ ($1$) | $q(L+1)(Lq+1)$ | $q(L+1)(Lq+1)$ |
| **$M^{\mathrm{state}}_{q,L}$** | $\{1\}$ | $1$ | $1$ | $1$ ($1$) | $1$ | $1$ |
| | $C_{L+1}^{(b)}$ ($\times q$) | $1$ | $1$ | $L+1$ ($C_{L+1}$) | $L+1$ | $1$ (each) |
| | $D_2$ | $qL+1$ | $q(L+1)$ | $2$ ($C_2$) | $2q(L+1)(qL+1)$ | $2q^2 + 2Lq$ |
| | $K$ (right-zero) | $1$ | $Lq+1$ | $1$ ($1$) | $Lq+1$ | $Lq+1$ |
| **$M^{\mathrm{len}}_{q,L}$** | $\{1\}$ | $1$ | $1$ | $1$ ($1$) | $1$ | $1$ |
| | $C_{L+1}^{(b)}$ ($\times q$) | $1$ | $1$ | $L+1$ ($C_{L+1}$) | $L+1$ | $1$ (each) |
| | $D_2$ | $qL+1$ | $qL+1$ | $2$ ($C_2$) | $2(qL+1)^2$ | $q^2 + 2Lq + 1$ |
| | $K$ (right-zero) | $1$ | $(L-1)q+2$ | $1$ ($1$) | $(L-1)q+2$ | $(L-1)q+2$ |

**Total cardinalities and idempotent counts:**
$$\begin{aligned}
|T_{q,L}| &= (3L + 2)(L + 1)q^2 + 2(L + 1)q + 1, & |E(T_{q,L})| &= (L^2 + L + 4)q^2 + 3Lq + 1, \\
|M^{\mathrm{state}}_{q,L}| &= 2L(L + 1)q^2 + (4L + 3)q + 2, & |E(M^{\mathrm{state}}_{q,L})| &= 2q^2 + (3L + 1)q + 2, \\
|M^{\mathrm{len}}_{q,L}| &= 2L^2 q^2 + 6Lq + 5, & |E(M^{\mathrm{len}}_{q,L})| &= q^2 + 3Lq + 4.
\end{aligned}$$

**Consequence (non-aperiodicity).** Because every one of the three finite monoids contains both $C_{L+1}$ ($L+1 \ge 3$) and $C_2$ maximal subgroups, none is aperiodic (star-free); in particular, none is $\mathcal{R}$-trivial or $\mathcal{H}$-trivial.

---

## 2. Proof of reachability, Green's decomposition, and idempotent counts

### Step 1: Every formal tag in $T_{q,L}$ is realised by a word in $A^*$

Fix $b \in A$ and $r \in \{0, 1, \dots, L\}$, and let $m \in \{1, \dots, L+1\}$ satisfy $m \equiv r \pmod{L+1}$ ($m = L + 1$ if $r = 0$, else $m = r$).

1. **Single-run tags:** $b^m$ realises $(\mathrm{run}, b, r)$.
2. **Rank-1 (synchronised) break tags:** Pick $d \in A \setminus \{b\}$ (exists as $q \ge 2$). The word $b^m d$ sends entering cases $i \ne i^*$ to $(d, 1)$ and case $i^*$ to $I$. Appending $b$ merges both tracks to $(b, 1)$, realising $(\mathrm{brk}, b, r, (b, 1), (b, 1))$. Every state $s \in Q^{\mathrm{word}}_{q,L}$ is reachable from $(b, 1)$ by a word $v_s$ of length $\le L$ ($b^{k-1}$ for $(b, k)$, $b^L$ for $I$, $e^k$ for $(e, k)$ with $e \ne b$). Hence $b^m d b v_s$ realises $(\mathrm{brk}, b, r, s, s)$.
3. **Rank-2 break tags:** Starting from $b^m d$ with track pair $((d, 1), I)$:
   - Appending $d^k$ ($0 \le k \le L$) rotates both tracks simultaneously around $d$'s $(L+1)$-cycle, realising all $L + 1$ forward-oriented adjacent pairs on $d$'s cycle. In particular, $k = L - 1$ reaches $(P(d), (d, L-1))$ and $k = L$ reaches $(I, P(d))$.
   - For any letter $e \ne d$: from $(I, P(d))$, appending $e$ gives $((e, 1), I)$ (forward orientation on $e$'s cycle); from $(P(d), (d, L-1))$, appending $e$ gives $(I, (e, 1))$ (reversed orientation on $e$'s cycle). Appending $e^k$ ($0 \le k \le L$) then reaches all $2(L+1)$ ordered adjacent pairs on $e$'s cycle.
   - To reach the reversed orientation $(I, (d, 1))$ on $d$'s own cycle: if $q \ge 3$, choose the initial break letter $d' \in A \setminus \{b, d\}$ and apply the previous bullet with $e = d$; if $q = 2$, bounce once through $b$ via $d^{L-1} b$ (reaching $(I, (b, 1))$), advance by $b^L$ to $(P(b), I)$, and append $d$ to reach $(I, (d, 1))$, then rotate by $d^k$ ($0 \le k \le L$).

Since $L \ge 2$, the $q(L+1)$ undirected edges of the bouquet of $q$ cycles of length $L + 1$ are pairwise distinct (only $I$ is shared between cycles, never an edge, and $(e, 1) \ne (e, L)$ for $L \ge 2$). Counting gives $1 + q(L+1) + 2q^2(L+1)^2 + q(L+1)(Lq+1) = (3L+2)(L+1)q^2 + 2(L+1)q + 1$.

**Cayley diameters.** Tracing the worst-case head $m = L + 1$ ($r = 0$) and worst-case reversed/rotated edge in the construction above gives the exact diameters:
- For $T_{q,L}$: $4L + 3$ when $q = 2$ (witnessed by $0^{L+1} 1^L 0^{L+1} 1^{L+1}$ realising $(\mathrm{brk}, 0, 0, P(1), I)$), and $3L + 3$ when $q \ge 3$ (witnessed by $0^{L+1} 1^{L+1} 0^{L+1}$ realising $(\mathrm{brk}, 0, 0, I, P(0))$).
- For $M^{\mathrm{state}}_{q,L}$: $4L + 2$ when $q = 2$ and $3L + 2$ when $q \ge 3$ (forgetting $b$ at $r = 0$ removes the $m = L + 1$ worst case; $m = L$ remains worst).
- For $M^{\mathrm{len}}_{q,L}$: $4L + 1$ when $q = 2$ (merging $\{P(1), I\} = \{P(0), I\} = \{P, I\}$ saves one final step) and $3L + 2$ when $q \ge 3$.

### Step 2: Green's classes and Rees sandwich-matrix idempotents

1. **Top and single-run layers.** No nonempty word acts as the identity (every letter $a$ maps $(a, 1) \to (a, 2)$ or $P(a) \to I$), so $\{1\}$ is a singleton $\mathcal{D}$-class. For each $b \in A$, the powers $\{(\mathrm{run}, b, r) : r \in \mathbb{Z}_{L+1}\}$ form a cyclic group $C_{L+1}$ of rank $L + 1$ with idempotent $(\mathrm{run}, b, 0)$ (image $\{I, (b, 1), \dots, (b, L)\}$). Multiplying a run of $b$ by any element involving a letter $d \ne b$ drops the rank to $\le 2$, so the $q$ single-run groups are $\mathcal{J}$-incomparable.
2. **Minimal ideal $K$.** In $T_{q,L}$, multiplying two synchronised tags gives $(\mathrm{brk}, b_1, r_1, s_1, s_1) \cdot (\mathrm{brk}, b_2, r_2, s_2, s_2) = (\mathrm{brk}, b_1, r_1, s_2, s_2)$, which is the exact multiplication law of the $q(L+1) \times (Lq+1)$ rectangular band; every element is idempotent. In $M^{\mathrm{state}}_{q,L}$ and $M^{\mathrm{len}}_{q,L}$, synchronised maps are constant maps $s \mapsto t$, forming right-zero bands of sizes $Lq + 1$ and $(L-1)q + 2$.
3. **Rank-2 layer $D_2$ in $T_{q,L}$.**
   - Right multiplication by any $y$ preserves $(b, r)$, and by Step 1 every rank-2 tag $(\mathrm{brk}, b, r, A', B')$ is reachable from $(\mathrm{brk}, b, r, A, B)$ by right multiplication (first rotate/switch $(A, B)$ to $((d, 1), I)$ or $(I, (d, 1))$ and then to $(A', B')$). Hence the $\mathcal{R}$-classes of $D_2(T_{q,L})$ are indexed by $(b, r) \in A \times \mathbb{Z}_{L+1}$ ($q(L+1)$ classes).
   - Left multiplication by a single run $(\mathrm{run}, b', r')$ shifts or replaces the head $(b, r)$, and for any unordered adjacent edge $\lambda = \{A, B\}$ on some cycle, the track pair of $x \cdot (\mathrm{brk}, b, r, A, B)$ either merges (dropping into $K$) or stays on the same unordered edge $\{A, B\}$ (preserving or swapping orientation). Every head $(b', r')$ can reach $\{A, B\}$ in either orientation by left multiplication (e.g. prepending $b'^{m'} d$ with appropriate phase so $(I, P(b'))$ hits the cut of $(b, r)$). Thus the $\mathcal{L}$-classes of $D_2(T_{q,L})$ are indexed by the $q(L+1)$ unordered edges $\lambda = \{A, B\}$, and each $\mathcal{H}$-class consists of the $2$ orientations $\{(A, B), (B, A)\}$.
   - **Rees sandwich criterion for group $\mathcal{H}$-cells.** Fix an $\mathcal{H}$-cell $H = ((b, r), \{A, B\})$ with distinguished entering class $i^* = (L - r) \bmod (L+1)$, and let $x = (\mathrm{brk}, b, r, A, B) \in H$. Then $x^2 = (\mathrm{brk}, b, r, \delta_x(A), \delta_x(B))$ remains in $H$ (so $H \cong C_2$ contains a unique idempotent) if and only if $\delta_x(A) \ne \delta_x(B)$, i.e., **exactly one of $A, B$ belongs to class $i^*$**:
     - If $i^* = L$ (all pending states $P(e)$): for each of the $q$ cycles, $P(e)$ has $2$ incident edges ($\{(e, L-1), P(e)\}$ and $\{P(e), I\}$), neither endpoint of which is pending. Thus each of the $q$ rows $(b, 0)$ cuts $2q$ edges, contributing $2q^2$ group cells.
     - If $i^* \in \{1, \dots, L-1\}$ (singleton $\{(b, i^*)\}$): the single vertex $(b, i^*)$ has $2$ incident edges on $b$'s cycle, contributing $2$ group cells per $(b, i^*)$, i.e., $2q(L-1)$ in total.
     - If $i^* = 0$ ($\{I\} \cup \{(c, k) : c \ne b, 1 \le k \le L-1\}$): on $b$'s cycle, only $I$ is in class $0$ ($2$ incident edges); on each of the $q - 1$ other cycles $c \ne b$, every vertex except $P(c)$ is in class $0$, so only $P(c)$'s $2$ incident edges are cut. Thus each of the $q$ rows $(b, L)$ cuts $2 + 2(q-1) = 2q$ edges, contributing $2q^2$ group cells.
     Summing gives $2q^2 + 2q(L-1) + 2q^2 = 4q^2 + 2(L-1)q$ group $\mathcal{H}$-cells (and idempotents) in $D_2(T_{q,L})$.
4. **Passage to $M^{\mathrm{state}}_{q,L}$ and $M^{\mathrm{len}}_{q,L}$.**
   - Under $T_{q,L} \twoheadrightarrow M^{\mathrm{state}}_{q,L}$, the $q$ rows $(b, 0)$ ($i^* = L$) collapse into a single $\mathcal{R}$-class, reducing $|\mathcal{R}(D_2)|$ from $q(L+1)$ to $qL + 1$ and reducing group cells by $2q(q-1)$, from $4q^2 + 2(L-1)q$ to $2q^2 + 2Lq$.
   - Under $M^{\mathrm{state}}_{q,L} \twoheadrightarrow M^{\mathrm{len}}_{q,L}$, the $q$ undirected edges $\{P(c), I\}$ collapse into the single edge $\{P, I\}$, reducing $|\mathcal{L}(D_2)|$ from $q(L+1)$ to $qL + 1$ (making $D_2(M^{\mathrm{len}}_{q,L})$ a square $(qL+1) \times (qL+1)$ eggbox). The $q$ merged edges had been cut by the unique row $i^* = L$ ($q \to 1$, saving $q - 1$) and by each of the $q$ rows $(b, L)$ ($q^2 \to q$, saving $q(q-1)$), and by no row $i^* \in \{1, \dots, L-1\}$. Subtracting $(q-1) + q(q-1) = q^2 - 1$ yields $q^2 + 2Lq + 1$ group cells in $D_2(M^{\mathrm{len}}_{q,L})$.

### Step 3: Connection to the 4-element exit-selector monoid $T_2 = \mathbb{Z}_2 \cup \{c_0, c_1\}$

Prepending a letter $c \ne b$ to a broken word with head $(b, r)$ and active tracks $(A, B)$ evaluates the broken word at entering cases $0$ ($I$) and $L$ ($P(c)$), acting on the ordered pair $(A, B)$ by one of three maps in $T_2$:
- $r = 0$ ($i^* = L$): $(A, B) \mapsto (A, B)$ (**keep**, $\mathrm{id}$);
- $r = L$ ($i^* = 0$): $(A, B) \mapsto (B, A)$ (**swap**, $\sigma$);
- $1 \le r \le L-1$ ($i^* \in \{1, \dots, L-1\}$): $(A, B) \mapsto (A, A)$ (**copy first**, $c_0$).

Composing $c_0$ after $\sigma$ yields $(A, B) \mapsto (B, B)$ (**copy second**, $c_1$). Thus the single-letter prepend generators $\{\mathrm{id}, \sigma, c_0\}$ generate all four elements of $T_2 = \mathbb{Z}_2 \cup \{c_0, c_1\}$, whose group of units $\mathbb{Z}_2$ mirrors the maximal subgroup $C_2$ of $D_2$ and whose 2-element right-zero ideal $\{c_0, c_1\}$ mirrors dropping from $D_2$ into the synchronised ideal $K$.

### Step 4: $\mathcal{J}$-triviality of the counter- and word-carrying monoids

**Proposition.** Every one of $\widehat{M}_{q,L}$, $E_{q,L}$, $M^{\mathrm{syn,len}}_{q,L}$, and $M^{\mathrm{syn,word}}_{q,L}$ is $\mathcal{J}$-trivial, with $\mathrm{id}$ as its unique idempotent.

*Proof.* Every word $w \in A^*$ and every state $s \in Q^{\mathrm{word}}_{q,L}$ satisfies $\ell(s, w) \ge \lfloor |w| / 2 \rfloor$: a zero-length transition occurs only on reading $0$ from a pending state $P(c)$, which immediately transitions to $I$, and every transition out of $I$ emits length $1$ (in fact at most one step in every $L + 1$ can emit $0$). Now suppose $x \mathrel{\mathcal{J}} x'$ in any of these four monoids (each of which determines $\ell(s, \cdot)$ for all $s$), so $x' = uxv$ and $x = u'x'v'$. Setting $p = u'u$ and $q' = vv'$, induction gives $x = p^n x (q')^n$ for all $n \ge 1$. Evaluating emitted length from $I$ yields
$$\ell(I, x) = \ell(I, p^n) + \ell(\delta(I, p^n), x) + \ell(\delta(I, p^n x), (q')^n) \ge \left\lfloor \frac{n|p|}{2} \right\rfloor + \left\lfloor \frac{n|q'|}{2} \right\rfloor.$$
Since $\ell(I, x)$ is finite, we must have $|p| = |q'| = 0$, hence $u = u' = v = v' = \varepsilon$ and $x = x'$. If $x^2 = x$, then $x = x^n$ forces $x = \varepsilon$. $\square$

---

## 3. Worked tables and resolution of the seed horizon counts

### Small worked example: $(q, L) = (2, 2)$

- **$T_{2,2}$ ($109$ elements, $53$ idempotents, diameter $11$):** $\{1\}$ ($1$); $C_3^{(0)}, C_3^{(1)}$ ($3$ each, $1$ idem each); $D_2$ ($6 \times 6$ eggbox of size-2 $\mathcal{H}$-cells $= 72$ elements, $20$ group cells); $K$ ($6 \times 5 = 30$ rectangular band, all idempotents).
- **$M^{\mathrm{state}}_{2,2}$ ($72$ elements, $24$ idempotents, diameter $10$):** $\{1\}$ ($1$); $C_3^{(0)}, C_3^{(1)}$ ($3$ each); $D_2$ ($5 \times 6$ eggbox of size-2 $\mathcal{H}$-cells $= 60$ elements, $16$ group cells); $K$ ($1 \times 5 = 5$ right-zero band).
- **$M^{\mathrm{len}}_{2,2}$ ($61$ elements, $20$ idempotents, diameter $9$):** $\{1\}$ ($1$); $C_3^{(0)}, C_3^{(1)}$ ($3$ each); $D_2$ ($5 \times 5$ eggbox of size-2 $\mathcal{H}$-cells $= 50$ elements, $13$ group cells); $K$ ($1 \times 4 = 4$ right-zero band).

### RLE1 specialisation ($L = 4$) and reconciliation with seed counts

| Alphabet $q$ | $|T_{q,4}|$ | $|M^{\mathrm{state}}_{q,4}|$ | $|M^{\mathrm{len}}_{q,4}|$ | $D_2(T_{q,4})$ group cells | $\mathrm{diam}(T_{q,4})$ | $\mathrm{diam}(M^{\mathrm{state}}_{q,4})$ |
|---:|---:|---:|---:|---:|---:|---:|
| $2$ | $301$ | $200$ | $181$ | $28 / 100$ | $19$ | $18$ |
| $3$ | $661$ | $419$ | $365$ | $54 / 225$ | $15$ | $14$ |
| $4$ | $1{,}161$ | $718$ | $613$ | $88 / 400$ | $15$ | $14$ |
| $256$ | $4{,}590{,}081$ | $2{,}626{,}306$ | $2{,}103{,}301$ | $263{,}680 / 1{,}638{,}400$ | $15$ | $14$ |

**Resolution of the 154 vs 228 vs 301 discrepancy.** Both `mibz2-rle1-pilot` and `mibz2-cut-cocycle` explicitly left their observed counts unclosed because their exhaustive enumerations stopped below the Cayley diameters:
- At $q = 2, L = 4$, words of length $\le 12$ reach exactly **$154$** of the $200$ elements of $M^{\mathrm{state}}_{2,4}$ (the remaining $46$ have shortest lengths $13\text{–}18$, peaking at $0^4 1^4 0^5 1^5$ of length $18$) and exactly **$228$** of the $290$ break tags of $T_{2,4}$ (the remaining $62$ have shortest lengths $13\text{–}19$, peaking at $0^5 1^4 0^5 1^5$ of length $19$; adding $1$ identity and $10$ single-run tags gives $1 + 10 + 290 = 301$).
- At $q = 3, L = 4$, words of length $\le 8$ reach exactly **$215$** of the $419$ elements of $M^{\mathrm{state}}_{3,4}$ (diameter $14$) and **$354$** of the $645$ break tags of $T_{3,4}$ (diameter $15$; $1 + 15 + 645 = 661$).
