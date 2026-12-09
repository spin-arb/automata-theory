# Wheeler Length-$L$ Prefix-Class Acquisition, Primary-Seam Copy Discovery, and RLE1 Count-Shadow Certificates

- **id:** `wheeler-prefix-acq-and-mark-sync-construction`
- **kind:** `construction`
- **notation:**
  - $T \in \Sigma^n$: a primitive cyclic word over a finite totally ordered alphabet $\Sigma$ of size $\sigma$ (all $n$ rotations $T^{(p)} = T[p:] + T[:p]$, $p \in \{0, \dots, n-1\}$, are distinct), anchored at the **primary seam** $p = 0$.
  - $\mathrm{SA}[0..n-1]$, $\mathrm{ISA}[0..n-1]$: cyclic rotation array and its inverse; $r_0 = \mathrm{ISA}[0]$ is the primary rank ($\mathrm{SA}[r_0] = 0$).
  - $F[x] = T[\mathrm{SA}[x]]$, $L[x] = \mathrm{BWT}[x] = T[(\mathrm{SA}[x] - 1) \bmod n]$; $r$ is the number of maximal equal-letter linear runs in $L[0..n-1]$.
  - $\psi(x) = \mathrm{ISA}[(\mathrm{SA}[x] + 1) \bmod n]$ (forward FL map), $\mathrm{LF}(x) = \psi^{-1}(x) = \mathrm{ISA}[(\mathrm{SA}[x] - 1) \bmod n]$ (backward LF map).
  - $h[x] = \mathrm{LCP}_{\mathrm{cyclic}}(T^{(\mathrm{SA}[x-1])}, T^{(\mathrm{SA}[x])})$ for $x \in \{1, \dots, n-1\}$, with $h[0] = 0$.
  - $B_L = \{0\} \cup \{x \in \{1, \dots, n-1\} : h[x] < L\}$: length-$L$ prefix-class cutoffs; $\Pi_L$ is the resulting partition of $\{0, \dots, n-1\}$ into $K_L(T) = |B_L|$ contiguous Wheeler prefix intervals $C = [\ell, u]$; $C_L(p)$ denotes the class containing $\mathrm{ISA}[p]$.
  - $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y] \in \{0, \dots, n-1\}$: earliest physical occurrence in class $C$.
  - $\mathcal{A}_L \subseteq \Pi_L$: **active** classes containing a BWT run boundary or the primary rank $r_0$; $\mathcal{P}_L = \Pi_L \setminus \mathcal{A}_L$: **passive** (interior-run) classes.
  - $\mathcal{T}_{\mathrm{RLE1}}$: bzip2's canonical RLE1 sequential decoder on $T \in \{0, \dots, 255\}^n$, with entry states $s(i) \in \{\bot\} \cup (\Sigma \times \{1, 2, 3, 4\})$, count-byte positions $Z = \{j \in [0, n) : s(j) = (\cdot, 4)\}$ ($|Z| = \zeta$), decoded output $\mathrm{dec}(i, L)$, and decoded buffer offset $\mathrm{out\_pos}(i)$.
