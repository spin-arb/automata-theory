# Derivation: Syntactic congruence, transition monoid, finite-tag monoids, and minimal sequential transducer on the threshold-$r$ run-length pilot

- **id:** `rle-syntactic-transition-transducer-comparison`
- **kind:** `derivation`
- **notation:** Threshold $r \ge 2$, cycle length $L = r + 1$, alphabet $A$ with $|A| = q \ge 2$, symbol weight function $w : A \to \mathbb{Z}_{\ge 0}$; output-word function $R : A^* \to A^*$ and output-length function $L_{\text{out}} : A^* \to \mathbb{N}$ starting from idle $I$; state evaluations $E_{\text{byte}}(u) = \delta_{\text{byte}}(I, u)$ and $E_{\text{len}}(u) = \delta_{\text{len}}(I, u)$; contextual (syntactic) congruence $u \equiv_f v \iff \forall x, y \in A^*,\; f(xuy) = f(xvy)$; five finite monoids $M_r^{\text{tag}}, M_r^{\text{wtag}}, T(\mathcal{A}_{\text{byte}}^{(r)}), M_r^{\text{wtag-len}}, T(\mathcal{A}_{\text{len}}^{(r)})$; infinite weighted interval-summary monoids $W_r^{\text{byte}}(A, w), W_r^{\text{len}}(A, w)$; two-bit exit-selector update monoid $T_2^{\text{sel}}$.
- **standing:** Exact hierarchy, $m \equiv 0 \pmod L$ weighted-congruence theorem, universal identity $a^L b^L a \equiv_{\text{byte+len}} b^L a^{L+1}$, unit-weight edge analysis, and all separation witnesses `independently-proved` and verified (`computational-evidence`, Checks 5–6 of `rle-summary-monoid-check`); $r = 4$ streaming state counts and 22-symbol selector witnesses `source-stated` in `mibz2-rle1-pilot` and `mibz2-p1-p3` and independently re-verified.
- **statement:** On the founding threshold-$r$ run-length pilot (answering `docs/REMIT.md` Question 4 and `docs/campaigns/2026-12-08.md`), the minimal sequential transducer, transition monoid, finite-tag monoids, and contextual (syntactic) congruences are **pairwise distinct** algebraic objects with exact separation witnesses between every adjacent pair:
  1. Minimal streaming state counts are linear in $q$ ($rq + 1$ for bytes, $(r-1)q + 2$ for length), whereas the corresponding state-transition monoids are quadratic in $q$ ($2rLq^2 + (3L+r)q + 2$ and $2r^2q^2 + 6rq + 5$).
  2. The syntactic congruence $\equiv_{E_{\text{byte}}}$ (resp. $\equiv_{E_{\text{len}}}$) of the pure exit-state evaluation is finite and isomorphic to $T(\mathcal{A}_{\text{byte}}^{(r)})$ (resp. $T(\mathcal{A}_{\text{len}}^{(r)})$), whereas the syntactic congruence $\equiv_{L_{\text{out}}}$ of the output-length evaluation is **infinite** and isomorphic to the full weighted interval-summary monoid $W_r^{\text{len}}(A, w)$, whose finite-tag quotient is $M_r^{\text{wtag-len}}(A)$ (strictly larger than $T(\mathcal{A}_{\text{len}}^{(r)})$ and strictly smaller than the literal tag $M_r^{\text{tag}}(A)$).
  3. Identifying $(b, 0, A, B; N, D) \sim (b', 0, A, B; N, D)$ across all $b, b' \in A$ is an exact two-sided congruence of the full weighted summary monoid $W_r^{\text{byte}}(A, w)$, witnessed universally for every $r \ge 2$ and every weight function $w : A \to \mathbb{Z}_{\ge 0}$ on a binary alphabet by $a^L b^L a \equiv_{\text{byte+len}} b^L a^{L+1}$.
  4. A symbol with unit weight $w(a) = 1$ (such as byte $1$ in bzip2) collapses no further tags in $M_r^{\text{wtag}}$ because the independent counter $D$ still observes the exceptional preimage $i^* = (r - m) \bmod L$ whenever $D \neq 0$; extra collapse occurs only on the measure-zero slice $A = B$ and $D = 0$.
  5. Under prepending, the exit-selector coordinates of a broken word evolve by the four-element full transformation monoid $T_2^{\text{sel}} = \{\text{id}, \text{swap}, \kappa_0, \kappa_1\} \cong \mathbb{Z}_2 \cup \{\kappa_0, \kappa_1\}$, and two selector bits are tight even when head, tail, and all $(r+1)$-case output lengths are fixed (verified by four 22-symbol witnesses at $r = 4$ and minimal length-8 witnesses at $r = 2$).
- **hypotheses:** $r \ge 2$, $L = r + 1$, $q = |A| \ge 2$, $w : A \to \mathbb{Z}_{\ge 0}$ non-constant (for streaming minimality and length separations; the $m \equiv 0 \pmod L$ identity holds for every $w$).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:19Z & 13:30Z)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/selector_and_alternation_check.py`)
  - Reconciled with newer journal note: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md` (14:01Z, 14:28Z, 14:43Z)
