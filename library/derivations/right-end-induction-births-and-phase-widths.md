# Right-End Induction: Formal Birth Uniqueness, Twin-Birth Left-Adjacency, and Phase-Width Realisability Obstruction

- **id:** `right-end-induction-births-and-phase-widths`
- **kind:** `derivation`
- **notation:** Sentinel word $T \in \Sigma^*$ with unique minimal character $\$$; BWT (L-column) runs forming initial bands with source order $\prec_{\text{src}}$ (L-order) and image order $\prec_{\text{img}}$ (F-order); interval exchange transformation $T_{\text{LF}} : [0, m) \to [0, m)$; formal alphabet $\hat{\Sigma}_0$, live formal-word basis $\mathcal{L}_t \subseteq \hat{\Sigma}_0^+$, letter-to-letter morphism $\pi : \hat{\Sigma}_0^* \to \Sigma^*$; elementary Nielsen/Rauzy–Veech morphism $\sigma_t : \mathcal{L}_{t+1}^* \hookrightarrow \mathcal{L}_t^*$; winner width $W$ and loser-width sequence $(w_1, \dots, w_k)$.
- **standing:** `proved` (complete standalone proofs of Theorems 1–3 and Corollary 3.1; checked exhaustively on all binary words of length $2 \dots 10$, all ternary words of length $2 \dots 7$, 500 random words of length $10 \dots 40$, and 339 explicit 5-symbol BWT constructions in `library/realisations/phase-slp-checker/check_phase_slp.py`).
- **statement:** For right-end (first-return) induction on a two-order band system / LF interval exchange:
  1. **Unique Formal Births:** When initial bands carry distinct formal letters, the live formal words $\mathcal{L}_t$ form a uniquely decipherable code at every step $t$, no formal word is ever born twice (nor reborn after dying), and every byte-level duplicate birth arises strictly from distinct formal itineraries colliding under $\pi$.
  2. **Twin-Birth Contiguity and Immediate-Left-Adjacency:** Under lexicographic image order, all live bands spelling a given word $W$ form a contiguous interval in image order, and every newly born occurrence of $W = UV$ appears strictly at the extreme left of that interval (so its immediate right successor in image order is an old live twin whenever any live twin exists).
  3. **Universal Realisability of Phase Loser Widths and $\Omega(k)$ Inspection Lower Bound:** For **every** positive integer winner width $W \ge 1$ and **every** positive integer tuple $(w_1, \dots, w_k) \in \mathbb{Z}_{\ge 1}^k$, there is an explicit sentinel word $T(W; w_1, \dots, w_k)$ over the fixed 5-symbol alphabet $\{\$, a, b, c, d\}$ whose LF right-end induction begins with rightmost source band width exactly $W$ and rightmost $k$ image bands of widths exactly $(w_1, \dots, w_k)$. Consequently, right-end induction maintains no monotone order on phase loser widths, and computing a same-winner phase's length $k$ without maintaining auxiliary prefix-sum structures requires inspecting $\Omega(k)$ loser widths in the worst case.
- **hypotheses:** Finite ordered alphabet $\Sigma$ with unique minimal sentinel $\$$ (ensuring distinct cyclic rotations and a single-cycle LF permutation) for Theorems 2–3; arbitrary finite two-order band system with distinct initial formal letters for Theorem 1.
- **sources:**
  - `docs/REMIT.md` (`d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`).
  - `word-algebra-equal-past` (`sources/registry.tsv`, commit `89a99387390ec092b6f8e0f4f377a374301ebdd0`: left-compatibility of lexicographic order).
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (§1: formal births and midpoint left-order) and `0212-claude.md` (Question 2: whether phase length can be found without reading $k$ widths).
- **dependencies:** `phase-native-shared-prefix-slp` (same-winner phases generate phase-SLP rules $\langle U; V_1, \dots, V_k \rangle$).

---

## 1. Right-End Induction on a Two-Order Band System

