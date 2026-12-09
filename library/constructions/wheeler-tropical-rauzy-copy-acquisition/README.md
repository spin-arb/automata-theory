# Constructive Wheeler Prefix-Class Copy Acquisition via Resettable-Tropical Weighted Rauzy Induction

- **id:** `wheeler-tropical-rauzy-copy-acquisition`
- **kind:** `construction` (with proved exactness theorems, $O(1)$ accelerated-phase power law, $4\zeta$ RLE1 clean-source extension, and acquisition comparison against $k$-local run-boundary sweeps)
- **notation:**
  - $T = T[0..n-1] \in \Sigma^n$: primitive cyclic word ($n \ge 2$) anchored at physical position $0$ (the **primary seam**).
  - $\mathrm{SA}[0..n-1]$, $\mathrm{ISA}[0..n-1]$, $L_{\mathrm{BWT}}[x] = T[(\mathrm{SA}[x]-1)\bmod n]$, $F[x] = T[\mathrm{SA}[x]]$, $\mathrm{LF}(x) = \mathrm{ISA}[(\mathrm{SA}[x]-1)\bmod n]$, $\Psi = \mathrm{LF}^{-1}$, $\Phi^{-1}(p) = \mathrm{SA}[(\mathrm{ISA}[p]+1)\bmod n]$.
  - $r := 1 + \#\{x \in [1, n-1] : L_{\mathrm{BWT}}[x] \neq L_{\mathrm{BWT}}[x-1]\}$: linear cyclic BWT run count.
  - $\mathrm{LCP}_{\mathrm{cyc}}[x]$ ($x \in [1, n-1]$, $\mathrm{LCP}_{\mathrm{cyc}}[0] = 0$) and $\mathrm{PLCP}_{\mathrm{cyc}}[p] = \mathrm{LCP}_{\mathrm{cyc}}[\mathrm{ISA}[p]]$.
  - For fixed copy length $L \in \{1, \dots, n-1\}$: length-$L$ Wheeler prefix class $C = I(w) = \{x \in [0, n-1] : T_{\mathrm{cyc}}[\mathrm{SA}[x]..+L] = w\}$; prefix-class-start set $Y_L := \{p \in [0, n-1] : \mathrm{ISA}[p] = 0 \text{ or } \mathrm{PLCP}_{\mathrm{cyc}}[p] < L\}$; class identifier $c_L(p) \in \{1, \dots, |Y_L|\}$; class-minimum physical position $m(C) := \min_{x \in C} \mathrm{SA}[x]$.
  - For valid bzip2 RLE1 streams: count-byte set $Z := \{j \in [0, n-1] : s(j) = (\cdot, 4)\}$ with $\zeta := |Z|$; seam-trigger set $B_{\mathrm{RLE1}} := \bigcup_{j \in Z} \{j-3, j-2, j-1, j\} \cap [0, n-1]$; clean class minimum $m_{\mathrm{clean}}(C) := \min\{\mathrm{SA}[x] : x \in C,\; \mathrm{SA}[x] \notin B_{\mathrm{RLE1}}\}$.
  - $\mathcal{M}_{\mathrm{RT}}$: the 5-tuple **resettable-tropical monoid** on $\{\text{False}, \text{True}\} \times (\mathbb{Z} \cup \{+\infty\})^2 \times \mathbb{Z}_{\ge 0}^2$.