- **standing:** Constructions 1–3 and Theorems 1–4 are **proved** below and **checked exhaustively** (including an independent second-reader audit) over all $7{,}232$ primitive cyclic words (binary $n \le 11$, ternary $n \le 7$; $61{,}324$ $(T, L)$ instances), all state pairs over $Q_{\mathrm{RLE1}}$ ($\sigma = 3, L \le 5$), canonical and arbitrary valid RLE1 streams, and targeted byte-alphabet benchmarks in `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/verify_wheeler_prefix_acq.py` (output pinned in `report.txt`).
- **statement:** Constructive acquisition of all Wheeler length-$L$ prefix classes $B_L$ directly from RLBWT runs and clipped terminal residuals (without full SA/LCP, suffix index, or chart overlays) in $O(rL)$ work with the exact class-count identity $K_L(T) = 1 + \sum_{e \in \mathcal{E}} \min(c(e), (L - Y_e)_+) \le 1 + (r - 1)L$; exact encoded-byte copy discovery at fixed length $L$ across arbitrary grammar boundaries with explicit primary-seam handling and active-class bound $|\mathcal{A}_L| \le r$; exact $4\zeta$ count-shadow RLE1 output-byte certificate; and direct acquisition/coverage comparison against the $k$-local run-boundary neighbour sweep.
- **hypotheses:** $T \in \Sigma^n$ is a primitive cyclic word; $L \in \{1, \dots, n\}$. For Construction 3 / Theorem 4, $T$ is any valid RLE1-encoded stream (every run of four identical literal bytes is immediately followed by a count byte $c \in \{0, \dots, 255\}$, and the stream does not end in state $(b, 4)$); canonical bzip2 RLE1 streams ($c \in \{0, \dots, 251\}$) are a strict subset, and all counterexamples in Law 2 / Obstruction 5 are witnessed inside canonical bzip2 RLE1 streams.
- **sources:**
  - `appendens/exp` commit `c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md` (`#post-9`, Fig. 8: length-$\ell$ prefix classes from PLCP cutoffs along the $\Phi^{-1}$ cycle; Tomohiro I & Dominik Köppl 2026, arXiv:2612.07135v1).
  - `lmmx/mibz2` commit `3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8`, `docs/journal/2026-12-08-exchange/2225-{chatgpt,claude}.md` and `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py` (cyclic $k$-local sweep, primary seam, RLE1 seam `1112222112`, `rank_obstruction` witness).
  - `lmmx/mibz2` commit `e0ceb4319f23228431597297a40980c9823fc508`, `docs/journal/2026-12-08-exchange/0029-{chatgpt,claude}.md` and `docs/journal/2026-12-08-routing-and-spelling/gap_activation_check.py` (forward-LCP terminals $e$, residuals $Y_e$, truncated mark-context sweep for clipped residuals $\min(L, Y_e)$).
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`), `mibz2-routing-spelling` (`a621a00bc5359c3001d306da8e421c226519dc4b`).
- **dependencies:** Paired with `library/laws/wheeler-prefix-acq-and-mark-sync/README.md` (sparse writer-mark sufficiency IFF laws and minimal obstructions) and `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/verify_wheeler_prefix_acq.py`.

---

## Construction 1 & Theorem 1: LF-Chain Terminal-Generated Prefix-Class Acquisition and Exact Class-Count Law

### Setup: Terminal gaps $\mathcal{E}$ and backward $\mathrm{LF}$-chains
Call a rank gap $x \in \{1, \dots, n-1\}$ **stepping** if $F[x-1] = F[x]$ and $\psi(x) = \psi(x-1) + 1$, in which case define its forward step $\tau(x) = \psi(x)$. Call a non-stepping gap $e \in \{1, \dots, n-1\}$ a **terminal gap** ($e \in \mathcal{E}$):
- **Type 0 ($F$-bucket boundary):** $F[e-1] \ne F[e]$; here $Y_e := h[e] = 0$.
- **Type 1 (same-letter BWT run gap):** $F[e-1] = F[e] = a$ and $\psi(e) > \psi(e-1) + 1$; here $\psi(e-1)$ is the tail of some BWT run of $a$ and $\psi(e)$ is the head of the next BWT run of $a$, with $Y_e := h[e] \ge 1$.

**Theorem 1 (Disjoint LF-Chain Decomposition and Exact Class-Count Law — Proved).**
1. *(Exact terminal count.)* $|\mathcal{E}| = r - 1$ identically.
2. *(Disjoint chain partition.)* The directed graph on $\{1, \dots, n-1\}$ with arcs $x \to \tau(x)$ is a disjoint union of $r - 1$ directed paths. Each path starts at a unique linear BWT run head $b \in \{1, \dots, n-1\}$ ($L[b-1] \ne L[b]$) and terminates at a unique $e \in \mathcal{E}$. Walking **backward** from $e \in \mathcal{E}$ via $\mathrm{LF}$—stopping as soon as the current gap is a BWT run head—enumerates the chain $y_0 = e, y_1 = \mathrm{LF}(e), \dots, y_{c(e)-1} = \mathrm{LF}^{c(e)-1}(e)$ of length $c(e) \ge 1$, with exact cyclic LCP values
   $$h[y_d] = Y_e + d \qquad (0 \le d < c(e)).$$
3. *(Exact cutoff set and class-count identity.)* For every $L \in \{1, \dots, n\}$,
   $$B_L = \{0\} \cup \bigsqcup_{e \in \mathcal{E},\; Y_e < L} \bigl\{\mathrm{LF}^d(e) : 0 \le d < \min(c(e),\, L - Y_e)\bigr\},$$
   and hence
   $$K_L(T) = 1 + \sum_{e \in \mathcal{E}} \min\bigl(c(e),\; \max(0, L - Y_e)\bigr) \le \min\bigl(n,\; 1 + (r - 1) L\bigr).$$
4. *(Tightness.)* The upper bound $1 + (r - 1) L$ is attained with **exact equality** by $T_{k,L} = \prod_{j=1}^k (0^L c_j)$ over alphabet $\{0, c_1, \dots, c_k\}$ ($r = k + 1$, $K_L = 1 + kL = 1 + (r - 1)L$). Over a **binary** alphabet $\Sigma = \{0, 1\}$, the family $T_{k,L}^{\mathrm{bin}} = \prod_{j=1}^k (0^L 1^j)$ ($L \ge k + 2$) has $r = 2k$ and $K_L(T_{k,L}^{\mathrm{bin}}) / (rL) \to 1/2$ as $L/k \to \infty$.

**Proof.**
1. Let $r_a \ge 1$ be the number of linear runs of letter $a$ in $L[0..n-1]$, so $\sum_a r_a = r$. Type-0 terminals count $\sigma - 1$ transitions between distinct letters in $F$; Type-1 terminals biject with consecutive same-letter run pairs $(\mathrm{tail}_i(a), \mathrm{head}_{i+1}(a))$ via $e = \mathrm{LF}(\mathrm{head}_{i+1}(a))$, giving $\sum_a (r_a - 1) = r - \sigma$. Their sum is $|\mathcal{E}| = r - 1$.
2. Because $\psi$ is a bijection, $\tau$ is injective on $\{1, \dots, n-1\} \setminus \mathcal{E}$. A gap $y \in \{1, \dots, n-1\}$ has a $\tau$-predecessor $x$ iff $x = \mathrm{LF}(y)$ satisfies $x \ge 1$, $F[x-1] = F[x]$, and $\psi(x-1) = y - 1$. By order-preservation of $\mathrm{LF}$ within each letter bucket, this holds iff $L[y-1] = L[y]$ (i.e., $y$ is not a BWT run head). Since $T$ is primitive, no gap satisfies $h[x] = h[\tau(x)] + 1$ around a cycle; every gap reaches a unique terminal in finite steps. Thus the in-degree and out-degree of every vertex are $\le 1$, yielding $r - 1$ disjoint directed paths from the $r - 1$ BWT run heads to the $r - 1$ terminals, with $h[\mathrm{LF}(y)] = h[y] + 1$ along each backward step.
3. Directly from (2): $h[y_d] = Y_e + d < L \iff d < L - Y_e$. Disjointness of the $r - 1$ paths gives the exact sum, bounded above by $1 + (r - 1)L$.
4. For $T_{k,L} = \prod_{j=1}^k (0^L c_j)$, the $k$ rotations starting with $0^L$ form one class, while all other $kL$ rotations contain a unique $c_j$ within their first $L$ letters, so $K_L = 1 + kL$. Sorting rotations places $0^L c_j$ in positions $0..k-1$ preceded by $c_{j-1}$ (giving $k$ distinct singletons in $L$, i.e. $k$ runs) and all remaining rotations preceded by $0$ (one run of $kL$ zeros), giving $r = k + 1$ and $K_L = 1 + (r - 1)L$ (verified at $k \in \{4, 8, 16\}, L = 8$: $r \in \{5, 9, 17\}$, $K_L \in \{33, 65, 129\}$). For binary $T_{k,L}^{\mathrm{bin}} = \prod_{j=1}^k (0^L 1^j)$, every offset $t \in \{1, \dots, L - j - 1\}$ inside block $j$ sees the unique pattern $0^{L-t} 1^j 0$ within length $L$, yielding $K_L = \Theta(kL) = \Theta(rL)$ with $K_L/(rL) = 0.4609, 0.4805, 0.4902$ for $k=4, L=16, 32, 64$ ($r = 8$). $\blacksquare$

### Construction 1 (Acquisition of $B_L$ without full SA/LCP, suffix index, or chart overlays)
Given the $r$-run RLBWT and the at most $2r$ run-boundary physical positions:
1. List the $r - 1$ terminals $\mathcal{E}$ directly from the $r$ runs (Type 0 = $F$-bucket starts; Type 1 = $\mathrm{LF}(\mathrm{head}_{i+1}(a))$ paired with $(u, v) = (\mathrm{tail}_i(a), \mathrm{head}_{i+1}(a))$).
2. Acquire the **clipped residuals** $\tilde{Y}_e = \min(L, Y_e)$ for Type-1 terminals via the two-lap truncated mark-context sweep over the $\le 2r$ run-boundary marks (`00:29` §2): $O(rL)$ time and $O(rL/w)$ words, avoiding both full SA/LCP and the $\sigma$-blowup of the full LCP interface graph.
3. For each $e \in \mathcal{E}$ with $\tilde{Y}_e < L$, walk backward from $e$ via $\mathrm{LF}$ for at most $L - \tilde{Y}_e - 1$ steps, stopping early at any BWT run head, and emit every visited rank into $B_L$.

**Work:** $O(rL)$ context acquisition plus at most $K_L - 1 \le (r - 1)L$ backward $\mathrm{LF}$ steps (each $O(1)$ on a balanced move structure or $O(\log r)$ on a bare RLBWT). **Zero** full SA, **zero** full LCP, **zero** suffix index, **zero** chart overlays.

---

## Construction 2 & Theorem 2: Primary-Seam Source Safety and Active-Class Reduction

**Theorem 2 (Primary-Seam Source Safety — Proved).**
Let $p \in \{0, \dots, n - L\}$ be any valid linear encoded destination, and let $C = C_L(p) \in \Pi_L$ be its **cyclic** length-$L$ prefix class.
1. Every rank $y \in C$ with physical coordinate $q = \mathrm{SA}[y] < p$ automatically satisfies $q + L < n$ (seam-free) and $T[q..q+L) = T[p..p+L)$ (exact linear match without wrapping at the primary seam $0/n$).
2. Seam-straddling rotations $q_{\mathrm{seam}} \in [n - L + 1, n - 1]$ inside $C$ always satisfy $q_{\mathrm{seam}} > n - L \ge p$, so they never satisfy $q < p$ and never attain $\mu_L(C)$ whenever $C$ contains any valid destination $p \le n - L$.
3. Consequently, storing the **single integer** $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y]$ per class gives an exact $O(1)$ query at every valid destination $p \in [0, n - L]$—independent of grammar boundaries and with zero rank-distance truncation ($M_\infty(L) = 0$):
   - **Overlap mode:** an earlier usable encoded source exists iff $\mu_L(C_L(p)) < p$, in which case $q = \mu_L(C_L(p))$ is one.
   - **Ordinary (non-overlapping) mode:** an earlier ordinary source exists iff $\mu_L(C_L(p)) \le p - L$, in which case $q = \mu_L(C_L(p))$ is one.
4. *(Destination clipping is necessary.)* Dropping $p \le n - L$ admits false wrap-around sources; minimal witness: $T = \mathtt{0010}$ ($n = 4, L = 2$), where $p = 3 > 4 - 2$ shares cyclic class $[0, 1]$ (`00`) with $\mu_2 = 0 < 3$.

**Proof.**
If $q < p \le n - L$, then $0 \le q < q + L < p + L \le n$, so neither $[q, q+L)$ nor $[p, p+L)$ crosses $n$, making equality of length-$L$ cyclic rotation prefixes identical to linear factor equality $T[q..q+L) = T[p..p+L)$. Since $\mu_L(C) \le q$ for every $q \in C$, there exists $q \in C$ with $q < p$ (resp. $q \le p - L$) iff $\mu_L(C) < p$ (resp. $\mu_L(C) \le p - L$). $\blacksquare$

**Theorem 3 (Active Prefix-Class Bound and Global Gap-End Theorem — Proved).**
Let $\mathcal{A}_L \subseteq \Pi_L$ be the set of **active** length-$L$ prefix classes (those spanning at least one BWT run boundary $L[b-1] \ne L[b]$, or containing the primary rank $r_0$).
1. $|\mathcal{A}_L| \le \min(K_L, r)$ identically, **independent of $L$**.
2. *(Global gap-end theorem.)* For both overlap ($\mathrm{LPF}^{\mathrm{ov}}$) and ordinary ($\mathrm{LPF}^{\mathrm{ord}}$) modes, every position $p \in [1, n - L]$ where global length-$L$ eligibility turns on ($\mathrm{LPF}(p-1) < L \le \mathrm{LPF}(p)$) satisfies $C_L(p) \in \mathcal{A}_L$.

**Proof.**
1. Because the intervals in $\Pi_L$ are pairwise disjoint, each of the $r - 1$ linear BWT run boundaries $(b - 1, b)$ lies strictly inside at most one interval of $\Pi_L$, and the primary rank $r_0$ lies in at most one interval of $\Pi_L$. Hence $|\mathcal{A}_L| \le (r - 1) + 1 = r$.
2. Suppose $C_L(p) \in \mathcal{P}_L$ (passive) and $\mathrm{LPF}(p) \ge L$. Let $q \in C_L(p)$ witness $\mathrm{LPF}(p) \ge L$ (so $q < p$, and $q \le p - L$ in ordinary mode). Because $r_0 \notin C_L(p)$, we have $q > 0$; because $C_L(p)$ lies inside one BWT run, $T[q-1] = L[\mathrm{ISA}[q]] = L[\mathrm{ISA}[p]] = T[p-1]$. Hence $T[q-1..q+L) = T[p-1..p+L)$ is a valid earlier match at $p - 1$ of length $L + 1 > L$ with the same source distance $(p-1) - (q-1) = p - q$, contradicting $\mathrm{LPF}(p-1) < L$. $\blacksquare$

*Caveat (proved in `library/laws/wheeler-prefix-acq-and-mark-sync/README.md`, Obstruction 4):* $\mathcal{A}_L$ covers 100% of global gap-ends in $O(r)$ space, but a greedy copy **landing** $p = p_{\mathrm{prev}} + \ell$ can enter a passive class $C_L(p) \in \mathcal{P}_L$ with $\mathrm{LPF}(p) \ge L$ and $\mu_L(C_L(p)) > \mu_L(C_L(p-1)) + 1$ (minimal witnesses `0010001` and `000100001`).

---

## Construction 3: Exact RLE1 Output-Byte Certificate (the $4\zeta$ Count-Shadow)

An encoded match $T[q..q+L) = T[p..p+L) = w$ does **not** automatically certify decoded output-byte equality $\mathrm{dec}(q, L) = \mathrm{dec}(p, L)$ (e.g., `22:25` witness `1112222112` at $q=1, p=7, L=3$: `112` decodes to `112` at $q=1$ vs `212` at $p=7$).

For $w = w_0 \cdots w_{L-1}$ with leading run length $\rho(w) = \max\{k \le L : w_0 = \dots = w_{k-1}\}$, define the **effective RLE1 entry tag** $\tau_w(s(i))$ of position $i \in C_L(w)$:
$$\tau_w(s(i)) = \begin{cases}
\mathrm{COUNT}(b) & \text{if } s(i) = (b, 4)\text{ (position } i \in Z\text{ is a count byte)}, \\
\mathrm{RUN}(m) & \text{if } s(i) = (w_0, m)\text{ with } m \in \{1, 2, 3\},\; 4 - m < L,\; \rho(w) \ge 4 - m, \\
\mathrm{FRESH} & \text{otherwise.}
\end{cases}$$

**Theorem 4 (Exact RLE1 Output-Byte Certificate and $4\zeta$ Count-Shadow — Proved).**
Let $Z = \{j \in [0, n) : s(j) = (\cdot, 4)\}$ ($|Z| = \zeta$) and define the length-$L$ count shadow
$$S_Z^{(L)} = \bigcup_{d=0}^{\min(3,\, L - 1)} \{j - d : j \in Z,\; j - d \ge 0\}, \qquad |S_Z^{(L)}| \le \min(4, L)\,\zeta \le 4\zeta.$$
1. *(Shadow confinement.)* Every position $i \in [0, n - L]$ with $\tau_w(s(i)) \ne \mathrm{FRESH}$ lies in $S_Z^{(L)}$. Hence at most $\min(4, L)\zeta \le 4\zeta$ positions across the entire block leave the default `FRESH` subclass.
2. *(Per-step, interior-cut, and output-byte sufficiency.)* For any $q < p \le n - L$ with $T[q..q+L) = T[p..p+L) = w$:
   $$\tau_w(s(q)) = \tau_w(s(p)) \implies \forall j \in \{0, \dots, L-1\},\; \mathrm{emit}(q + j) = \mathrm{emit}(p + j),$$
   which implies both whole decoded-byte equality $\mathrm{dec}(q, L) = \mathrm{dec}(p, L)$ and exact relative decoded-offset agreement $\mathrm{out\_pos}(q + j) - \mathrm{out\_pos}(q) = \mathrm{out\_pos}(p + j) - \mathrm{out\_pos}(p)$ at every interior encoded cut $0 \le j \le L$. Moreover, $\tau_w(s(q)) = \tau_w(s(p))$ with $q < p$ unconditionally implies strict decoded progress $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ (whereas $\mathrm{dec}(q, L) = \mathrm{dec}(p, L)$ alone can collapse to zero-lag $\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p)$; see `library/laws/` Obstruction 5.4). In particular, whenever $q, p \notin S_Z^{(L)}$, encoded length-$L$ equality unconditionally certifies per-step emission equality and $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$.
3. *(Automatic exit-state preservation for $L \ge 4$ or non-monochromatic $w$; strictly one-way.)* Whenever **$L \ge 4$** OR $w$ is non-monochromatic ($|\{w_0, \dots, w_{L-1}\}| \ge 2$), $\tau_w(s(q)) = \tau_w(s(p))$ **additionally guarantees identical RLE1 exit states** $s(q + L) = s(p + L)$. The converse is **strictly false** even for $L \ge 4$ and non-monochromatic $w$: equal $(\mathrm{dec}, s_{\mathrm{exit}})$ implies neither equal $\tau_w$ nor per-step / interior-cut offset agreement, and without matching $\tau_w$, output-byte equality alone fails to preserve exit state even at $L = 4$ (canonical witnesses in `library/laws/`, Law 2 / Obstruction 5).
4. *(Decoded buffer offset, copy length, and ordinary monotonicity.)* A runnable output-byte `memcpy` requires three exact quantities beyond the encoded match:
   - **Tag compatibility:** $\tau_w(s(q)) = \tau_w(s(p))$ (free outside $S_Z^{(L)}$; at most $4\zeta$ refined shadow positions; sufficient for whole copy, interior cuts, strict overlap progress, and—for $L \ge 4$ or non-monochromatic $w$—streaming continuation).
   - **Decoded length:** $|\mathrm{dec}(p, L)| = L + \sum_{j \in Z \cap [p, p+L)} (T[j] - 1)$ (equals $L$ whenever $Z \cap [p, p+L) = \emptyset$).
   - **Decoded source address:** $\mathrm{out\_pos}(q) = q + \Delta(q)$ where $\Delta(q) = \sum_{j \in Z,\, j < q} (T[j] - 1)$ is a step function with **only $\zeta$ jumps** ($O(\zeta)$ storage, or stored directly as $\mathrm{out\_pos}(\mu_L(C, \tau))$ alongside $\mu_L$).
   - **Ordinary preservation:** $q + L \le p \implies \mathrm{out\_pos}(q) + |\mathrm{dec}(q, L)| \le \mathrm{out\_pos}(p)$ unconditionally (encoded ordinary implies decoded ordinary; encoded overlapping can shift period in output space—even under equal $\tau_w$—and under $\mathrm{dec}$ alone can collapse to zero lag $\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p)$—witness `1111000000` in `library/laws/`).

**Proof.**
If $i \notin S_Z^{(L)}$, then $i \notin Z$ (so $s(i) \ne (\cdot, 4)$) and no $j \in Z$ lies in $\{i + 1, \dots, i + \min(3, L-1)\}$; hence if $s(i) = (w_0, m)$ with $m \in \{1, 2, 3\}$, the leading $w_0$-run cannot trigger a count byte strictly inside $[i, i+L)$, so $\tau_w(s(i)) = \mathrm{FRESH}$. Now suppose $\tau_w(s(q)) = \tau_w(s(p))$ with $q < p \le n - L$. If the common tag is $\mathrm{COUNT}(b)$ or $\mathrm{RUN}(m)$, then $s(q) = s(p)$ identically, so all per-step emissions and the exit state coincide. If both are $\mathrm{FRESH}$, neither position is a count byte and neither triggers a count byte during the leading $w_0$-run before its end (nor strictly inside $w$ when $w = w_0^L$): every step $0 \le j < \min(\rho(w), L)$ emits the literal byte $w_0$ identically at $q$ and $p$ (and if $\rho(w) \ge 4$ with $L \ge 4$, no $(w_0, m)$ with $m \in \{1,2,3\}$ has tag $\mathrm{FRESH}$, so both enter at states with $\mathrm{last} \ne w_0$ or $\bot$ and reach $(w_0, 4)$ together at step $4$). Whenever $\rho(w) < L$ (non-monochromatic), both positions enter step $\rho(w)$ with $\mathrm{run} \le 3$ and read $w_{\rho(w)} \ne w_0$, synchronizing into the exact same state $(w_{\rho(w)}, 1)$ and agreeing on every remaining per-step emission and on the exit state $s(q + L) = s(p + L)$. For strict overlap progress under $\tau_w(s(q)) = \tau_w(s(p))$: every literal byte emits length $1$ and every count byte resets to $\bot$ (so the following byte is a literal); hence $\mathrm{out\_pos}(p) = \mathrm{out\_pos}(q)$ with $q < p$ is possible only when $p = q + 1$, $q \in Z$, and $T[q] = 0$, which forces $\tau_w(s(q)) = \mathrm{COUNT}(b) \ne \mathrm{FRESH} = \tau_w(s(q+1))$, a contradiction. The offset and length formulas follow by summing the net expansion $T[j] - 1$ over each count byte $j \in Z$, and monotonicity of $\mathrm{out\_pos}$ yields $q + L \le p \implies \mathrm{out\_pos}(q) + |\mathrm{dec}(q, L)| = \mathrm{out\_pos}(q+L) \le \mathrm{out\_pos}(p)$. $\blacksquare$

---

## Acquisition and Coverage Comparison vs the $k$-Local Run-Boundary Neighbour Sweep

| Criterion | $k$-local run-boundary sweep (`22:25` / `00:29`) | Wheeler prefix classes + $\mu_L(C)$ (full $\Pi_L$) | Wheeler active classes only ($\mathcal{A}_L$) |
|---|---|---|---|
| Cutoff / LCP acquisition | $O(rL)$ clipped contexts + $O(kr)$ $\Phi$/$\Phi^{-1}$ steps | $O(rL)$ clipped contexts + $\le K_L - 1 \le (r-1)L$ $\mathrm{LF}$-steps | Same cutoffs around $\le r$ run-crossing/primary classes |
| Class / table size | $O(kr)$ neighbour halo | $K_L \le \min(n, 1 + (r-1)L)$ (tight $\Theta(rL)$) | $|\mathcal{A}_L| \le r$ (independent of $L$) |
| Source aggregate acquisition | Local $\Phi$ radius $2k$ + nearest-smaller-SA stack ($O(kr)$) | **Cannot come from run-end SA** (Obstruction 1); needs interval $\min \mathrm{SA}$ (e.g., streaming first-visit writer mark or $\Phi^{-1}$ tropical contraction) | Same interval $\min \mathrm{SA}$, restricted to $\le r$ active classes |
| Rank-distance regret $M_k(L)$ | $M_k(L) > 0$ (unbounded loss when $>k$ later occurrences intervene) | **$M_\infty(L) = 0$** (unrestricted earlier source, crosses arbitrary grammar boundaries) | $M_\infty(L) = 0$ at all global gap-ends; can miss passive copy landings |
| Extra RLE1 certificate | Refined run labels: $\le 2\zeta$ extra joins | $4\zeta$ count-shadow tags + $\zeta$ offset jumps | Same $O(\zeta)$ count-shadow + offset jumps |

### Measured comparison (ordinary copies, `verify_wheeler_prefix_acq.py` Suite 5)

| Benchmark ($n, r, L$) | Global greedy | $k=1$ / $k=2$ / $k=4$ cov ($M_k$) | Wheeler full ($K_L$, $\mathrm{LF}$ steps): fixed-$L$ / ext | Wheeler active ($|\mathcal{A}_L|$): fixed-$L$ / ext |
|---|---:|---:|---:|---:|
| `22:25` rank obstruction ($1027, 186, 16$) | 844 | 716 (144) / 716 (144) / 716 (144) | $K_{16}=273$, 89 steps: **784** (49c) / **844** (7c) | $|\mathcal{A}_{16}|=3$: 112 (7c) / 716 (6c) |
| Structured JSON proxy ($1947, 270, 8$) | 1838 | 1492 (397) / 1609 (191) / 1676 (130) | $K_8=435$, 301 steps: **1784** (223c) / **1832** (132c) | $|\mathcal{A}_8|=16$: 1248 (156c) / 1618 (130c) |
| Structured JSON proxy ($1947, 270, 16$) | 1543 | 1321 (263) / 1388 (106) / 1459 (63) | $K_{16}=897$, 698 steps: **1456** (91c) / **1569** (66c) | $|\mathcal{A}_{16}|=38$: 1104 (69c) / **1485** (65c) |

On the `22:25` rank obstruction, Wheeler prefix-class acquisition uses only **89** backward $\mathrm{LF}$-steps (vs $2kr = 1488$ $\Phi$-steps for $k=4$) and recovers the full **844**-byte optimum where $k=4$ stalls at 716. On the JSON proxy at $L=16$, even the 38-class active subset beats $k=4$ (1485 vs 1459), while the full table's earliest-source choice (1569) even surpasses longest-match greedy (1543). The exact remaining price of the Wheeler route is acquiring the per-class minimum $\mu_L(C)$ (provably unreachable from run-end SA values alone).
