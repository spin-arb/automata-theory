# Run-Record Cocycle Evaluation: Beatty Floor-Sum Collapse and Rauzy–Veech SLP Annotation for Weighted FSTs

- **id:** `wfst-run-record-cocycle-evaluation`
- **kind:** `construction` (exact algorithms, model-separation theorem, explicit cut-access accounting, and four-model complexity comparison)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer ($w : Q \times A \to \mathbb{Z}$), with cumulative offset $Z_p = w(q_0, T[0 \dots p - 1])$ and entering state $q_p = \delta(q_0, T[0 \dots p - 1])$ at text cut $p \in \{0, \dots, n\}$.
  - $T = T[0 \dots n - 1] \in A^n$ terminated by a unique least endmarker $T[n] = \$ \notin A$; $N = n + 1$; suffix array $\mathrm{SA}[0 \dots N - 1]$ and its inverse $\mathrm{ISA}[0 \dots N - 1]$; $\mathrm{BWT}$ column $L[i] = T[(\mathrm{SA}[i] - 1) \bmod N]$ with $r$ maximal equal-letter runs; first column $F[i] = T[\mathrm{SA}[i]]$; $\mathrm{LF}$ mapping $L$-rows to $F$-rows and $\Psi = \mathrm{LF}^{-1}$ advancing text position $p \mapsto (p + 1) \bmod N$.
  - $T_m = V_m \# V_m \$$ ($m = F_k = u + v$, $u = F_{k-2}$, $v = F_{k-1}$, $\$ < \# < a < b$): doubled modified Fibonacci family obtained by inverting the cyclic BWT $b^u \$ a^{v-1}$ to $V_m \in \{a, b\}^{m-1}$.
  - $\mathrm{floor\_sum}(n, m, a, b) = \sum_{t=0}^{n-1} \lfloor (at + b)/m \rfloor$ ($n \ge 0, m > 0, a \ge 0, b \ge 0$).
  - $G_R$: right-end Rauzy–Veech induction binary straight-line program (SLP) for $\$ \cdot T[0 \dots n - 1]$ of size $S_{\mathrm{Rauzy}}$ rules and height $h_R$.
  - Models A, B, C: the three cut-access interfaces defined in [`library/laws/weighted-transducer-affine-sampling.md`](../laws/weighted-transducer-affine-sampling.md) (Model A: reader knows text position $p$; Model B: reader knows only BWT row $i = \mathrm{ISA}[p]$; Model C: reader knows only output offset $Z_p$).