- **standing:** `independently-proved` (Lemmas 1–2 and Theorems 1–3 proved below) with `computational-evidence` (`research/composition-and-summaries/wheeler-tropical-rauzy-copy-acquisition/verify_wheeler_tropical.py`, `report.txt`, Checks 1, 3, 4, 5, 6, 7); `source-stated` items explicitly pinned.
- **statement:** Given strictly $O(r + \zeta)$ sparse inputs—the $\le r + 2$ pieces of the $\Phi^{-1}$ interval exchange, the $\le r$ maximal $\Psi$-connections equipped with only their **low-end $L$-clipped residuals** $\min(L, Y_e)$, optional $\zeta$ RLE1 count-byte indices $Z$, and any sparse set of writer marks $M \subseteq [0, n-1]$—one accelerated-phase weighted Rauzy induction carrying the resettable-tropical monoid $\mathcal{M}_{\mathrm{RT}}$ computes simultaneously, for every mark $p \in M$, its exact cyclic rank $\mathrm{ISA}[p]$, its exact length-$L$ Wheeler prefix-class ID $c_L(p)$, and its exact class-minimum eligible source $m(C_L(p))$ (or $m_{\mathrm{clean}}(C_L(p))$ for RLE1), without building full $\mathrm{SA}$, full $\mathrm{LCP}$, a suffix index, or chart overlays, and with complete invariance to grammar boundaries. Every accelerated same-winner Rauzy phase evaluates in $O(1)$ per losing piece and $O(1)$ per swept mark via an exact affine-shift closed form on $\mathcal{M}_{\mathrm{RT}}$.
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$ ($n \ge 2$); fixed copy length $L \in \{1, \dots, n-1\}$; for RLE1 output-byte certificates, $T$ is a valid bzip2 RLE1 stream (initial state $(\bot, 0)$, never ending in a run of 4 literals without its count byte).
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md` (posts 6–7, 9–10 / Figs. 6–9; Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, `0029-chatgpt.md`, `0029-claude.md`
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`), `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`), `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`)
- **dependencies:** `docs/REMIT.md`, `sources/registry.tsv`, `library/laws/wheeler-tropical-rauzy-copy-acquisition/README.md`

---

## 1. Exact $O(r)$ Construction of $Y_L$ from Low-End Clipped Residuals

A gap $e \in \{1, \dots, n-1\}$ in cyclic rotation order is a **terminal gap** (in the sense of `0029-chatgpt.md` §1) if either $F[e-1] \neq F[e]$ or $\Psi(e) \neq \Psi(e-1) + 1$. Its residual is $Y_e := \mathrm{LCP}_{\mathrm{cyc}}[e]$.

### Lemma 1 (Terminal-gap injection & $O(r)$ clipped $Y_L$ construction — `independently-proved`; Check 1)

For every primitive cyclic word $T \in \Sigma^n$ ($n \ge 2$) and every $L \in \{1, \dots, n-1\}$:

1. **Cyclic PLCP decrease:** $\mathrm{PLCP}_{\mathrm{cyc}}[p] \ge \mathrm{PLCP}_{\mathrm{cyc}}[(p-1)\bmod n] - 1$ for every $p \in [0, n-1]$, with strict inequality (irreducible PLCP) only when $\mathrm{ISA}[p]$ is a BWT run head ($\mathrm{ISA}[p] = 0$ or $L_{\mathrm{BWT}}[\mathrm{ISA}[p]] \neq L_{\mathrm{BWT}}[\mathrm{ISA}[p]-1]$).
2. **Terminal-gap injection:** The map $e \mapsto \Psi(e)$ injects the set of terminal gaps in $[1, n-1]$ into the set of BWT run heads excluding $\Psi(0)$; hence there are **at most $r - 1$ terminal gaps** ($\le r$).
3. **Exact partition by connections:** Every non-terminal gap $x \in [1, n-1]$ satisfies $F[x-1] = F[x]$ and $\Psi(x) = \Psi(x-1) + 1 \ge 1$, with $\mathrm{LCP}_{\mathrm{cyc}}[x] = 1 + \mathrm{LCP}_{\mathrm{cyc}}[\Psi(x)]$. Thus the maximal non-terminal $\Psi$-chains (connections) partition $[1, n-1]$ into at most $r - 1$ chains, each ending at a unique terminal gap $e$ with physical endpoint $p_e = \mathrm{SA}[e]$ and length $d_e \ge 1$.
4. **Exact $O(r)$ low-end clipped $Y_L$ formula:** Along the connection ending at $p_e$ of length $d_e$, the position at backward step $t \in \{0, \dots, d_e - 1\}$ before $p_e$ has exact $\mathrm{PLCP}_{\mathrm{cyc}}[(p_e - t)\bmod n] = t + Y_e$. Hence
   $$\mathrm{PLCP}_{\mathrm{cyc}}[(p_e - t)\bmod n] < L \iff t + \min(L, Y_e) < L \iff t < L - \min(L, Y_e).$$
   Therefore, $Y_L$ equals $\{\mathrm{SA}[0]\}$ together with the cyclic suffix of length $\min(d_e,\; L - \min(L, Y_e))$ ending at $p_e$ for each terminal gap $e$ with $\min(L, Y_e) < L$. This emits $Y_L$ as at most $r - 1$ cyclic intervals (at most $r$ linear intervals in $[0, n)$) in $O(r \log r)$ time from $\min(L, Y_e)$ alone—**zero unclipped full LCP values are needed**.

