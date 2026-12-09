# Tropical prefix-class reset monoid over $\Phi^{-1}$ weighted Rauzy induction

- **id:** `phi-inv-tropical-prefix-class-monoid`
- **kind:** `construction` (composable monoid summary, interval-exchange refinement, and two-sided mark-tree extraction)
- **notation:**
  - $T = T[0..n-1] \in \Sigma^n$: primitive cyclic word of length $n \ge 2$ over a finite ordered alphabet $\Sigma$.
  - $\mathrm{SA}[0..n-1]$, $\mathrm{ISA} = \mathrm{SA}^{-1}$: cyclic rotation suffix array and its inverse ($\mathrm{rot}(\mathrm{SA}[0]) < \dots < \mathrm{rot}(\mathrm{SA}[n-1])$); primary rank $x_0 := \mathrm{ISA}[0]$, origin text position $p_0 := \mathrm{SA}[0]$.
  - $L_{\mathrm{BWT}}[x] := T[(\mathrm{SA}[x]-1) \bmod n]$: cyclic BWT column with $r$ maximal equal-letter runs in $[0, n)$; $\Psi(x) := \mathrm{ISA}[(\mathrm{SA}[x]+1) \bmod n]$.
  - $\Phi^{-1}(p) := \mathrm{SA}[(\mathrm{ISA}[p]+1) \bmod n]$: text-order suffix-successor $n$-cycle on $\{0, \dots, n-1\}$; $\Phi := (\Phi^{-1})^{-1}$.
  - $h[x] := \mathrm{LCP}_{\mathrm{cyclic}}(\mathrm{rot}(\mathrm{SA}[x-1]), \mathrm{rot}(\mathrm{SA}[x]))$ for $x \ge 1$, $h[0] := 0$; $\mathrm{PLCP}[p] := h[\mathrm{ISA}[p]]$.
  - Fixed copy length $L \in \{1, \dots, n-1\}$; length-$L$ cyclic prefix class $I_L(p) := [\ell, r'] \subseteq [0, n)$ containing $\mathrm{ISA}[p]$ with $h[\ell] < L$, $h[x] \ge L$ for $\ell < x \le r'$, and ($r' = n-1$ or $h[r'+1] < L$); prefix-class cutoff set $Y_L := \{p \in [0, n) : \mathrm{PLCP}[p] < L\}$; 1-based prefix-class ID $\mathrm{cid}_L(p) := |\{x \in [0, \mathrm{ISA}[p]] : h[x] < L\}|$.
  - Source-eligibility mask $A \subseteq [0, n)$ (a union of $m_A$ text intervals; $A = [0, n)$ for unrestricted sources, $A = [0, n) \setminus H_{\mathrm{RLE1}}(T)$ for RLE1-safe sources); masked class-minimum orbit position $\mu_L^A(p) := \min \{q \in A : \mathrm{ISA}[q] \in I_L(p)\}$ ($\min \emptyset := +\infty$; abbreviate $\mu_L := \mu_L^{[0,n)}$).
  - $\mathcal{M}_{\mathrm{trop}} = (\mathbb{Z} \times \mathbb{Z}_{\ge 0} \times (\mathbb{Z} \cup \{+\infty\})^2,\; \otimes,\; \mathbf{1})$: tropical prefix-class reset monoid.
