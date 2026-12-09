# Wheeler Prefix-Class Orbit Minimum and Run-End Obstructions

- **id:** `wheeler-prefix-class-orbit-minimum`
- **kind:** law / obstruction
- **notation:**
  - $T \in \Sigma^n$: primitive cyclic word of length $n \ge 1$ over a finite totally ordered alphabet $\Sigma$ ($|\Sigma| = \sigma$), with physical coordinates $0, 1, \dots, n-1$ and primary seam between $n-1$ and $0$.
  - $R_i = T[i..n-1]T[0..i-1]$: cyclic rotation starting at physical position $i$.
  - $\mathrm{SA}[0..n-1]$: cyclic suffix array ($R_{\mathrm{SA}[0]} < \dots < R_{\mathrm{SA}[n-1]}$); $\mathrm{ISA}$: its inverse; $x_0 = \mathrm{ISA}[0]$: primary rank.
  - $B[x] = T[(\mathrm{SA}[x] - 1) \bmod n]$: cyclic BWT with $r$ maximal equal-letter runs; $F[x] = T[\mathrm{SA}[x]]$; $R_{\mathrm{end}} \subseteq [0, n)$: the set of all BWT run heads and run tails.
  - $h[x] = \mathrm{LCP}_{\mathrm{cyclic}}(\mathrm{SA}[x-1], \mathrm{SA}[x])$ for $1 \le x < n$ ($h[0] = 0$).
  - $I_L(w) = \{ x \in [0, n) : \mathrm{pref}_L(R_{\mathrm{SA}[x]}) = w \}$: length-$L$ Wheeler prefix class, a contiguous rank interval $[l_C, r_C]$; $K_L$: total number of length-$L$ prefix classes; $\mathrm{cid}_L(x)$: class index.
  - $q^*(C) := \min_{y \in C} \mathrm{SA}[y]$: class-minimum orbit position.
  - $\mathcal{C}_L^{\partial} := \{ C : x_0 \in C \text{ or } |\{B[y] : y \in C\}| \ge 2 \}$: boundary length-$L$ prefix classes.
- **standing:** proved (Theorems 1–2, Proposition 3, Obstructions 1–2, Parametric Family 4); checked exhaustively on 4,011 primitive binary words ($n = 4 \dots 12$, 30,320 true activations) and verified across 12 parametric $(k, L)$ cases by `library/constructions/wheeler-orbit-min-and-rle1-cert/check_wheeler_orbit_min_rle1.py`.
- **statement:** At a fixed copy length $L \in [1, n]$ on a primitive cyclic word $T$, Wheeler path coherence makes length-$L$ prefix classes $C = I_L(w)$ contiguous rank intervals completely independent of grammar boundaries. Together with the explicit primary-seam guard $p \le n - L$, the single class-level scalar $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ is both necessary and sufficient to decide existence and produce one earlier usable encoded source (in both overlap-allowing and ordinary non-overlapping modes). Restricting to the at most $\min(K_L, r)$ boundary classes $\mathcal{C}_L^{\partial}$ suffices for every true unrestricted activation (gap end). By contrast, knowing $C$ together with $\mathrm{SA}$ at all BWT run heads, run tails, and the primary rank $x_0$ is strictly insufficient—even at a true activation—because $q^*(C)$ can lie strictly inside a BWT run while every run-end and primary mark in $C$ has $\mathrm{SA} \ge p$.
- **hypotheses:** $T \in \Sigma^n$ is primitive (all $n$ cyclic rotations distinct); physical copy destination does not cross the primary seam ($p \le n - L$).
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (lines 42–55, post-7 to post-9 on weighted Rauzy induction and thresholded-PLCP prefix classes; cites I & Köppl 2026, arXiv:2612.07135v1).
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md` (cyclic $k$-local sweep, primary-seam exception, $M_k(L)$ greedy bound).
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508:docs/journal/2026-12-08-exchange/0029-chatgpt.md` (forward matches, activation list, grammar-boundary independence).
- **dependencies:** `library/constructions/wheeler-orbit-min-and-rle1-cert/seam-rotated-orbit-min-and-rle1-certificate.md` (acquisition without full SA/LCP or chart overlays, and RLE1 output-byte lift); `library/constructions/wheeler-orbit-min-and-rle1-cert/check_wheeler_orbit_min_rle1.py`.

---

## 1. Exact Encoded-Byte Earlier-Source Query (Primary Seam Explicit)

**Theorem 1 (Exactness and Minimality of $q^*(C)$) [proved; checked exhaustively on 4,011 primitive binary words, $n = 4 \dots 12$].**
Let $p \in \{0, \dots, n-1\}$ be a physical target position, $x = \mathrm{ISA}[p]$, and $C = I_L(T[p..p+L-1])$ its length-$L$ Wheeler prefix class.

