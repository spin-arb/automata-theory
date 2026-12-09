# Seam-Rotated Orbit-Minimum Acquisition and Exact RLE1 Output-Byte Certificate

- **id:** `seam-rotated-orbit-min-and-rle1-certificate`
- **kind:** construction / law
- **notation:**
  - Same cyclic BWT notation as `wheeler-prefix-class-orbit-minimum`: primitive $T \in \Sigma^n$ ($|\Sigma| = \sigma$), cyclic $\mathrm{SA}$, $\mathrm{ISA}$, $x_0 = \mathrm{ISA}[0]$, $B$ ($r$ runs), $F$, $\mathrm{LF}(x) = \mathrm{ISA}[(\mathrm{SA}[x] - 1) \bmod n]$, $\mathrm{FL}(x) = \psi(x) = \mathrm{LF}^{-1}(x)$, length-$L$ prefix classes $I_L(w)$, boundary classes $\mathcal{C}_L^{\partial}$, class-minimum $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$.
  - $\tau_{\mathrm{RLE1}}$: bzip2 RLE1 decoding sequential transducer with state set $Q_{\mathrm{RLE1}} = \{\bot\} \cup (\Sigma \times \{1, 2, 3, 4\})$ ($|Q_{\mathrm{RLE1}}| = 4\sigma + 1$), start state $s(0) = \bot$, transitioning on byte $b$ by: from $(a, 4)$ emit $a^b$ and move to $\bot$; from literal state $(a, m)$ ($m \le 3$) or $\bot$ emit $b$ and move to $(b, m+1)$ if $a = b$ else $(b, 1)$. Valid blocks end in a non-count state ($s(n) \notin \Sigma \times \{4\}$).
  - $\zeta = |\{p \in [0, n) : s(p) \in \Sigma \times \{4\}\}|$: number of count-byte positions in $T$.
  - $\mathrm{out}(s, w)$ and $\delta(s, w)$: decoded byte string and exit state of $\tau_{\mathrm{RLE1}}$ starting from $s$ on encoded factor $w$.
  - $\mathrm{out\_pos}(p) = |\mathrm{out}(\bot, T[0..p-1])|$: cumulative decoded byte offset at physical position $p$.
  - $\kappa_c : Q_{\mathrm{RLE1}} \to \mathcal{K}_c$: first-letter-conditioned RLE1 entry-state tag for $c \in \Sigma$.