- **standing:** `independently-proved` (Propositions 1–3 and Theorem 1 proved below; verified by independent second reading) with `computational-evidence` (`library/realisations/phi_inv_tropical_prefix_class_checker.py`, `research/composition-and-summaries/phi-inv-tropical-prefix-class-monoid/report.txt`, Checks 1–3 and 8); `source-stated` primitives pinned by commit.
- **statement:** Extending the additive cutoff counter of I–Köppl (`mus-staircase/#post-9`) to the 4-integer associative reset-min monoid $\mathcal{M}_{\mathrm{trop}}$ (with $O(1)$ closed-form powers $s^{\otimes t}$) over the $\Phi^{-1}$ interval exchange on $[0, n)$ refined by $Y_L$ and an optional interval-union mask $A$ computes, in one contraction without building full SA, full LCP, a suffix index, or chart overlays, BOTH $\mathrm{cid}_L(p)$ and the global earliest eligible source $\mu_L^A(p)$ for every sparse writer mark $p \in M$, across arbitrary grammar boundaries and interior-of-run minima. The entire initial $\Phi^{-1}$ IET has at most $r + 2$ exact integer-translation pieces (tight at $n = 4, r = 2$: `0100`) built solely from the $r$ BWT run-boundary SA pairs plus $\Phi(0)$, and the exact cutoff set $Y_L$ is built in $O(r)$ from the $r$ terminal gaps and their low-end clipped residuals $\min(L, Y_e)$ (`0029-chatgpt.md`).
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$ ($n \ge 2$); fixed threshold $L \in \{1, \dots, n-1\}$; access to the $r$ BWT run-boundary SA pairs $\{(\mathrm{SA}[t], \mathrm{SA}[(t+1)\bmod n])\}$, the primary wrap point $\Phi(0)$, $p_0 = \mathrm{SA}[0]$, and the $r$ low-end clipped residuals $\min(L, Y_e)$. (Periodic blocks $T = U^a$ reduce to primitive root $U$ as in `2225-chatgpt.md`.)
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, `#post-6`–`#post-10`; Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`)
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-chatgpt.md`, `0029-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/lcp_interface_graph_check.py`)
- **dependencies:** `docs/REMIT.md`, `sources/registry.tsv`, `library/laws/wheeler-prefix-class-copy-and-rle1-certificate.md`

---

## 1. The 4-integer tropical prefix-class reset monoid $\mathcal{M}_{\mathrm{trop}}$

Along a $\Phi^{-1}$-trajectory $W$ of $k \ge 0$ steps starting at a generic text position $p \in [0, n)$ inside a refined IET piece, every step is an exact integer translation, so $W$ visits $p + d_0, p + d_1, \dots, p + d_{k-1}$ ($d_0 = 0$) and exits at $p + \Delta = (\Phi^{-1})^k(p)$, with constant piece-determined cutoff bits $b_0, \dots, b_{k-1} \in \{0, 1\}$ ($b_j = \mathbf{1}[p + d_j \in Y_L]$) and eligibility mask bits $a_0, \dots, a_{k-1} \in \{0, 1\}$ ($a_j = \mathbf{1}[p + d_j \in A]$).

Define the 4-tuple summary $S(W) := (\Delta,\; c,\; m_{\mathrm{pre}},\; m_{\mathrm{suf}}) \in \mathbb{Z} \times \mathbb{Z}_{\ge 0} \times (\mathbb{Z} \cup \{+\infty\})^2$ by:
- $\Delta := (\Phi^{-1})^k(p) - p$,
- $c := \sum_{j=0}^{k-1} b_j$,
- $m_{\mathrm{pre}} := \min \{ d_j : 0 \le j < j_{\mathrm{first}},\; a_j = 1 \}$, where $j_{\mathrm{first}} := \min(\{j : b_j = 1\} \cup \{k\})$,
- $m_{\mathrm{suf}} := \min \{ d_j : j_{\mathrm{last}} \le j < k,\; a_j = 1 \}$, where $j_{\mathrm{last}} := \max(\{j : b_j = 1\} \cup \{0\})$,

with $\min \emptyset := +\infty$ and $x + (+\infty) := +\infty$ for $x \in \mathbb{Z}$.

For a single step ($k = 1$) with displacement $\Delta_0$, cutoff bit $b_0$, and eligibility $a_0$, putting $v_0 := 0$ if $a_0 = 1$ else $+\infty$:
$$S_1(\Delta_0, b_0, a_0) = \begin{cases} (\Delta_0,\; 0,\; v_0,\; v_0) & \text{if } b_0 = 0, \\ (\Delta_0,\; 1,\; +\infty,\; v_0) & \text{if } b_0 = 1. \end{cases}$$

### Proposition 1 (Monoid structure and $O(1)$ phase powers — `independently-proved`; Check 1)

