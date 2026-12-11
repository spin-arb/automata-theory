# Output-Offset-to-Cut Inversion for Weighted Finite-State Transducers and Exact $O(1)$ RLE1 Unary Floor Inverse

- **id:** `wfst-output-offset-inversion`
- **kind:** `construction` (inversion algorithms, canonical plateau preimage laws, closed-form RLE1 unary inverse, and signed-weight obstruction)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$, transition function $\delta : Q \times A \to Q$, and step weight $w : Q \times A \to \mathbb{Z}$.
  - $u \in A^\ell$ ($\ell \ge 1$): period word on a periodic stretch $u^\infty$; $s \in Q$: entering state; $W_s(j) = w(s, u^\infty[0 \dots j-1])$ ($j \ge 0$, $W_s(0) = 0$) and $q_j = \delta(s, u^\infty[0 \dots j-1])$.
  - $\mu_s \ge 0$, $h_s \ge 1$, $s^* = \delta(s, u^{\mu_s})$: preperiod, cycle length, and cycle-entry state of $s$ under the 1-lap map $f_u(q) = \delta(q, u)$.
  - $T_s = W_s(\mu_s \ell)$: transient cumulative weight; $W_s^{\mathrm{cyc}} = w(s^*, u^{h_s})$: single-cycle weight; $W_{\mathrm{trans}}[0 \dots \mu_s \ell]$ and $C_s[0 \dots h_s \ell]$: transient and 1-cycle prefix weight arrays.
  - Given a target cumulative output offset $Z \ge 0$:
    - $j_{\min}(Z) = \min\{j \ge 0 : W_s(j) \ge Z\}$ (first input cut reaching output $\ge Z$; $Z \in \mathrm{im}(W_s) \iff W_s(j_{\min}(Z)) = Z$);
    - $j_{\max}(Z) = \max\{j \ge 0 : W_s(j) \le Z\}$ (last input cut with output $\le Z$, or $+\infty$ if unbounded);
    - $\rho(Z) = Z - W_s(j_{\max}(Z))$: intra-symbol output offset inside input step $j_{\max}(Z)$.
  - For bzip2 RLE1 on a unary block $x^m$ ($x \in \{0, \dots, 255\}$) entered in state `(prev, streak)`: $\phi = \mathrm{streak}$ if $\mathrm{streak} = 4$ or $\mathrm{prev} = x$, else $\phi = 0$; $W_{\phi, x}(j) = j + (x - 1)\lfloor (j + \phi)/5 \rfloor$.