A **band system** on active length $m \ge 1$ consists of a finite set of bands, each $X$ carrying width $w(X) \ge 1$ ($\sum w(X) = m$), formal word $\hat{s}(X) \in \hat{\Sigma}_0^+$, observed word $s(X) = \pi(\hat{s}(X)) \in \Sigma^+$, a position in **source order** $\prec_{\text{src}}$ partitioning $[0, m)$ into source intervals $I_{\text{src}}(X)$, and a position in **image order** $\prec_{\text{img}}$ partitioning $[0, m)$ into image intervals $I_{\text{img}}(X)$, defining the piecewise translation (interval exchange) $T : [0, m) \to [0, m)$ translating $I_{\text{src}}(X) \to I_{\text{img}}(X)$.

For a word $T_{\text{str}} \in \Sigma^+$ with unique minimal sentinel $\$$, the initial bands are the maximal equal-letter runs of its Burrows–Wheeler transform (L-column), with $\prec_{\text{src}}$ equal to L-column order and $\prec_{\text{img}}$ equal to F-column order (stable sort of L-runs by letter). Each point $x \in [0, m_0)$ corresponds to a sorted rotation $R(x) \in \Sigma^{m_0}$ (strictly increasing in lexicographic order with $x$), and $T_{\text{LF}}$ satisfies $R(T_{\text{LF}}(x)) = \operatorname{letter}(x) \cdot R(x)$ (cyclic left-prepend).