1. **Primary-seam admissibility.** A physical length-$L$ destination $[p, p+L)$ does not cross the primary seam iff $p \le n - L$. Whenever $q < p \le n - L$, the source $[q, q+L)$ automatically satisfies $q + L < p + L \le n$, so neither occurrence wraps across the primary seam. Hence for all $0 \le q < p \le n - L$:
   $$T[q..q+L-1] = T[p..p+L-1] \iff \mathrm{ISA}[q] \in C \iff \mathrm{cid}_L(\mathrm{ISA}[q]) = \mathrm{cid}_L(\mathrm{ISA}[p]).$$
2. **Overlap-allowing query.** Target $p$ admits an earlier usable overlap-allowing encoded source of length $L$ iff $p \le n - L$ and $q^*(C) < p$, in which case $q = q^*(C)$ is a valid source.
3. **Ordinary (non-overlapping) query.** Target $p$ admits an earlier usable non-overlapping encoded source of length $L$ iff $p \le n - L$ and $q^*(C) \le p - L$, in which case $q = q^*(C)$ is a valid source.
4. **Minimality of the class aggregate.** No class-level candidate subset $S_C \subseteq \mathrm{SA}(C)$ that omits $q^*(C)$ can decide or answer all queries in $C$: if $q_1 = q^*(C) < q_2 \le n - L$ are the two earliest occurrences in $C$, then at target $p = q_2$ (with $q_2 \ge q_1 + L$ in ordinary mode), $q_1$ is the unique usable earlier source in $C$.
5. **Grammar-boundary independence.** Because $C = I_L(w)$ depends solely on the cyclic rotation prefix $w$, $q^*(C)$ certifies and produces an earlier source regardless of whether any straight-line program (including the Rauzy acquisition orbit grammar) aligns its rule boundaries with $q^*(C)$ or $p$.

*Proof.* Lexicographic monotonicity of sorted cyclic rotations makes $I_L(w)$ a contiguous rank interval whose starts are $\{0\} \cup \{x \ge 1 : h[x] < L\}$. For $q < p \le n - L$, no cyclic wrap occurs in either length-$L$ prefix, so prefix equality of cyclic rotations coincides with physical factor equality $T[q..q+L-1] = T[p..p+L-1]$. Minimizing $q$ over $C$ simultaneously minimizes $q$ (deciding $q < p$) and maximizes the source distance $p - q$ (deciding $p - q \ge L$). $\square$

---

## 2. Boundary-Class Sufficiency for True Activations (Gap Ends)

A physical position $p \in \{1, \dots, n - L\}$ is a **true unrestricted activation** (gap end) at length $L$ (in overlap or ordinary mode) if $p$ admits an earlier usable encoded source of length $L$ while $p - 1$ does not.

**Theorem 2 (Boundary-Class Sufficiency) [proved; checked exhaustively on 30,320 true activations across $n = 4 \dots 12$].**
1. Because length-$L$ prefix classes are pairwise disjoint intervals in $[0, n)$, the number of boundary classes satisfies
   $$|\mathcal{C}_L^{\partial}| \le \min(K_L, r),$$
   since there are $r - 1$ internal BWT run boundaries and $1$ primary rank $x_0$.
2. For every true unrestricted activation $p \in \{1, \dots, n - L\}$ (in either overlap-allowing or ordinary non-overlapping mode), its prefix class $C = I_L(T[p..p+L-1])$ belongs to $\mathcal{C}_L^{\partial}$.

*Proof.* Let $q^* = q^*(C)$ be the earliest source for $p$ (so $q^* < p$ in overlap mode, or $q^* \le p - L$ in ordinary mode). If $q^* = 0$, then $x_0 = \mathrm{ISA}[0] \in C$, so $C \in \mathcal{C}_L^{\partial}$. If $q^* > 0$, suppose for contradiction that $T[q^* - 1] = T[p - 1]$. Then $T[q^* - 1 .. q^* + L - 1] = T[p - 1 .. p + L - 1]$ has length $L + 1 \ge L$, satisfies $q^* - 1 < p - 1 < n - L$, and preserves the distance $(p - 1) - (q^* - 1) = p - q^*$. Thus $q^* - 1$ would be a valid earlier source for $p - 1$ in the same mode, contradicting that $p$ is a true activation. Therefore $B[\mathrm{ISA}[q^*]] = T[q^* - 1] \ne T[p - 1] = B[\mathrm{ISA}[p]]$. Since both ranks lie in the contiguous interval $C$, $B$ is non-constant on $C$, so $C \in \mathcal{C}_L^{\partial}$. $\square$