- **standing:** `independently-proved` (all constructions, proofs, and obstructions below), with `computational-evidence` from [`library/realisations/wfst_affine_bit_bounds_and_inversion_check.py`](../realisations/wfst_affine_bit_bounds_and_inversion_check.py).
- **statement:** Given a target cumulative output offset $Z \ge 0$ on a known periodic stretch $u^\infty$ entered in state $s$, the feasibility and exact complexity of recovering the input cut $(j, \rho, q_j)$ split cleanly by weight sign:
  1. **Strictly positive weights ($w \ge 1$, Construction 1):** $W_s$ is strictly increasing with $W_s^{\mathrm{cyc}} \ge h_s \ell \ge 1$. One integer division locates the cycle $k = \lfloor (Z - T_s) / W_s^{\mathrm{cyc}} \rfloor$ in $O(1)$ time, and one binary search inside $C_s$ (or $W_{\mathrm{trans}}$) recovers the unique $(j, \rho, q_j)$ with $W_s(j) \le Z < W_s(j+1)$ in $O(\log(\max(\mu_s, h_s)\ell))$ time using $O((|Q|\ell + |Q|^2))$ shared space per period word (or $O((\mu_s + h_s)\ell)$ per state). Across an $M$-stretch chain with boundary offsets $0 = Z_0 < Z_1 < \dots < Z_M$, binary search over boundaries plus single-stretch inversion takes $O(\log M + \log(\max_m (\mu_m + h_m)\ell_m))$ time.
  2. **Non-negative weights ($w \ge 0$, Construction 2 — covering bzip2 RLE1 count byte `0`):** $W_s$ is monotone non-decreasing, so $Z$ may admit a contiguous preimage plateau $[j_{\min}(Z), j_{\max}(Z)]$. When $W_s^{\mathrm{cyc}} > 0$ (always true in bzip2 RLE1, where every 5-byte window emits weight $\ge 4$ and every plateau has width $\le 2$, i.e. $j_{\max}(Z) - j_{\min}(Z) \le 1$), both canonical endpoints $j_{\max}(Z)$ and $j_{\min}(Z)$ are recovered exactly in $O(\log(\max(\mu_s, h_s)\ell))$ time—using $(Z - T_s)$ division for $j_{\max}$ and $(Z - T_s - 1)$ division for $j_{\min}$ to handle trailing zero-weight steps at cycle boundaries without special cases. When $W_s^{\mathrm{cyc}} = 0$, $W_s$ saturates at $T_s$ with an unbounded plateau $j_{\max}(T_s) = +\infty$ and no preimage for $Z > T_s$.
  3. **Exact $O(1)$ table-free RLE1 unary floor inverse (Construction 3):** For every byte $x \ge 0$ (including $x = 0$), every entry phase $\phi \in \{0, 1, 2, 3, 4\}$, and every $Z \ge 0$, both $j_{\min}(Z)$ and $j_{\max}(Z)$ (plus $\rho(Z)$) for $W_{\phi, x}(j) = j + (x - 1)\lfloor (j + \phi)/5 \rfloor$ are computed in $O(1)$ integer arithmetic with **zero tables and zero binary search** via a single division by $x + 4 \ge 4$.
  4. **Signed weights ($w \in \mathbb{Z}$, Obstruction 1):** Allowing negative step weights destroys monotone inversion: even a 2-state period-2 transducer with weights $(+1, -1)$ gives $\lfloor n/2 \rfloor + 1 = \Theta(n)$ preimages for a single target $Z = 0$.
- **hypotheses:** Deterministic finite-state transition function $\delta$ and additive weights $w : Q \times A \to \mathbb{Z}$; entering state $s$ and stretch base offset $Z_0$ supplied (single stretch) or boundary offset array $(Z_0, \dots, Z_M)$ supplied (multi-stretch chain).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
- **dependencies:**
  - Complements [`library/laws/weighted-transducer-affine-sampling.md`](../laws/weighted-transducer-affine-sampling.md) (Theorem 1 forward affine law and Theorem 3 Model C output-offset access analysis).
  - Companion bit/cochain laws: [`library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md`](../laws/wfst-affine-bit-bounds-and-bwt-cochain.md).
  - Executable verification suite: [`library/realisations/wfst_affine_bit_bounds_and_inversion_check.py`](../realisations/wfst_affine_bit_bounds_and_inversion_check.py).

---

## 1. General Periodic Inversion for Non-Negative and Strictly Positive Weights

### Construction 1 & 2 (Canonical Plateau Preimage Inversion for $w \ge 0$ and Unique Inversion for $w \ge 1$)
*Standing: `independently-proved`; checked across 500 seeded random WFSTs (250 positive, 250 non-negative with $45\%$ zero-weight transitions, 35 zero-cycle machines, 27,549 target offsets) in `check_pillar3_output_offset_inversion()`.*

Let $M = (Q, A, \delta, w)$ have non-negative step weights $w(q, a) \ge 0$, period word $u \in A^\ell$, and entering state $s \in Q$ with orbit parameters $(\mu_s, h_s, s^*, T_s, W_s^{\mathrm{cyc}})$. Precompute:
- Transient prefix weights $W_{\mathrm{trans}}[0 \dots \mu_s \ell]$ and states $S_{\mathrm{trans}}[0 \dots \mu_s \ell]$;
- 1-cycle prefix weights $C_s[0 \dots h_s \ell]$ and states $S_{\mathrm{cyc}}[0 \dots h_s \ell]$ starting from $s^*$, so $C_s[0] = 0$ and $C_s[h_s \ell] = W_s^{\mathrm{cyc}}$.