One **elementary right-end induction step** compares the rightmost source band $A$ and rightmost image band $B$ (inducing first return to $[0, m')$):
- **Case 1 (Source wins, $w(A) > w(B)$, hence $A \neq B$):** $m' = m - w(B)$; $A$ keeps its positions with width $w(A) - w(B)$; $B$ is replaced by $C$ of width $w(B)$ with $\hat{s}(C) = \hat{s}(A)\hat{s}(B)$, same source position as $B$, and image position immediately to the right of $A$.
- **Case 2 (Image wins, $w(B) > w(A)$, hence $A \neq B$):** $m' = m - w(A)$; $B$ keeps its positions with width $w(B) - w(A)$; $A$ is replaced by $C$ of width $w(A)$ with $\hat{s}(C) = \hat{s}(A)\hat{s}(B)$, same image position as $A$, and source position immediately to the right of $B$.
- **Case 3 (Tie, $w(A) = w(B)$):** $m' = m - w(A)$. If $A \neq B$, both $A$ and $B$ are replaced by $C$ of width $w(A)$ with $\hat{s}(C) = \hat{s}(A)\hat{s}(B)$, source position of $B$, and image position of $A$. If $A = B$, $A$ is a closed fixed component on $[m', m)$ and is retired with no birth.

A **strict same-winner (source-wins) phase** of length $k$ is a run of $k$ consecutive Case 1 cuts with the same rightmost source band $X$ of initial width $W$ absorbing the rightmost $k$ image bands of widths $w_k, w_{k-1}, \dots, w_1$ (right-to-left) satisfying $\sum_{r=1}^k w_r < W$. Its word effect is the phase-SLP production $\langle \operatorname{word}(X);\, \operatorname{word}(B_1), \dots, \operatorname{word}(B_k) \rangle$.

---

## 2. Theorem 1: Unique Formal Births via Elementary Nielsen Morphisms

**Theorem 1.** Suppose the initial bands carry pairwise distinct formal letters $\mathcal{L}_0 = \hat{\Sigma}_0$. At every step $t \ge 0$, let $\mathcal{L}_t$ be the list of formal words of the live bands. Then:
1. All live bands at step $t$ carry pairwise distinct formal words, and the expansion morphism $\eta_t : \mathcal{L}_t^* \to \hat{\Sigma}_0^*$ is **injective** (so $\mathcal{L}_t$ is a uniquely decipherable code over $\hat{\Sigma}_0$).
2. No formal word $\hat{w} \in \hat{\Sigma}_0^+$ is ever born twice (even if an earlier band carrying $\hat{w}$ was later retired or replaced).
3. Consequently, under any letter-to-letter morphism $\pi : \hat{\Sigma}_0^* \to \Sigma^*$, every duplicate birth of an image word $W \in \Sigma^+$ comes strictly from distinct formal itineraries $\hat{w}_1 \neq \hat{w}_2$ with $\pi(\hat{w}_1) = \pi(\hat{w}_2) = W$.

**Proof.**
Note that $\mathcal{L}_t$ is in general neither a prefix code (Case 1 creates $\{A, AB\}$) nor a suffix code (Case 2 creates $\{AB, B\}$); unique decipherability is the exact invariant preserved across all three cases.

At $t = 0$, $\eta_0 = \mathrm{id}_{\hat{\Sigma}_0^*}$ is injective and the initial bands are distinct letters. Assume inductively that at step $t$, the live bands carry pairwise distinct words forming a code $\mathcal{L}_t$ (i.e. $\eta_t : \mathcal{L}_t^* \hookrightarrow \hat{\Sigma}_0^*$ is injective). Define the one-step substitution $\sigma_t : \mathcal{L}_{t+1}^* \to \mathcal{L}_t^*$ mapping each live symbol of $\mathcal{L}_{t+1}$ to its expansion over $\mathcal{L}_t$, so $\eta_{t+1} = \eta_t \circ \sigma_t$:
- **Case 1 ($A \neq B$, $A$ survives, $B \mapsto C = AB$):** $\sigma_t(C) = AB$ and $\sigma_t(X) = X$ for all $X \in \mathcal{L}_{t+1} \setminus \{C\}$. In any image word $y = \sigma_t(z) \in \mathcal{L}_t^*$, the letter $B$ appears **only** as the second letter of $\sigma_t(C) = AB$ (since $B \notin \mathcal{L}_{t+1}$). Hence scanning $y$ uniquely pairs every occurrence of $B$ with the immediately preceding $A$ to recover $C$, and every remaining letter $X$ recovers $X$. Thus $\sigma_t$ is injective.
- **Case 2 ($A \neq B$, $B$ survives, $A \mapsto C = AB$):** Symmetrically, $A \notin \mathcal{L}_{t+1}$ appears in $\sigma_t(z)$ only as the first letter of $\sigma_t(C) = AB$, so every $A$ pairs uniquely with the immediately following $B$. Thus $\sigma_t$ is injective.
- **Case 3 (Tie, $A \neq B$, $\{A, B\} \mapsto C = AB$):** Neither $A$ nor $B$ lies in $\mathcal{L}_{t+1}$, so every occurrence of $A$ (paired with the following $B$) uniquely recovers $C$. Thus $\sigma_t$ is injective.
- **Case 3 (Tie, $A = B$, retire $A$):** $\sigma_t$ is the inclusion of a subalphabet, trivially injective.

Since $\eta_t$ and $\sigma_t$ are injective, $\eta_{t+1} = \eta_t \circ \sigma_t$ is injective, establishing (1).

For (2), suppose a formal word $\hat{w}$ is born at step $t + 1$ as a symbol $C \in \mathcal{L}_{t+1}$, so $\hat{w} = \eta_{t+1}(C)$ has **length $1$** over the code $\mathcal{L}_{t+1}$. By induction on $t' > t + 1$, every symbol in $\mathcal{L}_{t'}$ maps under $\sigma_{t+1} \circ \cdots \circ \sigma_{t'-1}$ to a non-empty word in $\mathcal{L}_{t+1}^+$. Therefore every subsequent birth at step $t' + 1 > t + 1$ concatenates two live symbols of $\mathcal{L}_{t'}$, yielding a word of **length $\ge 2$** over $\mathcal{L}_{t+1}$. Because $\eta_{t+1} : \mathcal{L}_{t+1}^* \hookrightarrow \hat{\Sigma}_0^*$ is injective, no word of length $\ge 2$ over $\mathcal{L}_{t+1}$ can equal the length-$1$ word $C$. Thus $\hat{w}$ is never born again. Assertion (3) is immediate. $\square$

---

## 3. Theorem 2: Twin-Birth Contiguity and Immediate-Left-Adjacency

**Theorem 2.** In right-end induction on the LF interval exchange of a sentinel word $T_{\text{str}}$, suppose a cut lowering the active domain from $[0, m)$ to $[0, m')$ creates a new band $C$ with observed word $W = UV$ ($|U| \ge 1, |V| \ge 1$). Then:
1. For every already-live band $C_{\text{old}}$ surviving the cut with observed word $W$, every point of $I_{\text{img}}(C)$ strictly precedes every point of $I_{\text{img}}(C_{\text{old}})$ in image order.
2. All live bands spelling $W$ after the cut form a **single contiguous interval** in image order.
3. Consequently, whenever any old live twin of $W$ survives the cut, the **immediate right successor** of $C$ in image order is an old live twin.

**Proof.**
Let $y_{\text{new}} \in I_{\text{img}}(C)$ and $y_{\text{old}} \in I_{\text{img}}(C_{\text{old}})$. Each point $y$ in the image interval of a band spelling $S$ is the endpoint of a first-return excursion to $[0, m')$ that prepended $S$ to its starting point $x \in [0, m')$; hence its sorted rotation satisfies $R(y) = S \cdot R(x)$, and every strictly internal point visited along the excursion lies in $[m', m_0)$.

1. **Strict left-order ($y_{\text{new}} < y_{\text{old}}$):**
   Strip the common prefix $U$ (length $|U| \ge 1$) from $R(y_{\text{new}})$ and $R(y_{\text{old}})$.
   - For $y_{\text{new}}$, stripping $U$ reaches the glue point $z_{\text{new}}$ between the $V$-excursion and the $U$-excursion, which lies in the strip just removed: $z_{\text{new}} \in [m', m)$.
   - For $y_{\text{old}}$, since $C_{\text{old}}$ already existed before the cut as a first-return excursion to $[0, m)$ and survived untouched, its strictly internal point $z_{\text{old}}$ after stripping the proper prefix $U$ of $W = UV$ lies outside $[0, m)$: $z_{\text{old}} \in [m, m_0)$.
   Thus $z_{\text{new}} < m \le z_{\text{old}}$, so $R(z_{\text{new}}) <_{\text{lex}} R(z_{\text{old}})$. By left-compatibility of lexicographic order,
   $$R(y_{\text{new}}) = U \cdot R(z_{\text{new}}) <_{\text{lex}} U \cdot R(z_{\text{old}}) = R(y_{\text{old}}),$$
   hence $y_{\text{new}} < y_{\text{old}}$.

2. **Contiguity (no non-$W$ band can lie between two $W$-bands):**
   Suppose any live band $D$ spelling $W'$ contains a point $y \in I_{\text{img}}(D)$ with $y_1 < y < y_2$, where $y_1, y_2$ lie in live bands spelling $W$. Since $R(y_1)$ and $R(y_2)$ both start with $W$, prefix convexity of lexicographic order forces $R(y)$ to start with $W$.
   - If $|W'| < |W|$ ($W'$ a proper prefix of $W$): stripping $W'$ from $y$ reaches $D$'s return point $x_D \in [0, m')$, while stripping $W'$ from $y_1$ reaches an internal point $z_1 \in [m', m_0)$ of $y_1$'s excursion. Thus $x_D < m' \le z_1$, giving $R(y) <_{\text{lex}} R(y_1)$ and contradicting $y_1 < y$.
   - If $|W'| > |W|$ ($W$ a proper prefix of $W'$): stripping $W$ from $y_2$ reaches its return point $x_2 \in [0, m')$, while stripping $W$ from $y$ reaches an internal point $z_D \in [m', m_0)$ of $D$'s excursion. Thus $x_2 < m' \le z_D$, giving $R(y_2) <_{\text{lex}} R(y)$ and contradicting $y < y_2$.
   Therefore $|W'| = |W|$, so $W' = W$.

3. Combining (1) and (2): $C$ is at the leftmost position of the contiguous block of all live $W$-bands, so its immediate right neighbour in image order belongs to that block whenever at least one old twin exists. $\square$

---

## 4. Theorem 3: Universal Realisability of Phase Loser Widths and the $\Omega(k)$ Obstruction

**Theorem 3 (Universal $(W; w_1, \dots, w_k)$ Realisability over 5 Symbols).**
Fix the ordered 5-symbol alphabet $\Sigma_5 = \{\$, a, b, c, d\}$ with $\$ < a < b < c < d$. For **every** $k \ge 1$, **every** tuple of positive integers $(w_1, \dots, w_k) \in \mathbb{Z}_{\ge 1}^k$ with $M := \sum_{i=1}^k w_i$, and **every** target winner width $W \ge 1$, define $b_{\text{quota}} := \max(0, M - W)$ and $e := \max(0, W - M)$. Partition each $w_i = b_i + a_i$ greedily from left to right so that $\sum_{i=1}^k b_i = b_{\text{quota}}$ (assigning the leftmost $b_{\text{quota}}$ occurrences of $d$ to type $b$ and the rightmost $\min(M, W)$ occurrences of $d$ to type $a$). Define the explicit word
$$T(W; w_1, \dots, w_k) := \texttt{\$} \cdot (\texttt{acc})^{e} \cdot \prod_{i=1}^{k} \Bigl( (\texttt{abdb}\,\texttt{a}^{k+2-i}\texttt{b})^{b_i} \; (\texttt{adb}\,\texttt{a}^{k+2-i}\texttt{bb})^{a_i} \; \texttt{ab}\,\texttt{a}^{k+2-i}\texttt{bc} \Bigr).$$
Then in the initial BWT / LF-IET of $T(W; w_1, \dots, w_k)$:
1. The rightmost $k$ image bands (the entire $d$-bucket of F) have widths **exact $(w_1, w_2, \dots, w_k)$** from left to right.
2. The rightmost source band (the final run of L) is `a`$^W$, of width **exact $W$**.
3. In particular:
   - Taking $W = M + 1$ yields an initial maximal strict same-winner phase of **exact length $k$** absorbing loser widths $(w_k, w_{k-1}, \dots, w_1)$ in order (stopping after $k$ cuts because remaining winner width is $1 \le w_{\text{next}}$).
   - Taking $W \le M$ terminates the initial strict same-winner phase strictly inside the $d$-bucket at exact length $\max\{t \le k : \sum_{r=1}^t w_{k+1-r} < W\}$.

**Proof.**
Let $j_i := k + 2 - i \in \{k+1, k, \dots, 2\}$ so $j_1 > j_2 > \dots > j_k \ge 2$. Every character in $T$ is accounted for by four observations:

1. **Exact $d$-runs in L (giving image widths $w_1, \dots, w_k$):**
   The letter `d` occurs exclusively inside the $b_i$ copies of `abdb`$\,a^{j_i}$`b` and the $a_i$ copies of `adb`$\,a^{j_i}$`bb`. In every occurrence, the rotation immediately following `d` begins with `b`$\,a^{j_i}$`ba...` (type $b$, since the following block begins with `a`) or `b`$\,a^{j_i}$`bb...` (type $a$). Every other `b` in $T$ is followed by `c`, `d`, `b`, `a` followed by `b`/`d` (only one `a`, never $a^2$), or $a^{j_i}$`bc` (in the separator `ab`$\,a^{j_i}$`bc`, preceded by `a`). Because $j_i \ge 2$ for every $i$ and $a < b < c < d$, the rotations starting with `b`$\,a^2$ are ordered strictly as:
   $$\texttt{b}a^{j_1}\texttt{ba} < \texttt{b}a^{j_1}\texttt{bb} < \texttt{b}a^{j_1}\texttt{bc} < \texttt{b}a^{j_2}\texttt{ba} < \texttt{b}a^{j_2}\texttt{bb} < \texttt{b}a^{j_2}\texttt{bc} < \dots < \texttt{b}a^{2}\texttt{ba} < \texttt{b}a^{2}\texttt{bb} < \texttt{b}a^{2}\texttt{bc} < \texttt{bab} < \texttt{bad} < \texttt{bb} < \texttt{bc} < \texttt{bd}.$$
   For each $i$, all $b_i$ rotations `b`$\,a^{j_i}$`ba...` and all $a_i$ rotations `b`$\,a^{j_i}$`bb...` are immediately adjacent with no intervening rotation and are all preceded by `d`, while the immediately following separator `b`$\,a^{j_i}$`bc...` is preceded by `a`. Hence L contains **exactly $k$ maximal runs of `d`**, appearing in left-to-right order $i = 1, \dots, k$ with exact widths $b_i + a_i = w_i$. Since F sorts runs stably by letter and `d` is the largest letter, the rightmost $k$ image bands have exact widths $(w_1, \dots, w_k)$.

2. **Exact ordering of the $d$-bucket in L:**
   Every rotation in the $d$-bucket starts with `d`$\,ba^{j_i}$`ba...` (type $b$, preceded by `b`) or `d`$\,ba^{j_i}$`bb...` (type $a$, preceded by `a`). Because $j_1 > j_2 > \dots > j_k$ and `d`$\,ba^{j_i}$`ba` $<$ `d`$\,ba^{j_i}$`bb`, the $d$-bucket of F orders all $b$-type occurrences strictly to the left of all $a$-type occurrences! Thus the $d$-bucket of L reads `b`$^{b_{\text{quota}}}$`a`$^{\min(M, W)}$.

3. **Exact ordering of the $c$-bucket in L:**
   Every separator `c` is preceded by `b` and followed by `a` or `$`. If $e = 0$ ($W \le M$), no `acc` block is present; if $W < M$ then $b_{\text{quota}} > 0$ already terminates the trailing `a`-run inside the $d$-bucket at width $W$; if $W = M$ then the rightmost `c` is preceded by `b`, terminating the trailing `a`-run at the $c$/$d$ boundary at width $M = W$. If $e = W - M \ge 1$, the $e$ blocks `acc` introduce $e$ rotations starting with `cc...` (strictly larger than every `c$` and `ca...` rotation, all preceded by `a`) and $e$ rotations starting with `ca...` (preceded by `c`). Hence the $c$-bucket of L ends with `a`$^e$, preceded by `b` or `c`.

4. Combining (2) and (3), the rightmost run of L is `a`$^{\min(M, W) + e} =$ `a`$^W$, of exact width $W$. Since `a` $\neq$ `d`, this rightmost source band is disjoint from the $d$-bucket image bands. When $W = M + 1$, absorbing all $k$ $d$-runs leaves winner width $1$, preventing any further strict cut ($1 \le w_{\text{next}}$). $\square$

### Corollary 3.1 ($\Omega(k)$ Query Lower Bound for Phase-Length Detection)

**Corollary.** Any algorithm that computes the length of a same-winner phase in right-end induction from the winner width $W$ and oracle access to individual image-band widths (without maintaining auxiliary aggregate/prefix-sum structures across cuts) must inspect **at least $k$ loser widths** ($\Omega(k)$) in the worst case.

**Proof.** Fix any $k \ge 1$ and set $W = k + 1$. Consider the base instance $T_0 = T(k + 1;\, 1, 1, \dots, 1)$ (with $k$ ones), whose initial same-winner phase has exact length $k$. Suppose an algorithm inspects fewer than $k$ of the rightmost $k$ image-band widths on $T_0$, leaving the $t$-th absorbed band ($0 \le t < k$, index $k - t$ from the left) uninspected. Let $T_t = T(k + 1;\, w^{(t)})$ where $w^{(t)}_{k-t} = k + 1$ and all other $k - 1$ entries equal $1$. By Theorem 3, both $T_0$ and $T_t$ are genuine single-cycle BWT instances over $\Sigma_5$ with identical winner width $W = k + 1$ and identical widths on all $k - 1$ bands inspected by the algorithm, yet $T_0$ has phase length $k$ while $T_t$ has phase length $t < k$. No algorithm inspecting fewer than $k$ loser widths can distinguish them. $\square$

**Consequence for phase-native induction:** Right-end dynamics impose **no** monotone or bounded-variation order on image-suffix loser widths. Computing phase length in $o(k)$ time (e.g. $O(\log d)$) is **impossible without maintaining an auxiliary prefix-sum / dynamic split-join tree**; without such an auxiliary structure, stepping through the $k$ loser widths is unavoidable, and phase grouping saves relinking/rule-record work rather than width-inspection complexity.

---

## Verification Summary

Checked by `library/realisations/phase-slp-checker/check_phase_slp.py`:
- **Theorems 1 & 2:** 5,820 sentinel words (all 2,044 binary words of length $2 \dots 10$, all 3,276 ternary words of length $2 \dots 7$, and 500 random words of length $10 \dots 40$ over alphabets of size $2 \dots 5$), spanning 50,233 formal births (0 duplicates) and 2,636 live-twin births (100% strictly left-adjacent and contiguous in image order).
- **Theorem 3 & Corollary 3.1:** 339 explicit 5-symbol BWT constructions across all regimes ($W < M$, $W = M$, $W = M + 1$, $W > M + 1$) plus complete fixed-$W$ adversarial families for $k = 6$ and $k = 10$ verified across every uninspected index $t \in \{0, \dots, k - 1\}$.
