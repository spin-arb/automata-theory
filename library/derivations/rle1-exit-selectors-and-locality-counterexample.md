# Exit-selector monoid of $\mathcal{T}_{L,w}$, parity obstruction, and the `#abac#abba#abbc` locality counterexample

- **id:** `rle1-exit-selectors-and-locality-counterexample`
- **kind:** `derivation`
- **notation:** $L$-threshold run-length transducer $\mathcal{T}_{L,w}$ ($L \ge 2$, modulus $M = L + 1$, weight map $w : A \to \mathbb{N}$); trailing run $y^t$ with $u = t \bmod M$ and $v = (t - 1) \bmod M$; head run $h^{h_{\mathrm{len}}}$; exit-selector pair $(P, Q) \in \{u, v\}^2$; 4-element update monoid $U_2 = \{\mathrm{id}, \tau, \kappa_0, \kappa_1\} \cong T_2$; cyclic text `#abac#abba#abbc` and its BWT/LF 4th floor.
- **standing:** proved (Theorems 1, 2, and 3; Proposition 4) and computationally verified in [`checker.py`](../constructions/order-vs-fragmentation-check/checker.py) (88,488 broken ternary words across $L \in \{2, 3, 4\}$; 4-witness sets for $L = 2, 3, 4$; odd-$L$ parity obstruction across 65 $(|w|, h, t)$ classes; exact BWT/LF floor and order check for `#abac#abba#abbc`).
- **statement:** Derives the exact two-selector-bit exit law and 4-element update monoid $U_2 \cong T_2$ for every threshold $L \ge 2$ of $\mathcal{T}_{L,w}$, proves a fixed-input-length parity obstruction separating odd $L$ (even $M$) from even $L$ (odd $M$) while proving 2-bit tightness over equal output-length vectors for all $L \in \{2, 3, 4\}$, independently verifies the `#abac#abba#abbc` locality counterexample and its depth-dependent convexification ($G : 3 \to 2$), and reconciles the 8 December commissioning leads against newer `lmmx/mibz2` journal results through commit `d31c941e`.
- **hypotheses:** $L \ge 2$ ($M = L + 1$), finite alphabet $A$ with $|A| \ge 3$; for Part I, words contain at least one letter change (break).
- **sources:**
  - `mibz2-routing-spelling` (`lmmx/mibz2` @ `a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:30Z)
  - `mibz2-p1-p3` (`lmmx/mibz2` @ `6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z; `selector_and_alternation_check.py`)
  - Newer `lmmx/mibz2` journal reconciliation @ `d31c941ea9303e04197e76d9b7c568db7e7f44e1` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z–14:43Z)
- **dependencies:** [`ordered-family-fragmentation`](../structures/ordered-family-fragmentation.md), [`order-vs-fragmentation-two-tag-lower-bound`](../laws/order-vs-fragmentation-two-tag-lower-bound.md).

---

## Part I. Exit-selector law and update monoid $U_2 \cong T_2$ for $\mathcal{T}_{L, w}$

### Theorem 1 (Two-selector exit law for arbitrary threshold $L \ge 2$; *standing: proved, computationally checked*)

Let $w \in A^+$ be any word containing at least one break, decomposed into maximal runs as
$$w \;=\; h^{m_0}\, x_1^{m_1} \cdots x_s^{m_s}\, y^t \qquad (s \ge 0,\; m_i \ge 1,\; t \ge 1,\; h \ne x_1 \ne \dots \ne x_s \ne y).$$
Set $M = L + 1$, $u = t \bmod M$, and $v = (t - 1) \bmod M$. Define the pair $(P, Q) \in \{u, v\}^2$ by starting at $(P_0, Q_0) = (u, v)$ and applying, for each internal run length $m = m_s, m_{s-1}, \dots, m_1$ (from tail toward head), the update map $F_m : \{u, v\}^2 \to \{u, v\}^2$:
$$F_m(P, Q) \;=\; \begin{cases} (P, Q) & \text{if } m \equiv 0 \pmod M \quad (\mathrm{id}), \\ (Q, P) & \text{if } m \equiv L \pmod M \quad (\tau), \\ (P, P) & \text{if } m \equiv 1, \dots, L - 1 \pmod M \quad (\kappa_0). \end{cases}$$
Then across all $M$ entering boundary cases $j \in \{0, 1, \dots, L\}$ of $\mathcal{T}_{L, w}$:
1. Every exit phase belongs to $\{u, v\}$ (with exit symbol $y$ if nonzero, $\bot$ if $0$).
2. Let $j^* = (L - m_0) \bmod M$. Then entering case $j^*$ exits in phase $Q$, and **every** entering case $j \ne j^*$ exits in phase $P$.
3. In particular, the pair $(\mathrm{exit\_phase}(w, 0),\, \mathrm{exit\_phase}(w, L))$ — which governs how $w$ behaves once a further prepend of a letter $h' \ne h$ closes the head run $h^{m_0}$ — equals $F_{m_0}(P, Q)$.