**Proof.**
(1) Let $q' = (p-1)\bmod n$. If $\mathrm{PLCP}_{\mathrm{cyc}}[q'] = \ell \ge 1$, put $x' = \mathrm{ISA}[q'] \ge 1$ and $u = \mathrm{SA}[x'-1]$. Then $T[q'] = T[u]$ puts $x'-1, x'$ in the same $F$-bucket, so $\Psi(x'-1) < \Psi(x') = \mathrm{ISA}[p]$ and their cyclic rotations at $(u+1)\bmod n, p$ agree for $\ge \ell - 1$ symbols; by ultrametricity of LCP, $\mathrm{PLCP}_{\mathrm{cyc}}[p] = \mathrm{LCP}_{\mathrm{cyc}}[\Psi(x')] \ge \ell - 1$. If $x = \mathrm{ISA}[p] > 0$ is not a BWT run head, $L_{\mathrm{BWT}}[x] = L_{\mathrm{BWT}}[x-1]$ implies $\mathrm{LF}(x-1) = \mathrm{LF}(x) - 1$, so prepending that shared byte yields $\mathrm{PLCP}_{\mathrm{cyc}}[(p-1)\bmod n] = 1 + \mathrm{PLCP}_{\mathrm{cyc}}[p]$, i.e., exact equality $\mathrm{PLCP}_{\mathrm{cyc}}[p] = \mathrm{PLCP}_{\mathrm{cyc}}[(p-1)\bmod n] - 1$ with no strict upward jump. (The index is necessarily $\mathrm{ISA}[p]$ rather than $\mathrm{ISA}[(p-1)\bmod n]$: on $T = \texttt{aab}$, $p = 0$ has $\mathrm{PLCP}_{\mathrm{cyc}}[0] = 0 > \mathrm{PLCP}_{\mathrm{cyc}}[2] - 1 = -1$ with $\mathrm{ISA}[0] = 0$ a run head while $\mathrm{ISA}[2] = 2$ is not.)

(2) Let $e \in [1, n-1]$ be terminal and put $c = F[e]$. If $F[e-1] = c$, then $\Psi(e-1) < \Psi(e)$ are consecutive occurrences of $c$ in $L_{\mathrm{BWT}}$; since $\Psi(e) \neq \Psi(e-1) + 1$, we have $\Psi(e) \ge \Psi(e-1) + 2$, so $L_{\mathrm{BWT}}[\Psi(e) - 1] \neq c = L_{\mathrm{BWT}}[\Psi(e)]$, making $\Psi(e)$ a BWT run head. If $F[e-1] \neq c$, then $e$ is the first row of $F$-bucket $c$, so $\Psi(e)$ is the first occurrence of $c$ in $L_{\mathrm{BWT}}$, which is either $0$ or preceded by a letter $\neq c$—again a BWT run head. Moreover, rank $0$ is the first row of the smallest $F$-bucket $a_0 = F[0]$, so $\Psi(0)$ is the first occurrence of $a_0$ in $L_{\mathrm{BWT}}$—also a BWT run head—and since $\Psi$ is bijective and $0 \notin [1, n-1]$, $\Psi$ injects the terminal gaps into the remaining at most $r - 1$ BWT run heads.

(3–4) Because $T$ is primitive ($n \ge 2$), $|\Sigma| \ge 2$, so at least one terminal gap exists; no non-terminal step can land on $0$ since $\Psi(x) = \Psi(x-1) + 1 \ge 1$; and $\Psi$ is a single $n$-cycle, so every $x \in [1, n-1]$ reaches a unique terminal gap $e$. Along that chain, $\mathrm{PLCP}$ decreases by $1$ per forward step to $Y_e$, and $t + Y_e < L \iff t + \min(L, Y_e) < L$ holds for all $t \ge 0$ (both sides are false when $Y_e \ge L$, and identical when $Y_e < L$). Finally, let $b = T[(\mathrm{SA}[0]-1)\bmod n]$. Since $R(\mathrm{SA}[0])$ is the unique lexicographically smallest cyclic rotation of primitive $T$, we must have $b > a_0$ (if $b = a_0$, prepending $a_0$ to the leading $a_0$-run of $R(\mathrm{SA}[0])$ would yield a strictly smaller rotation), and $b \cdot R(\mathrm{SA}[0]) = R((\mathrm{SA}[0]-1)\bmod n)$ is the lexicographically smallest rotation starting with $b$. Therefore $e_0 := \mathrm{ISA}[(\mathrm{SA}[0]-1)\bmod n] \in [1, n-1]$ starts the $b$-bucket in $F$, making $e_0$ a terminal gap with $Y_{e_0} = 0 < L$ for every $L \ge 1$. Its interval ends at $(\mathrm{SA}[0]-1)\bmod n$, immediately adjacent to $\mathrm{SA}[0]$ cyclically, so adding $\{\mathrm{SA}[0]\}$ creates zero new cyclic intervals and leaves at most $r - 1$ cyclic intervals (`Check 1` verified $\max(|Y_L|_{\mathrm{cyc}} - r) = -1$ across all 15,818 binary pairs). $\square$

---

## 2. The Resettable-Tropical Monoid $\mathcal{M}_{\mathrm{RT}}$ and $O(1)$ Accelerated-Phase Power Law

To compute the exact class-minimum eligible position $m(C) = \min_{x \in C} \mathrm{SA}[x]$ alongside exact rank and prefix-class ID during weighted Rauzy induction over $\Phi^{-1}$, equip each return word with a 5-tuple summary in $\mathcal{M}_{\mathrm{RT}}$.

### Definition (Resettable-Tropical Monoid $\mathcal{M}_{\mathrm{RT}}$)

Let $\mathcal{M}_{\mathrm{RT}} := \{\text{False}, \text{True}\} \times (\mathbb{Z} \cup \{+\infty\})^2 \times \mathbb{Z}_{\ge 0} \times \mathbb{Z}_{\ge 0}$ with identity $e := (\text{False}, +\infty, +\infty, 0, 0)$ and product
$$(h_1, p_1, q_1, c_1, \ell_1) \odot (h_2, p_2, q_2, c_2, \ell_2) := \begin{cases}
  (\text{False},\; \min(p_1, p_2),\; \min(p_1, p_2),\; 0,\; \ell_1 + \ell_2) & \text{if } \neg h_1 \land \neg h_2,\\
  (\text{True},\; \min(p_1, p_2),\; q_2,\; c_2,\; \ell_1 + \ell_2) & \text{if } \neg h_1 \land h_2,\\
  (\text{True},\; p_1,\; \min(q_1, p_2),\; c_1,\; \ell_1 + \ell_2) & \text{if } h_1 \land \neg h_2,\\
  (\text{True},\; p_1,\; q_2,\; c_1 + c_2,\; \ell_1 + \ell_2) & \text{if } h_1 \land h_2.
\end{cases}$$
For any integer shift $\delta \in \mathbb{Z}$, define $\tau_\delta(h, p, q, c, \ell) := (h, p + \delta, q + \delta, c, \ell)$ (with $+\infty + \delta = +\infty$).

**Interpretation on a trajectory segment** $W$ (for piece offset $u = 0$) visiting physical positions $a_0, \dots, a_{\ell-1}$ with reset flags $y_j \in \{0, 1\}$ and eligibility flags $e_j \in \{0, 1\}$:
- $h = \bigvee_j y_j$; $c = \sum_j y_j$; $\ell = |W|$;
- $p = \min\{a_j : j < j_{\text{first}},\; e_j = 1\}$ (minimum eligible position strictly before the first reset, or over all $j$ if $\neg h$);
- $q = \min\{a_j : j \ge j_{\text{last}},\; e_j = 1\}$ (minimum eligible position from the last reset onward, equal to $p$ if $\neg h$).

### Lemma 2 (Algebraic laws & $O(1)$ affine-shift power law — `independently-proved`; Check 3)

1. $(\mathcal{M}_{\mathrm{RT}}, \odot, e)$ is a monoid (subdirect product of the resettable tropical semigroup and $(\mathbb{Z}_{\ge 0}^2, +)$), and each $\tau_\delta$ is a monoid automorphism: $\tau_\delta(s_1 \odot s_2) = \tau_\delta(s_1) \odot \tau_\delta(s_2)$.
2. For every $s = (h, p, q, c, \ell) \in \mathcal{M}_{\mathrm{RT}}$, repetition count $q_{\mathrm{rep}} \ge 1$, base shift $\delta_0 \in \mathbb{Z}$, and constant step $\Delta \in \mathbb{Z}$:
   $$\bigodot_{i=0}^{q_{\mathrm{rep}}-1} \tau_{\delta_0 + i\Delta}(s) = \begin{cases}
     \bigl(\text{False},\; p + \delta_0 + \min(0, (q_{\mathrm{rep}}-1)\Delta),\; p + \delta_0 + \min(0, (q_{\mathrm{rep}}-1)\Delta),\; 0,\; q_{\mathrm{rep}}\ell\bigr) & \text{if } \neg h,\\
     \bigl(\text{True},\; p + \delta_0,\; q + \delta_0 + (q_{\mathrm{rep}}-1)\Delta,\; q_{\mathrm{rep}} c,\; q_{\mathrm{rep}}\ell\bigr) & \text{if } h.
   \end{cases}$$

**Proof.**
Associativity and $\tau_\delta$-automorphism follow immediately from $\min(x + \delta, y + \delta) = \min(x, y) + \delta$ and the fact that $\odot$ preserves the invariant "min before the first reset / min from the last reset onward". For (2): when $\neg h$, no reset occurs in any copy, so the global minimum is $\min_{0 \le i < q_{\mathrm{rep}}} (p + \delta_0 + i\Delta)$, attained at $i = 0$ if $\Delta \ge 0$ and $i = q_{\mathrm{rep}} - 1$ if $\Delta < 0$. When $h = \text{True}$, the first reset lies inside copy $i = 0$ (fixing the pre-reset minimum to $p + \delta_0$) and the last reset lies inside copy $i = q_{\mathrm{rep}} - 1$ (fixing the post-reset minimum to $q + \delta_0 + (q_{\mathrm{rep}} - 1)\Delta$). $\square$

---

## 3. Accelerated-Phase Weighted $\Phi^{-1}$-Rauzy Acquisition

### Theorem 1 (Exact $O(r + \zeta + |M|)$-space acquisition of `(rank, class_id, m(C))` — `independently-proved`; Checks 4, 5)

Let $\Phi^{-1}$ on $[0, n)$ be given by its $\le r + 2$ piecewise-translation pieces $(\mathrm{dom}_i, \mathrm{img}_i, w_i)$, let $Y_L$ be given by its $\le r + 1$ linear intervals (Lemma 1), let $B \subseteq [0, n)$ be any ineligible subset given by $\le \zeta$ linear intervals ($B = \emptyset$ for encoded queries; $B = B_{\mathrm{RLE1}}$ for RLE1 clean-source queries), and let $M \subseteq [0, n)$ be any sparse set of writer marks.

1. **Refined initial IET:** Splitting $[0, n)$ at the endpoints of the $\Phi^{-1}$ pieces, $Y_L$, and $B$ yields $P_0 \le 3r + 2\zeta + 3$ pieces. On each initial piece $[a, a + w)$, both $y \in \{0, 1\}$ and $e = \mathbf{1}_{[a, a+w) \cap B = \emptyset}$ are constant, and physical position is affine $a + u$ ($u \in [0, w)$). Initialise its $\mathcal{M}_{\mathrm{RT}}$ summary at $u = 0$ to $(\text{True}, +\infty, a \text{ if } e \text{ else } +\infty, 1, 1)$ if $y = 1$, or $(\text{False}, a \text{ if } e \text{ else } +\infty, a \text{ if } e \text{ else } +\infty, 0, 1)$ if $y = 0$.
2. **Offset-invariance under Rauzy induction:** At every step of right-end Rauzy induction on $\Phi^{-1}$, every surviving piece of width $w$ represents return words whose visited physical positions at offset $u \in [0, w)$ shift uniformly by $+u$ with $u$-invariant reset and eligibility flags. Hence its return-word summary at offset $u$ is exactly $\tau_u(S_{\text{piece}})$.
3. **Mark state & accelerated phases:** Attach each mark $m \in M \cup \{\mathrm{SA}[0]\}$ with state `(off, lo, ro, cmin, cid, rk)` initialised to `(m - a, not y, True, m if e else +inf, 1 if y else 0, 0)`.
   - On any concatenation $A \cdot B$ of matched-width pieces, marks in $A$ update via `cmin = min(cmin, p_B + off)` (if `ro`), `ro = ro and not h_B`; marks in $B$ update via `cmin = min(cmin, q_A + off)` (if `lo`), `lo = lo and not h_A`, `cid += c_A`, `rk += l_A`.
   - On an accelerated top-win phase where rightmost domain piece $\alpha$ of width $w_\alpha$ defeats the losing block of total width $W_{\mathrm{loss}} = D - (\alpha.\mathrm{img} + w_\alpha) < w_\alpha$ for $q_{\mathrm{rep}} = \lfloor (w_\alpha - 1) / W_{\mathrm{loss}} \rfloor$ complete rotations: each losing piece $\zeta_j$ (base offset $\delta_0 = \zeta_j.\mathrm{img} - \alpha.\mathrm{dom}$) appends the $O(1)$ power summary `power_mrt(S_alpha, q_rep, delta0, -W_loss)` in one step; each swept mark in $\alpha$ at offset $u \ge w_\alpha - q_{\mathrm{rep}} W_{\mathrm{loss}}$ computes its exact rotation $k = \lfloor (w_\alpha - 1 - u) / W_{\mathrm{loss}} \rfloor$, destination piece $\zeta_j$, and offset $v = u + k W_{\mathrm{loss}} - \delta_0$, and updates in $O(1)$ from the closed-form prefix of $k$ copies and suffix of $q_{\mathrm{rep}} - 1 - k$ copies. Bottom-win phases are dual with step $+W_{\mathrm{loss}}$ (prepending rotations $q_{\mathrm{rep}}-1, \dots, 0$).
4. **Final wrap & normalisation:** At the final singleton piece ($D = 1$, width $1$, summary $(h_F, p_F, q_F, c_F, n)$ with $h_F = \text{True}$ since $\mathrm{SA}[0] \in Y_L$), each mark merges $q_F$ if `lo` and $p_F$ if `ro`, then normalises $\mathrm{ISA}[m] = (\mathrm{rk} - \mathrm{rk}_0)\bmod n$ and $c_L(m) = ((\mathrm{cid} - \mathrm{cid}_0)\bmod c_F) + 1$ relative to $\mathrm{SA}[0]$. The returned triple `(cmin, c_L(m), ISA[m])` equals $(\min\{\mathrm{SA}[x] : x \in C_L(m),\, \mathrm{SA}[x] \notin B\},\; c_L(m),\; \mathrm{ISA}[m])$ **exactly** for every $m \in M$.

**Proof.**
Because $\Phi^{-1}$ is a single $n$-cycle on primitive $T$, right-end Rauzy induction terminates at a single width-$1$ piece whose return word is the complete $\Phi^{-1}$-cycle. Splitting at the endpoints of $\Phi^{-1}$, $Y_L$, and $B$ ensures piecewise constancy of $(y, e)$ and unit-slope affinity of physical coordinates on every piece, preserved by splitting and matched-width concatenation (`img_1 + u == dom_2 + u`). By Lemma 2, both elementary concatenations and $q_{\mathrm{rep}}$-rotation accelerated phases compute the exact $\mathcal{M}_{\mathrm{RT}}$ product of the underlying return words. Because $\mathrm{SA}[0] \in Y_L$ guarantees at least one reset in the full cycle, closing `lo` against $q_F$ (the post-last-reset minimum of the final word) and `ro` against $p_F$ (the pre-first-reset minimum) captures the exact cyclic class interval containing $m$ regardless of where the final singleton return word starts. $\square$

### Corollary (Exact $O(1)$ per-mark queries & RLE1 clean-source certificate)

- **Encoded bytes (primary seam explicit):** For any mark $p \in M$ with $p + L \le n$, an earlier usable encoded source exists iff $m(C_L(p)) < p$ (overlap) or $m(C_L(p)) \le p - L$ (ordinary), with certified source $q = m(C_L(p))$ (automatically satisfying $q + L < p + L \le n$ and completely invariant to grammar boundaries).
- **RLE1 output-byte certificate:** Setting $B = B_{\mathrm{RLE1}}$ (at most $\zeta$ intervals, $\le 2\zeta$ extra cuts) yields $m_{\mathrm{clean}}(C_L(p))$ in the same pass. For every clean mark $p \in M \setminus B_{\mathrm{RLE1}}$ with $p + L \le n$: if $m_{\mathrm{clean}}(C_L(p)) < p$ (overlap) or $\le p - L$ (ordinary), then $q = m_{\mathrm{clean}}(C_L(p))$ has **identical per-encoded-step emissions** (hence both byte-for-byte identical decoded RLE1 output and identical decoded offsets at every interior encoded cut $0 \le i \le L$) for all $L \ge 1$, **identical RLE1 exit state** for all $L \ge 3$, and **exact decoded-buffer non-overlap equivalence** $\mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) \le \mathrm{out\_pos}(p) \iff q + L \le p$ (proved in `library/laws/wheeler-tropical-rauzy-copy-acquisition/README.md`). Decoded byte addresses follow in $O(\log \zeta)$ from the $\zeta$-entry prefix-sum table $\mathrm{out\_pos}(p) = p + \sum_{j \in Z,\, j < p} (\mathrm{val}(T[j]) - 1)$.

---

## 4. Acquisition and Coverage Comparison vs the $k$-Local Run-Boundary Neighbour Sweep

Comparing against `2225-chatgpt.md` / `2225-claude.md` / `0029-chatgpt.md` / `0029-claude.md`:

| Dimension | Prefix Class + Run-Ends Only | $k$-Local Run-Boundary Sweep (`22:25`, `00:29`) | Wheeler Tropical $\Phi^{-1}$-Rauzy (this construction) |
|---|---|---|---|
| **Sparse inputs required** | $Y_L$ + $2r$ run-end SAs + seam | Run-boundary SAs + $\Phi/\Phi^{-1}$ + low-end clipped $\min(L', Y_e)$ (or LCE) | Same $\Phi^{-1}$ pieces ($\le r+2$) + low-end clipped $\min(L, Y_e)$ ($\le r$) + optional $Z$ ($\zeta$) |
| **Full SA / full LCP / chart overlay?** | No | No (with `00:29` §2 clipped residuals) | **No** (strictly $O(r + \zeta + |M|)$ space) |
| **Fixed-$L$ locality loss $M_k(L)$** | Severe (misses Modes A & B; loses 50–85% of copies) | Positive for every finite $k$ (Mode C $T_{k,L}$; loses 4–30 pp on benchmarks) | **Zero ($M_\infty(L) = 0$):** exact earliest source $m(C)$ |
| **Grammar-boundary invariance** | Yes (when sampled) | Yes (within rank radius $k$) | **Yes (unconditional):** 33–93% of hits cross RePair SLP boundaries |
| **RLE1 output-byte safety** | Poisoned by $B_{\mathrm{RLE1}}$ | Adds $\le 2\zeta$ refined joins (`22:25`) | Adds $\le 2\zeta$ eligibility cuts in same pass; exact $m_{\mathrm{clean}}(C)$ + $L \ge 3$ exit sync |
| **Variable match length $> L$** | No | **Yes** (extends via $a(x) + \min(L', Y_e)$ or LCE) | Fixed threshold $L$ only (requires output extension or ladder of $L$'s for $> L$) |
| **Extra Rauzy pass?** | No (if class IDs exist) | **No** (uses $O(kr)$ $\Phi$-steps directly from run-boundary SAs) | **Yes** (one accelerated $\Phi^{-1}$-Rauzy pass: $P_0/r \in [1.07, 1.52]$, `phases/r` $\in [1.65, 5.03]$) |

**Measured Check 7 results** (stride-8 sparse writer marks, ordinary copies $q \le p - L$, `report.txt`):

| Corpus | $n$ | $r$ ($r/n$) | $\zeta$ | $L$ | $P_0/r$ | `phases/r` | Run-ends only | $k=1$ | $k=2$ | $k=4$ | **$m(C)$** | **$m_{\mathrm{clean}}(C)$** | Cross-grammar % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `json_like` | 4,477 | 355 (0.079) | 0 | 8 | 1.23 | 3.27 | 31.7% | 60.8% | 72.3% | 81.6% | **89.1%** | 89.1% | 47.2% |
| `json_like` | 4,477 | 355 (0.079) | 0 | 16 | 1.34 | 3.39 | 21.3% | 56.6% | 65.9% | 73.3% | **77.6%** | 77.6% | 48.0% |
| `jsonl_like` | 2,959 | 886 (0.299) | 0 | 8 | 1.15 | 1.80 | 26.3% | 35.8% | 42.5% | 49.6% | **52.0%** | 52.0% | 38.0% |
| `jsonl_like` | 2,959 | 886 (0.299) | 0 | 16 | 1.07 | 1.65 | 12.0% | 19.3% | 23.4% | 27.4% | **28.5%** | 28.5% | 33.3% |
| `rle1_rich` | 2,486 | 118 (0.047) | 22 | 8 | 1.41 | 4.62 | 26.8% | 56.5% | 77.4% | 83.9% | **91.0%** | **89.4%** | 92.6% |
| `rle1_rich` | 2,486 | 118 (0.047) | 22 | 16 | 1.52 | 5.03 | 13.3% | 53.7% | 71.8% | 79.3% | **83.2%** | **81.9%** | 82.5% |

**Engineering trade-off (honest caveat):** Wheeler tropical $\Phi^{-1}$-Rauzy strictly eliminates the $M_k(L)$ locality loss at fixed $L$ (`+21.0 pp` over $k=1$ on `json_like` at $L=16$, `+28.3 pp` over $k=1$ on `json_like` at $L=8$, `+29.5 pp` over $k=1$ on `rle1_rich` at $L=16$) and completely breaks grammar-boundary alignment, using the **exact same** low-end clipped residuals $\min(L, Y_e)$ already computed by `00:29` §2. Its price is one additional accelerated Rauzy pass over $P_0 \approx 1.1\text{–}1.5r$ pieces (in ~`1.7–5.0r` phases) and fixed-length threshold output (extending a discovered copy past $L$ requires either direct decoded-buffer comparison once emitted or a small ladder of lengths).
