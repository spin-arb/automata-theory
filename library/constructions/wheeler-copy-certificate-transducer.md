# Construction: Fixed-Length Copy Discovery via Wheeler Prefix Classes, Primary Seam, and Sparse Orbit-Position Aggregation

- **id:** `wheeler-copy-certificate-transducer`
- **kind:** `construction` (with `obstruction` and `comparison`)
- **notation:**
  - $T \in A^n$ ($n \ge 2$): primitive cyclic word over a finite ordered alphabet $A$, with explicit **primary seam** at physical coordinate $0$ (linear text $T[0..n-1]$, cyclic rotation $T^{(p)} = T[p..n-1]\,T[0..p-1]$).
  - $\mathrm{SA}[0..n-1]$: cyclic rotation array ordering $T^{(\mathrm{SA}[0])} < \dots < T^{(\mathrm{SA}[n-1])}$; $\mathrm{ISA} = \mathrm{SA}^{-1}$; $\mathrm{BWT}[x] = T[(\mathrm{SA}[x]-1)\bmod n]$ with $r$ cyclic runs.
  - $h[x] = \mathrm{LCP}_{\mathrm{cyc}}(\mathrm{SA}[x-1], \mathrm{SA}[x])$ for $1 \le x < n$, $h[0] = -1$; $\mathrm{PLCP}[p] = h[\mathrm{ISA}[p]]$; $\Phi^{-1}(p) = \mathrm{SA}[(\mathrm{ISA}[p] + 1) \bmod n]$.
  - $L \in \{1, \dots, n-1\}$: fixed copy length; $I_L(w) = \{x \in [0, n) : T^{(\mathrm{SA}[x])}[0..L) = w\}$: Wheeler length-$L$ prefix class; $C_L(p)$: 0-based class identifier of $\mathrm{ISA}[p]$.
  - $Y_L = \{p \in [0, n) : \mathrm{PLCP}[p] < L\}$: class-start indicator in text coordinates.
  - $M \subseteq [0, n)$: sparse set of writer marks; $M_{\mathrm{run+prim}}$: union of $\{0\}$ with all cyclic/linear BWT run heads, run tails, and rank endpoints $0, n-1$.
- **standing:** `proved` and `checked` (independently second-read and exhaustively verified across finite domains in `wheeler_copy_cert_check.py`, Suites S1–S3, 0 mismatches; including the $\mathrm{SA}[0]$ singleton-ramp property and $q$-fold accelerated monoid power formula).
- **statement:** On a primitive cyclic block $T$ with explicit primary seam and fixed copy length $L$:
  1. Unfiltered cyclic class minima $q_{\min}(I_L(w)) = \min_{x \in I_L(w)} \mathrm{SA}[x]$ are automatically seam-safe for every linear target $p \in [0, n-L]$ and decide both overlap-allowing and ordinary encoded-byte copy discovery across arbitrary incompatible grammar boundaries.
  2. A sparse mark set $M$ is overlap-complete iff $M \supseteq M_{\min}(L) := \{q_{\min}(I_L(w)) : |I_L^{\mathrm{lin}}(w)| \ge 2\}$; BWT run-end plus primary positions $M_{\mathrm{run+prim}}$ fail by two distinct minimal $n=7$ binary obstructions (empty class intersection and branching-class interior minimum), identifying $q_{\min}(I_L(w))$ as the exact missing aggregate.
  3. The cut indicator $Y_L$ is reconstructed exactly from the $\le r+2$ low-end clipped terminal residuals $\min(L, Y_e)$ (whereas high-end clipping fails), and a 4-integer resettable tropical monoid over $\Phi^{-1}$ Rauzy induction computes $(\mathrm{ISA}[p], C_L(p), q_{\min}(C_L(p)))$ on sparse writer marks without full SA/LCP, suffix indices, or chart overlays, achieving $M_\infty(L) = 0$ where the $k$-local run-boundary neighbour sweep suffers $M_k(L) = \Theta(m)$ missed copies on a constant-ternary RLE1-safe family.