**Honest scope boundary (copy landings vs true activations) [proved by witness; checked].**
Theorem 2 covers every **gap end** (where $p - 1$ is unmatched). A **copy landing** $p$ immediately after a previous copy $[a, p)$ can have $p - 1$ matched, and its class $C = I_L(T[p..p+L-1])$ can lie strictly inside a single BWT run ($C \notin \mathcal{C}_L^{\partial}$):
- **Minimal witness:** $T = \mathtt{0010001}$ ($n = 7, r = 2, L = 2$). Overlap greedy copies $[3, 5) = \mathtt{00}$ from $[0, 2)$ and lands at $p = 5$ (`01`, rank $3$). Its class $C = [3, 4]$ has $B[3..4] = \mathtt{00}$ (monochromatic) and $x_0 = 0 \notin [3, 4]$, so $C \notin \mathcal{C}_2^{\partial}$, yet $q^*(C) = 1 < 5$ (and $1 \le 5 - 2$) is a usable earlier source.

**Honest scope boundary (fixed-$L$ source vs longest earlier match) [proved by witness; checked].**
$q^*(C)$ guarantees one usable length-$L$ source, not necessarily the longest earlier match beyond $L$:
- **Minimal witness:** $T = \mathtt{0001001}$ ($n = 7, r = 2, L = 2$). In class $I_2(\mathtt{00}) = [0, 2]$ ($\mathrm{SA} = [0, 4, 1]$), at target $p = 4$ (`001`), $q^*(C) = 0$ matches only length $2$ (`00`), whereas the later earlier source $q' = 1 \in C$ (still non-overlapping: $4 - 1 = 3 \ge 2$) matches length $3$ (`001`).

---

## 3. Why Prefix Class + Run-End SA Positions Are Not Enough (Minimal Obstructions)

Let $M_{\mathrm{re}} = R_{\mathrm{end}} \cup \{x_0\}$ be the set of all BWT run heads, BWT run tails, and the primary rank $x_0$, and define $q_{\mathrm{re}}(C) := \min \{ \mathrm{SA}[y] : y \in C \cap M_{\mathrm{re}} \}$ ($+\infty$ if empty).

**Obstruction 1 (Interior prefix class with zero run-end or primary marks) [proved by minimal witness; checked].**
On the primitive 2-run binary word $T = \mathtt{0001001}$ ($n = 7, r = 2$) at $L = 2$:

| rank $x$ | $\mathrm{SA}[x]$ | $B[x]$ | $F[x]$ | $h[x]$ | $\mathrm{cid}_2(x)$ | $x \in M_{\mathrm{re}}$ | rotation |
|---:|---:|---:|---:|---:|---:|:---:|---|
| 0 | 0 | 1 | 0 | 0 | 0 | head, $x_0$ | `0001001` |
| 1 | 4 | 1 | 0 | 2 | 0 | tail | `0010001` |
| 2 | 1 | 0 | 0 | 5 | 0 | head | `0010010` |
| 3 | 5 | 0 | 0 | 1 | 1 | — | `0100010` |
| 4 | 2 | 0 | 0 | 4 | 1 | — | `0100100` |
| 5 | 6 | 0 | 1 | 0 | 2 | — | `1000100` |
| 6 | 3 | 0 | 1 | 3 | 2 | tail | `1001000` |

Class $C = [3, 4] = I_2(\mathtt{01})$ has $\mathrm{SA}(C) = \{2, 5\}$, giving a non-overlapping copy of `01` at $p = 5$ from $q^*(C) = 2 \le 5 - 2$, yet $C \cap M_{\mathrm{re}} = \emptyset$ ($q_{\mathrm{re}}(C) = +\infty$).

**Obstruction 2 (Even at a true activation $p$, all run-end and primary marks in $C$ can have $\mathrm{SA} \ge p$) [proved by minimal witness; checked].**
On the primitive 2-run binary word $T = \mathtt{0101101}$ ($n = 7, r = 2$) at $L = 2$:

| rank $x$ | $\mathrm{SA}[x]$ | $B[x]$ | $F[x]$ | $h[x]$ | $\mathrm{cid}_2(x)$ | $x \in M_{\mathrm{re}}$ | rotation |
|---:|---:|---:|---:|---:|---:|:---:|---|
| 0 | 5 | 1 | 0 | 0 | 0 | head | `0101011` |
| 1 | 0 | 1 | 0 | 4 | 0 | $x_0$ | `0101101` |
| 2 | 2 | 1 | 0 | 2 | 0 | — | `0110101` |
| 3 | 4 | 1 | 1 | 0 | 1 | tail | `1010101` |
| 4 | 6 | 0 | 1 | 5 | 1 | head | `1010110` |
| 5 | 1 | 0 | 1 | 3 | 1 | — | `1011010` |
| 6 | 3 | 0 | 1 | 1 | 2 | tail | `1101010` |

