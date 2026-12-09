# Resetting Tropical Rauzy Construction for Wheeler Prefix-Class Copy Discovery

- **id:** `wheeler-prefix-class:resetting-tropical-phi-inv`
- **kind:** `construction`
- **standing:** `proved + exhaustively checked`
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (post-9 / Fig. 8, Figs. 6–9; I & Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508:docs/journal/2026-12-08-exchange/0029-chatgpt.md`, `0029-claude.md`
- **dependencies:** companion obstruction & RLE1 record [run-end-obstruction-and-rle1-certificate.md](../../derivations/wheeler-prefix-class-copy-discovery/run-end-obstruction-and-rle1-certificate.md), verifier [checker.py](checker.py)

---

## 1. Notation and Hypotheses

Let $T = T[0..n-1] \in \Sigma^n$ be a **primitive** word (all $n$ cyclic rotations $R_p = T[p..n-1]T[0..p-1]$ are distinct), numbered from the explicit **primary seam** $0$.

- $\mathrm{SA}[0..n-1]$ is the cyclic rotation order ($R_{\mathrm{SA}[0]} < \dots < R_{\mathrm{SA}[n-1]}$), $\mathrm{ISA} = \mathrm{SA}^{-1}$, $x_0 = \mathrm{ISA}[0]$ is the primary rank.
- $L_{\mathrm{BWT}}[x] = T[(\mathrm{SA}[x] - 1) \bmod n]$ has $r$ maximal equal-letter runs; $\mathcal{B}_{\mathrm{run}}$ is the set of run-end ranks (heads and tails of BWT runs), and $S_{\mathrm{run}} = \mathcal{B}_{\mathrm{run}} \cup \{x_0\}$.
- $\psi(x) = \mathrm{ISA}[(\mathrm{SA}[x] + 1) \bmod n]$, $\mathrm{LF} = \psi^{-1}$, and $\Phi^{-1}(p) = \mathrm{SA}[(\mathrm{ISA}[p] + 1) \bmod n]$ is the single $n$-cycle advancing SA rank by $+1 \pmod n$ in text coordinates.
- $h[0] := 0$ and $h[x] = \mathrm{LCP}_{\mathrm{cyc}}(R_{\mathrm{SA}[x-1]}, R_{\mathrm{SA}[x]})$ for $1 \le x < n$; $h_{\mathrm{after}}(p) := h[(\mathrm{ISA}[p] + 1) \bmod n]$.
- Fix a copy length $L \in \{1, \dots, n-1\}$ and lag $\delta \in \{1, \dots, L\}$ ($\delta = 1$: overlap-allowing; $\delta = L$: ordinary non-overlapping).
- The **Wheeler length-$L$ prefix equivalence** $x \sim_L y \iff R_{\mathrm{SA}[x]}[0..L) = R_{\mathrm{SA}[y]}[0..L)$ partitions $[0, n)$ into contiguous rank intervals $\mathcal{C}_L = \{C_0, \dots, C_{K-1}\}$ delimited by $\{x : h[x] < L\}$; $\kappa_L(p) \in \{0, \dots, K-1\}$ is the class index of $\mathrm{ISA}[p]$.
- A **usable $\delta$-earlier linear length-$L$ source** for target $p \in [0, n-1]$ is an index $q$ with $0 \le q \le p - \delta$, $p + L \le n$, and $T[q..q+L) = T[p..p+L)$ (no wrap across the primary seam).

---

## 2. Encoded-Byte Query with Explicit Primary Seam

### Theorem 1 (Primary-Seam Equivalence and Unique Minimality of $q^*(C)$)
For each length-$L$ prefix class $C \in \mathcal{C}_L$, define the **class minimum physical position**
$$q^*(C) := \min_{y \in C} \mathrm{SA}[y].$$
1. **Exactness with explicit primary seam:** For every $p \in [0, n-1]$ and every $\delta \in \{1, \dots, L\}$,
   $$\exists\,\text{usable }\delta\text{-earlier linear length-}L\text{ source for } p \iff (p \le n - L) \land \bigl(q^*(C_L(\mathrm{ISA}[p])) \le p - \delta\bigr),$$
   and whenever the right-hand side holds, $q = q^*(C_L(\mathrm{ISA}[p]))$ itself is a valid $\delta$-earlier linear length-$L$ source.
2. **Grammar-boundary and locality invariance:** Whether $q^*(C)$ and $p$ share grammar boundaries or how many later occurrences intervene between $\mathrm{ISA}[q^*(C)]$ and $\mathrm{ISA}[p]$ in suffix order has no effect: $M_k(L)$ vanishes identically.
3. **Unique minimal class aggregate:** Any class-level summary $f(C)$ that decides $\delta$-earlier source existence from $(f(C), p)$ alone must uniquely determine $q^*(C)$ on every class with $q^*(C) \le n - L - \delta$.

**Proof.**
1. ($\Leftarrow$) If $p \le n - L$ and $q = q^*(C) \le p - \delta$, then $0 \le q < p \le n - L$ implies $q + L < p + L \le n$. Thus neither $R_q[0..L)$ nor $R_p[0..L)$ crosses the primary seam $0/n$, so $T[q..q+L) = R_q[0..L) = R_p[0..L) = T[p..p+L)$.
   ($\Rightarrow$) Conversely, if $0 \le q \le p - \delta$ and $p + L \le n$ with $T[q..q+L) = T[p..p+L)$, then $R_q[0..L) = R_p[0..L)$, so $\mathrm{ISA}[q] \in C_L(\mathrm{ISA}[p])$, whence $q^*(C) \le q \le p - \delta$. Notice that any wrapping rotation $R_{q'}$ with $q' > n - L$ that happens to fall in $C$ satisfies $q' > n - L \ge p > p - \delta$ and therefore never contaminates the test once the explicit destination guard $p \le n - L$ is enforced; conversely, omitting $p \le n - L$ allows illegal wrapping copies at $p > n - L$.
2. Immediate from $C_L$ depending solely on $T$ and $q^*(C)$ minimizing over the entire interval $C$.
3. If $q^*(C_1) < q^*(C_2)$ and $q^*(C_1) \le n - L - \delta$, then querying at $p = q^*(C_1) + \delta \le n - L$ must answer yes for $C_1$ and no for $C_2$, forcing $f(C_1) \neq f(C_2)$. $\blacksquare$

### Theorem 2 (Tight $r$-Class Activation Bound)
An **activation** (gap end) is a target $p \in [0, n - L]$ that has a usable $\delta$-earlier linear length-$L$ source while $p - 1$ does not (note $p > 0$ since $q \ge 0$). Every activation $p$ satisfies $C_L(\mathrm{ISA}[p]) \cap S_{\mathrm{run}} \neq \emptyset$. Consequently, at most **$r$** length-$L$ prefix classes carry activations, and this bound is **tight**.

**Proof.**
Let $q \le p - \delta$ be a usable source for $p$ and $C = C_L(\mathrm{ISA}[p])$. If $q = 0$, then $x_0 = \mathrm{ISA}[0] \in C \cap S_{\mathrm{run}}$. If $q > 0$ and $C$ contained no BWT run boundary, then $L_{\mathrm{BWT}}$ would be constant on $C$, giving $T[q-1] = L_{\mathrm{BWT}}[\mathrm{ISA}[q]] = L_{\mathrm{BWT}}[\mathrm{ISA}[p]] = T[p-1]$; then $q - 1 \le (p - 1) - \delta$ would be a usable linear length-$L$ source for $p - 1$, contradicting that $p$ is an activation. Since the $r$ linear BWT runs have $r - 1$ interior boundaries $(x-1, x)$ and the classes in $\mathcal{C}_L$ are pairwise disjoint (and never cross the cyclic wrap boundary $h[0] = 0$), at most $r - 1$ classes cross a run boundary and at most $1$ contains $x_0$, giving at most $(r - 1) + 1 = r$ activation classes. Tightness: on `0101101` ($n = 7, r = 2, L = 2, \delta = 1$), both prefix classes `[0, 2]` and `[3, 5]` carry activations ($2 = r$). $\blacksquare$

*(Remark: non-activation targets—such as copy landings $p = p_{\mathrm{prev}} + \ell$ or arbitrary writer marks $p \in M$—can lie in pure run-interior classes $C$ with $C \cap S_{\mathrm{run}} = \emptyset$, so an arbitrary-mark query cannot discard pure-run classes.)*

---

## 3. Sparse Linear $\Phi^{-1}$ IET from Clipped Terminal Residuals

### Theorem 3 (Exact Linear $\Phi^{-1}$ Decomposition Without Full SA or Full LCP)
Let $\mathcal{T} = \{t \in [0, n-1] : t = n - 1 \text{ or } L_{\mathrm{BWT}}[t] \neq L_{\mathrm{BWT}}[t + 1]\}$ be the $r$ BWT run tails, and let $p_{\mathrm{wrap}} = \Phi(0) = \mathrm{SA}[(x_0 - 1) \bmod n]$ be the unique position with $\Phi^{-1}(p_{\mathrm{wrap}}) = 0$.
1. **Linear IET pieces ($\le r + 2$):** Cutting $[0, n)$ at $\{0, n, p_{\mathrm{wrap}}\} \cup \{\mathrm{SA}[t] : t \in \mathcal{T}\}$ yields at most $r + 2$ intervals $[u, v)$ on each of which $\Phi^{-1}(p) = p + \Delta$ for a constant integer shift $\Delta \in (-n, n)$ determined solely by the $r$ pairs $(\mathrm{SA}[t], \mathrm{SA}[(t+1) \bmod n])$.
2. **Exact $-1$ slope of $h_{\mathrm{after}}$:** On every linear piece $[u, v)$ and every $p \in [u, v)$,
   $$h_{\mathrm{after}}(p) = (v - 1 - p) + h_{\mathrm{after}}(v - 1).$$
3. **Terminal-residual sufficiency:** For every cyclic run-tail cut $c \in \{\mathrm{SA}[t] : t \in \mathcal{T}\}$, the preceding text position $p_{\mathrm{end}} = (c - 1) \bmod n$ has after-gap $e = (\mathrm{ISA}[p_{\mathrm{end}}] + 1) \bmod n$ equal to a **terminal gap** of the `0029` residual system ($e = 0$, or $F[e-1] \neq F[e]$, or $\psi(e) \neq \psi(e-1) + 1$). Hence for every linear piece $[u, v)$, letting $c^*$ be the next cyclic run-tail cut $\ge v$ (wrapping to $\min \mathrm{SA}[\mathcal{T}]$) and $d_{\mathrm{end}} = (c^* - v) \bmod n$,
   $$\min\bigl(L,\, h_{\mathrm{after}}(v - 1)\bigr) = \min\Bigl(L,\; d_{\mathrm{end}} + \min\bigl(L,\, Y_{e((c^*-1) \bmod n)}\bigr)\Bigr).$$
   Splitting each linear piece at $p_{\mathrm{cut}} = \max(u,\; v - (L - y_{\mathrm{end}}))$ partitions $[0, n)$ into at most **$2r + 4$ pure pieces** on each of which the class-cut predicate $[h_{\mathrm{after}}(p) < L]$ is constant, using **only** the $r$ run-tail SA pairs, $p_{\mathrm{wrap}}$, and the $\le r$ clipped terminal residuals $\min(L, Y_e)$ (from `0029` §2's $O(gL/w)$ clipped contexts).

**Proof.**
1. If $p \in (u, v)$, then $p > 0$, $p \neq p_{\mathrm{wrap}}$, and $x = \mathrm{ISA}[p] \notin \mathcal{T}$. Because $x < n - 1$ and $L_{\mathrm{BWT}}[x] = L_{\mathrm{BWT}}[x+1]$, $\mathrm{LF}$ maps $x$ and $x + 1$ adjacently: $\mathrm{LF}(x + 1) = \mathrm{LF}(x) + 1 = \mathrm{ISA}[p - 1] + 1$. Thus $\Phi^{-1}(p - 1) = \mathrm{SA}[\mathrm{LF}(x+1)] = (\mathrm{SA}[x+1] - 1) \bmod n = (\Phi^{-1}(p) - 1) \bmod n$. Since $p \neq p_{\mathrm{wrap}}$, $\Phi^{-1}(p) \neq 0$, so $\Phi^{-1}(p) - \Phi^{-1}(p-1) = 1$ in $\mathbb{Z}$ (no modular wrap).
2. For $p \in (u, v)$ as above, $L_{\mathrm{BWT}}[x] = L_{\mathrm{BWT}}[x+1]$ states $T[p - 1] = T[\Phi^{-1}(p) - 1] = T[\Phi^{-1}(p-1)]$. Moreover $\mathrm{ISA}[p - 1] = \mathrm{LF}(x) < n - 1$ (since $\mathrm{LF}(x+1) = \mathrm{LF}(x) + 1 \le n - 1$), so neither $\mathrm{ISA}[p]$ nor $\mathrm{ISA}[p-1]$ equals $n - 1$. Therefore $h_{\mathrm{after}}(p - 1) = \mathrm{LCP}_{\mathrm{cyc}}(R_{p-1}, R_{\Phi^{-1}(p-1)}) = 1 + \mathrm{LCP}_{\mathrm{cyc}}(R_p, R_{\Phi^{-1}(p)}) = 1 + h_{\mathrm{after}}(p)$.
3. For $c = \mathrm{SA}[t]$ ($t \in \mathcal{T}$) and $p_{\mathrm{end}} = (c - 1) \bmod n$, let $x = \mathrm{ISA}[p_{\mathrm{end}}] = \mathrm{LF}(t)$, so $\psi(x) = t$. If $x = n - 1$, then $e = (x + 1) \bmod n = 0$ (artificial terminal gap). If $x < n - 1$ and $F[x] = F[x+1]$, then $\psi(x)$ and $\psi(x+1)$ are consecutive occurrences of $F[x]$ in $L_{\mathrm{BWT}}$; because $t = \psi(x)$ is a BWT run tail, $L_{\mathrm{BWT}}[t + 1] \neq F[x]$, so $\psi(x + 1) > t + 1 = \psi(x) + 1$, making $e = x + 1$ a non-adjacent terminal gap. Since $0$ and $p_{\mathrm{wrap}}$ are non-terminal linear cuts, $h_{\mathrm{after}}$ continues to decrease by $1$ per cyclic step until $c^*$, yielding the displayed low-end clipped formula. $\blacksquare$

---

## 4. The 4-Integer Resetting Tropical Monoid $\mathcal{M}_{\mathrm{reset}}$ and Weighted Rauzy Induction

Define $\mathcal{M}_{\mathrm{reset}} := \mathbb{Z}_{\ge 0} \times \mathbb{Z} \times (\mathbb{Z} \cup \{+\infty\}) \times (\mathbb{Z} \cup \{+\infty\})$ with identity $\mathbf{1} = (0, 0, +\infty, +\infty)$ and binary operation $(c_1, d_1, p_1, s_1) \otimes (c_2, d_2, p_2, s_2) = (c_1 + c_2,\, d_1 + d_2,\, p,\, s)$, where $d + (+\infty) := +\infty$ and
$$p = \begin{cases} \min(p_1,\, d_1 + p_2) & \text{if } c_1 = 0, \\ p_1 & \text{if } c_1 > 0, \end{cases}
\qquad
s = \begin{cases} \min(s_1,\, d_1 + s_2) & \text{if } c_2 = 0, \\ d_1 + s_2 & \text{if } c_2 > 0. \end{cases}$$

**Interpretation on a $\Phi^{-1}$-trajectory segment** $W = (p_0 \to p_1 \to \dots \to p_\ell)$ with optional excluded vertex set $E \subseteq [0, n)$ ($E = \emptyset$ for encoded bytes; $E = D_{\mathrm{RLE1}}$ for RLE1):
- $c$: number of class-cut edges ($h_{\mathrm{after}}(p_j) < L$) among $j \in \{0, \dots, \ell - 1\}$;
- $d = p_\ell - p_0$: net displacement in text coordinates;
- $p = \min\{p_j - p_0 : 0 \le j < \ell,\; p_j \notin E,\; \text{no cut before } j\}$ (prefix relative minimum finishing the incoming class);
- $s = \min\{p_j - p_0 : 0 \le j < \ell,\; p_j \notin E,\; \text{no cut after } j\}$ (suffix relative minimum beginning the outgoing class).

For a single pure step of shift $\Delta$, let $v = 0$ if the piece is included ($p_0 \notin E$) and $v = +\infty$ if excluded ($p_0 \in E$). Its generator is:
- non-cut piece ($h_{\mathrm{after}} \ge L$): $(0, \Delta, v, v)$;
- cut piece ($h_{\mathrm{after}} < L$): $(1, \Delta, v, +\infty)$ (the cut lies on the edge immediately **after** $p_0$).

### Theorem 4 (Monoid Laws, Shift-Equivariance, $O(1)$ Phase Acceleration, and Cyclic Extraction)
1. **Associative monoid with $O(1)$ powering:** $(\mathcal{M}_{\mathrm{reset}}, \otimes, \mathbf{1})$ is an associative monoid, and for every $x = (c, d, p, s)$ and integer $k \ge 1$,
   $$x^k = \begin{cases} \bigl(0,\; k d,\; p + \min(0, (k-1)d),\; s + \min(0, (k-1)d)\bigr) & \text{if } c = 0, \\ \bigl(k c,\; k d,\; p,\; (k-1)d + s\bigr) & \text{if } c > 0. \end{cases}$$
2. **Shift-equivariance under Rauzy induction:** Because every initial piece of Theorem 3 is pure (constant shift $\Delta$, constant cut flag, constant exclusion flag), every point $u_\alpha + \delta$ ($\delta \in [0, w_\alpha)$) in an induced piece $\alpha$ executes the exact same sequence of piece shifts, cuts, and exclusions. Its trajectory summary in $\mathcal{M}_{\mathrm{reset}}$ is therefore independent of $\delta$.
3. **Doubly-accelerated phases:** When a top winner $\alpha$ defeats a rightmost block of bottom losers $\beta_1, \dots, \beta_s$ of total width $S$ for $q \ge 2$ mark-free rotations, each $\beta_j$ updates $W'_{\beta_j} = W_{\beta_j} \otimes W_\alpha^q$ in $O(1)$; symmetrically, when a bottom winner $\beta$ defeats a rightmost block of top losers $\alpha_1, \dots, \alpha_s$ for $q \ge 2$ mark-free rotations, each $\alpha_j$ updates $W'_{\alpha_j} = W_\beta^q \otimes W_{\alpha_j}$ in $O(1)$.
4. **Cyclic mark-tree extraction:** Tracking a binary concatenation tree for any sparse set of writer marks $M \cup \{\mathrm{SA}[0]\}$ yields, upon contraction of $\Phi^{-1}$ to a singleton of width $1$, a rooted tree whose leaves sit in $\Phi^{-1}$-cycle order with total weight $W_{\mathrm{total}} = (K, 0, \dots)$ ($K = |\mathcal{C}_L| \ge 1$). One linear DFS produces for every $q \in M$ the exact prefix product $P_L(q)$ (edges strictly before $q$) and suffix-from-$q$ product $P_R(q)$ (edges starting at $q$ back to the origin). Setting $U(q) := P_R(q) \otimes P_L(q)$ gives, with zero boundary special cases:
   $$\kappa_L(q) = \bigl(P_L(q).c - P_L(\mathrm{SA}[0]).c\bigr) \bmod K, \qquad q^*\bigl(C_L(\mathrm{ISA}[q])\setminus E\bigr) = q + \min\bigl(U(q).p,\; U(q).s\bigr).$$

**Proof.**
1. Associativity follows directly from case analysis on $(c_1 > 0, c_2 > 0, c_3 > 0)$: in all 8 cases, $p$ is the minimum relative offset before the earliest cut across the triple, and $s$ is the minimum relative offset after the latest cut across the triple. For $x^k$: when $c = 0$, the $j$-th copy ($0 \le j < k$) shifts offsets by $j d$, whose minimum over $0 \le j < k$ is attained at $j = 0$ if $d \ge 0$ and $j = k - 1$ if $d < 0$, i.e. $\min(0, (k-1)d)$; when $c > 0$, the first cut lies in copy $0$ (preserving $p$) and the last cut lies in copy $k - 1$ (shifting $s$ by $(k-1)d$).
2. Induction on Rauzy steps: translating $u_\alpha \mapsto u_\alpha + \delta$ adds $\delta$ to every visited text position along the return word without changing any step's piece membership or relative offset $p_j - p_0$.
3. Each full rotation appends $W_\alpha$ on the right of every bottom loser (top-winner phase) or prepends $W_\beta$ on the left of every top loser (bottom-winner phase); associativity collapses $q$ rotations to $W_\alpha^q$ or $W_\beta^q$.
4. Since $P_L(q)$ traverses $p_{\mathrm{orig}} \leadsto q$ and $P_R(q)$ traverses $q \leadsto p_{\mathrm{orig}}$, their product $U(q) = P_R(q) \otimes P_L(q)$ traverses the entire $n$-step $\Phi^{-1}$ cycle starting and ending at $q$ (with $U(q).d = 0$ and $U(q).c = K \ge 1$ because $h[0] = 0 < L$). Hence $q + U(q).p$ is the minimum non-excluded position in $C_L(\mathrm{ISA}[q])$ at ranks $\ge \mathrm{ISA}[q]$, and $q + U(q).s$ is the minimum non-excluded position in $C_L(\mathrm{ISA}[q])$ at ranks $< \mathrm{ISA}[q]$ (including when $K = 1$ or when $C_L$ is a singleton). $\blacksquare$

---

## 5. Acquisition Comparison vs the $k$-Local Run-Boundary Neighbour Sweep

| Method | Sparse inputs beyond RLBWT ($r$ runs) | Across distinct grammar boundaries? | Exact $q^*(C)$ ($M_k(L) = 0$)? | Survives run-interior $q^*(C)$? | Acquisition structure & honest cost trade-off |
|---|---|---|---|---|---|
| **$k$-local run-boundary neighbour sweep** (`22:25` + `00:29` §2) | $2r$ run-end SA samples, $\Phi/\Phi^{-1}$ moves, $\le r$ clipped residuals $\min(L, Y_e)$ ($O(gL/w)$) | Yes | **No** ($M_k(L) > 0$; loses 128 B on `22:25` $k=4, L=16$ witness; fails at $k=1$ on `0101101`) | Only if $\le k$ ranks intervene | No $\Phi^{-1}$ contraction: $O(kr)$ $\Phi$-steps + $O(kr + z_L \log(k+1))$ sweep; cheap at $k = 1$ ($\le 0.074$ $\Phi$-steps/B on JSON proxy in `22:25`) |
| **Prefix classes + run-end positions only** ($q_{\mathrm{run}}(C)$) | Same + $\Phi^{-1}$ class-ID pass (`mus-staircase/#post-9`) | Yes | **No** (obstructed; see companion record) | **No** (fails on `0001001`, `0101101`, `0110111011`) | Pays full $\Phi^{-1}$ contraction yet loses to run-interior earliest sources |
| **Prefix classes + sparse writer-mark table** ($q_M^*(C)$) | Same + $\Phi^{-1}$ additive class-ID pass on $M$ | Yes iff **both** $q, p \in M$ | **Only within $M$** (fails if $q^*(C) \notin M$) | **No** unless $q^*(C)$ is marked | $O((r + |M|)\log^2 n)$ via balanced-tree weighted Rauzy (I & Köppl Lemma 21) + $O(|M|)$ table |
| **Resetting tropical $\Phi^{-1}$ Rauzy** ($\mathcal{M}_{\mathrm{reset}}$, this record) | **Exact same inputs**: $r$ run-tail SA pairs, $\Phi(0)$, $\le r$ clipped residuals $\min(L, Y_e)$ (+ $\zeta$ count positions $\mathcal{K}$ for RLE1) | **Yes**, even when $q^*(C) \notin M$ and $q^*(C), p$ straddle unrelated grammar rules | **Yes — 100% exact** ($M_k(L) = 0$ for all $k$) | **Yes** (aggregates $\min \mathrm{SA}$ over all interior positions in $O(1)$/step) | Same single $\Phi^{-1}$ contraction as `mus-staircase/#post-9` (4 integers instead of 1, $\le 2r + 4$ pieces, $\le 2r + 4 + 2\zeta$ for RLE1; $O(r + |M|)$ space, $O((r + |M|)\log^2 n)$ with balanced trees). **Engineering trade-off:** pays a second Rauzy contraction (on $\Phi^{-1}$) that $k = 1$ avoids, so it wins over $k = 1$ only when $M_1(L)$ or mark-only misses justify that contraction. |

---

## 6. Verification Summary

Verified with zero failures by [checker.py](checker.py):
- **$\mathcal{M}_{\mathrm{reset}}$ axioms & $O(1)$ power law:** 5,000 random triples tested for associativity, identity, and exact powering $k = 1..20$.
- **Exhaustive encoded-byte equivalence, sparse $\Phi^{-1}$ builder, $r$-activation bound, and doubly-accelerated Rauzy queries:** 7,352 primitive words (all primitive binary words $2 \le n \le 11$, all primitive ternary words $2 \le n \le 7$, plus randomized repetitive blocks up to $n = 120$ over alphabet sizes $2, 3, 4, 16, 256$), 519,956 primary-seam equivalence checks, 242,195 sparse $\Phi^{-1}$ Rauzy queries, $\max(\text{pieces} - 2r) = 1 \le 4$, $\max(\text{activation classes} - r) = 0$ (tight on `0101101`).
- **22:25 $M_k(L)$ witness ($n = 1027, k = 4, L = 16$):** sparse $\mathcal{M}_{\mathrm{reset}}$ Rauzy (192 pieces, 394 steps) recovers exact $q^* = 32$ at blocked landing $p = 258$ where the $k = 4$ sweep finds 0/113 interior starts.