- **dependencies:**
  - `library/structures/run-length-summary-monoid.md`
  - `library/laws/rle-summary-monoid-greens-structure.md`
  - `library/constructions/rle-summary-monoid-check/`

---

## 1. Master comparison of the seven algebraic representations (`independently-proved`)

For any function $f : A^* \to V$, its **contextual (syntactic) congruence** is
$$u \equiv_f v \;\iff\; \forall x, y \in A^*,\quad f(xuy) = f(xvy).$$
When $f$ is a monoid homomorphism, $u \equiv_f v \iff f(u) = f(v)$. For a sequential transducer, however, $R : A^* \to A^*$ and $L_{\text{out}} : A^* \to \mathbb{N}$ are **not** homomorphisms on $A^*$ (the output of $uv$ depends on the state reached after $u$), so $\equiv_f$ is strictly finer than $\ker f$, and differs sharply from both the minimal streaming state space and the state-transition monoid.

| # | Object | What it remembers | Size (general $r, q$) | Size ($r = 4$) | What it forgets relative to finer objects |
|---|---|---|---|---|---|
| 1 | Minimal sequential byte transducer $\mathcal{T}_r^{\text{byte}}$ | Left-to-right entering state from known start $I$ | $rq + 1$ states | $4q + 1$ states | All interval composition under unknown entering state |
| 2 | Minimal sequential length transducer $\mathcal{T}_r^{\text{len}}$ | Left-to-right state for output length only | $(r-1)q + 2$ states | $3q + 2$ states | Identity of pending symbol $c$ in $(c, r) \mapsto P$ |
| 3 | Syntactic monoid $A^*/{\equiv_R}$ (output word) | Exact emitted word from every $s \in Q_{\text{byte}}$ and exit $\delta_{\text{byte}}(s, u)$ | Infinite | Infinite | Only distinct words with identical emitted word & exit from all $s \in Q_{\text{byte}}$ |
| 4 | Weighted byte-state-and-length monoid $W_r^{\text{byte}} \cong A^*/{\equiv_{E_{\text{byte+len}}}}$ | Minimal weighted tag in $M_r^{\text{wtag}}$ plus $(N, D) \in \mathbb{Z}^2$ | Infinite ($\text{finite tag} \times \mathbb{Z}^2$) | Infinite | Emitted symbol identities (retains total length and byte-exit state) |
| 5 | Weighted length-only monoid $W_r^{\text{len}} \cong A^*/{\equiv_{L_{\text{out}}}}$ | Minimal weighted tag in $M_r^{\text{wtag-len}}$ plus $(N, D) \in \mathbb{Z}^2$ | Infinite ($\text{finite tag} \times \mathbb{Z}^2$) | Infinite | Pending symbol $c$ at exit ($(c, r) \mapsto P$) |
| 6 | Literal tag monoid $M_r^{\text{tag}}$ | $(b, m \bmod L, A, B)$ literally from normal form | $L(2L+r)q^2 + 2Lq + 1$ | $70q^2 + 10q + 1$ | Counters $(N, D)$; retains redundant $b$ at $m \equiv 0 \pmod L$ |
| 7a | Minimal byte weighted-tag monoid $M_r^{\text{wtag}}$ | Minimal tag $(i \in I_{\min}, A, B)$ faithfully carrying $(N, D)$ | $(2rL+r^2)q^2 + (3L+2r)q + 2$ | $56q^2 + 23q + 2$ | Counters $(N, D)$ and unobservable $b$ at $m \equiv 0 \pmod L$ |
| 7b | Byte-state transition monoid $T(\mathcal{A}_{\text{byte}}^{(r)}) \cong A^*/{\equiv_{E_{\text{byte}}}}$ | State transformation $s \mapsto \delta_{\text{byte}}(s, u)$ on $Q_{\text{byte}}$ | $2rLq^2 + (3L+r)q + 2$ | $40q^2 + 19q + 2$ | Head index $i$ on synchronised ($A = B$) words (since lengths are forgotten) |
| 7c | Minimal length weighted-tag monoid $M_r^{\text{wtag-len}}$ | Minimal tag $(i \in I_{\min}, \pi_Q(A), \pi_Q(B))$ | $(3r^2-r)q^2 + 8rq + 5$ | $44q^2 + 32q + 5$ | Counters $(N, D)$, $b$ at $m \equiv 0 \pmod L$, and pending exit symbol $c$ |
| 7d | Length-state transition monoid $T(\mathcal{A}_{\text{len}}^{(r)}) \cong A^*/{\equiv_{E_{\text{len}}}}$ | State transformation $s \mapsto \delta_{\text{len}}(s, u)$ on $Q_{\text{len}}$ | $2r^2q^2 + 6rq + 5$ | $32q^2 + 24q + 5$ | Minimal-ideal head index and pending exit symbol $c$ |