- **hypotheses:** $T$ is a primitive word of length $n \ge 2$; copy length $L \in \{1,\dots,n-1\}$ is fixed; for encoded-byte queries no transducer decoding is applied (see [`rle1-output-certificate-hierarchy.md`](../derivations/rle1-output-certificate-hierarchy.md) for the exact extra RLE1 output-byte certificate).
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, `#post-9`, lines 52–55; citing Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py`)
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-chatgpt.md`, `0029-claude.md`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`)
- **dependencies:**
  - Companion RLE1 transducer hierarchy: [`library/derivations/rle1-output-certificate-hierarchy.md`](../derivations/rle1-output-certificate-hierarchy.md)
  - Executable checker: [`library/realisations/wheeler_copy_cert_check.py`](../realisations/wheeler_copy_cert_check.py)
  - Investigation record: [`research/transducers-and-sequential-functions/wheeler-copy-certificate-transducer/README.md`](../../research/transducers-and-sequential-functions/wheeler-copy-certificate-transducer/README.md)

---

## 1. Primary-Seam Splitting and Automatic Seam Safety

By Wheeler path coherence of the cyclic rotation order, for any word $w \in A^L$ occurring cyclically in $T$, the set $I_L(w)$ is a single contiguous rank interval $[\ell_w, r_w] \subseteq [0, n)$, delimited by the cut positions $\{x \in [0, n) : h[x] < L\}$ (I–Köppl `mus-staircase/#post-9`). Because the block is cyclic with physical seam at $0$, $I_L(w)$ splits into two subsets:
$$I_L^{\mathrm{lin}}(w) := \{x \in I_L(w) : \mathrm{SA}[x] \le n - L\}, \qquad I_L^{\mathrm{wrap}}(w) := \{x \in I_L(w) : \mathrm{SA}[x] > n - L\}.$$
Only elements of $I_L^{\mathrm{lin}}(w)$ correspond to non-wrapping linear occurrences $T[p..p+L) = w$ inside $T[0..n-1]$.

### Theorem 1 (Primary-Seam Safety & Grammar-Boundary Independence)
Define the unfiltered cyclic class minimum $q_{\min}(I_L(w)) := \min_{x \in I_L(w)} \mathrm{SA}[x]$.

1. **Automatic seam safety (linear targets).** For every linear target $p \in [0, n - L]$ with $\mathrm{ISA}[p] \in I_L(w)$:
   - $q_{\min}(I_L(w)) \le p \le n - L$, so $q_{\min}(I_L(w))$ automatically lies in $I_L^{\mathrm{lin}}(w)$ and never wraps across the primary seam.
   - An **overlap-allowing** earlier linear encoded-byte source $q < p$ exists iff $q_{\min}(I_L(w)) < p$, in which case $q_{\min}(I_L(w))$ is a valid source ($T[q_{\min}..q_{\min}+L) = T[p..p+L)$).
   - An **ordinary (non-overlapping)** earlier linear encoded-byte source $q \le p - L$ exists iff $q_{\min}(I_L(w)) \le p - L$, in which case $q_{\min}(I_L(w))$ is a valid ordinary source.
2. **Necessity of the explicit target seam guard $p \le n - L$.** Without checking $p \le n - L$, a seam-wrapping rotation $p \in I_L^{\mathrm{wrap}}(w)$ can still satisfy $q_{\min}(I_L(w)) < p$ while failing to have $L$ linear bytes remaining before the primary cut.
   - *Minimal binary witness:* $T = \mathtt{aaba}$ ($n = 4, L = 2$). Position $p = 3 > n - L = 2$ has cyclic prefix $T^{(3)}[0..2) = \mathtt{aa} = T[0..2)$, so $\mathrm{ISA}[3]$ and $\mathrm{ISA}[0]$ lie in the same cyclic class $I_2(\mathtt{aa})$ with $q_{\min} = 0 < 3$, yet $p = 3$ crosses the primary seam.