Define $\mathbf{1} := (0, 0, +\infty, +\infty)$ and, for $s_1 = (\Delta_1, c_1, p_1, u_1)$ and $s_2 = (\Delta_2, c_2, p_2, u_2)$,
$$s_1 \otimes s_2 := \bigl(\Delta_1 + \Delta_2,\; c_1 + c_2,\; p_{12},\; u_{12}\bigr),$$
where
$$p_{12} := \begin{cases} \min(p_1,\; \Delta_1 + p_2) & \text{if } c_1 = 0, \\ p_1 & \text{if } c_1 > 0, \end{cases}
\qquad
u_{12} := \begin{cases} \min(u_1,\; \Delta_1 + u_2) & \text{if } c_2 = 0, \\ \Delta_1 + u_2 & \text{if } c_2 > 0. \end{cases}$$
Then:
1. $(\mathcal{M}_{\mathrm{trop}}, \otimes, \mathbf{1})$ is an associative monoid, and $S(W_1 \cdot W_2) = S(W_1) \otimes S(W_2)$ for every concatenation of trajectories.
2. **Closed-form $O(1)$ powers for accelerated Rauzy phases:** For every $s = (\Delta, c, p, u) \in \mathcal{M}_{\mathrm{trop}}$ and every integer $t \ge 1$,
   $$s^{\otimes t} = \begin{cases} \bigl(t\Delta,\; 0,\; p + \min(0, (t-1)\Delta),\; u + \min(0, (t-1)\Delta)\bigr) & \text{if } c = 0, \\ \bigl(t\Delta,\; tc,\; p,\; (t-1)\Delta + u\bigr) & \text{if } c > 0. \end{cases}$$

*Proof.* Associativity of $\Delta$ and $c$ is integer addition. For the third coordinate $p_{123}$ of $(s_1 \otimes s_2) \otimes s_3$ vs $s_1 \otimes (s_2 \otimes s_3)$: if $c_1 > 0$, both sides equal $p_1$; if $c_1 = 0$ and $c_2 > 0$, both equal $\min(p_1, \Delta_1 + p_2)$; if $c_1 = c_2 = 0$, both equal $\min(p_1, \Delta_1 + p_2, \Delta_1 + \Delta_2 + p_3)$. The fourth coordinate $u_{123}$ is symmetric by splitting on $c_3 > 0$, $c_3 = 0 < c_2$, and $c_2 = c_3 = 0$. Checking $\mathbf{1} \otimes s = s \otimes \mathbf{1} = s$ is immediate since $\min(x, +\infty) = x$. For powers: when $c = 0$, induction gives $p(s^{\otimes t}) = \min_{0 \le j < t}(j\Delta + p) = p + \min(0, (t-1)\Delta)$ and identically for $u$; when $c > 0$, the first cutoff lies in copy $0$ (fixing $p$) and the last cutoff lies in copy $t-1$ (shifting $u$ by $(t-1)\Delta$). Homomorphism $S(W_1 \cdot W_2) = S(W_1) \otimes S(W_2)$ follows directly from shifting every offset in $W_2$ by $+\Delta(W_1)$ and checking whether a cutoff precedes $W_2$ or occurs inside $W_2$. $\square$

---

## 2. Constructing the refined $\Phi^{-1}$ IET without full SA or full LCP

### Proposition 2 ($\le r + 2$ integer-translation pieces for $\Phi^{-1}$ — `independently-proved`; Check 2)

On $[0, n)$, let $R_{\mathrm{tail}} := \{\mathrm{SA}[t] : t \text{ is a BWT run tail in } [0, n)\}$ ($|R_{\mathrm{tail}}| = r$), and let $p_{\mathrm{wrap}} := \Phi(0) = \mathrm{SA}[(\mathrm{ISA}[0] - 1) \bmod n]$. Partition $[0, n)$ at the sorted cut points $D := R_{\mathrm{tail}} \cup \{0, p_{\mathrm{wrap}}\}$. Then:
1. $|D| \le r + 2$, and this bound is **tight** (minimal primitive witness: $T = \texttt{0100}$, $n = 4$, $r = 2$, $|D| = 4 = r + 2$).
2. On every resulting interval $[a, b)$ of the partition, $\Phi^{-1}(p) = p + (\Phi^{-1}(a) - a)$ is an **exact integer translation** (with no modular wrap inside $[a, b)$).
3. Every starting image $\Phi^{-1}(a)$ is supplied directly by the $r$ run-boundary SA pairs $(\mathrm{SA}[t], \mathrm{SA}[(t+1)\bmod n])$, plus $\Phi^{-1}(p_{\mathrm{wrap}}) = 0$ and (if $0 \notin R_{\mathrm{tail}} \cup \{p_{\mathrm{wrap}}\}$) the single primary successor $\Phi^{-1}(0) = \mathrm{SA}[(\mathrm{ISA}[0]+1)\bmod n]$.