### Proof of the syntactic-congruence identifications (`independently-proved`)

1. **$A^*/{\equiv_{E_{\text{byte}}}} \cong T(\mathcal{A}_{\text{byte}}^{(r)})$ and $A^*/{\equiv_{E_{\text{len}}}} \cong T(\mathcal{A}_{\text{len}}^{(r)})$:** Every state $s \in Q_{\text{byte}}$ is reachable from $I$ (by $\varepsilon$ or $c^k$), so $E_{\text{byte}}(xuy) = E_{\text{byte}}(xvy)$ for all $x, y$ holds iff $\delta_{\text{byte}}(\delta_{\text{byte}}(s, u), y) = \delta_{\text{byte}}(\delta_{\text{byte}}(s, v), y)$ for all $s \in Q_{\text{byte}}$ and all $y \in A^*$. Setting $y = \varepsilon$ immediately gives $\delta_{\text{byte}}(s, u) = \delta_{\text{byte}}(s, v)$ for all $s$, and conversely equal state maps imply equal outputs for all $x, y$. The exact same proof applies to $Q_{\text{len}}$.
2. **$A^*/{\equiv_{L_{\text{out}}}} \cong W_r^{\text{len}}(A, w)$ (whenever $w$ is non-constant):** Every $s \in Q_{\text{len}}$ is reachable from $I$. For any $x$ reaching $s$ and any suffix $y$,
   $$L_{\text{out}}(xuy) = L_{\text{out}}(x) + L_s(u) + L_{\delta_{\text{len}}(s, u)}(y).$$
   Thus $u \equiv_{L_{\text{out}}} v$ iff for every $s \in Q_{\text{len}}$ and every $y \in A^*$:
   $$L_s(u) + L_{\delta_{\text{len}}(s, u)}(y) = L_s(v) + L_{\delta_{\text{len}}(s, v)}(y).$$
   Setting $y = \varepsilon$ forces $L_s(u) = L_s(v)$ for every $s \in Q_{\text{len}}$. Subtracting then forces $L_{\delta_{\text{len}}(s, u)}(y) = L_{\delta_{\text{len}}(s, v)}(y)$ for all $y \in A^*$. Because $\mathcal{T}_r^{\text{len}}$ is the minimal length-residual automaton when $w$ is non-constant (every pair of distinct states in $Q_{\text{len}}$ is separated by a suffix of length at most $r$), this holds iff $\delta_{\text{len}}(s, u) = \delta_{\text{len}}(s, v)$ for all $s \in Q_{\text{len}}$. Therefore $u \equiv_{L_{\text{out}}} v$ iff $u$ and $v$ have the identical weighted state-and-length action $s \mapsto (\delta_{\text{len}}(s, \cdot), L_s(\cdot))$ on $Q_{\text{len}}$, which is precisely equality in $W_r^{\text{len}}(A, w)$. $\square$