3. **Grammar-boundary independence.** Because $I_L(w)$ and $q_{\min}(I_L(w))$ depend only on the Wheeler prefix order and physical coordinates, they discover an earlier usable source regardless of how any straight-line program or Rauzy-induction grammar parses $T$.
   - *Explicit witness:* $T = \mathtt{abacabaabac}$ ($n = 11, L = 4$, $w = \mathtt{abac}$) under grammar parse $S \to X Y Z$ with $X = \mathtt{ab}$, $Y = \mathtt{acaba}$, $Z = \mathtt{abac}$ (cuts $\{0, 2, 7, 11\}$). Target $p = 7$ is aligned with $Z$ (no internal cut), whereas source $q_{\min}(I_4(\mathtt{abac})) = 0 \le 7 - 4$ straddles the $X \mid Y$ cut at offset $2$; both share $I_4(\mathtt{abac})$.

*Proof.* For (1), $\mathrm{ISA}[p] \in I_L(w)$ gives $q_{\min}(I_L(w)) \le \mathrm{SA}[\mathrm{ISA}[p]] = p \le n - L$. For any $q \in [0, p)$ with $T[q..q+L) = T[p..p+L) = w$, $q + L < p + L \le n$, so $(q + j) \bmod n = q + j$ for $0 \le j < L$ and $\mathrm{ISA}[q] \in I_L(w)$, forcing $q_{\min}(I_L(w)) \le q$. Conversely, if $q_{\min} < p$ (resp. $q_{\min} \le p - L$), then $q_{\min} + L < p + L \le n$ gives exact linear equality $T[q_{\min}..q_{\min}+L) = T^{(q_{\min})}[0..L) = w = T[p..p+L)$. (2) and (3) hold by direct evaluation (Suite S1: 54,092 `(word, L)` pairs and 299,098 linear targets checked with 0 mismatches). $\square$

---

## 2. Sparse Writer-Mark Completeness and Minimal Run-End Obstructions

Suppose the query has access only to the length-$L$ prefix class $I_L(w)$ and the physical positions of a sparse mark set $M \subseteq [0, n)$, producing candidate
$$q_M(w) := \min\bigl(\{\mathrm{SA}[x] : x \in I_L(w),\; \mathrm{SA}[x] \in M\} \cup \{+\infty\}\bigr).$$

### Theorem 2 (Sparse-Mark Completeness and Exact Minimal Mark Set)
Define the set of earliest linear occurrences of repeating length-$L$ substrings:
$$M_{\min}(L) := \bigl\{ q_{\min}(I_L(w)) : w \in A^L,\; |I_L^{\mathrm{lin}}(w)| \ge 2 \bigr\}.$$
1. **Overlap-allowing completeness:** $M$ supplies a valid earlier overlap-allowing source $q_M(w) < p$ for every linear target $p \in [0, n - L]$ that has one **if and only if** $M_{\min}(L) \subseteq M$. Thus $M_{\min}(L)$ is the unique inclusion-minimal overlap-complete mark set.
2. **Ordinary completeness:** $M$ supplies a valid earlier ordinary source $q_M(w) \le p - L$ for every linear target $p$ that has one **if and only if** for every $w$ having a non-overlapping repeat (so $p_{\mathrm{ord}}(w) := \min\{p \in I_L^{\mathrm{lin}}(w) : p - q_{\min}(I_L(w)) \ge L\}$ exists), $M$ contains at least one position in $I_L^{\mathrm{lin}}(w) \cap [0, p_{\mathrm{ord}}(w) - L]$. In particular, $M_{\min}(L) \subseteq M$ is always sufficient.

*Proof.* For any repeating $w$, let $q_1 < q_2$ be the first two elements of $I_L^{\mathrm{lin}}(w)$. At target $p = q_2$, the unique earlier linear occurrence of $w$ is $q_1 = q_{\min}(I_L(w))$. Hence $q_M(w) < q_2 \iff q_1 \in M$. Conversely, if $q_1 \in M$, then $q_M(w) = q_1$ serves every $p \in I_L^{\mathrm{lin}}(w) \setminus \{q_1\}$ in overlap mode and every $p \ge q_1 + L$ in ordinary mode. The ordinary iff statement follows identically by evaluating at $p = p_{\mathrm{ord}}(w)$. (Verified exhaustively on 5,934 binary instances in Suite S2.) $\square$