**Proof.**
Induction on the number $s$ of internal runs.
- *Base case ($s = 0$, $w = h^{m_0} y^t$ with $h \ne y$):* For $j \in \{0, \dots, L - 1\}$, starting at $(h, j)$ (or $\bot$ when $j = 0$) and reading $h^{m_0}$ advances the phase modulo $M$ to $(j + m_0) \bmod M$. For $j = L$, the first $h$ is consumed as a count (resetting to $\bot$) and the remaining $m_0 - 1$ copies leave phase $(m_0 - 1) \bmod M = (L + m_0) \bmod M$. In all $M$ cases, the phase after $h^{m_0}$ equals $(j + m_0) \bmod M$.
  Hence the unique entering case reaching the count-expecting phase $L$ at the end of $h^{m_0}$ is $j^* = (L - m_0) \bmod M$.
  - On $j^*$, the first $y$ of $y^t$ is consumed as a count (phase $0$), and the remaining $t - 1$ copies of $y$ finish in phase $(t - 1) \bmod M = v$.
  - On every $j \ne j^*$, the phase after $h^{m_0}$ lies in $\{0, \dots, L - 1\}$ on letter $h \ne y$, so the first $y$ is a literal (phase $1$) and $y^t$ finishes in phase $t \bmod M = u$.
  Thus $(P, Q) = (u, v)$ satisfies (1) and (2).
- *Inductive step:* Write $w = h^{m_0} w'$ where $w'$ has $s - 1$ internal runs, head run $x_1^{m_1}$ ($x_1 \ne h$), and selector pair $(P', Q')$. By the same phase calculation through $h^{m_0}$, entering case $j^*$ reaches phase $L$ after $h^{m_0}$ and enters $w'$ in case $L$, whereas every $j \ne j^*$ enters $w'$ in case $0$ (since $h \ne x_1$). By the inductive hypothesis applied to $w'$, the unique exceptional case of $w'$ is $j'^* = (L - m_1) \bmod M$:
  - If $m_1 \equiv 0 \pmod M$, then $j'^* = L$, so $w'$ exits at $P'$ on case $0$ and $Q'$ on case $L$: $(P, Q) = (P', Q') = \mathrm{id}(P', Q')$.
  - If $m_1 \equiv L \pmod M$, then $j'^* = 0$, so $w'$ exits at $Q'$ on case $0$ and $P'$ on case $L$: $(P, Q) = (Q', P') = \tau(P', Q')$.
  - If $m_1 \equiv 1, \dots, L - 1 \pmod M$, then $j'^* \in \{1, \dots, L - 1\}$ is neither $0$ nor $L$, so $w'$ exits at $P'$ on **both** case $0$ and case $L$: $(P, Q) = (P', P') = \kappa_0(P', Q')$.
  This proves (1) and (2) for $w$. Claim (3) is the same case analysis applied to $j \in \{0, L\}$ against $j^* = (L - m_0) \bmod M$. $\square$

### Theorem 2 (Algebraic structure of the exit-selector update monoid $U_2$; *standing: proved, computationally checked*)

The update maps $\{F_m : m \ge 1\}$ generate the 4-element transformation monoid
$$U_2 \;=\; \{\,\mathrm{id},\; \tau,\; \kappa_0,\; \kappa_1\,\} \;\cong\; T_2$$
under composition $(f \circ g)(P, Q) = f(g(P, Q))$, where $\kappa_1(P, Q) = (Q, Q) = (\kappa_0 \circ \tau)(P, Q)$:

| $\circ$ | $\mathrm{id}$ | $\tau$ | $\kappa_0$ | $\kappa_1$ |
|---|---|---|---|---|
| **$\mathrm{id}$** | $\mathrm{id}$ | $\tau$ | $\kappa_0$ | $\kappa_1$ |
| **$\tau$** | $\tau$ | $\mathrm{id}$ | $\kappa_0$ | $\kappa_1$ |
| **$\kappa_0$** | $\kappa_0$ | $\kappa_1$ | $\kappa_0$ | $\kappa_1$ |
| **$\kappa_1$** | $\kappa_1$ | $\kappa_0$ | $\kappa_0$ | $\kappa_1$ |