- **standing:** proved (Constructions 1–2, Theorems 3–5, Proposition 6, Obstructions R1–R3); checked exhaustively and at random by `library/constructions/wheeler-orbit-min-and-rle1-cert/check_wheeler_orbit_min_rle1.py` (3,408 encoded acquisition instances / 8,047 boundary classes; exhaustive $\kappa_c$ minimality for $\sigma = 4, L = 1 \dots 5$; 499,749 decoded-offset positivity pairs; 2,004 LF-pullback words; 116 canonical RLE1 blocks / 2,093 $(C, \kappa)$ aggregates).
- **statement:**
  1. **Encoded acquisition without full SA/LCP or chart overlays:** Refining the $r$-piece $\mathrm{FL}$ interval exchange at $\{x_0, x_0+1\}$ and the $\le 2r$ endpoints of $\mathcal{C}_L^{\partial}$ (plus at most $2|M|$ endpoints for optional sparse writer marks $M$), contracting by accelerated Rauzy induction into an orbit grammar $G'$ of size $g'$ and height $H'$, splitting the root at the unique singleton leaf $\{x_0\}$ into physical-order sequence $V \cdot U$, and executing one top-down minimum-offset pass recovers $q^*(C)$ for every queried class in $O(g' + H')$ time with **zero $\sigma$-factor blowup** (each leaf belongs to at most one disjoint class).
  2. **Exact extra RLE1 information for an output-byte certificate:** Beyond the encoded prefix class $C = I_L(w)$ (whose first byte $c = w[0]$ is free from the BWT $F$-column), an output-byte copy certificate requires (i) the first-letter-conditioned RLE1 entry-state tag $\kappa_c(s(p))$ ($|\mathcal{K}_c| = \sigma + 4$ for $c \ge 1$, $|\mathcal{K}_0| = 5$ for $c = 0$: only 4 literal tags plus count-byte identity at $\zeta$ count positions), (ii) the refined class minimum $q^*(C, \kappa)$, and (iii) the decoded-buffer coordinates $(\mathrm{out\_pos}(q^*), \mathrm{out\_len}(s(q^*), w))$. The tag $\kappa_c$ is exact-minimal for `(output + exit)` at all $L \ge 1$, exact-minimal for `output-only` at all $L \ge 5$ (with an exact finite collapse for $1 \le L \le 4$), and automatically eliminates a canonical zero-offset decoded-overlap obstruction (`1111000000` at $L = 5$).
  3. **Compressed RLE1 rank-interval partition and unified acquisition:** The entire $(F, \kappa)$ tag partitions cyclic ranks $[0, n)$ into at most $13r + 8\zeta$ maximal constant intervals, constructible directly from the $r$-piece BWT and $\zeta$ count positions via three LF-pullbacks ($S_1, S_2, S_3$) in $O(r \log r + \zeta \log(r + \zeta))$ time. Refining the $\mathrm{FL}$ IET by these cuts and the $\zeta$ count singletons yields constant per-leaf decoded output length, so the same seam-rotated top-down pass over $(|X|_{\mathrm{enc}}, |X|_{\mathrm{out}})$ acquires **both** $q^*(C, \kappa)$ and $\mathrm{out\_pos}(q^*(C, \kappa))$ in a single $O(g_{\mathrm{RLE1}} + H_{\mathrm{RLE1}})$ pass.
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$; for RLE1 results, valid RLE1-encoded stream ($s(n) \notin \Sigma \times \{4\}$); for the endpoints of $\mathcal{C}_L^{\partial}$, thresholded length-$L$ prefix-class boundaries obtained from clipped length-$L$ contexts (`0029` §2) or $\Phi^{-1}$ weighted Rauzy induction (`mus-staircase` post-9).
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (posts 6–9).
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md` and `2225-claude.md`.
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508:docs/journal/2026-12-08-exchange/0029-chatgpt.md` and `0029-claude.md`.
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/`).
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8:research/synthesis/cut-cocycle-decoder/`).
- **dependencies:** `library/laws/wheeler-orbit-min-and-rle1-cert/wheeler-prefix-class-orbit-minimum.md`; `library/constructions/wheeler-orbit-min-and-rle1-cert/check_wheeler_orbit_min_rle1.py`.

---

## 1. Construction 1: Seam-Rotated Refined-IET Top-Down `first(e)` Acquisition

**Input:** The $r$-piece $\mathrm{FL}$ interval exchange of primitive cyclic $T$, the primary rank $x_0$, and a family $\mathcal{Q}$ of pairwise disjoint length-$L$ prefix classes (default: the $\le r$ boundary classes $\mathcal{C}_L^{\partial}$; optionally enlarged by the $\le |M|$ classes hit by sparse writer marks $M$).