*(Space note: using the single-state 1-lap table $P_u[q][0 \dots \ell]$ and lap-orbit arrays from `weighted-transducer-affine-sampling.md` Theorem 1b, the same binary search runs in two stages—first over the $h_s$ laps, then over the $\ell$ positions of $u$—reducing shared space across all $s \in Q$ to $O(|Q|\ell + |Q|^2)$ while keeping query time $O(\log h_s + \log \ell) = O(\log(h_s \ell))$.)*

Given any target $Z \ge 0$:

1. **Case $W_s^{\mathrm{cyc}} = 0$ (Zero-Weight Cycle):**
   - Since $W_s(j) = T_s$ for all $j \ge \mu_s \ell$:
     - If $Z > T_s$: unreachable ($j_{\min}(Z) = j_{\max}(Z) = \varnothing$).
     - If $Z = T_s$: $j_{\min}(Z) = \min\{j \le \mu_s \ell : W_{\mathrm{trans}}[j] \ge Z\}$ (via `bisect_left`), and $j_{\max}(Z) = +\infty$ (unbounded plateau).
     - If $Z < T_s$: $j_{\min}(Z) = \mathrm{bisect\_left}(W_{\mathrm{trans}}, Z)$ and $j_{\max}(Z) = \mathrm{bisect\_right}(W_{\mathrm{trans}}, Z, 0, \mu_s \ell) - 1$, with $\rho = Z - W_{\mathrm{trans}}[j_{\max}]$ and $q_{j_{\max}} = S_{\mathrm{trans}}[j_{\max}]$.

2. **Case $W_s^{\mathrm{cyc}} > 0$ (Positive-Weight Cycle):**
   - **Exact $j_{\max}(Z) = \max\{j \ge 0 : W_s(j) \le Z\}$:**
     - If $Z < T_s$: $j_{\max} = \mathrm{bisect\_right}(W_{\mathrm{trans}}, Z, 0, \mu_s \ell) - 1$, $\rho = Z - W_{\mathrm{trans}}[j_{\max}]$, $q_{j_{\max}} = S_{\mathrm{trans}}[j_{\max}]$.
     - If $Z \ge T_s$: set $k = \lfloor (Z - T_s) / W_s^{\mathrm{cyc}} \rfloor$ and $R = (Z - T_s) \bmod W_s^{\mathrm{cyc}} \in \{0, \dots, W_s^{\mathrm{cyc}} - 1\}$. Find
       $$v_{\max} = \max\{0 \le v < h_s \ell : C_s[v] \le R\} = \mathrm{bisect\_right}(C_s, R, 0, h_s \ell) - 1,$$
       and return $j_{\max} = \mu_s \ell + k h_s \ell + v_{\max}$, $\rho = R - C_s[v_{\max}]$, $q_{j_{\max}} = S_{\mathrm{cyc}}[v_{\max}]$.
   - **Exact $j_{\min}(Z) = \min\{j \ge 0 : W_s(j) \ge Z\}$:**
     - If $Z \le T_s$: $j_{\min} = \mathrm{bisect\_left}(W_{\mathrm{trans}}, Z)$.
     - If $Z > T_s$: set $Z' = Z - T_s \ge 1$, $k_{\min} = \lfloor (Z' - 1) / W_s^{\mathrm{cyc}} \rfloor$, and $R' = ((Z' - 1) \bmod W_s^{\mathrm{cyc}}) + 1 \in \{1, \dots, W_s^{\mathrm{cyc}}\}$. Find
       $$v_{\min} = \min\{1 \le v \le h_s \ell : C_s[v] \ge R'\} = \mathrm{bisect\_left}(C_s, R', 1, h_s \ell + 1),$$
       and return $j_{\min} = \mu_s \ell + k_{\min} h_s \ell + v_{\min}$.

3. **Strictly positive specialization ($w \ge 1$):** Every step has weight $\ge 1$, so $W_s^{\mathrm{cyc}} \ge h_s \ell \ge 1$ automatically, $W_s$ is strictly increasing, $W_s(j_{\max}(Z)) \le Z < W_s(j_{\max}(Z) + 1)$ holds uniquely, and $j_{\min}(Z) = j_{\max}(Z)$ if $Z \in \mathrm{im}(W_s)$ (else $j_{\min}(Z) = j_{\max}(Z) + 1$).