- **standing:** `independently-proved` and `second-reader-checked` (Theorems 4–5 and all complexity separations audited by an independent second reader), with `computational-evidence` from [`library/realisations/wfst_reduced_holonomy_birkhoff_check.py`](../realisations/wfst_reduced_holonomy_birkhoff_check.py) (Checks C4–C5); motivating run-record vs grammar separation `source-stated` in the pinned mibz2 journal.
- **statement:** Grammar lower bounds on bad-stretch relative increments bind only grammar-record evaluators, not run-record / interval-exchange evaluators. (1) On the doubled modified Fibonacci family $T_m = V_m \# V_m \$$ ($r = 4$ BWT runs at every scale $m = F_k$) equipped with the 2-state Tier-2 marker transducer $M_c$ ($w(0, x) = 1$, $w(1, x) = 1 + c(x)$ with $c(a) \neq c(b)$), every bounded-period affine cover requires $\Omega(m)$ records ($\sum p_i > (m - 1)/4$) and every run-length straight-line program (RLSLP) whose expansion contains the relative increment string $c(V_m)$ requires at least $1 + \lceil \log_4(m - 1) \rceil = \Omega(\log m)$ rules; **yet** in the run-record (interval-exchange) model, storing only the five integers $(m, u, u^{-1} \bmod m, c(a), c(b))$ ($O(1)$ words of space) answers exact $N_b(j)$, $Z_p$, and $D(i) = Z_{\mathrm{SA}[i+1]} - Z_{\mathrm{SA}[i]}$ queries in $O(\log m)$ arithmetic operations under **both** Model A (text position $p$) and Model B (BWT row $i$, using one modular inverse plus parity for $O(1)$ row-to-position recovery) via the exact Euclidean Beatty floor-sum recursion (Theorem 4). (2) For an arbitrary deterministic additive-weight FST $M = (Q, A, \delta, w)$ and any primitive text $T\$$, right-end Rauzy–Veech induction on the $r$-interval exchange $\Psi = \mathrm{LF}^{-1}$ constructs a binary SLP $G_R$ of $S_{\mathrm{Rauzy}}$ rules spelling $\$ \cdot T$, and annotating each rule $U$ bottom-up with its single-state transducer action $(f_U, g_U) : Q \to Q \times \mathbb{Z}$ uses $O(|Q| S_{\mathrm{Rauzy}})$ words (with no separate bad-stretch grammar $g_B$) and answers exact $(q_p, Z_p)$ queries at any cut $p$ in $O(h_R)$ time ($O(\log n)$ after balancing), explicitly charging stretch/cut navigation, step accumulation, and state propagation (Theorem 5).
- **hypotheses:** Deterministic finite-state transition function $\delta : Q \times A \to Q$; integer-valued additive weights $w : Q \times A \to \mathbb{Z}$; unique least endmarker $\$$ ensuring $\Psi = \mathrm{LF}^{-1}$ is a single cycle of length $N = n + 1$; word-RAM with word size $\Theta(\log n)$.
- **sources:**
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - Upstream provenance for the four-run Fibonacci witness, Beatty floor-sum collapse, and Rauzy–Veech induction annotation: `lmmx/mibz2@8d523eaef2624d1f7139c449a902b1e0a41f30ac` (`docs/journal/2026-12-08-exchange/1621-chatgpt.md`, `1621-claude.md`, and `docs/journal/2026-12-08-routing-and-spelling/README.md` §§16:12Z–16:21Z).
- **dependencies:**
  - Periodic-stretch affine law and access models: [`library/laws/weighted-transducer-affine-sampling.md`](../laws/weighted-transducer-affine-sampling.md)
  - Companion reduced-holonomy and RLE1 pair-SCC law: [`library/laws/wfst-reduced-holonomy-birkhoff-normal-form.md`](../laws/wfst-reduced-holonomy-birkhoff-normal-form.md)
  - Executable verification suite: [`library/realisations/wfst_reduced_holonomy_birkhoff_check.py`](../realisations/wfst_reduced_holonomy_birkhoff_check.py)
  - Investigation log: [`research/transducers-and-sequential-functions/wfst-birkhoff-and-run-record-collapse/README.md`](../../research/transducers-and-sequential-functions/wfst-birkhoff-and-run-record-collapse/README.md)

---

## 1. Theorem 4: Exact $O(1)$-Space Beatty Floor-Sum Collapse of the Four-BWT-Run Tier-2 Fibonacci Family

### Setup
Let $F_1 = 1, F_2 = 1, F_3 = 2, F_4 = 3, F_5 = 5, F_6 = 8, \dots, F_{16} = 987, \dots$ be the 1-indexed Fibonacci sequence. For any order $k \ge 5$, set $u = F_{k-2}$, $v = F_{k-1}$, and $m = F_k = u + v$ (so $\gcd(u, v) = \gcd(u, m) = 1$). Define the length-$m$ BWT column
$$L_{\mathrm{base}} = b^u \, \$ \, a^{v - 1} \qquad (\$ < a < b).$$
Its $\mathrm{LF}$ map on $\{0, \dots, m - 1\}$ is exact modular addition:
$$\mathrm{LF}_{\mathrm{base}}(x) = (x + v) \bmod m$$
(for $0 \le x < u$, $L_{\mathrm{base}}[x] = b$ maps to $v + x$; for $x = u$, $\$$ maps to $0 = (u + v) \bmod m$; for $u < x < m$, $a$ maps to $1 + (x - u - 1) = x - u = (x + v) \bmod m$). Because $\gcd(v, m) = 1$, $\mathrm{LF}_{\mathrm{base}}$ is a single cycle of length $m$, so inverting from row $0$ ($\mathrm{SA}_{\mathrm{base}}[0] = m - 1$) yields a unique terminated binary word $V_m \$$ ($V_m \in \{a, b\}^{m - 1}$) with $\mathrm{BWT}(V_m \$) = L_{\mathrm{base}}$.