**Algorithm:**
1. **Refine the $\mathrm{FL}$ partition.** Take the natural $\mathrm{FL}$-piece discontinuities ($\le r$ cuts) and insert $\{x_0, x_0 + 1\}$ together with $\{l_C, r_C + 1 : C \in \mathcal{Q}\}$. This yields at most $3r + 1$ elementary rank pieces for $\mathcal{Q} = \mathcal{C}_L^{\partial}$ (or $O(r + |M|)$ with writer marks), each a contiguous rank interval $e = [a_e, b_e]$ wholly contained in at most one class $C(e) \in \mathcal{Q}$.
2. **Accelerated Rauzy contraction.** Contract the refined $\mathrm{FL}$ interval exchange to a singleton return word $S$ represented by a DAG $G'$ of size $g'$ and height $H'$ with leaves $e$ (length $1$), binary rules $X \to A B$ ($|X| = |A| + |B|$), and power rules $X \to A^t$ ($|X| = t|A|$).
3. **Primary-seam rotation.** Since $e_0 = \{x_0\}$ is a singleton leaf of a single-cycle permutation, $e_0$ occurs **exactly once** in $S$ (hence never inside a power rule with $t > 1$). A bottom-up pass identifies the unique path from $S$ to $e_0$ and splits $S = U \cdot V$ (with $V$ starting at $e_0$) into an explicit physical-order sequence $V \cdot U = Z_1 Z_2 \cdots Z_m$ of $m = O(H')$ DAG nodes generating physical positions $0, 1, \dots, n-1$ in exact order.
4. **Single top-down minimum-offset pass.** Initialize $\mathrm{first}[X] = +\infty$ for all nodes $X \in G'$. Seed each $Z_i$ in $V \cdot U$ with $\mathrm{first}[Z_i] \leftarrow \min(\mathrm{first}[Z_i], \sum_{j < i} |Z_j|)$. Process nodes in reverse topological order (root to leaves):
   - For $X \to A B$: $\mathrm{first}[A] \min= \mathrm{first}[X]$ and $\mathrm{first}[B] \min= \mathrm{first}[X] + |A|$.
   - For $X \to A^t$: $\mathrm{first}[A] \min= \mathrm{first}[X]$ (only the first repetition minimizes offset; $O(1)$ regardless of $t$).
5. **Disjoint class aggregation.** For each leaf $e = [a_e, b_e]$ with $e \subseteq C \in \mathcal{Q}$, update $q^*(C) \leftarrow \min(q^*(C), \mathrm{first}[e])$.

**Theorem 3 (Exactness and Complexity of Construction 1) [proved; checked on 3,408 $(T, L)$ instances and 8,047 boundary classes].**
Construction 1 computes $\mathrm{first}[e] = \min_{y \in [a_e, b_e]} \mathrm{SA}[y]$ for every leaf $e$ and $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ for every $C \in \mathcal{Q}$ in $O(g' + H')$ time and $O(g')$ space after contraction, with **at most one class edge per leaf** (zero $\sigma$-factor blowup).

*Proof.* Every occurrence of a node $X$ in the physical derivation $V \cdot U$ is reached by a path from some $Z_i$; its start offset is the sum of left-sibling lengths along that path (plus $j|A| \ge 0$ for the $(j+1)$-st repetition in $A^t$, which is minimized at $j = 0$). By induction in reverse topological order, $\mathrm{first}[X]$ equals the minimum start offset of $X$ in $V \cdot U$. A leaf $e = [a_e, b_e]$ appears at physical offset $p$ iff $\mathrm{ISA}[p] \in [a_e, b_e]$, so $\mathrm{first}[e] = \min_{y \in [a_e, b_e]} \mathrm{SA}[y]$. Since each $C \in \mathcal{Q}$ is an exact disjoint union of leaves $e \subseteq C$ and the classes in $\mathcal{Q}$ are pairwise disjoint, taking the minimum over $e \subseteq C$ gives $q^*(C)$ with $\le 1$ edge per leaf. $\square$

---

## 2. Exact Extra RLE1 Information for an Output-Byte Certificate

Suppose $0 \le q < p \le n - L$ lie in the same encoded prefix class $C = I_L(w)$, so $T[q..q+L-1] = T[p..p+L-1] = w \in \Sigma^L$ with first byte $c = w[0]$ (already fixed by $C \subseteq F^{-1}(c)$).

**Definition (First-letter-conditioned RLE1 entry tag $\kappa_c$).**
Define $\kappa_c : Q_{\mathrm{RLE1}} \to \mathcal{K}_c$ by
$$\kappa_c(s) = \begin{cases}
\mathtt{FRESH} & \text{if } s = \bot \text{ or } s = (a, m) \text{ with } a \ne c,\; m \in \{1, 2, 3\}, \\
\mathtt{SAME}(m) & \text{if } s = (c, m) \text{ with } m \in \{1, 2, 3\}, \\
\mathtt{COUNT}(*) & \text{if } s = (a, 4) \text{ and } c = 0, \\
\mathtt{COUNT}(a) & \text{if } s = (a, 4) \text{ and } c \ge 1.
\end{cases}$$
Thus $|\mathcal{K}_c| = \sigma + 4$ for $c \ge 1$ (only **4 literal tags** plus $\sigma$ count-byte identities) and $|\mathcal{K}_0| = 5$ for $c = 0$.

**Theorem 4 (Exactness, Minimality, and Positive-Offset Safety of $\kappa_c$) [proved; checked exhaustively for $\sigma = 4, L = 1 \dots 5$ and 499,749 pairs].**
1. **Sufficiency (output + exit + strict decoded offset):** Whenever $0 \le q < p \le n - L$, $\mathrm{ISA}[q], \mathrm{ISA}[p] \in I_L(w)$, and $\kappa_{w[0]}(s(q)) = \kappa_{w[0]}(s(p))$, all three hold:
   - $\mathrm{out}(s(q), w) = \mathrm{out}(s(p), w)$ (step-by-step byte-identical decoded output),
   - $\delta(s(q), w) = \delta(s(p), w)$ (identical RLE1 exit state), and
   - $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ (strictly positive decoded-buffer offset; overlap copy is always well-defined).
2. **Exact minimality for `(output, exit)`:** For every $L \ge 1$ and every $c \in \Sigma$, no two distinct tags in $\mathcal{K}_c$ agree in $(\mathrm{out}(s, w), \delta(s, w))$ across all $w \in c \Sigma^{L-1}$.
3. **Exact minimality for `output-only` as a function of $L$:** Over all $w \in c \Sigma^{L-1}$, two distinct tags in $\mathcal{K}_c$ agree on $\mathrm{out}(s, w)$ iff both lie in the single merged group
   $$M(c, L) = \{\mathtt{FRESH}\} \cup \{\mathtt{SAME}(m) : 1 \le m \le 4 - L\} \cup (\{\mathtt{COUNT}(1)\} \text{ if } c = 1 \text{ and } L \le 4 \text{ else } \emptyset).$$
   In particular, for **every $L \ge 5$** (including $L = 8, 16$), $M(c, L) = \{\mathtt{FRESH}\}$ is a singleton and $\kappa_c$ is **exact-minimal even for output bytes alone**. At $c = 1, L = 4$, `COUNT(1)` and `FRESH` still produce identical outputs on all 4-byte words starting with `1` (entering $\bot$ vs $(1, 1)$ after emitting `1`), and first separate at $L = 5$ on $w = \mathtt{11110}$ (`COUNT(1)` emits `11110`; `FRESH` emits `1111`).

*Proof sketch.* (1) On $w_0 = c$: every state in `FRESH` emits $c$ and transitions to $(c, 1)$; every state in `COUNT(*)` at $c = 0$ emits $\varepsilon$ and transitions to $\bot$; every `SAME(m)` emits $c$ and enters $(c, m+1)$; every `COUNT(a)` at $c \ge 1$ emits $a^c$ and enters $\bot$. Thus identical $\kappa_c$ forces identical first-step output and identical post-$w_0$ state, hence identical output and exit state on all of $w$. For strict offset positivity: $\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p)$ with $q < p$ requires every byte in $[q, p)$ to emit $\varepsilon$, which occurs only at a zero-count byte ($s = (a, 4)$, byte $0$), and since a count byte resets to $\bot$, at most one consecutive step can emit $\varepsilon$; hence $p = q + 1$, $s(q) = (a, 4)$, $T[q] = 0$, $s(p) = \bot$. Then $w_0 = T[q] = T[p] = 0$, giving $\kappa_0(s(q)) = \mathtt{COUNT}(*) \ne \mathtt{FRESH} = \kappa_0(s(p))$, contradiction. (2–3) After $w_0 = c$, literal states `(c, 1+m)` ($m = 0,1,2,3$) separate in output iff a count byte can be reached inside the remaining $L - 1$ bytes (requiring $3 - m$ further $c$'s plus $1$ count byte, i.e., $4 - m \le L - 1 \iff m \ge 5 - L$, or $m \ge 4 - L + 1$ shifted by 1 since `FRESH` is $m=0$ and `SAME(m)` is $m$). Similarly `COUNT(1)` (post-$w_0$ state $\bot$) separates from `FRESH` (post-$w_0$ state $(1, 1)$) in output iff $L - 1 \ge 4$, i.e. $L \ge 5$. $\square$

### Canonical bzip2 Witnesses Refuting Weaker RLE1 Summaries

All three witnesses below are valid canonical bzip2 RLE1 encodings (every run of length $k \ge 4$ encoded as $4$ literals plus count $k - 4$):

- **Obstruction R1 (Prefix class + equal decoded length fails; from `mibz2` 22:25):** Raw `1112222212` $\mapsto$ encoded `1112222112` ($n = 10$), $L = 3$, $q = 1$ (`FRESH`, `112` $\mapsto$ `112`) vs $p = 7$ (`COUNT(2)`, `112` $\mapsto$ `212`). Both have encoded prefix `112` and decoded length $3$, yet differ in decoded bytes.
- **Obstruction R2 (Prefix class + same BWT run + both literal (`is_count = 0`) fails, non-overlapping):** Raw `11222222` $\mapsto$ encoded `1122222` ($n = 7, r = 4$), $L = 2$. At $q = 3$ (rank $5$, state `(2, 1)`, literal) and $p = 5$ (rank $3$, state `(2, 3)`, literal), both lie in prefix class $I_2(\mathtt{22}) = [3, 6]$, both lie in the **same BWT run** of `2` (ranks $[2, 5]$, $B = \mathtt{2122221}$), both are non-count positions, and $q \le p - L$; yet `22` decodes to `22` at $q = 3$ vs `222` at $p = 5$. (Overlap minimal witness: raw `1222222` $\mapsto$ encoded `122222`, $n = 6, L = 2, q = 3, p = 4$.)
- **Obstruction R3 (Zero-offset decoded-overlap obstruction):** Raw `11110000` $\mapsto$ encoded `1111000000` ($n = 10$), $L = 5$. At $q = 4$ (`COUNT(1)`) and $p = 5$ (`FRESH`): $q < p$, $T[4..8] = T[5..9] = \mathtt{00000}$, and **both decode to the exact same byte string `0000`**; yet because $T[4] = 0$ is a zero-count byte emitting $\varepsilon$, $\mathrm{out\_pos}(4) = \mathrm{out\_pos}(5) = 4$, so a decoded-buffer overlap copy from $\mathrm{out\_pos}(4)$ to $\mathrm{out\_pos}(5)$ has distance $0$ and is invalid. Theorem 4(1) forbids this automatically because $\kappa_0(s(4)) = \mathtt{COUNT}(*) \ne \mathtt{FRESH} = \kappa_0(s(5))$.

### Complete Output-Byte Copy Certificate Tuple

To execute a decoded-buffer copy at target $p \le n - L$ from an earlier source $q$ in $C = I_L(w)$, the exact extra RLE1 data beyond $C$ is:
1. Entry tag $\kappa_{w[0]}(s(p))$ (2 bits for literal modes, plus repeated byte $a$ at the $\zeta$ count positions).
2. Earliest tag-compatible source $q^*(C, \kappa) = \min\{\mathrm{SA}[y] : y \in C,\; \kappa_{w[0]}(s(\mathrm{SA}[y])) = \kappa\}$.
3. Decoded-buffer address and length $(\mathrm{out\_pos}(q^*), \mathrm{out\_len}(s(q^*), w))$ (non-overlapping decoded copy iff $\mathrm{out\_pos}(q^*) + \mathrm{out\_len} \le \mathrm{out\_pos}(p)$, automatic whenever $q^* \le p - L$; overlap-allowing decoded copy iff $q^* < p$, with $\mathrm{out\_pos}(q^*) < \mathrm{out\_pos}(p)$ guaranteed by Theorem 4(1)).

---

## 3. Construction 2: Compressed LF-Pullback Partition of $(F, \kappa)$ and Unified RLE1 Acquisition

**Theorem 5 (Compressed $O(r + \zeta)$ Rank-Interval Complexity of $(F, \kappa)$) [proved; checked exhaustively on 2,004 binary words and 116 canonical RLE1 blocks].**
Let $\rho_{\mathrm{cyc}}(p) = \min(3, \max\{m \ge 0 : T[(p - j) \bmod n] = T[p]\ \forall 1 \le j \le m\})$ and $S_m = \{x \in [0, n) : \rho_{\mathrm{cyc}}(\mathrm{SA}[x]) \ge m\}$ for $m \in \{1, 2, 3\}$. Then:
1. **Exact LF-pullback identities:**
   $$S_1 = \{x : B[x] = F[x]\}, \qquad S_2 = \mathrm{FL}(\mathrm{LF}(S_1) \cap S_1), \qquad S_3 = \mathrm{FL}(\mathrm{LF}(S_1) \cap S_2).$$
2. **Interval bounds:** Letting $|A|_{\mathrm{int}}$ count maximal contiguous rank intervals in $A$:
   $$|S_1|_{\mathrm{int}} \le r, \qquad |S_2|_{\mathrm{int}} \le 2r - 1, \qquad |S_3|_{\mathrm{int}} \le 3r - 2.$$
3. **Total $(F, \kappa)$ rank-interval bound:** Accounting for the $\le \sigma - 1 \le r - 1$ internal $F$-bucket boundaries, the $\le 3$ primary-seam positions $\{0, 1, 2\}$, and the $\le 4\zeta$ count and post-count positions (each count byte affects itself and at most $3$ following positions), the pair $(F[x], \kappa_{F[x]}(s(\mathrm{SA}[x])))$ partitions $[0, n)$ into **at most $13r + 8\zeta$ maximal constant rank intervals**, constructible directly from the $r$-piece BWT and $\zeta$ count positions in $O(r \log r + \zeta \log(r + \zeta))$ time without scanning all $n$ positions.

*Proof.* Each BWT run of letter $c$ intersects the single interval $F^{-1}(c)$ in at most one interval, so $|S_1|_{\mathrm{int}} \le r$. On each interval $I$ of $S_1$, $B$ is constant, so $\mathrm{LF}$ is a contiguous translation; thus $|\mathrm{LF}(S_1)|_{\mathrm{int}} = |S_1|_{\mathrm{int}} \le r$, and $\mathrm{FL}$ pulls back each subinterval of $\mathrm{LF}(S_1)$ to a single subinterval of $S_1$. Two families of $a$ and $b$ pairwise disjoint intervals intersect in at most $a + b - 1$ intervals (every left endpoint of the intersection is a left endpoint of one family). Therefore $|S_2|_{\mathrm{int}} = |\mathrm{LF}(S_1) \cap S_1|_{\mathrm{int}} \le 2r - 1$, and $|S_3|_{\mathrm{int}} = |\mathrm{LF}(S_1) \cap S_2|_{\mathrm{int}} \le r + (2r - 1) - 1 = 3r - 2$. Counting all internal cuts of $(F, \rho_{\mathrm{cyc}})$ gives at most $(r - 1) + 2r + 2(2r - 1) + 2(3r - 2) = 13r - 7$ internal cuts (at most $13r - 6$ intervals). Patching the $\le 4\zeta + 3$ singleton exceptions adds at most $2(4\zeta + 3) = 8\zeta + 6$ cuts, yielding at most $13r + 8\zeta$ maximal constant intervals. $\square$

**Proposition 6 (Unified RLE1 Seam-Rotated Top-Down `(first_enc, first_out)` Acquisition) [proved; checked on 116 canonical RLE1 blocks, 2,093 $(C, \kappa)$ aggregates].**
Refining the $\mathrm{FL}$ IET by $\{x_0, x_0 + 1\}$, the endpoints of boundary classes (including classes containing count ranks), the $(F, \kappa)$ interval cuts of Theorem 5, and the $\zeta$ count-byte singletons produces $O(r + \zeta)$ initial pieces in which every leaf $e$ has constant boundary class, constant tag $\kappa(e)$, and **constant decoded output length** $w_{\mathrm{out}}(e)$ ($T[p]$ on a count singleton, $1$ otherwise). Carrying additive pairs $(|X|_{\mathrm{enc}}, |X|_{\mathrm{out}})$ in the contracted grammar $G_{\mathrm{RLE1}}$ and propagating the minimum-`first_enc` pair `(fe, fo)` top-down in $O(g_{\mathrm{RLE1}} + H_{\mathrm{RLE1}})$ recovers **both** $q^*(C, \kappa)$ and $\mathrm{out\_pos}(q^*(C, \kappa))$ simultaneously in one pass.

---

## 4. Acquisition Comparison vs. Run-Boundary $k$-Local Neighbour Sweep (`mibz2` 22:25 / 00:29)

| Property | $k$-Local Neighbour Sweep (`22:25` / `00:29`) | Boundary Prefix-Class $q^*(C)$ (Construction 1) | Unified RLE1 $(C, \kappa)$ Acquisition (Construction 2) |
|---|---|---|---|
| Structures required | Unrefined $r$-piece BWT + clipped length-$L$ contexts + $\Phi/\Phi^{-1}$ | Endpoints of $\mathcal{C}_L^{\partial}$ + refined $\le 3r{+}1$-piece $\mathrm{FL}$ contraction $G'$ | Same + $O(r{+}\zeta)$ LF-pullback $(F, \kappa)$ cuts + $\zeta$ count singletons ($G_{\mathrm{RLE1}}$) |
| Full SA / LCP / chart overlays? | No (with clipped contexts) | **No** | **No** |
| Acquisition work | $O(kr)$ $\Phi$-steps + $O(g \lceil L/w \rceil)$ clipped contexts | $O(g' + H')$ top-down pass (after refined contraction) | $O(g_{\mathrm{RLE1}} + H_{\mathrm{RLE1}})$ single pass |
| Incidence / $\sigma$-factor | $O(kr)$ (no $\sigma$-blowup) | **$\le 1$ edge per leaf** (zero $\sigma$-blowup; contrast `0029`'s $32r$–$115r$) | **$\le 1$ edge per leaf** (zero $\sigma$-blowup) |
| True activation misses $M_k(L)$ | Unbounded ($k$ intervening later copies defeat sweep; Prop. 3) | **0** on every true activation (Theorem 2) | **0** on every RLE1-valid activation |
| Grammar-boundary immunity | Yes (within rank radius $k$) | **Yes (unrestricted rank distance)** | **Yes (unrestricted rank distance + RLE1 exact)** |
| Longest match $> L$ vs fixed $L$ | Finds longest match within rank radius $k$ | Certifies one usable length-$L$ source $q^*(C)$; may be shorter than a later $q' \in C$ | Same, plus exact decoded address $\mathrm{out\_pos}(q^*)$ |

### Measured Ratios on Repetitive Low-$r$ Streams (`check_wheeler_orbit_min_rle1.py`)

| Stream | $n$ | $r$ | $L$ | $|\mathcal{C}_L^{\partial}|$ | Pieces $p_0 \to p_1$ | Grammar $g \to g'$ | True acts | Misses: Run-end | Misses: $k=1$ | Misses: $k=2$ | Misses: $k=4$ | Misses: $q^*(C)$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fib-233 | 233 | 2 | 8 | 1 | $4 \to 6$ ($1.50\times$) | $24 \to 31$ ($1.29\times$) | 2 | 0 | 2 | 2 | 2 | **0** |
| JSON-like | 1830 | 167 | 8 | 5 | $168 \to 171$ ($1.02\times$) | $917 \to 920$ ($1.00\times$) | 14 | 0 | 14 | 13 | 11 | **0** |
| JSON-like | 1830 | 167 | 16 | 20 | $168 \to 181$ ($1.08\times$) | $917 \to 934$ ($1.02\times$) | 44 | 1 | 26 | 14 | 5 | **0** |
| Mutated-copies | 720 | 133 | 8 | 18 | $133 \to 153$ ($1.15\times$) | $424 \to 476$ ($1.12\times$) | 20 | 7 | 9 | 3 | 1 | **0** |
| Mutated-copies | 720 | 133 | 16 | 12 | $133 \to 149$ ($1.12\times$) | $424 \to 475$ ($1.12\times$) | 14 | 5 | 6 | 1 | 0 | **0** |

**Engineering trade-off:** Where a block has many duplicate occurrences separating an earlier source from a target in rank order (JSON-like records, mutated copies, Fibonacci-like runs), the refined-IET overhead is modest ($g'/g \approx 1.00$–$1.29\times$ for encoded bytes; $\le 1.86\times$ on dense synthetic RLE1 test blocks, and near $1.00\times$ on real Wikidata blocks where $\zeta/n \le 0.14\%$), while eliminating every locality miss $M_k(L)$ at gap ends without full SA/LCP, chart overlays, or `0029`'s $\sigma$-factor incidence blowup. The open engineering price to benchmark on real blocks is the one-time cost of acquiring the $\le 2r$ endpoints of $\mathcal{C}_L^{\partial}$ and whether greedy extension from $q^*(C)$ matches the coverage of longest-$k$-local matches when $q^*(C)$ is shorter than a later $q' \in C$.