---

## 2. Theorem: The $m \equiv 0 \pmod L$ collapse is an exact weighted congruence (`independently-proved`)

### Theorem (Unobservability of head symbol $b$ when $m \equiv 0 \pmod L$)

Let $u, v \in A^+$ be broken words whose normal forms have $m_u \equiv m_v \equiv 0 \pmod L$, identical exit pairs $(A_u, B_u) = (A_v, B_v)$, and identical integer counters $(N_u, D_u) = (N_v, D_v)$, regardless of whether $u$ and $v$ begin with the same symbol $b_u$ or different symbols $b_u \neq b_v$. Then for **every** weight function $w : A \to \mathbb{Z}_{\ge 0}$, every entering state $s \in Q_{\text{byte}}$, and every context $(x, y) \in A^* \times A^*$:
$$\delta_{\text{byte}}(s, u) = \delta_{\text{byte}}(s, v) \quad\text{and}\quad L_s(u) = L_s(v), \qquad\text{hence}\qquad u \equiv_{E_{\text{byte+len}}} v \;\text{ and }\; u \equiv_{L_{\text{out}}} v.$$
Consequently, identifying $(\text{brk}, b, 0, A, B) \sim (\text{brk}, *, 0, A, B)$ is a two-sided congruence of $M_r^{\text{tag}}(A)$ and of the full weighted monoid $W_r^{\text{byte}}(A, w)$, reducing the faithful finite-tag count at $r = 4$ from $70q^2 + 10q + 1$ ($4{,}590{,}081$ on bytes) to $56q^2 + 23q + 2$ ($3{,}675{,}906$ on bytes) with zero information loss.

*Proof.* When $m \equiv 0 \pmod L$, the exceptional phase is $i^* = (r - 0) \bmod L = r$, whose preimage in $Q_{\text{byte}}$ is $P_r = \{(c, r) : c \in A\}$ — independent of $b$. Moreover, for every entering state $s \in Q_{\text{byte}}$, $(m \bmod L) + \mathrm{ph}_b(s) = \mathrm{ph}_b(s) \le r < L$, so the head-carry indicator $\mathbf{1}[(m \bmod L) + \mathrm{ph}_b(s) \ge L]$ vanishes identically for all $s$. Hence
$$\delta_{\text{byte}}(s, u) = \begin{cases} B_u & s \in P_r, \\ A_u & s \notin P_r, \end{cases} \qquad L_s(u) = N_u + D_u \mathbf{1}[s \in P_r],$$
which depends solely on $(A_u, B_u, N_u, D_u)$ and not on $b_u$. Since the pair $(\delta_{\text{byte}}(\cdot, u), L_\cdot(u))$ completely determines $E_{\text{byte+len}}(xuy)$ for every context $(x, y)$, we obtain $u \equiv_{E_{\text{byte+len}}} v$ (and by Theorem 4 of `rle-summary-monoid-greens-structure.md`, left multiplication by any $c \in A$ also yields the identical normal form $((c, 1), A_u, B_u; N_u + 1, D_u)$ independent of $b_u$). $\square$

### Universal binary witness separating $M_r^{\text{tag}}$ from $M_r^{\text{wtag}}$ (and $\equiv_R$ from $\equiv_{E_{\text{byte+len}}}$)