Its Green's-relation decomposition has exactly two $\mathcal{J}$-classes (which coincide with $\mathcal{D}$-classes):
1. **Top class (group of units):** $G = \{\mathrm{id}, \tau\} \cong \mathbb{Z}_2$ (one $\mathcal{H}$-class, invertible).
2. **Minimal ideal (synchronised states):** $K = \{\kappa_0, \kappa_1\}$, a **2-element right-zero semigroup** ($f \circ g = g$ for all $f, g \in K$): one $\mathcal{R}$-class, two singleton $\mathcal{L}$-classes $\{\kappa_0\}$ and $\{\kappa_1\}$.

*Operational consequence.* Under left-prepending, once any internal run of length $m \not\equiv 0, L \pmod M$ is encountered, the cumulative update drops into the minimal ideal $K$, forcing $P = Q$ and freezing the exit phase permanently under every subsequent prepend.

### Theorem 3 (Odd-$L$ fixed-input-length parity obstruction and 2-bit tightness; *standing: proved, computationally checked*)

1. **Fixed-input-length parity obstruction for odd thresholds $L$ (even $M = L + 1$):** Suppose $M = L + 1$ is even and $w = h^{m_0} x_1^{m_1} \cdots x_s^{m_s} y^t$ is non-synchronised ($P \ne Q$). Let $r = |\{i \in \{1, \dots, s\} : m_i \equiv L \pmod M\}|$. Then every internal run satisfies $m_i \equiv 0$ or $-1 \pmod M$, so
   $$|w| - m_0 - t \;=\; \sum_{i=1}^s m_i \;\equiv\; -r \pmod M \;\implies\; r \;\equiv\; |w| - m_0 - t \pmod 2.$$
   Consequently, when $L$ is odd, $(P, Q) = (u, v)$ ($r$ even) and $(P, Q) = (v, u)$ ($r$ odd) **can never both occur at the same tuple $(|w|, m_0, t)$**.
2. **Two-bit tightness across equal summary metadata:** Fixing only the transducer summary coordinates — head run $h^{m_0}$, trailing run $y^t$, and all $M$ decoded output lengths $(\mathrm{len}_0(w), \dots, \mathrm{len}_L(w))$ — does **not** determine $(P, Q)$: all four pairs $(P, Q) \in \{u, v\}^2$ occur simultaneously. For even $L \in \{2, 4\}$ ($M$ odd), all four witnesses exist at equal input length $4L + 6$; for odd $L = 3$ ($M = 4$ even), three exist at input length $18$ and $(v, u)$ at input length $19$ with the exact same 4-case output-length vector `(18, 18, 17, 18)`.

| $L$ ($M$) | Shared output lengths | $(1, 1)$ | $(1, 0)$ | $(0, 0)$ | $(0, 1)$ |
|---|---|---|---|---|---|
| $L = 2$ ($3$) | `(14, 13, 14)` | `10000001120020` (len 14) | `10000002222220` (len 14) | `10000112002110` (len 14) | `10022110002220` (len 14) |
| $L = 3$ ($4$) | `(18, 18, 17, 18)` | `100000000111200020` (len 18) | `100000000222222220` (len 18) | `100000111200021110` (len 18) | `1000222111000011110` (len 19) |
| $L = 4$ ($5$) | `(22, 22, 22, 21, 22)` | `1000000000011112000020` (len 22) | `1000000000022222222220` (len 22) | `1000000111120000211110` (len 22) | `1000022220000111122220` (len 22) |

*(Alphabet $\{0, 1, 2\}$ with $w(x) = x$, head $1^1$, tail $0^1$, so $u = 1, v = 0$, $j^* = L - 1$. The $L = 4$ witnesses are from `mibz2-p1-p3`, independently re-verified; the $L = 2, 3$ witnesses and the odd-$L$ parity obstruction are new.)*

---

## Part II. The `#abac#abba#abbc` locality counterexample and reachable orders

### Proposition 4 (Semantic equivalence does not imply floor convexity; *standing: proved, computationally checked*)

