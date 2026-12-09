# FL Endpoint-Refined Accelerated Rauzy First-Visit Cocycle for Wheeler Prefix-Class Copy Discovery

- **id:** `fl-rauzy-endpoint-refined-first-visit-cocycle`
- **kind:** `construction`
- **notation:**
  - $T \in \Sigma^n$: primitive cyclic word of length $n \ge 2$ over finite ordered alphabet $\Sigma$, with physical positions $p \in \{0, \dots, n-1\}$ numbered from the primary rotation ($p = 0$).
  - $R(p) = T[p:]T[:p]$: cyclic rotation starting at $p$; $\mathrm{SA}[x] \in \{0, \dots, n-1\}$: physical start of rank-$x$ rotation in lexicographic order; $\mathrm{ISA}[p]$: inverse suffix array; $x_0 = \mathrm{ISA}[0]$: primary rank.
  - $F[x] = T[\mathrm{SA}[x]]$, $L_{\mathrm{BWT}}[x] = T[(\mathrm{SA}[x]-1) \bmod n]$, $\psi(x) = \mathrm{FL}(x) = \mathrm{ISA}[(\mathrm{SA}[x]+1) \bmod n]$: forward cyclic orbit map (a single cycle of length $n$).
  - $r$: number of BWT runs in $L_{\mathrm{BWT}}$; $r_\psi = 1 + |\{x \in \{1, \dots, n-1\} : \psi(x) \neq \psi(x-1) + 1\}| \le r$: number of minimal $\psi$-continuity intervals.
  - $I_L(w) = [\ell_w, r_w] \subseteq \{0, \dots, n-1\}$: Wheeler length-$L$ prefix class of all ranks $x$ with $R(\mathrm{SA}[x])[0..L) = w$.
  - $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y]$: class-minimum physical position of prefix class $C$.
  - $M \subseteq \{0, \dots, n-1\}$: sparse set of writer marks with truncated $L$-byte contexts $w_p = R(p)[0..L)$.