*Proof of Exactness.*
Monotonicity of $W_s$ follows from $w \ge 0$, and for every $j = \mu_s \ell + k h_s \ell + v$ ($k \ge 0$, $0 \le v \le h_s \ell$), $W_s(j) = T_s + k W_s^{\mathrm{cyc}} + C_s[v]$.
- For $j_{\max}$ when $W_s^{\mathrm{cyc}} > 0$: if $Z < T_s = W_s(\mu_s \ell)$, monotonicity forces $j_{\max} < \mu_s \ell$, so searching $W_{\mathrm{trans}}[0 \dots \mu_s \ell - 1]$ is exact. If $Z \ge T_s$, write $Z = T_s + k W_s^{\mathrm{cyc}} + R$ with $0 \le R < W_s^{\mathrm{cyc}}$. Then $W_s(\mu_s \ell + k h_s \ell) = T_s + k W_s^{\mathrm{cyc}} \le Z < T_s + (k + 1) W_s^{\mathrm{cyc}} = W_s(\mu_s \ell + (k + 1) h_s \ell)$, so $j_{\max}$ must lie in $[\mu_s \ell + k h_s \ell, \mu_s \ell + (k + 1) h_s \ell - 1]$. Within this interval, $W_s(\mu_s \ell + k h_s \ell + v) \le Z \iff C_s[v] \le R$; since $C_s[0] = 0 \le R < C_s[h_s \ell]$, `bisect_right` finds the exact maximum $v_{\max}$, even if $C_s$ has leading or interior zero-weight steps.
- For $j_{\min}$ when $W_s^{\mathrm{cyc}} > 0$: if $Z \le T_s = W_s(\mu_s \ell)$, monotonicity forces $j_{\min} \le \mu_s \ell$, so searching $W_{\mathrm{trans}}[0 \dots \mu_s \ell]$ is exact (correctly catching any trailing zero-weight steps at the end of the transient when $Z = T_s$). If $Z > T_s$, write $Z = T_s + k_{\min} W_s^{\mathrm{cyc}} + R'$ with $1 \le R' \le W_s^{\mathrm{cyc}}$. Because $R' \ge 1$, $W_s(\mu_s \ell + k_{\min} h_s \ell) = T_s + k_{\min} W_s^{\mathrm{cyc}} < Z \le T_s + (k_{\min} + 1) W_s^{\mathrm{cyc}} = W_s(\mu_s \ell + (k_{\min} + 1) h_s \ell)$, so $j_{\min}$ lies strictly in $[\mu_s \ell + k_{\min} h_s \ell + 1, \mu_s \ell + (k_{\min} + 1) h_s \ell]$. Within this interval, $W_s(\mu_s \ell + k_{\min} h_s \ell + v) \ge Z \iff C_s[v] \ge R'$; `bisect_left` over $1 \dots h_s \ell$ finds the exact minimum $v_{\min}$, automatically handling trailing zero-weight steps at the end of cycle $k_{\min}$ when $R' = W_s^{\mathrm{cyc}}$.
- Every binary search takes $O(\log(\max(\mu_s, h_s)\ell))$ comparisons after $O(1)$ division. $\square$

### Corollary 2.1 (RLE1 Bounded-Plateau Law and Multi-Stretch Chain Inversion)
*Standing: `independently-proved`; verified on all 150 target offsets of a 6-stretch heterogeneous RLE1 chain including `x = 0` runs in `check_pillar3_output_offset_inversion()`.*