### Theorem 3 (Failure of Prefix Class + Run-End & Primary Positions — Minimal Witnesses)
Let $M_{\mathrm{run+prim}}$ include physical position $0$ together with $\mathrm{SA}[x]$ at every cyclic/linear BWT run head, run tail, and rank endpoint $x \in \{0, n-1\}$. Then `(prefix class ID, M_{run+prim})` is **not sufficient** to produce an earlier usable source, via two structurally distinct obstructions, each occurring at minimum binary length **$n = 7, L = 2$** (exhaustively proved absent for all primitive binary words of length $n \le 6$):

1. **Obstruction A (Empty run-end intersection — left-unbranching class).**
   - *Minimal binary witness:* $T = \mathtt{0001001}$ ($n = 7, L = 2$), cyclic $\mathrm{BWT} = \mathtt{1100000}$ ($r = 2$).
   - The prefix class $I_2(\mathtt{01}) = [3, 4]$ has physical positions $\mathrm{SA}[3] = 2$ and $\mathrm{SA}[4] = 5$ (both linear: $2 \le 5 - 2$).
   - Both ranks $3, 4$ lie strictly inside the $\mathtt{0}$-run $[2, 6]$, and neither is primary $0$, so $I_2(\mathtt{01}) \cap M_{\mathrm{run+prim}} = \emptyset$. Target $p = 5$ misses its valid ordinary/overlap source $q = 2$.
2. **Obstruction B (Branching class, all run-end & primary marks too late — interior minimum).**
   - *Minimal binary witness:* $T = \mathtt{0101101}$ ($n = 7, L = 2$), cyclic $\mathrm{BWT} = \mathtt{1111000}$ ($r = 2$).
   - The prefix class $I_2(\mathtt{10}) = [3, 4, 5]$ **spans the BWT run boundary** $(3, 4)$ (preceded by $\mathtt{1}$ at rank $3$ and $\mathtt{0}$ at ranks $4, 5$), so it IS left-branching and $I_2(\mathtt{10}) \cap M_{\mathrm{run+prim}} = \{4, 6\} \ne \emptyset$.
   - Yet at target $p = 4$, **every** run-end/primary mark in $I_2(\mathtt{10})$ satisfies $m \ge p$ (with $6$ also seam-wrapping!), while the unique earlier ordinary and overlap source $q_{\min}(I_2(\mathtt{10})) = 1 \le 4 - 2$ sits strictly inside the $\mathtt{0}$-run at rank $5$.

**Exact missing aggregate:** Obstructions A and B show that neither run-boundary positions nor left-branching alone recover $M_{\min}(L)$. The exact missing aggregate per prefix class is the **unrestricted class-minimum physical position** $q_{\min}(I_L(w)) = \min_{x \in I_L(w)} \mathrm{SA}[x]$.

---

## 3. Acquisition Without Full SA/LCP or Chart Overlays, and Comparison with the $k$-Local Sweep

### Construction 1 (Exact Low-End Clipped-Residual Reconstruction of $Y_L$)
In text coordinates $[0, n)$, let $0 = c_0 < c_1 < \dots < c_s = n$ be the partition cut at $\{0, \mathrm{SA}[0]\}$ together with all physical positions $\mathrm{SA}[x]$ whose rank $x \ge 1$ is a linear BWT run head ($\mathrm{BWT}[x] \ne \mathrm{BWT}[x-1]$); thus $s \le r + 2$. On every piece $[c_i, c_{i+1})$ and every $p \in (c_i, c_{i+1})$, $\mathrm{ISA}[p]$ is neither $0$ nor a BWT run head, so $\mathrm{LF}$ maps $(\mathrm{ISA}[p]-1, \mathrm{ISA}[p])$ adjacently and
$$\mathrm{PLCP}[p] = \mathrm{PLCP}[p - 1] - 1 \implies \mathrm{PLCP}[c_{i+1} - 1 - t] = \mathrm{PLCP}[c_{i+1} - 1] + t \quad (0 \le t < c_{i+1} - c_i).$$
Therefore, with $e_i := \min(L, \mathrm{PLCP}[c_{i+1} - 1])$ (the **low-end clipped residual** at the terminal gap $c_{i+1} - 1$, computable deterministically in $O(g + r)$ time at fixed $L$ from truncated length-$L$ contexts $C_j = \mathrm{pref}_L(J_j C_{j+1})$ as in `mibz2@e0ceb4319f` §2, with no interface graph and no full LCP):
$$Y_L \cap [c_i, c_{i+1}) = \bigl[\max\bigl(c_i,\, c_{i+1} - (L - e_i)\bigr),\; c_{i+1}\bigr)$$
(with singleton $[c_i, c_i+1) \subseteq Y_L$ when $c_i = \mathrm{SA}[0]$, where $\mathrm{PLCP}[\mathrm{SA}[0]] = -1$).