For any $r \ge 2$ ($L = r + 1$), any two distinct symbols $a \neq b \in A$, and **any** weight function $w : A \to \mathbb{Z}_{\ge 0}$, define
$$u = a^L b^L a, \qquad v = b^L a^{L+1}.$$
- **Ordinary track ($s \notin P_r$):** $u$ emits $a^L$ (length $r + w(a)$, exit $I$), then $b^L$ (length $r + w(b)$, exit $I$), then $a$ (length $1$, exit $(a, 1)$): total length $2r + w(a) + w(b) + 1$, exit $(a, 1)$. Symmetrically, $v = b^L a^L a$ emits $b^L$ ($r + w(b)$, exit $I$), $a^L$ ($r + w(a)$, exit $I$), and $a$ ($1$, exit $(a, 1)$): identical length and exit.
- **Exceptional track ($s \in P_r$):** $u$ consumes the first $a$ as count ($w(a) \to I$), reads $a^r$ ($r \to (a, r)$), consumes the first $b$ as count ($w(b) \to I$), reads $b^r$ ($r \to (b, r)$), and consumes the final $a$ as count ($w(a) \to I$): total length $2r + 2w(a) + w(b)$, exit $I$. Symmetrically, $v = b^L a^L a$ yields $w(b) + r + w(a) + r + w(a) = 2r + 2w(a) + w(b)$, exit $I$.
- **Consequences:**
  1. $u$ and $v$ lie in $D_2$ (two distinct exits $(a, 1) \neq I$) and have **different** literal tags $(\text{brk}, a, 0, (a, 1), I) \neq (\text{brk}, b, 0, (a, 1), I)$ in $M_r^{\text{tag}}(A)$, yet satisfy $u \equiv_{E_{\text{byte+len}}} v$ (hence equal in $M_r^{\text{wtag}}(A)$ and $W_r^{\text{byte}}(A, w)$).
  2. Their emitted words from $I$ differ ($a^{r + w(a)} b^{r + w(b)} a \neq b^{r + w(b)} a^{r + w(a) + 1}$), so $u \not\equiv_R v$, strictly separating $\equiv_R$ from $\equiv_{E_{\text{byte+len}}}$.

---

## 3. Complete table of explicit separation witnesses (`independently-proved` & `computational-evidence`)

Verified for all $r \in \{2, 3, 4\}$ over $A = \{0, 1, 2\}$ with $w = \{0 \mapsto 2, 1 \mapsto 3, 2 \mapsto 5\}$ in Check 5 of `rle-summary-monoid-check`:

| Adjacent pair separated | Witness $(u, v)$ | Identical in coarser object | Separated in finer object |
|---|---|---|---|
| $\equiv_R \;\subsetneq\; \equiv_{E_{\text{byte+len}}}$ and $M_r^{\text{tag}} \twoheadrightarrow M_r^{\text{wtag}}$ | $u = 0^L 1^L 0$, $v = 1^L 0^{L+1}$ | Identical in $W_r^{\text{byte}}$ and $M_r^{\text{wtag}}$ (all $rq+1$ states, all contexts) | Distinct emitted words ($\equiv_R$) and distinct literal tags in $M_r^{\text{tag}}$ |
| $M_r^{\text{wtag}} \twoheadrightarrow T(\mathcal{A}_{\text{byte}}^{(r)})$ | $u = 012$, $v = 102$ | Both map every $s \in Q_{\text{byte}}$ to constant $(2, 1)$ in $T_{\text{byte}}$ | Distinct relative length profiles $L_s - L_I$ (heads $(0, 1)$ vs $(1, 1)$) |
| $M_r^{\text{wtag}} \twoheadrightarrow M_r^{\text{wtag-len}}$ and $T_{\text{byte}} \twoheadrightarrow T_{\text{len}}$ | $u = 0120^r$, $v = 0121^r$ | Identical in $W_r^{\text{len}}$, $M_r^{\text{wtag-len}}$, and $T_{\text{len}}$ (constant exit $P$) | Distinct byte exits $(0, r) \neq (1, r)$ |
| $W_r^{\text{len}} \twoheadrightarrow M_r^{\text{wtag-len}}$ ($\equiv_{L_{\text{out}}}$ infinite) | $u = 012$, $v = 01202$ | Identical tag in $M_r^{\text{wtag-len}}$ (head $(0, 1)$, constant exit $(2, 1)$) | Constant length shift $L_s(v) - L_s(u) = 2$ for every $s \in Q_{\text{len}}$ |

### Edge case: unit symbol weight $w(a) = 1$ (`independently-proved` & `computational-evidence`)