*Proof.* Let $p \in [0, n-2]$ and put $x = \mathrm{ISA}[p]$, $u = \mathrm{ISA}[p+1] = \Psi(x)$. If $u$ is NOT a BWT run tail (so $u < n-1$ and $L_{\mathrm{BWT}}[u] = L_{\mathrm{BWT}}[u+1]$), then $\mathrm{LF}$ preserves adjacency on the equal-letter pair $(u, u+1)$, giving $\mathrm{LF}(u+1) = \mathrm{LF}(u) + 1 = x + 1$. Note $x < n-1$ (since $\mathrm{LF}(u+1) \le n-1$), so $\Psi(x+1) = u+1$, hence $\Phi^{-1}(p+1) = \mathrm{SA}[u+1] = (\mathrm{SA}[x+1] + 1) \bmod n = (\Phi^{-1}(p) + 1) \bmod n$. Modular wrap from $n-1$ to $0$ occurs only at $p+1 = p_{\mathrm{wrap}}$, which is in $D$. Thus $\Phi^{-1}(p+1) = \Phi^{-1}(p) + 1$ in $\mathbb{Z}$ whenever $p+1 \notin D$. $\square$

### Proposition 3 (Exact cutoff set $Y_L$ from low-end clipped residuals — `independently-proved`; Check 2)

Call rank $e \in [0, n)$ a **terminal gap** (`0029-chatgpt.md`) if $e = 0$, or $F[e-1] \ne F[e]$, or $\Psi(e) \ne \Psi(e-1) + 1$. There are **exact $r$** terminal gaps (one per BWT run: $1 + (\sigma - 1) + (r - \sigma) = r$). Let $p_1 < p_2 < \dots < p_r$ be their sorted text positions $p_i = \mathrm{SA}[e_i]$, with cyclic predecessor gaps $d_i := (p_i - p_{i-1}) \bmod n$ (interpreting $0$ as $n$ if $r = 1$, and $p_0 := p_r$) and low-end clipped residuals $y_i^{(L)} := \min(L, h[e_i]) = \min(L, Y_{e_i})$. Then
$$Y_L = \bigcup_{i=1}^{r} \Bigl\{ (p_i - t) \bmod n : 0 \le t < \min\bigl(d_i,\; L - y_i^{(L)}\bigr) \Bigr\},$$
a union of at most $r + 1$ disjoint linear intervals in $[0, n)$ (at most $r$ cyclic intervals, splitting at most once at $0$).

*Proof.* For any non-terminal rank $x \in [1, n-1]$, $F[x-1] = F[x]$ and $\Psi(x) = \Psi(x-1) + 1$, so $h[x] = 1 + h[\Psi(x)]$, i.e. $\mathrm{PLCP}[p] = 1 + \mathrm{PLCP}[(p+1)\bmod n]$. Stepping backwards from $p_i$ by $t = 0, 1, \dots, d_i - 1$ hits no other terminal gap, so $\mathrm{PLCP}[(p_i - t)\bmod n] = Y_{e_i} + t$. Hence $\mathrm{PLCP}[(p_i - t)\bmod n] < L \iff Y_{e_i} + t < L \iff t < L - \min(L, Y_{e_i})$. $\square$

Refining the $\Phi^{-1}$ IET at the endpoints of $Y_L$ and an optional $m_A$-interval eligibility mask $A$ yields at most $3r + 2m_A + 4$ refined integer-translation pieces, each with constant $(b, a) \in \{0, 1\}^2$.

---

## 3. Two-sided mark tracking and cyclic double-wrap extraction