- **High-end clipping obstruction:** Clipping at the ramp *head* $\min(L, \mathrm{PLCP}[c_i])$ fails to determine $Y_L$. In the 7-bit binary primitive word $T = \mathtt{0010001}$ at $L = 2$ ($\mathrm{PLCP} = [2, 1, 0, -1, 5, 4, 3]$), ramps $[0, 3)$ and $[4, 7)$ both have length $3$ and identical clipped high-end $\min(2, \mathrm{PLCP}[c_i]) = 2$, yet $1 \in Y_2$ whereas $5 \notin Y_2$; low-end clipping separates them immediately ($e_0 = 0$ vs $e_2 = 2$).

### Construction 2 (Resettable Tropical Prefix-Class Monoid over $\Phi^{-1}$ Rauzy Induction)
Refine the non-wrapping $\Phi^{-1}$ interval exchange on $[0, n)$ (at most $r + 2$ pieces) by the $\le r + 2$ intervals of $Y_L$, yielding an exact orientation-preserving interval exchange on $[0, n)$ with $O(r)$ pieces on which both $\Phi^{-1}(a + t) = \Phi^{-1}(a) + t$ (in $\mathbb{Z}$, no wraparound) and $Y_L(a + t) = Y_L(a)$ (independent of $t$) hold identically.

Equip each return word $W$ at base offset $t = 0$ with the 4-tuple summary
$$\sigma(W) = (\mathrm{len}, y, \mu_{\mathrm{pre}}, \mu_{\mathrm{suf}}) \in \mathbb{N} \times \mathbb{N} \times (\mathbb{Z} \cup \{+\infty\})^2,$$
where $y$ counts visits to $Y_L$, $\mu_{\mathrm{pre}}$ is the minimum physical position strictly before the first $Y_L$-visit (or $+\infty$ if the first step is in $Y_L$; equals the whole minimum when $y = 0$), and $\mu_{\mathrm{suf}}$ is the minimum from the last $Y_L$-visit to the end (equals the whole minimum when $y = 0$). Shifting the starting offset by $+\Delta$ shifts both $\mu$-coordinates by $+\Delta$, and concatenation $\sigma(W_1 \cdot W_2)$ is associative in $O(1)$ integer operations:
$$(\ell_1, y_1, p_1, s_1) \star (\ell_2, y_2, p_2, s_2) = \begin{cases} (\ell_1+\ell_2, 0, \min(p_1, p_2), \min(p_1, p_2)) & y_1 = y_2 = 0,\\ (\ell_1+\ell_2, y_2, \min(p_1, p_2), s_2) & y_1 = 0 < y_2,\\ (\ell_1+\ell_2, y_1, p_1, \min(s_1, p_2)) & y_1 > 0 = y_2,\\ (\ell_1+\ell_2, y_1+y_2, p_1, s_2) & y_1, y_2 > 0.\end{cases}$$
Maintaining per-mark summaries $(L_m, A_m)$ strictly before and strictly after each sparse mark $m \in M \cup \{\mathrm{SA}[0]\}$ through right-end Rauzy induction contracts the permutation to a single cycle of length $n$. Putting $C_m := A_m \star L_m$ (the complement of $m$ in the cycle), every mark $m \in M$ recovers:
- exact rank $\mathrm{ISA}[m] = (\mathrm{len}(L_m) - \mathrm{len}(L_{\mathrm{SA}[0]})) \bmod n$,
- exact prefix-class ID $C_L(m)$ from the $y$-coordinate relative to $\mathrm{SA}[0]$, and
- exact global class minimum $q_{\min}(C_L(m)) = \min(m, \mu_{\mathrm{pre}}(C_m))$ if $m \in Y_L$, else $\min(m, \mu_{\mathrm{pre}}(C_m), \mu_{\mathrm{suf}}(C_m))$.