1. **RLE1 plateau width $\le 2$:** In bzip2 RLE1, every zero-weight step is a count byte of value `0` (occurring only from `streak == 4`, which immediately resets to `(-1, 0)`). After any reset, at least $4$ literal bytes (each emitting weight $1$) must be read before `streak` can reach $4$ again. Hence $W_s(j + 2) - W_s(j) \ge 1$ for every $j \ge 0$ and every word, every cycle of length $L_{\mathrm{cyc}}$ has $W_s^{\mathrm{cyc}} \ge \lceil 4 L_{\mathrm{cyc}} / 5 \rceil > 0$, and every output offset $Z$ has at most two input preimages ($j_{\max}(Z) - j_{\min}(Z) \le 1$).
2. **Multi-stretch chain inversion:** On a chain of $M$ periodic stretches with cumulative boundary offsets $0 = Z_0 \le Z_1 \le \dots \le Z_M$, finding the last stretch $m$ with $Z_m \le Z$ takes $\lceil \log_2 M \rceil$ comparisons (`bisect_right(boundary_Z, Z, 0, M) - 1`), and applying Construction 2 to target $Z - Z_m$ inside stretch $m$ yields $j_{\max}(Z)$ in $O(\log M + \log(\max_m (\mu_m + h_m)\ell_m))$ total time (or $O(\log M)$ time when every stretch uses Construction 3 below).

---

## 2. Exact $O(1)$ Table-Free Closed-Form RLE1 Unary Floor Inverse

### Construction 3 (Closed-Form Inverse of $W_{\phi, x}(j) = j + (x - 1)\lfloor (j + \phi)/5 \rfloor$)
*Standing: `independently-proved`; exhaustively checked across all 22,110 triples $(x, \phi, Z) \in (\{0, \dots, 20\} \cup \{255\}) \times \{0, \dots, 4\} \times \{0, \dots, 200\}$ in `check_pillar3_output_offset_inversion()`.*

On a bzip2 RLE1 unary block $x^m$ ($x \ge 0$) entered with phase $\phi \in \{0, 1, 2, 3, 4\}$, let $r_0 = 4 - \phi \in \{0, 1, 2, 3, 4\}$. For any target output offset $Z \ge 0$:

- If $Z < r_0$:
  $$j_{\min}(Z) = j_{\max}(Z) = Z, \qquad \rho(Z) = 0.$$
- If $Z \ge r_0$: set $Z' = Z - r_0 \ge 0$, $B = x + 4 \ge 4$, $q = \lfloor Z' / B \rfloor$, and $r = Z' \bmod B \in \{0, \dots, x + 3\}$. Then:
  $$j_{\max}(Z) = r_0 + 5q + \begin{cases} 0, & r < x, \\ 1 + (r - x), & r \ge x, \end{cases} \qquad \rho(Z) = \begin{cases} r, & r < x, \\ 0, & r \ge x, \end{cases}$$
  and
  $$j_{\min}(Z) = \begin{cases} r_0 + 5q, & x = 0 \text{ and } r = 0, \\ r_0 + 5q + 1, & 0 < r < x, \\ j_{\max}(Z), & \text{otherwise.} \end{cases}$$

*Proof.*
For $0 \le j \le r_0 = 4 - \phi$, $(j + \phi) \le 4$, so $\lfloor (j + \phi)/5 \rfloor = 0$ and $W_{\phi, x}(j) = j$ (the first $r_0$ bytes are literals of weight $1$). Thus for $Z < r_0$, $W_{\phi, x}(Z) = Z < Z + 1 = W_{\phi, x}(Z + 1)$, giving $j_{\min}(Z) = j_{\max}(Z) = Z$ and $\rho = 0$.