At target $p = 4$ (`10`, rank $3$, $p \le 7 - 2 = 5$):
1. **True activation:** $p - 1 = 3$ starts with `11` (singleton class $[6, 6]$), so $p - 1$ has no earlier length-$2$ source.
2. **Run-end failure:** $C = [3, 5] \in \mathcal{C}_2^{\partial}$ contains run-end ranks $3$ ($\mathrm{SA} = 4 = p$) and $4$ ($\mathrm{SA} = 6 > p$), and $x_0 = 1 \notin C$, so $q_{\mathrm{re}}(C) = 4 \ge p$ fails in both overlap and ordinary modes.
3. **$k=1$ sweep failure:** The $k=1$ rank neighbours of rank $3$ are rank $2$ ($h[3] = 0$, outside $C$) and rank $4$ ($\mathrm{SA}[4] = 6 > 4$).
4. **Grammar-boundary mismatch:** In the unrefined seam-rotated Rauzy orbit grammar of `0101101` (physical top-level chunks $[0,1), [1,2), [2,5), [5,7)$ with internal span $[2,4)$), neither $[1,3)$ nor $[4,6)$ is a grammar nonterminal: $[1,3)$ crosses the cut at $2$, while $[4,6)$ crosses the cut at $5$.
5. **Missing aggregate succeeds:** The interior rank $5 \in C$ supplies $q^*(C) = \mathrm{SA}[5] = 1 \le 4 - 2$, certifying a valid non-overlapping copy of `10` across distinct grammar boundaries.

**Proposition 3 (Parametric obstruction defeating BOTH arbitrary $k$-local sweep AND run-end marks simultaneously) [proved; checked for all $(k, L) \in \{1, 2, 4, 8\} \times \{2, 4, 8\}$].**
For every $k \ge 1$ and $L \ge 2$ over alphabet $\{0, 1, 2, 3\}$, let $W = w_0 \dots w_{L-1}$ with $w_i = 1 + (i \bmod 2)$, and form the primitive word
$$T_{k,L} \;=\; (0\,W\,0^{k+1})\;\cdot\;(3\,W\,3^{k+1})\;\cdot\;\Bigl(\prod_{j=1}^{k} 0\,W\,0^{k+1-j}\,3\Bigr)\;\cdot\;(0\,W\,0^{k+2}).$$
Let $p = L + k + 3$ be the start of the second $W$ (preceded by $3$). Then:
1. $p$ is a true activation ($3\,W[0..L-2]$ occurs uniquely at $p - 1$), with $p \le |T_{k,L}| - L$.
2. In $C = I_L(W)$, the rotations are ordered by their suffixes after $W$:
   $$0^{k+2} \;<\; 0^{k+1} \;<\; 0^k 3 \;<\; \dots \;<\; 0\,3 \;<\; 3^{k+1}.$$
   - The leftmost occurrence ($0^{k+2}$, preceded by $0$) has $\mathrm{SA} > p$.
   - The earliest occurrence $q^*(C) = 1$ ($0^{k+1}$, preceded by $0$) sits strictly interior to the $0$-run inside $C$ (neither run head nor run tail nor $x_0$).
   - The $k$ intervening occurrences ($0^{k+1-j}3$, all preceded by $0$) all have $\mathrm{SA} > p$ and separate $\mathrm{ISA}[1]$ from $\mathrm{ISA}[p]$ by rank distance $k + 1$.
3. Consequently, at $p$, **both** every $k$-local run-boundary neighbour sweep **and** all run-end + primary marks in $C$ find **zero** earlier sources, whereas $q^*(C) = 1 \le p - L$ immediately produces a non-overlapping earlier usable source.

---

## 4. Identified Missing Aggregate and Consequences

- **Missing aggregate:** $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ (restricted to the $\le \min(K_L, r)$ boundary classes $\mathcal{C}_L^{\partial}$ for all gap ends, or to the $\le |M|$ classes hit by sparse writer marks $M$ for arbitrary marked targets).
- **Consequence for greedy bounds:** In `mibz2` 22:25's corrected greedy bound $S_{\mathrm{greedy},k} \le S_P + (L - 1) z_P + M_k(L)$, the locality loss $M_k(L)$ is caused by later occurrences intervening within radius $k$ of a boundary rank; replacing $k$-local lookup with $q^*(C)$ eliminates $M_k(L)$ completely at every queried class.
- **Acquisition and RLE1 lift:** See `library/constructions/wheeler-orbit-min-and-rle1-cert/seam-rotated-orbit-min-and-rle1-certificate.md` for how to acquire $q^*(C)$ in $O(g' + H')$ without full SA/LCP or chart overlays (zero $\sigma$-factor blowup), and for the exact RLE1 entry-state certificate $\kappa_c$ and decoded-buffer offset acquisition.