Take the alphabet $\{\# < a < b < c\}$ and the cyclic text $T = \text{\#abac\#abba\#abbc}$ of length $15$.
1. Its Burrows–Wheeler column (last letters of the $15$ lexicographically sorted cyclic rotations) is `ccab###bbaaabba`.
2. Starting from the $\#$-bucket (rows $0, 1, 2$) and taking $4$ backward LF steps yields the 4th floor in physical row order:
   $$\mathcal{F} \;=\; [\,\text{abac},\; \text{abba},\; \text{abbc}\,].$$
3. Under $\mathcal{T}_{4, w}$ with **any** weight map $w : \{a, b, c\} \to \mathbb{N}$:
   - All three words share length $4$, prefix `ab`, head-run length $1 \equiv 1 \pmod 5$, and the exact same 5-case emitted length vector $(4, 4, 4, 3 + w(b), 3 + w(a))$ — concretely `(4, 4, 4, 5, 4)` for abstract weights $(1, 2, 3)$ and `(4, 4, 4, 101, 100)` for ASCII weights $(97, 98, 99)$.
   - Every entering case exits at $(c, 1)$ for `abac` and `abbc`, and at $(a, 1)$ for `abba`.
   - Hence $\varphi_{4,w}(\text{abac}) = \varphi_{4,w}(\text{abbc}) \ne \varphi_{4,w}(\text{abba})$, giving $Q = 2$, $G = 3$, and $\Gamma = 1.5$: the evaluation class of `abac` and `abbc` is **non-convex** on a single LF floor.
4. **Reachable orders:** Dropping physical-row preservation and allowing one alphabet permutation $\sigma_d$ per depth reduces fragmentation to convex ($G = 2 = Q$): reversing $a$ and $c$ at depth $4$ orders the floor as `abac, abbc, abba` (values $A, A, B$).

*Contrast with [`order-vs-fragmentation-two-tag-lower-bound`](../laws/order-vs-fragmentation-two-tag-lower-bound.md):* while a depth-dependent order cures the 3-word counterexample `#abac#abba#abbc`, no depth-dependent (nor even unrestricted per-trie-node) order can cure $\mathcal{F}_k(L, t)$, which forces $G = 2^{k+1}$ (depth-dependent) and $G \ge 2^k + 1$ (per-trie-node) with $Q = 2$.

---

## Part III. Reconciliation with newer `lmmx/mibz2` journal results

Before treating any commissioning question in `docs/campaigns/2026-12-08.md` as open, we checked `lmmx/mibz2` through commit `d31c941ea9303e04197e76d9b7c568db7e7f44e1` (entries 14:01Z–14:43Z of `docs/journal/2026-12-08-routing-and-spelling/README.md`) and `master` @ `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`:

| Commissioning topic (`docs/campaigns/2026-12-08.md`) | Status in newer `lmmx/mibz2` (`d31c941e`) | Status in `automata-theory` |
|---|---|---|
| Three-colour no-adjacent-repeat SCS hardness citation (P1) | Citation supplied in 14:01Z: Lagoutte & Tavenas, Corollary 6. | Source citation noted; standalone reduction record not yet written in `library/`. |
| Two-tag exponential fragmentation & order freedom (P1/P2) | Checked for $L = 4$ in `mibz2-p1-p3`. | **Proved & checked here** for general DFAs and all $L \ge 2$, sharpening $G = 2^{k+1}$ (depth-dependent) vs $G \ge 2^k + 1$ (per-trie-node, attained). |
| Universal convexity acyclicity test & $\chi_\varphi$ (P3) | Stated for monoids in `mibz2-p1-p3`; finite-$|\chi|$ coloured DFA theorem proved/checked in 14:11Z. | **Proved & checked here** for general DFAs + monoids + $4|Q|^3$ equal-length test; finite-$|\chi|$ theorem not yet standalone in `library/`. |
| Growth dichotomy for floor fragmentation | Resolved in 14:01Z / 14:43Z: Weber–Seidl trichotomy $\Theta(1), \Theta(d^m), \Theta(\rho^d)$ with order-invariant $\log_{|A|} \rho$. | Settled in `mibz2` (not open); standalone `library/` proof & checker still welcome. |
| Convexification of RLE1 summary / convex quotient | 14:28Z: finest convex coarsening of $E$ collapses to $2q + 1$ classes ($513$ on bytes); head $(b, m \bmod 5)$ lies on a degree-1 palindromic spine ($2(q-1)d - q + 2$ runs on complete floors). | Settled in `mibz2`; standalone `library/` record still open. |
| Green's relations of the RLE1 summary monoid | 14:01Z / 14:28Z: literal tag monoid has $70q^2 + 10q + 1$ elements in 4 layers (identity, $C_5$ homogeneous, rank-2 $C_2$ H-cells, rectangular-band minimal ideal); exact suffix payload $|\Lambda|\cdot|G|\cdot c$ depends on sandwich matrix. | Partially advanced in `mibz2`; **genuinely open**: full Green's-relation / sandwich-matrix record for general $\mathcal{T}_{L,w}$, and the 14:43Z canonical minimal prepend-cascade question. |
| Relation between $\Gamma_\varphi$ and co-lex width | 14:01Z notes width and fragmentation separate in both directions. | **Genuinely open** for a standalone comparative law and minimal separating witnesses in `library/`. |