For $j = r_0 + 5q + v$ ($q \ge 0$, $v \in \{0, 1, 2, 3, 4\}$), we have $j + \phi = 4 + 5q + v$, so $\lfloor (j + \phi)/5 \rfloor = q$ if $v = 0$ and $q + 1$ if $v \in \{1, 2, 3, 4\}$. Substituting into $W_{\phi, x}(j) = j + (x - 1)\lfloor (j + \phi)/5 \rfloor$ yields the exact piecewise formula:
$$W_{\phi, x}(r_0 + 5q + v) - r_0 = q(x + 4) + \begin{cases} 0, & v = 0, \\ x + (v - 1), & v \in \{1, 2, 3, 4\}, \end{cases}$$
and $W_{\phi, x}(r_0 + 5(q + 1)) - r_0 = (q + 1)(x + 4)$. Since $B = x + 4 \ge 4 > 0$, writing $Z' = Z - r_0 = qB + r$ ($0 \le r < x + 4$) traps $Z'$ inside cycle $q$ ($qB \le Z' < (q + 1)B$).
- If $r < x$ (possible only when $x \ge 1$): $0 \le r < x = C[1]$, so $v_{\max} = 0$, $j_{\max} = r_0 + 5q$, and $\rho = r$. For $j_{\min}$: if $r = 0$, $C[0] = 0$ already attains $r$, so $j_{\min} = j_{\max} = r_0 + 5q$; if $0 < r < x$, $C[0] < r < C[1]$, so $j_{\min} = r_0 + 5q + 1$.
- If $r \ge x$: then $0 \le r - x \le 3$, so $v = 1 + (r - x) \in \{1, 2, 3, 4\}$ satisfies $C[v] = x + (v - 1) = r$ exactly! Since $v \ge 1$ and the next step (whether $v < 4$ or $v = 4 \to$ next cycle) has weight $1$ (for $v < 4$) or starts the next cycle at $C[5] = x + 4 > r$, we have $C[v + 1] > r$, so $j_{\max} = r_0 + 5q + 1 + (r - x)$ and $\rho = 0$. For $j_{\min}$: $C[v] = r$ is attained earlier at $v = 0$ if and only if $C[0] = 0 = r$ and $v > 0$, which occurs precisely when $x = 0$ and $r = 0$ (giving $v = 1$ and $j_{\min} = r_0 + 5q$, a width-2 plateau); in all other cases $C[v - 1] < r = C[v]$, so $j_{\min} = j_{\max}$. $\square$

---

## 3. Signed-Weight Non-Invertibility Obstruction

### Obstruction 1 (Linear Preimage Multiplicity Under Signed Step Weights)
*Standing: `independently-proved`; checked at $n = 20, 100, 500$ in `check_pillar3_output_offset_inversion()`.*

If negative step weights $w : Q \times A \to \mathbb{Z}$ are permitted, output-offset inversion fails even on a single period-2 stretch: take $Q = \{0\}$, $A = \{a, b\}$, $u = ab$, $w(0, a) = +1$, $w(0, b) = -1$. Then $W_0(2k) = 0$ and $W_0(2k + 1) = 1$ for all $k \ge 0$, so along $u^{n/2}$ the single target $Z = 0$ has $\lfloor n/2 \rfloor + 1 = \Theta(n)$ distinct preimages (and more generally $u = a^m b^m$ achieves arbitrary oscillation amplitude $m$, so no local monotone cut inversion exists).

---

## Summary Table

| Weight Class | Cycle Weight | Single-Stretch Inversion | $M$-Stretch Chain Inversion | Preimage Multiplicity |
|---|---|---|---|---|
| Strictly positive ($w \ge 1$) | $W_s^{\mathrm{cyc}} \ge h_s \ell \ge 1$ | $O(\log(\max(\mu_s, h_s)\ell))$ | $O(\log M + \log(\max_m(\mu_m + h_m)\ell_m))$ | Unique $j$ ($W_s(j) \le Z < W_s(j+1)$) |
| Non-negative ($w \ge 0$), $W_s^{\mathrm{cyc}} > 0$ | $W_s^{\mathrm{cyc}} \ge 1$ | $O(\log(\max(\mu_s, h_s)\ell))$ for both $j_{\min}, j_{\max}$ | Same $+ O(\log M)$ | Bounded plateau (RLE1: width $\le 2$) |
| Non-negative ($w \ge 0$), $W_s^{\mathrm{cyc}} = 0$ | $0$ | Exact for $Z < T_s$; saturates at $T_s$ | Exact until saturation | Unbounded at $Z = T_s$; empty for $Z > T_s$ |
| RLE1 unary $x^m$ ($x \ge 0$) | $x + 4 \ge 4$ | **$O(1)$ table-free closed form** (Constr. 3) | **$O(\log M)$** total | Unique for $x \ge 1$; width $\le 2$ for $x = 0$ |
| Signed ($w \in \mathbb{Z}$) | Arbitrary | Monotone inversion impossible | Impossible | Up to $\Theta(n)$ preimages (Obstr. 1) |