When a symbol $a \in A$ satisfies $w(a) = 1$ (e.g. byte $1$ in bzip2), its head-carry factor $(w(a) - 1) = 0$ vanishes identically. Does this induce a further finite-tag quotient of $M_r^{\text{wtag}}$? **No**, as a tag monoid:
- For any broken word $u$ starting with $a^m$ ($1 \le m \le r$), $L_s(u) - L_I(u) = D_u \mathbf{1}[\mathrm{ph}_a(s) = i^*]$ still depends on $a$ and $m$ through $i^* = (r - m) \bmod L$ whenever $D_u \neq 0$, even in the minimal ideal $K$ ($A_u = B_u$). Witness (Check 5): with $w(1) = 1, w(0) = 2, w(2) = 5$, $u = 120$ (head $(1, 1)$, synchronised at $(0, 1)$, $D = w(2) - 1 = 4 \neq 0$) and $v = 0^L 20$ (head $(*, 0)$, synchronised at $(0, 1)$, $D = 4$) have distinct relative length vectors $L_s - L_I$ (separated at state $(1, r-1)$ vs $P$).
- Only on the **codimension-1 slice** $A_u = B_u$ **and** $D_u = 0$ (e.g. $u = 102$ vs $v = 0^L 12$ when $w(0) = w(1) = 1$) does $L_s - L_I$ vanish identically, collapsing $(a, m, s, s; N, 0)$ with $(*, 0, s, s; N, 0)$ in $W_r^{\text{len}}(A, w)$.

---

## 4. Two-bit exit-selector update monoid $T_2^{\text{sel}}$ and tightness witnesses (`independently-proved` & `computational-evidence`)

On any broken word $u$ whose trailing run has length $t \ge 1$ on symbol $e$, the two tracks $(A_u, B_u)$ always exit at phases in $\{t \bmod L,\; (t - 1) \bmod L\}$ on $e$'s cycle (since $A_u$ and $B_u$ are equal or adjacent). Encoding each exit by one selector bit into $\{u_0 = t \bmod L,\; v_0 = (t - 1) \bmod L\}$ yields a two-bit pair $(p, q) \in \{0, 1\}^2$.

By Theorem 4 of `rle-summary-monoid-greens-structure.md`, whenever an internal run of length $m \ge 1$ is sealed by prepending a different symbol, the selector pair $(p, q)$ updates by:
- $\text{id}: (p, q) \mapsto (p, q)$ when $m \equiv 0 \pmod L$;
- $\text{swap}: (p, q) \mapsto (q, p)$ when $m \equiv r \pmod L$;
- $\kappa_0: (p, q) \mapsto (p, p)$ when $m \not\equiv 0, r \pmod L$.

Closing $\{\text{id}, \text{swap}, \kappa_0\}$ under composition yields $\kappa_1 = \kappa_0 \circ \text{swap}: (p, q) \mapsto (q, q)$ and no further maps:
$$T_2^{\text{sel}} = \{\text{id}, \text{swap}, \kappa_0, \kappa_1\} \cong \mathbb{Z}_2 \cup \{\kappa_0, \kappa_1\},$$
the full transformation monoid on $2$ points ($|T_2^{\text{sel}}| = 4$, $|E| = 3$, two $\mathcal{D}$-classes: the group $\{\text{id}, \text{swap}\} \cong C_2$ above the two-element left-zero ideal $\{\kappa_0, \kappa_1\}$ of constant synchronising maps).

### Tightness witnesses (two bits necessary even with fixed head, tail, and full length vector)

1. **Founding pilot $r = 4, L = 5$** (`mibz2-p1-p3`, independently verified in Check 6): Over $A = \{0, 1, 2\}$ with $w(a) = a$, the four length-22 words
   - `1000000000011112000020` $\to$ exits $(1, 1)$,
   - `1000000000022222222220` $\to$ exits $(1, 0)$,
   - `1000000111120000211110` $\to$ exits $(0, 0)$,
   - `1000022220000111122220` $\to$ exits $(0, 1)$
   all share head run $1^1$, trailing run $0^1$, and the identical 5-case output-length vector $(22, 22, 22, 21, 22)$, while realising all four selector pairs in $\{0, 1\}^2$.
2. **Smallest standalone pilot $r = 2, L = 3$** (found exhaustively in Check 6): Over $A = \{0, 1, 2\}$ with $w(a) = a$, the four words of length at most $8$
   - `10001220` $\to$ exits $(0, 0)$,
   - `1001110` $\to$ exits $(0, 1)$,
   - `122110` $\to$ exits $(1, 0)$,
   - `1000120` $\to$ exits $(1, 1)$
   all share head run $1^1$, trailing run $0^1$, and the identical 3-case output-length vector $(6, 6, 6)$, while realising all four selector pairs in $\{0, 1\}^2$.