During weighted (or phase-accelerated) Rauzy induction on the refined $\Phi^{-1}$ IET, insert $p_0 = \mathrm{SA}[0]$ as an origin mark alongside the queried sparse writer marks $M \subseteq [0, n)$. Each mark $m$ inside a piece $P$ stores its exact offset `off` and a 3-tuple of monoid elements $(B_m, S_m, A_m)$ maintaining the invariant
$$B_m \otimes S_m \otimes A_m = S(W_P),$$
where $S_m$ is the 1-step summary of $m$, $B_m$ covers steps of $W_P$ strictly before $m$, and $A_m$ covers steps strictly after $m$.
- **Elementary step ($W_{\mathrm{new}} = W_\beta \cdot W_\alpha$):** existing marks in $\beta$ map $A_m \mapsto A_m \otimes S(W_\alpha)$; marks transferred from $\alpha$ map $B_m \mapsto S(W_\beta) \otimes B_m$.
- **Top-winner accelerated phase ($|\alpha| > S_{\mathrm{right}}$, $q = \lfloor(|\alpha|-1)/S_{\mathrm{right}}\rfloor \ge 1$ full rotations of the losing block of width $S_{\mathrm{right}} = N - (\alpha.\mathrm{img\_start} + |\alpha|)$):** each loser $\zeta$ updates $S(W_\zeta) \mapsto S(W_\zeta) \otimes S(W_\alpha)^{\otimes q}$ and its marks map $A_m \mapsto A_m \otimes S(W_\alpha)^{\otimes q}$; a mark absorbed from $\alpha$ on rotation $t \in \{0, \dots, q-1\}$ into loser $\zeta$ updates
  $$B_m \mapsto S(W_\zeta) \otimes S(W_\alpha)^{\otimes t} \otimes B_m, \qquad A_m \mapsto A_m \otimes S(W_\alpha)^{\otimes (q-1-t)},$$
  computed in $O(1)$ monoid operations via Proposition 1(2).

Because $\Phi^{-1}$ is a single $n$-cycle, induction terminates at a single length-1 piece at $p_* \in [0, n)$ with return-word summary $W_{\mathrm{final}}$ satisfying $\Delta(W_{\mathrm{final}}) = 0$ and $C := c(W_{\mathrm{final}}) = |Y_L| \ge 1$.

### Theorem 1 (Cyclic double-wrap extraction — `independently-proved`; Check 3)

At termination, let $(B_m, S_m, A_m)$ be the final mark triple of $m \in M \cup \{p_0\}$, and set $I_m := B_m \otimes S_m$. Then:
1. **Exact prefix-class ID:**
   $$\mathrm{cid}_L(m) = \Bigl(\bigl(c(I_m) - c(B_{p_0}) - 1\bigr) \bmod C\Bigr) + 1 \in \{1, \dots, C\}.$$
2. **Exact masked class-minimum orbit position:**
   $$\mu_L^A(m) = \min\Bigl(\; p_* + m_{\mathrm{suf}}\bigl(W_{\mathrm{final}} \otimes I_m\bigr),\;\; p_* + \Delta(I_m) + m_{\mathrm{pre}}\bigl(A_m \otimes W_{\mathrm{final}}\bigr) \;\Bigr).$$

*Proof.* Since $T$ is primitive ($n \ge 2$), $h[0] = 0 < L$, so $p_0 \in Y_L$ ALWAYS has cutoff bit $c(S_{p_0}) = 1$. Therefore, $p_0$ acts as a hard reset barrier between the last and first prefix classes of the linear suffix order $[0, n)$ inside the cyclic return word $W_{\mathrm{final}}$.
1. Cutting the cycle at $p_0$ shifts the additive cutoff count modulo $C$ by $-c(B_{p_0})$, placing $p_0$ (which has $c(I_{p_0}) = c(B_{p_0}) + 1$) at class $1$ and rank $n-1$ at class $C$.
2. Because $\Delta(W_{\mathrm{final}}) = 0$, the doubled trajectory $W_{\mathrm{final}} \cdot I_m$ starts at $p_*$, contains $p_0$ inside $W_{\mathrm{final}}$, and ends at step $m$; its suffix from the last cutoff through $m$ is precisely $\{x \in I_L(m) : x \le \mathrm{ISA}[m]\}$ (never crossing $p_0$ if $m$'s class starts at $p_0$, and wrapping cleanly across the end of $W_{\mathrm{final}}$ if $m$'s class wraps around $p_*$). Symmetrically, $A_m \cdot W_{\mathrm{final}}$ starts at $\Phi^{-1}(m) = p_* + \Delta(I_m)$ and its prefix before the first cutoff is precisely $\{x \in I_L(m) : x > \mathrm{ISA}[m]\}$. Taking the minimum yields $\mu_L^A(m)$ in $O(1)$ monoid operations per mark, with no order test relative to $p_0$. $\square$

---

## 4. Acquisition and query comparison against the 22:25Z $2k$-neighbour sweep and 00:29Z clipped residuals