- **standing:** `proved` and `checked` (exhaustively verified on 2,012 primitive binary/ternary words, 23,856 prefix intervals, 69,708 encoded queries, and the 1,027-byte 22:25 rank-obstruction witness; provisional pending independent second-reader check).
- **statement:**
  1. **Primary-seam encoded-byte copy-discovery law.** For fixed $L \in \{1, \dots, n\}$ and any target position $p \in \{0, \dots, n-1\}$ with rank $x = \mathrm{ISA}[p]$ and prefix class $C = I_L(R(p)[0..L))$, a non-wrapping length-$L$ encoded copy starting at $p$ inside $T[0..n)$ is permitted iff $p \le n - L$. Under $p \le n - L$:
     - An **overlap-allowing** earlier usable encoded source $q < p$ with $T[q..q+L) = T[p..p+L)$ exists iff $\mu_L(C) < p$, and $q^* = \mu_L(C)$ is always a valid non-wrapping source.
     - An **ordinary (disjoint)** earlier usable encoded source $q \le p - L$ with $T[q..q+L) = T[p..p+L)$ exists iff $\mu_L(C) \le p - L$, and $q^* = \mu_L(C)$ is always a valid non-wrapping disjoint source.
     Cyclic wrapping positions inside $C$ require no separate exclusion from $\mu_L(C)$ because $p \le n - L$ and $q^* < p$ automatically force $q^* < n - L$.
  2. **First-visit $(\min, +)$ cocycle on the FL interval exchange.** Given the bare RLBWT, $x_0$, and the $L$-byte contexts $\{w_p : p \in M\}$ of a sparse mark set $M$:
     - Acquire the exact prefix intervals $I_L(w_p) = [\ell_p, r_p]$ by $L$-step Wheeler backward search on the RLBWT (without full SA, full LCP, PLCP cutoffs, or the $\Phi^{-1}$ interval exchange).
     - Form the endpoint-refined FL ($\psi$) interval exchange by inserting passive domain cuts at $U_M = \{\ell_p, (r_p + 1) \bmod n : p \in M\}$ ($|U_M| \le 2|M|$), yielding $m \le r_\psi + |U_M| + 1 \le r + 2|M| + 1$ initial pieces $P_0, \dots, P_{m-1}$ such that every queried $I_L(w_p)$ is an exact disjoint union of pieces.
     - Contract the refined FL interval exchange via right-to-left accelerated Rauzy induction into a power-SLP $G'$ (concatenation rules $X \to A \cdot B$ and accelerated phase power rules $X \to A^t$, $t \ge 1$) pinned to physical origin $x_0$ either by (Variant A) cyclically shifting rank coordinates by $-x_0 \bmod n$ with an extra cut at original rank $0$, or (Variant B) contracting unshifted FL with singleton $\{x_0\}$ isolated and splitting the final root at primary offset $d_0$ into $S_{\ge d_0} \cdot S_{< d_0}$ ($O(H)$ extra nodes).
     - Execute one top-down $(\min, +)$ DAG pass from $f(S) = 0$:
       $$X \to A \cdot B \implies f(A) \leftarrow \min(f(A), f(X)), \quad f(B) \leftarrow \min(f(B), f(X) + |A|);$$
       $$X \to A^t \implies f(A) \leftarrow \min(f(A), f(X)).$$
     Then $f(Q) = \min_{y \in Q} \mathrm{SA}[y]$ for every leaf piece $Q$, and $\mu_L(I_L(w_p)) = \min_{Q \subseteq I_L(w_p)} f(Q)$ recovers the exact unrestricted class minimum for every $p \in M$ in $O(|G'|)$ work after contraction, independent of grammar boundaries in the unrefined orbit grammar.
  3. **Comparison with the $k$-local run-boundary neighbour sweep.** The prefix-class first-visit construction eliminates the locality regret term $M_k(L)$ in the 22:25 greedy bound ($M_{\mathrm{prefix}}(L) = 0$ identically), while charging $O(|M| L)$ backward-search steps plus accelerated Rauzy contraction on $r_\psi + |U_M| + 1$ pieces rather than $O(kr)$ $\Phi/\Phi^{-1}$ neighbour sweeps and forward-LCP acquisition.
- **hypotheses:**
  - $T \in \Sigma^n$ is a primitive cyclic word (so $\psi$ is a single $n$-cycle; for periodic $T = U^a$, apply to the primitive root $U$ with the 22:25 periodic-lap formula).
  - For sparse mark acquisition, the $L$-byte contexts $w_p = R(p)[0..L)$ are available at the writer marks $p \in M$ (for example via the 2-lap cyclic mark-window sweep of `lmmx/mibz2@e0ceb4319f` §2 in $O(|M| L / w)$ word operations).
- **sources:**
  - `appendens/exp@c90ffe5222:2026/12/mus-staircase.md` (posts 4–10, Figs 4–9: FL interval exchange, accelerated Rauzy induction, and length-$L$ prefix classes)
  - `lmmx/mibz2@3d8fbc10f0:docs/journal/2026-12-08-exchange/2225-chatgpt.md` (§1–§2: cyclic primary seam, $k$-local sweep, $M_k(L)$ greedy bound, and $k=4, L=16$ rank-obstruction witness)
  - `lmmx/mibz2@e0ceb4319f:docs/journal/2026-12-08-exchange/0029-chatgpt.md` (§2: 2-lap cyclic mark contexts $C_i = \mathrm{pref}_L(J_i C_{i+1})$)
  - `mibz2-routing-spelling` (`sources/registry.tsv`)
- **dependencies:**
  - `library/derivations/fl-rauzy-first-visit-rle1-cert/prefix-class-copy-obstructions.md` (proves necessity of the primary-seam gate, of $\mu_L(C)$ over run-end SA positions, and of endpoint refinement over the unrefined $r$-piece FL Rauzy grammar)
  - `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py` (Suites C1, C2, C5)

## Algebraic Law and Proof

### 1. Proof of the Primary-Seam Encoded-Byte Law

Let $p \in \{0, \dots, n-1\}$ with $x = \mathrm{ISA}[p]$ and $C = I_L(w)$ where $w = R(p)[0..L)$.
If $p > n - L$, then $p + L > n$, so no non-wrapping slice $T[p..p+L)$ exists inside $T[0..n)$.
Now assume $p \le n - L$, so $R(p)[0..L) = T[p..p+L) = w$.
- **Overlap-allowing:** If $q < p$ satisfies $T[q..q+L) = T[p..p+L)$, then $q < p \le n - L$ implies $R(q)[0..L) = T[q..q+L) = w$, so $\mathrm{ISA}[q] \in C$ and hence $\mu_L(C) \le q < p$. Conversely, if $q^* = \mu_L(C) < p$, then $q^* < p \le n - L$ implies $R(q^*)[0..L) = T[q^*..q^*+L)$, and $\mathrm{ISA}[q^*] \in C$ gives $T[q^*..q^*+L) = w = T[p..p+L)$.
- **Ordinary (disjoint):** Identical with $q \le p - L$ in place of $q < p$; again $q^* \le p - L < p \le n - L$ excludes wrapping automatically.

### 2. Proof of the First-Visit $(\min, +)$ Cocycle over Accelerated Rauzy Induction

In Variant A, shifting ranks by $-x_0 \bmod n$ places $x_0$ at coordinate $0$ of the domain $\{0, \dots, n-1\}$, and cutting at original rank $0$ (shifted coordinate $(-x_0) \bmod n$) guarantees that every initial piece $P_i$ is a contiguous interval in original rank order (none wraps across $n-1 \to 0$). Cutting at all $\psi$-discontinuities makes $\psi$ a unit-slope translation on each initial piece; cutting at $U_M$ ensures each $I_L(w_p)$ is an exact disjoint union of initial pieces.

Right-to-left Rauzy induction removes strictly positive suffixes from the right end of the domain, so coordinate $0$ is never removed. Since $\psi$ is a single $n$-cycle, contraction terminates at the singleton $\{0\} = \{x_0\}$ whose return word $W(S)$ over the alphabet of initial pieces has length $n$ and satisfies: for every $t \in \{0, \dots, n-1\}$, the $t$-th symbol $W(S)[t]$ is the unique initial piece containing $\psi^t(x_0) = \mathrm{ISA}[t]$. Thus the physical positions of all ranks inside leaf piece $Q$ are precisely $\{t \in \{0, \dots, n-1\} : W(S)[t] = Q\}$, and
$$\min_{y \in Q} \mathrm{SA}[y] = \mathrm{first}_Q(W(S)) := \min\{t : W(S)[t] = Q\}.$$

On the power-SLP $G'$ generating $W(S)$, the operator $\mathrm{first}_Q$ satisfies the exact tropical monoid laws:
$$\mathrm{first}_Q(U \cdot V) = \min\bigl(\mathrm{first}_Q(U),\; |U| + \mathrm{first}_Q(V)\bigr), \qquad \mathrm{first}_Q(U^t) = \mathrm{first}_Q(U) \quad (t \ge 1).$$
For the top-down DAG relaxation initialized with $f(S) = 0$:
- **Soundness ($f(Q) \ge \min_{y \in Q} \mathrm{SA}[y]$):** Every DAG path from $S$ to $Q$ with edge weights $0$ on $X \to A$, $|A|$ on $X \to B$, and $0$ on $X \to A^t$ traces a concrete derivation of an occurrence of $Q$ inside $W(S)$ at offset equal to the path weight.
- **Completeness ($f(Q) \le \min_{y \in Q} \mathrm{SA}[y]$):** Let $t^* = \min_{y \in Q} \mathrm{SA}[y]$ and follow the unique parse-tree path from $S$ to the leaf occurrence at offset $t^*$. At any power node $X \to A^t$ on this path, if the path entered the $j$-th copy of $A$ with $j \ge 1$, replacing it by the $0$-th copy would yield an occurrence of $Q$ at offset $t^* - j|A| < t^*$, contradicting minimality of $t^*$. Thus the path takes copy $j = 0$ (weight $0$) at every power node, so its exact path weight equals $t^*$. Hence $f(Q) = t^*$.

In Variant B (unshifted FL with singleton $\{x_0\}$ isolated), contraction terminates at rank $0$ with return word $W(S_{\mathrm{raw}})$ in which $\{x_0\}$ occurs uniquely at offset $d_0 = f_{\mathrm{raw}}(\{x_0\})$. Splitting $S_{\mathrm{raw}}$ at $d_0$ into $S_{\ge d_0} \cdot S_{< d_0}$ adds at most $O(H)$ nodes (where $H$ is the power-SLP height; splitting a power node $A^t$ at $k = q|A| + r$ creates at most two powers $A^q$, $A^{t - q - \mathbf{1}_{r>0}}$ and recurses once on $A$) and produces a root generating the exact same physical-order word $W(S)$, reducing to Variant A.

Since each queried $I_L(w_p) = \bigsqcup_{Q \subseteq I_L(w_p)} Q$ is an exact disjoint union of initial pieces,
$$\mu_L(I_L(w_p)) = \min_{y \in I_L(w_p)} \mathrm{SA}[y] = \min_{Q \subseteq I_L(w_p)} f(Q).$$

## Comparison Against the $k$-Local Run-Boundary Neighbour Sweep

| Criterion | $k$-local run-boundary neighbour sweep (`22:25` / `00:29` mibz2) | FL endpoint-refined first-visit cocycle (this construction) |
|---|---|---|
| Prerequisite index | $O(r)$ run-boundary SA samples + clipped $L'$-byte contexts or forward-LCP graph | Bare RLBWT + $x_0$ + $L$-byte contexts at sparse writer marks $M$ (no SA/LCP, no PLCP, no $\Phi^{-1}$ IET, no chart overlays) |
| Acquisition work | $O(kr)$ $\Phi/\Phi^{-1}$ moves + $O(g L'/w)$ context sweep (exact full LCP graph carries $32r$–$115r$ byte-alphabet incidences) | $O(|M| L)$ backward-search steps + accelerated Rauzy on $m \le r_\psi + 2|M| + 1$ pieces + $O(|G'|)$ single DAG pass |
| Locality regret $M_k(L)$ | Nonzero ($M_4(16) = 144$ on 22:25 witness; $M_1 = 1406, M_2 = 270, M_3 = 90$ on binary $n = 4..10, L \in \{2,3\}$) | $M_{\mathrm{prefix}}(L) = 0$ identically (unrestricted rank radius $k = \infty$ at length $L$) |
| Grammar-boundary dependence | Independent of grammar cuts, but bounded to rank radius $k$ | Independent of both grammar cuts and rank distance (witness `00001000`, $n=8, L=3$) |
| Piece-count tradeoff | Fixed $r$ BWT runs regardless of query count | Sparse marks stay tiny ($18$ pieces / $71$ SLP nodes for 4 marks on 22:25 $n=1027, r=186, r_\psi=11$); full all-class refinement grows to $O(rL)$ ($276$ pieces / $1302$ SLP nodes on 22:25) |

**Engineering trade-off summary:** The FL first-visit cocycle strictly dominates the $k$-local sweep on coverage ($M_{\mathrm{prefix}}(L) = 0$) and avoids computing PLCP or building a $\Phi^{-1}$ IET or forward-LCP interface graph. Its cost scales with the number of *distinct queried prefix-interval endpoints* $|U_M|$ added to $r_\psi$: it is cheapest on a genuinely sparse writer-mark set ($|M| \ll r$ or $|M| = O(r)$) and grows toward $O(rL)$ pieces if all length-$L$ prefix classes are refined simultaneously.

## Evidence

- `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py` (Suites C1, C2, C5) and `report.txt`:
  - C1: 2,012 primitive words (binary $2 \le n \le 9$, ternary $2 \le n \le 6$), 23,856 prefix intervals, 69,708 encoded queries — exact agreement of both Variant A (primary-shifted) and Variant B (unshifted primary-split) with brute-force $\mu_L(C)$ and encoded copy existence.
  - C5: On the 22:25 witness ($n = 1027, r = 186, r_\psi = 11, k = 4, L = 16$), $M_4(16) = 144$ vs $M_{\mathrm{prefix}}(16) = 0$; at blocked landing $p = 258$, FL first-visit recovers $\mu_{16} = 32$ at rank distance $5 > k = 4$ using 18 pieces / 71 SLP nodes (41 steps) for 4 sparse writer marks, and 276 pieces / 1302 SLP nodes (1026 steps) for all 273 classes. On all 1,956 binary primitive words $4 \le n \le 10$ ($L \in \{2, 3\}$), $M_{\mathrm{prefix}} = 0$ vs $M_1 = 1406, M_2 = 270, M_3 = 90$.