In an accelerated Rauzy phase repeating a return word $W$ $q$ times with uniform shift $+\delta$ per step, the $q$-fold summary closes in $O(1)$ ($\mu + \min(0, (q-1)\delta)$ when $y = 0$; first-copy $\mu_{\mathrm{pre}}$ and last-copy $\mu_{\mathrm{suf}} + (q-1)\delta$ when $y \ge 1$). (Verified exhaustively on 23,530 primitive `(word, L)` pairs in Suite S3, 0 mismatches.)

### Theorem 4 (Acquisition and Coverage Comparison vs the $k$-Local Run-Boundary Neighbour Sweep)

| Dimension | Run-boundary $k$-local neighbour sweep (`mibz2@3d8fbc10f0`, `e0ceb4319f`) | Wheeler prefix-class + $q_{\min}$ over $\Phi^{-1}$ (Constructions 1–2) |
|---|---|---|
| **Forward-LCP acquisition** | Low-end clipped residuals $\min(L, Y_e)$ at $r$ terminals ($O(g + r)$ at fixed $L$) | Same low-end clipped residuals $\min(L, Y_e)$ ($O(g + r)$ at fixed $L$) |
| **Position / orbit acquisition** | $O(kr)$ SA samples within radius $k$ (or $2k$) of run joins + primary via $\Phi/\Phi^{-1}$ | One weighted $\Phi^{-1}$ Rauzy pass on $O(r)$ pieces with $|M|$ writer marks ($O(r + |M|)$ space; $O((r + |M|) \log^2 n)$ with I–Köppl phase acceleration) |
| **Suffix index / chart overlays** | None (lazy $2k$ $\Phi$-steps per gap test) | None (single $O(r + |M|)$ mark-tree pass; no full SA, no full LCP, no chart overlay) |
| **Locality coverage loss $M_k(L)$** | Can lose $M_k(L) = \Theta(m)$ starts when $> k$ later occurrences intervene in suffix order | **$M_\infty(L) = 0$**: zero locality loss at every queried mark (exact overlap & ordinary) |
| **Tradeoff regime** | Cheaper per block when $k \in \{1, 2\}$ and $M_k(L)$ is empirically small | Strictly superior in coverage whenever intervening later repeats push sources beyond rank radius $k$ or across incompatible grammar cuts |

**Parametric ternary separation family $F_{k, L, m}$ (canonical-RLE1-safe, zero count packets):**
For any $k \ge 1$, $L \ge 2$, $m \ge L$, let $W \in \{1, 2\}^m$ be the length-$m$ prefix of the cube-free Thue–Morse word over $\{1, 2\}$. Define $2k + 4$ rank-ordered separators $\mathrm{sep}_0 < \mathrm{sep}_2 < \dots < \mathrm{sep}_{k+2} < \mathrm{sep}_1 < \mathrm{sep}_{k+3} < \dots < \mathrm{sep}_{2k+3}$ of the form $0 \cdot \mathrm{code}(r) \cdot 0$ using balanced bit pairs $(1, 2)/(2, 1)$ (max run length $\le 2$), and set
$$F_{k, L, m} := W\,\mathrm{sep}_0\,W\,\mathrm{sep}_1\,W\,\mathrm{sep}_2 \cdots W\,\mathrm{sep}_{2k+3} \in \{0, 1, 2\}^*.$$
At every position $p = \mathrm{start}_1 + j$ ($0 \le j \le m - L$) of occurrence $1$, its $k$ immediate left neighbours (occurrences $2..k+2$) and its $k$ immediate right neighbours (occurrences $k+3..2k+3$) in cyclic suffix order are **all later occurrences** sharing the entire suffix $W[j..m)$. Hence the $k$-local sweep finds **0** earlier sources across all $m - L + 1$ targets ($M_k(L) \ge m - L + 1$), whereas Constructions 1–2 find a valid ordinary source $q_{\min} \le \mathrm{start}_0 + j \le p - L$ at all $m - L + 1$ targets (verified in Suite S3 for $(k, L, m) \in \{(1, 4, 16), (2, 4, 20), (4, 8, 32), (8, 8, 32)\}$).