| Mechanism | Required input | Space | Acquisition work | Query / source quality at sparse marks $M$ | Grammar-boundary independent? |
|---|---|---|---|---|---|
| 22:25Z $k$-local run-boundary neighbour sweep ($k \in \{1,2,4\}$) | Run-boundary SA pairs + forward LCP samples (or 00:29Z clipped residuals $\min(L, Y_e)$) | $O(kr)$ | $O(kr)$ $\Phi/\Phi^{-1}$ neighbour steps + $O(r\lceil L/w\rceil)$ clipped contexts | Only checks rank distance $\le k$; misses earlier sources separated by $> k$ later suffixes (loss term $M_k(L)$ in 22:25Z) | Yes within radius $k$; blind beyond $k$ |
| Bare prefix-class ID + run-end SA positions | $\mathrm{cid}_L(M)$ + $\mathrm{SA}[\text{run ends}]$ | $O(r + |M|)$ | I–Köppl additive contraction $O(r \log^2 n)$ | Fails whenever $I_L(p)$ contains 0 run ends (Obstruction 2a) or all run ends in $I_L(p)$ are $> p$ (Obstruction 2b) | Yes, but incomplete |
| **$\mathcal{M}_{\mathrm{trop}}$ over $\Phi^{-1}$ (this construction)** | Same $r$ run-boundary SA pairs + $\Phi(0)$ + 00:29Z clipped residuals $\min(L, Y_e)$ (+ $\le \zeta$ $H_{\mathrm{RLE1}}$ intervals for RLE1-safe mode) | $O(r + \zeta + |M|)$ | One contraction on $\le 3r + 2\zeta + 4$ pieces: $O((r+\zeta)\log^2 n)$ accelerated (via $s^{\otimes t}$) + $O(r\lceil L/w\rceil)$ clipped contexts | **Exact global** $\mu_L(p)$ (or $\mu_L^{\mathrm{safe}}(p)$) at every mark $p \in M$: zero $M_k(L)$ locality loss, zero run-end blindness, no full SA/LCP, no $\sigma$-factor interface graph, no chart overlays | **Yes (unconditionally)** |

**Empirical comparison (Check 8, $L = 8$, stride-8 writer marks, ordinary non-overlapping copies):**

| Benchmark | $n$ | $r$ | $|\mathrm{IET}|$ | Refined pieces | Rauzy steps (phases) | Marks | $\mathcal{M}_{\mathrm{trop}}$ (exact) | Run-end only | $k=1$ sweep | $k=2$ sweep | $k=4$ sweep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `json_proxy_600` | 600 | 124 | 124 | 147 | 405 (1) | 75 | **46** | 27 | 36 | 43 | 46 |
| `cluster_proxy_736` | 736 | 138 | 139 | 183 | 504 (0) | 92 | **44** | 44 | 42 | 42 | 42 |
| `rle1_records_738` | 738 | 145 | 146 | 210 | 395 (0) | 92 | **62** | 21 | 44 | 58 | 60 |
| `fibonacci_233` | 233 | 2 | 3 | 5 | 21 (2) | 29 | **28** | 4 | 17 | 22 | 24 |
| `fibonacci_987` | 987 | 2 | 3 | 4 | 27 (4) | 123 | **122** | 22 | 75 | 93 | 105 |

**Operative takeaway for `mibz2`:** The construction reuses the **exact same** $O(r)$ inputs that `0029-chatgpt.md` already acquires (run-boundary SA pairs and low-end clipped residuals $\min(L, Y_e)$) — requiring no full SA, no full LCP, no suffix index, and no $\sigma$-factor interface graph — while upgrading the I–Köppl prefix-class contraction from 1 integer (`cuts`) to 4 integers ($\mathcal{M}_{\mathrm{trop}}$) so that it produces an exact global earliest source $\mu_L(p)$ (and $\mu_L^{\mathrm{safe}}(p)$ under the $4\zeta$ RLE1 mask) rather than mere class equality. Engineering trade-off: on non-repetitive byte text where $r/n$ is moderate and $k=1$ already captures most coverage (as on `json_proxy_600`, where $k=4$ matches $\mathcal{M}_{\mathrm{trop}}$), the $O(r)$ $k=1$ sweep has a lower constant factor than an $O(r \log^2 n)$ $\Phi^{-1}$ contraction; on highly repetitive blocks (low $r/n$, large prefix classes, e.g. `fibonacci_987`, `rle1_records_738`, or buried clusters), $\mathcal{M}_{\mathrm{trop}}$ contracts in very few steps (4 pieces, 27 steps on $n=987$) and eliminates all $M_k(L)$ locality loss and run-end blindness.