Form the doubled text $T_m = V_m \# V_m \$$ ($N = 2m$, $\$ < \# < a < b$) and equip it with the 2-state deterministic Tier-2 marker transducer $M_c$:
- State $0$ (before $\#$): $w(0, x) = 1$ for all $x \in \{a, b, \#\}$; $\delta(0, \#) = 1$, $\delta(0, a) = \delta(0, b) = 0$.
- State $1$ (after $\#$): $\delta(1, x) = 1$, $w(1, x) = 1 + c(x)$ for $x \in \{a, b\}$ with distinct positive integers $c(a) \neq c(b)$.

### Statement
*Standing: `independently-proved` and `second-reader-checked`; verified across $m = F_5 \dots F_{16}$ ($m = 5 \dots 987$; $5{,}152$ BWT rows, Fibonacci-factor membership through $m = 987$, 4th-power-freeness checked through $m = 610$) in Check C4 of `wfst_reduced_holonomy_birkhoff_check.py`.*

1. **(a) Exact 4-run BWT and single unbroken Tier-2 chain.** For every $k \ge 5$:
   - $\mathrm{SA}_{T_m}[2r] = m + \mathrm{SA}_{\mathrm{base}}[r]$ and $\mathrm{SA}_{T_m}[2r + 1] = \mathrm{SA}_{\mathrm{base}}[r]$ for all $0 \le r < m$.
   - $\mathrm{BWT}(T_m) = b^{2u} \, \# \, \$ \, a^{2(v - 1)}$, so $r(T_m) = 4$ at every scale.
   - The pairs $(m + j, j)$ ($0 \le j \le m - 2$) form a single unbroken forward chain of $m - 1$ edges spelling $V_m$, staying in the fixed pair state $(1, 0)$ (two self-loops with distinct weights $c(a) \neq c(b)$, hence Tier-2 nonzero reduced holonomy), with relative increments $\Delta[j] = -c(V_m[j])$ (or $+c(V_m[j])$ oriented $(j, m + j)$).

2. **(b) Simultaneous lower bounds in affine-periodic and RLSLP grammar models.** Because $V_m$ is a factor of the infinite Fibonacci word, $V_m$ is **fourth-power-free** (no nonempty factor $x^4$ occurs in $V_m$). Consequently:
   - Any affine-periodic covering of the chain with period lengths $p_1, \dots, p_S$ satisfies $\sum_{s=1}^S (4p_s - 1) \ge m - 1$, hence $\sum_{s=1}^S p_s > (m - 1)/4 = \Omega(m)$ (and $S = \Omega(m)$ for any bounded period $p_s \le P$).
   - Any binary run-length straight-line program (RLSLP, permitting terminal, binary concatenation $X \to YZ$, and power $X \to Y^e$ rules) whose expansion contains $c(V_m)$ as a factor has rule count
     $$g_{\mathrm{RLSLP}}(c(V_m)) \ge 1 + \lceil \log_4(m - 1) \rceil = \Omega(\log m).$$

3. **(c) Exact $O(1)$-space, $O(\log m)$-time run-record collapse under both Model A and Model B.** Storing only the five integers $(m, u, u^{-1} \bmod m, c(a), c(b))$ ($O(1)$ words of space):
   - **Model B row-to-position map ($O(1)$ time):** For every BWT row $i \in \{0, \dots, 2m - 1\}$, writing $r = \lfloor i / 2 \rfloor$,
     $$\mathrm{SA}_{\mathrm{base}}[r] = (r \cdot u^{-1} - 1) \bmod m, \qquad \mathrm{SA}_{T_m}[i] = \begin{cases} m + \mathrm{SA}_{\mathrm{base}}[r] & \text{if } i \text{ is even}, \\ \mathrm{SA}_{\mathrm{base}}[r] & \text{if } i \text{ is odd}. \end{cases}$$
   - **Exact prefix $b$-count via Euclidean Beatty floor-sum ($O(\log m)$ time, $O(1)$ space):** Setting $r_0 = (2u) \bmod m$, for every $j \in \{0, \dots, m - 1\}$,
     $$N_b(j) = \big|\{t \in [0, j) : V_m[t] = b\}\big| = j + \mathrm{floor\_sum}(j, m, u, r_0) - \mathrm{floor\_sum}(j, m, u, r_0 + m - u).$$
   - **Exact $Z_p$ and $D(i)$ queries ($O(\log m)$ time, $O(1)$ space):** For any text cut $p \in \{0, \dots, 2m - 1\}$,
     $$Z_p = \begin{cases} p & \text{if } 0 \le p \le m, \\ m + (1 + c(a))(p - m) + (c(b) - c(a))\, N_b(p - m) & \text{if } m < p \le 2m - 1, \end{cases}$$
     and for any BWT row $i \in \{0, \dots, 2m - 2\}$, $D(i) = Z_{\mathrm{SA}_{T_m}[i+1]} - Z_{\mathrm{SA}_{T_m}[i]}$ is evaluated in two $O(\log m)$ calls.

### Proof
**(a)** Every suffix of $V_m \$$ at position $p \in \{0, \dots, m - 1\}$ appears in $T_m$ at $m + p$ (terminated by $\$$) and at $p$ (followed by $\# V_m \$$). Since $\$ < \#$, for every $p$, $T_m[m + p \dots] < T_m[p \dots]$, and for distinct $p, q$, the suffixes of $V_m \$$ already differ at or before the sentinel, so no third suffix intervenes between $m + p$ and $p$. Hence $\mathrm{SA}_{T_m}[2r] = m + \mathrm{SA}_{\mathrm{base}}[r]$ and $\mathrm{SA}_{T_m}[2r + 1] = \mathrm{SA}_{\mathrm{base}}[r]$. Reading preceding characters yields $L_{\mathrm{base}}[r]$ twice for $r \neq u$, while at $r = u$ ($\mathrm{SA}_{\mathrm{base}}[u] = 0$), position $m$ is preceded by $\#$ and position $0$ by $\$$, giving $\mathrm{BWT}(T_m) = b^{2u} \# \$ a^{2(v - 1)}$ ($r = 4$).

**(b)** Because $V_m$ is a factor of the square of the $k$-th standard Fibonacci word, which occurs in the infinite Fibonacci Sturmian word, $V_m$ is fourth-power-free (Karhumäki 1983 / Mignosi–Pirillo 1992; additionally verified exhaustively in C4 through $m = 610$).
- *Affine-periodic lower bound:* If a $p$-periodic affine segment covered $4p$ consecutive increments $\Delta[i \dots i + 4p - 1]$, then $\Delta[t + p] = \Delta[t]$ for $i \le t < i + 3p$, yielding a fourth power of period $p$ in $c(V_m)$, hence in $V_m$ (since $c$ is injective) — contradiction. Thus every $p_s$-periodic segment covers at most $4p_s - 1$ edges, giving $\sum_s (4p_s - 1) \ge m - 1$ and $\sum_s p_s > (m - 1)/4$.
- *RLSLP lower bound:* Order the $g$ rules of any binary RLSLP topologically as $X_1, \dots, X_g$, and let $M(X)$ denote the maximum length of a fourth-power-free factor of $\mathrm{exp}(X)$, with $M_t = \max_{1 \le i \le t} M(X_i)$. Clearly $M(X_1) = 1$. For a binary concatenation $X_t \to YZ$, any factor of $\mathrm{exp}(Y)\mathrm{exp}(Z)$ splits into a factor of $\mathrm{exp}(Y)$ and a factor of $\mathrm{exp}(Z)$, so $M(X_t) \le M(Y) + M(Z) \le 2 M_{t - 1} \le 4 M_{t - 1}$. For a power rule $X_t \to Y^e$ ($e \ge 2$), let $F$ be any fourth-power-free factor of $\mathrm{exp}(Y)^e$:
  - If $F$ touches at most $2$ consecutive copies of $\mathrm{exp}(Y)$, then $|F| \le 2 M(Y) \le 4 M_{t - 1}$.
  - If $F$ touches at least $3$ consecutive copies of $\mathrm{exp}(Y)$, then $F$ contains a complete copy of $\mathrm{exp}(Y)$, so $\mathrm{exp}(Y)$ is itself fourth-power-free and $|\mathrm{exp}(Y)| = M(Y)$. If $|F| \ge 4|\mathrm{exp}(Y)|$, the length-$4|\mathrm{exp}(Y)|$ prefix of $F$ is a fourth power of a conjugate of $\mathrm{exp}(Y)$, contradicting fourth-power-freeness of $F$. Thus $|F| \le 4|\mathrm{exp}(Y)| - 1 < 4 M(Y) \le 4 M_{t - 1}$.
  By induction, $M_g \le 4^{g - 1}$. Since $c(V_m)$ is a fourth-power-free factor of $\mathrm{exp}(X_g)$ of length $m - 1$, $m - 1 \le 4^{g - 1}$, yielding $g \ge 1 + \lceil \log_4(m - 1) \rceil$.

**(c)** Since $\mathrm{LF}_{\mathrm{base}}(\mathrm{ISA}_{\mathrm{base}}[p]) = \mathrm{ISA}_{\mathrm{base}}[(p - 1) \bmod m]$ and $\mathrm{LF}_{\mathrm{base}}(x) = (x + v) \bmod m$, advancing $p \mapsto p + 1$ adds $-v \equiv u \pmod m$. Anchoring at $\mathrm{ISA}_{\mathrm{base}}[m - 1] = 0$ gives
$$\mathrm{ISA}_{\mathrm{base}}[p] = \big((p + 1) \cdot u\big) \bmod m \qquad (0 \le p < m).$$
Multiplying by $u^{-1} \bmod m$ immediately inverts this to $\mathrm{SA}_{\mathrm{base}}[r] = (r \cdot u^{-1} - 1) \bmod m$, giving exact $O(1)$ Model B navigation via part (a).

For $N_b(j)$: for every $0 \le t < m - 1$, $V_m[t] = L_{\mathrm{base}}[\mathrm{ISA}_{\mathrm{base}}[t + 1]]$, and $L_{\mathrm{base}}[x] = b \iff x < u$. Since $\mathrm{ISA}_{\mathrm{base}}[t + 1] = ((t + 2)u) \bmod m = (r_0 + t u) \bmod m$ with $r_0 = (2u) \bmod m$, we have $V_m[t] = b \iff (r_0 + tu) \bmod m < u$. For any integer $x \ge 0$ and $0 \le u \le m$, writing $x = qm + \rho$ ($0 \le \rho < m$) gives $\lfloor (x + m - u)/m \rfloor = q + [\rho \ge u]$, hence the exact identity
$$\mathbf{1}[(x \bmod m) < u] = 1 + \left\lfloor \frac{x}{m} \right\rfloor - \left\lfloor \frac{x + m - u}{m} \right\rfloor.$$
Summing over $t = 0, \dots, j - 1$ yields $N_b(j) = j + \mathrm{floor\_sum}(j, m, u, r_0) - \mathrm{floor\_sum}(j, m, u, r_0 + m - u)$. The Euclidean lattice-point identity
$$\mathrm{floor\_sum}(n, m, a, b) = \mathrm{floor\_sum}\!\left(y_{\max} \mathbin{\mathrm{div}} m,\; a,\; m,\; y_{\max} \bmod m\right) \qquad (0 < a < m,\; 0 \le b < m,\; y_{\max} = an + b)$$
reduces $(m, a) \mapsto (a, m \bmod a)$ at every iteration in $O(\log m)$ steps and $O(1)$ words of space (standard Euclidean algorithm / 2-band Rauzy induction). Substituting $N_b(p - m)$ into the additive weights of $M_c$ yields the exact formulas for $Z_p$ and $D(i)$. $\square$

---

## 2. Theorem 5: General WFST Run-Record Evaluation via Right-End Rauzy–Veech SLP Annotation

### Construction and Statement
*Standing: `independently-proved`; verified exact at every cut across Fibonacci ($m = 34, 55, 89, 144$), RLE1 multi-bridge ($n = 265$), and $25$ random WFSTs ($1{,}009$ cuts) in Check C5 of `wfst_reduced_holonomy_birkhoff_check.py`.*

Let $T = T[0 \dots n - 1] \in A^n$ with unique least endmarker $T[n] = \$ \notin A$ ($N = n + 1$), and let $M = (Q, A, \delta, w)$ be any deterministic additive-weight FST (extending $\delta(s, \$) = s$, $w(s, \$) = 0$).

1. **(a) Exact right-end Rauzy–Veech induction SLP $G_R$.** Let the $r$ maximal equal-letter runs of $L = \mathrm{BWT}(T\$)$ have letters $c_0, \dots, c_{r-1}$ and widths $\lambda_0, \dots, \lambda_{r-1}$. Order bands on the bottom by $L$-position $(0, \dots, r - 1)$ and on the top by stable sort of $c_\alpha$ ($F$-position), so the induced map $\Psi = \mathrm{LF}^{-1}$ is an $r$-band discrete interval exchange whose band $\alpha$ consumes letter $c_\alpha$ in forward text order. Repeatedly excise the shorter of the rightmost top band $\alpha$ and rightmost bottom band $\beta$ ($\alpha \neq \beta$ while $\ge 2$ bands remain, because $\Psi$ is a single cycle of length $N$):
   - create one binary rule $W_{\mathrm{new}} \to W_\beta \cdot W_\alpha$;
   - if $\lambda_\alpha > \lambda_\beta$: set $\lambda_\alpha \leftarrow \lambda_\alpha - \lambda_\beta$, update $W_\beta \leftarrow W_{\mathrm{new}}$, and move $\beta$ on the bottom immediately to the right of $\alpha$;
   - if $\lambda_\alpha < \lambda_\beta$: set $\lambda_\beta \leftarrow \lambda_\beta - \lambda_\alpha$, update $W_\alpha \leftarrow W_{\mathrm{new}}$, and move $\alpha$ on the top immediately to the right of $\beta$;
   - if $\lambda_\alpha = \lambda_\beta$: update $W_\beta \leftarrow W_{\mathrm{new}}$, move $\beta$ to $\alpha$'s bottom slot, and delete $\alpha$.
   When one band survives, it has width $1$ anchored at row $0$ ($\mathrm{SA}[0] = n$, letter $\$$), and its root rule $R$ expands to **exactly $\$ \cdot T[0 \dots n - 1]$** in $S_{\mathrm{Rauzy}} = r + (\text{\# induction steps})$ rules.

2. **(b) Single-state WFST action annotation (no separate bad-stretch grammar $g_B$).** Annotating each rule $U$ bottom-up with its single-state action $(f_U, g_U) \in Q^Q \times \mathbb{Z}^Q$,
   $$f_{UV}(s) = f_V(f_U(s)), \qquad g_{UV}(s) = g_U(s) + g_V(f_U(s)),$$
   requires $O(|Q| S_{\mathrm{Rauzy}})$ words of space and $O(|Q| S_{\mathrm{Rauzy}})$ construction time. Given any cut position $p \in \{0, \dots, n\}$ (Model A), descending $G_R$ from root $R$ to prefix length $p + 1$ (accumulating $(s, z) \leftarrow (f_L(s), z + g_L(s))$ whenever branching right past a left child $L$) recovers the **exact** entering state $q_p$ and absolute offset $Z_p$ in $O(h_R)$ time ($O(\log n)$ time after Ganardi–Jeż–Lohrey SLP balancing, preserving $O(|Q| S_{\mathrm{Rauzy}})$ space). Evaluating $D(p) = Z_{\Phi^+(p)} - Z_p$ takes two descents (or $O(r)$ chain-start anchors plus one descent), with **no separate bad-stretch grammar $g_B$**.

3. **(c) Explicit cut-access cost accounting.** Nothing is assumed free:
   - *Model A (reader knows $p$):* Locating the cut and accumulating prefix lengths / steps is paid explicitly by the $O(h_R)$ tree descent (replacing the $T_{\mathrm{pred}}(S, n)$ predecessor query of affine segment tables); endpoint state $q_p$ is propagated automatically during descent at $O(1)$ per tree level.
   - *Model B (reader knows only BWT row $i$):* On an arbitrary text, $G_R$ alone does not index by BWT row $i$; converting $i \mapsto p$ still requires an SA-access structure (e.g. $O(r)$ run-boundary SA samples plus $O(h_R)$ or LF-walk navigation), whereas on 2-band Sturmian/Fibonacci texts (Theorem 4c), the rotation law $\mathrm{LF}(x) = (x + v) \bmod m$ collapses Model B row-to-position conversion to $O(1)$ modular arithmetic.
   - *Model C (reader knows only output offset $Z_p$):* When $w > 0$ everywhere, each rule stores $g_U(q_0)$ (or per-state monotone prefix weights along the unique root-to-leaf path from $q_0$), permitting binary descent by $Z_p$ in $O(h_R)$ time; when $0$-weights exist (such as RLE1 count byte `0`), non-injectivity still obstructs unique cut recovery (cf. `weighted-transducer-affine-sampling`, Theorem 3).

### Proof
**(a)** By induction on the number of excisions, at every stage with active domain $[0, M)$ ($M = \sum \lambda_\gamma \ge 1$), the active bands partition $[0, M)$ on top and bottom such that the current permutation is the exact first-return map $\Psi_{[0, M)}$ of $\Psi$ to $[0, M)$, and each band's word $W_\gamma$ spells the exact letters consumed by $\Psi$ along the orbit of any point in $\gamma$'s top interval until its first return to $[0, M)$. Excising $[M - \min(\lambda_\alpha, \lambda_\beta), M)$ forces every orbit landing in $\beta$'s excised bottom interval (which coincides on top with the excised right end of $\alpha$) to take one additional $\Psi$-excursion through $\alpha$ before returning to $[0, M')$, concatenating $W_\beta \cdot W_\alpha$ and inserting the composite band in the exact image slot of the excised piece. Because $\Psi$ is a single cycle of length $N$, no proper suffix of $[0, M)$ can be $\Psi_{[0, M)}$-invariant, so $\alpha \neq \beta$ throughout, and the unique surviving interval at $M = 1$ is $[0, 1)$ (row $0$, $\mathrm{SA}[0] = n$), whose first return traverses the entire cycle starting at $\$$, spelling $\$ \cdot T[0 \dots n - 1]$.

**(b)** Associativity of the semidirect action $(f_U, g_U) \cdot (f_V, g_V) = (f_V \circ f_U,\; g_U + g_V \circ f_U)$ yields exact single-state summaries at every rule by induction on rule depth; prefix descent decomposes $(\$ \cdot T)[0 \dots p]$ into at most $h_R$ left-child rule blocks plus at most one terminal, applying $(f, g)$ at each right branch in $O(1)$ time per level. **(c)** follows directly from the descent invariants and Theorem 4(c). $\square$

---

## 3. Four-Model Complexity Separation Table

Comparing exact space (words) and Model A / Model B query time across four representation models on six benchmark families (fixed transducer $|Q| = O(1)$):

| Family & Transducer | $r$ | Constant-toehold (raw weighted runs) | Bounded-period affine sampling (`weighted-transducer-affine-sampling`) | Localised bad-stretch RLSLP ($O(Pr + |Q|g_B)$) | Run-record / Rauzy-SLP cocycle (Theorems 4–5) |
|---|---|---|---|---|---|
| $a^n d$ (RLE1) | $3$ | $\Theta(n)$ space | $O(1)$ space ($S \le r - 1 + 2H = 4$), $O(1)$ time | $O(1)$ space (1 power rule) | $O(\log n)$ naive / $O(1)$ Zorich-accelerated |
| $(a^4 b^4)^k$ (RLE1) | $O(1)$ | $\Theta(k)$ space | $O(1)$ space ($\ell = 8$, slope $a - b$), $O(1)$ time | $O(1)$ space (1 power rule) | $O(\log k)$ naive / $O(1)$ Zorich-accelerated |
| Square-free Thue $W_m \# W_m \$$ (2-state Tier-2) | $O(\log m)$ | $\Theta(m)$ space | $\Omega(m)$ space ($\rho = 0$, $\sum p_i > m/2$) | $O(\log m)$ space ($g_B = O(\log m)$) | $O(\log m)$ space ($S_{\mathrm{Rauzy}} = O(\log m)$), $O(\log m)$ Model A |
| Fibonacci $V_m \# V_m \$$ (Tier-1, $\lambda = 1, h = 0$) | $4$ | $\Theta(m)$ space | $O(1)$ space (via uniform-mean $\lambda j$) | $O(\log m)$ RLSLP for $V_m$ (avoidable by Tier-1) | **$O(1)$ space, $O(1)$ Model A & B** |
| **Fibonacci $V_m \# V_m \$$ (Tier-2, $1 + c(a)$)** | **$4$** | $\Theta(m)$ space | **$\Omega(m)$ space** ($\sum p_i > (m - 1)/4$) | **$\Omega(\log m)$ RLSLP rules** ($g \ge 1 + \lceil \log_4(m - 1) \rceil$) | **$O(1)$ space, $O(\log m)$ Model A & B** (Beatty floor-sum, Thm. 4) |
| RLE1 Thue-bridge $T_{m, k}$ ($m$ crossings, $k$ laps) | $O(\log m)$ | $\Theta(mk)$ space | $\Theta(m)$ space ($2S + \frac{2}{B}\sum p_i \ge m$), $T_{\mathrm{pred}}$ time | $O(m)$ or $O(\log m)$ RLSLP (grammar compresses bridges) | $O(S_{\mathrm{Rauzy}})$ space, $O(h_R)$ Model A (Thm. 5) |

**Key takeaway:** On the Tier-2 four-run Fibonacci witness $T_m = V_m \# V_m \$$ with weights $1 + c(a)$, the four models separate strictly:
$$\text{Constant-toehold } \Theta(m) \;\approx\; \text{Bounded-period affine } \Omega(m) \;\gg\; \text{Bad-stretch RLSLP } \Omega(\log m) \;\gg\; \text{Run-record Beatty floor-sum } O(1).$$
Any lower bound claiming to bind all positional offset representations on BWT-compressed inputs must therefore charge the **interval-exchange renormalisation itself**, not merely periodic-run counts or bad-stretch grammar size.
