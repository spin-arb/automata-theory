# Syntactic congruence, transition monoid, and minimal transducer for threshold run-length coding

- **id:** `rle1-syntactic-congruence-vs-transition-monoid`
- **kind:** `derivation`
- **notation:** As in `threshold-rle-summary-monoid`: $q \ge 2$, $L \ge 2$, $A = \{0, \dots, q-1\}$, transducer $R_{q,L}$ with word evaluation $f^{\mathrm{word}}_{q,L} : A^* \to A^* \cup \{\bot\}$, length evaluation $f^{\mathrm{len}}_{q,L} : A^* \to \mathbb{N} \cup \{\bot\}$, and validity language $V_{q,L} \subseteq A^*$. For any map $f : A^* \to Y$, its two-sided **syntactic (contextual) congruence** is $u \sim_f v \iff \forall x, y \in A^*,\; f(xuy) = f(xvy)$. For a sequential/subsequential consumer, $\equiv_R^{\mathrm{word}}$ and $\equiv_R^{\mathrm{len}}$ denote the right Myhill–Nerode / Choffrut residual equivalences (identifying prefixes with equal residuals). Also $\mathrm{nf} : A^* \to \widehat{M}_{q,L}$, $E(w) : s \mapsto (\delta(s, w), \ell(s, w))$ on $Q^{\mathrm{word}}_{q,L}$, $\pi_{\mathrm{tag}} : A^* \to T_{q,L}$, $\tau_{M^{\mathrm{state}}} : A^* \to M^{\mathrm{state}}_{q,L}$, and $\tau_{M^{\mathrm{len}}} : A^* \to M^{\mathrm{len}}_{q,L}$.
- **standing:** `independently-proved` (every equality, strict inclusion, incomparability, minimal DFA size, and the exact kernel characterisation of $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$ proved for all $q \ge 2, L \ge 2$); `computational-evidence` (all general-$(q, L)$ witnesses verified for $(q, L) \in \{2, 3, 4\}^2$ and exact $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$ kernel verified exhaustively over 12,696 words with 0 mismatches by `check_rle1_monoid.py`).
- **statement:** On the threshold-$L$ run-length transducer $R_{q,L}$ ($q \ge 2, L \ge 2$), the minimal subsequential transducer, the transition monoid, the literal finite tag monoid, the cut-cocycle normal form, and the syntactic congruences of the word, length, and validity evaluations form an **eight-node strict lattice of two-sided congruences** plus two **strictly one-sided right congruences** (the minimal transducers). In particular:
  1. The minimal DFA of the validity language $V_{q,L}$ is $Q^{\mathrm{len}}_{q,L}$ of exact size $(L-1)q + 2$ ($3q + 2$ at $L = 4$), with pairwise separating words of length $\le L - 1$; consequently, the minimal subsequential length transducer has exact state count $(L-1)q + 2$, and $\sim_{V_{q,L}} = \ker(\tau_{M^{\mathrm{len}}})$.
  2. The two-sided syntactic congruence $\sim_{f^{\mathrm{word}}}$ is strictly coarser than word equality (witnessed by $010^L 11 \sim_{f^{\mathrm{word}}} 010^L 001$), infinite-index, $\mathcal{J}$-trivial, and strictly finer than $\ker(\mathrm{nf})$.
  3. The cut-cocycle normal form $\ker(\mathrm{nf})$ is strictly finer than the full $(Lq+1)$-state-and-length semantic congruence $\ker(E)$; the kernel of $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$ is generated completely by three elementary identities (step-shift, $r = 0$ head-forgetting, and unit-byte constancy).
  4. The length syntactic congruence $\sim_{f^{\mathrm{len}}}$ is the exact quotient of $\ker(E)$ forgetting pending exit letters, is infinite-index and $\mathcal{J}$-trivial, refines $M^{\mathrm{len}}_{q,L}$, and is **incomparable** with both $T_{q,L}$ and $M^{\mathrm{state}}_{q,L}$.
  5. Choffrut's minimal byte and length transducers ($\equiv_R^{\mathrm{word}}$, $Lq+1$ classes; $\equiv_R^{\mathrm{len}}$, $(L-1)q + 2$ classes) are right congruences that are **not** two-sided; their largest contained two-sided congruences are precisely $\ker(\tau_{M^{\mathrm{state}}})$ and $\ker(\tau_{M^{\mathrm{len}}}) = \sim_{V_{q,L}}$.
- **hypotheses:** $q \ge 2$ and $L \ge 2$.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`, Choffrut minimal states $4q+1$ and conjectured $3q+2$).
  - `mibz2-cut-cocycle` (`lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md` §1–§3, normal form $\widehat{M}_{q,4}$).
  - `lmmx/mibz2` commit `a5d331be12c06443164baa5626254ca7386dfa21` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:28Z, and `rle1_floor_convexity.py`, noting that $E$ forgets first-byte distinctions on length-8 words).
  - `docs/REMIT.md` Question 4 and `docs/campaigns/2026-12-08.md` (syntactic congruence, transition monoid, and minimal transducer comparison).
- **dependencies:** `threshold-rle-summary-monoid`, `rle1-summary-monoid-greens-relations`.

---

## 1. The congruence lattice and what each quotient forgets

Write $\rho_1 \subsetneq \rho_2$ when $\rho_1$ is strictly finer than $\rho_2$ (every $\rho_1$-class lies inside a $\rho_2$-class, and strictly so). The two-sided congruences on $A^*$ form the following exact poset (every downward arrow is a strict coarsening):

```
                      =_{A*}   (free monoid; infinite, J-trivial)
                        |
                   ~_{f^word}  (word syntactic congruence; infinite, J-trivial)
                        |
                    ker(nf)    (cut-cocycle normal form M_hat_{q,L}; infinite, J-trivial)
                   /        \
               ker(E)     ker(pi_tag)  (literal tag monoid T_{q,L}; finite, non-aperiodic)
              /     \        |
       ~_{f^len}    ker(tau_{M^state}) (byte transition monoid M^state_{q,L}; finite)
              \     /
        ker(tau_{M^len}) = ~_{V_{q,L}} (length/validity syntactic & transition monoid M^len_{q,L}; finite)
```

In addition, the two Choffrut right residual equivalences sit **outside** the two-sided lattice:
- $\ker(\tau_{M^{\mathrm{state}}}) \subsetneq \equiv_R^{\mathrm{word}}$ (right congruence only, $Lq + 1$ classes);
- $\ker(\tau_{M^{\mathrm{len}}}) \subsetneq \equiv_R^{\mathrm{len}}$ (right congruence only, $(L-1)q + 2$ classes).

| Equivalence / Monoid | Two-sided? | Index (size) | Green structure | What it keeps / forgets |
|---|---|---|---|---|
| $=_{A^*}$ | Yes | $\infty$ | $\mathcal{J}$-trivial | Exact input word |
| $\sim_{f^{\mathrm{word}}}$ | Yes | $\infty$ | $\mathcal{J}$-trivial | Exact map $s \mapsto (\delta(s,\cdot), \lambda(s,\cdot))$; forgets count-vs-literal re-encodings after reaching $P(c)$ |
| $\ker(\mathrm{nf})$ ($\widehat{M}_{q,L}$) | Yes | $\infty$ | $\mathcal{J}$-trivial | $(b, m \bmod (L+1), A, B; N, D)$; forgets actual emitted bytes, keeps literal head $(b, m \bmod (L+1))$ |
| $\ker(E)$ ($E_{q,L}$) | Yes | $\infty$ | $\mathcal{J}$-trivial | Exact map $s \mapsto (\delta(s,\cdot), \ell(s,\cdot))$ on $Q^{\mathrm{word}}_{q,L}$; forgets redundant $(b, r)$ parameters via Step-Shift / $r=0$ / unit-byte laws |
| $\sim_{f^{\mathrm{len}}}$ ($M^{\mathrm{syn,len}}_{q,L}$) | Yes | $\infty$ | $\mathcal{J}$-trivial | Exact map $s \mapsto (\delta^{\mathrm{len}}(s,\cdot), \ell(s,\cdot))$ on $Q^{\mathrm{len}}_{q,L}$; additionally forgets pending exit letter $c$ in $P(c)$ |
| $\ker(\pi_{\mathrm{tag}})$ ($T_{q,L}$) | Yes | $(3L+2)(L+1)q^2 + 2(L+1)q + 1$ | $q+3$ $\mathcal{D}$-classes ($C_{L+1}, C_2$) | Keeps literal head $(b, r)$ and exit pair $(A, B)$; forgets counters $(N, D)$ |
| $\ker(\tau_{M^{\mathrm{state}}})$ ($M^{\mathrm{state}}_{q,L}$) | Yes | $2L(L+1)q^2 + (4L+3)q + 2$ | $q+3$ $\mathcal{D}$-classes ($C_{L+1}, C_2$) | Exact state map on $Q^{\mathrm{word}}_{q,L}$; forgets head on $K$ and $b$ at $r=0$ in $D_2$ |
| $\ker(\tau_{M^{\mathrm{len}}}) = \sim_{V_{q,L}}$ ($M^{\mathrm{len}}_{q,L}$) | Yes | $2L^2 q^2 + 6Lq + 5$ | $q+3$ $\mathcal{D}$-classes ($C_{L+1}, C_2$) | Exact state map on $Q^{\mathrm{len}}_{q,L}$; forgets pending letter $c$ in $P(c)$ |
| $\equiv_R^{\mathrm{word}}$ | Right only | $Lq + 1$ | — | Known-entry minimal byte streaming state (Choffrut) |
| $\equiv_R^{\mathrm{len}}$ | Right only | $(L-1)q + 2$ | — | Known-entry minimal length / validity streaming state |

---

## 2. Proofs of the structural theorems

### Theorem 1: Minimality of $Q^{\mathrm{len}}_{q,L}$ for $V_{q,L}$ and $f^{\mathrm{len}}_{q,L}$

**Claim.** For all $q \ge 2$ and $L \ge 2$, the $(L-1)q + 2$-state automaton $Q^{\mathrm{len}}_{q,L}$ is the minimal DFA of $V_{q,L}$, with pairwise separating words of length $\le L - 1$. Consequently, the minimal subsequential transducer for $f^{\mathrm{len}}_{q,L}$ has exact state count $(L-1)q + 2$ ($3q + 2$ at $L = 4$), and $\sim_{V_{q,L}} = \ker(\tau_{M^{\mathrm{len}}})$.

*Proof.* Every state of $Q^{\mathrm{len}}_{q,L}$ is reachable from $I$ ($\varepsilon \mapsto I$, $c^k \mapsto (c, k)$ for $1 \le k \le L - 1$, $0^L \mapsto P$). For pairwise separation:
- $P$ is the unique rejecting state, so $\varepsilon$ separates $P$ from every other state.
- For any $(c, k)$ with $1 \le k \le L - 1$, the word $c^{L-k}$ (length $L - k \le L - 1$) drives $(c, k)$ to $P$ (rejected), while from $I$ or $(d, j)$ ($d \ne c, 1 \le j \le L-1$) it reaches $(c, L-k) \ne P$ (accepted).
- For two states $(c, k_1)$ and $(c, k_2)$ on the same letter with $1 \le k_2 < k_1 \le L - 1$, the word $c^{L-k_1}$ drives $(c, k_1)$ to $P$ (rejected) and drives $(c, k_2)$ to $(c, L - (k_1 - k_2))$ with $1 \le L - (k_1 - k_2) \le L - 1$ (accepted).

Because $Q^{\mathrm{len}}_{q,L}$ computes $f^{\mathrm{len}}_{q,L}$ and already needs all $(L-1)q + 2$ states merely to decide whether $f^{\mathrm{len}}_{q,L}(w) = \bot$, no subsequential transducer for $f^{\mathrm{len}}_{q,L}$ can have fewer states (settling the general-$q$ distinctness half left conjectured in `mibz2-rle1-pilot`). By the Myhill–Nerode theorem, the syntactic monoid $A^*/{\sim_{V_{q,L}}}$ equals the transition monoid $M^{\mathrm{len}}_{q,L}$ of its minimal DFA. $\square$

### Theorem 2: Exact characterisations of $\sim_{f^{\mathrm{word}}}$ and $\sim_{f^{\mathrm{len}}}$

**Claim.** For all $q \ge 2, L \ge 2$ and all $u, v \in A^*$:
1. $u \sim_{f^{\mathrm{word}}} v \iff \forall s \in Q^{\mathrm{word}}_{q,L},\; (\delta(s, u), \lambda(s, u)) = (\delta(s, v), \lambda(s, v))$.
2. $u \sim_{f^{\mathrm{len}}} v \iff \forall s \in Q^{\mathrm{len}}_{q,L},\; (\delta^{\mathrm{len}}(s, u), \ell(s, u)) = (\delta^{\mathrm{len}}(s, v), \ell(s, v))$.
3. Moreover, $u \sim_{f^{\mathrm{word}}} v \implies \mathrm{nf}(u) = \mathrm{nf}(v)$ (in fact $u$ and $v$ have the exact same initial letter $b$ and exact same initial run length $m$).

*Proof.*
- **Sufficiency in (1) and (2)** is immediate from determinism of $\delta$ and concatenation/additivity of $\lambda$ and $\ell$.
- **Necessity in (2):** Suppose $u \sim_{f^{\mathrm{len}}} v$. Every $s \in Q^{\mathrm{len}}_{q,L}$ is reached by some prefix $x$. For every $y \in A^*$, $\delta^{\mathrm{len}}(\delta^{\mathrm{len}}(s, u), y) = P \iff f^{\mathrm{len}}(xuy) = \bot \iff f^{\mathrm{len}}(xvy) = \bot \iff \delta^{\mathrm{len}}(\delta^{\mathrm{len}}(s, v), y) = P$. By Theorem 1, $\delta^{\mathrm{len}}(s, u) = \delta^{\mathrm{len}}(s, v) =: t$. Choosing a valid continuation $y$ from $t$ ($y = \varepsilon$ if $t \ne P$, $y = 0$ if $t = P$) gives $\ell(I, x) + \ell(s, u) + \ell(t, y) = \ell(I, x) + \ell(s, v) + \ell(t, y)$, hence $\ell(s, u) = \ell(s, v)$.
- **Necessity in (1):** Suppose $u \sim_{f^{\mathrm{word}}} v$. Every $s \in Q^{\mathrm{word}}_{q,L}$ is reached by some prefix $x$. By the same argument on validity, $t_1 = \delta(s, u)$ and $t_2 = \delta(s, v)$ agree in $Q^{\mathrm{len}}_{q,L}$: either $t_1 = t_2 \notin \{P(c)\}$, or $t_1 = P(c_1)$ and $t_2 = P(c_2)$. In the non-pending case, taking $y = \varepsilon$ gives $\lambda(I, x)\lambda(s, u) = \lambda(I, x)\lambda(s, v)$ and left cancellation in the free monoid $A^*$ gives $\lambda(s, u) = \lambda(s, v)$. In the pending case, taking $y = 0$ (count 0, emitting $\varepsilon$) gives $\lambda(s, u) = \lambda(s, v)$, and taking $y = 1$ (count 1, emitting $c_1$ vs $c_2$) gives $\lambda(s, u) c_1 = \lambda(s, v) c_2$, forcing $c_1 = c_2$, i.e., $t_1 = t_2$.
- **Proof of (3):** Suppose $u \sim_{f^{\mathrm{word}}} v$. If $u = \varepsilon$, then $\lambda(I, v) = \varepsilon$, forcing $v = \varepsilon$ (any nonempty word emits at least 1 letter from $I$). Otherwise both are nonempty, and the first emitted letter of $\lambda(I, u) = \lambda(I, v)$ equals the first input letter $b$ of both $u$ and $v$. Suppose $u = b^{m_1} d_1 \dots$ and $v = b^{m_2} d_2 \dots$ (allowing $u = b^{m_1}$ with no $d_1$) with $m_1 < m_2$. Choose $i = (-m_1) \bmod (L+1) \in \{0, \dots, L\}$ and an entering state $s$ of phase $i$ on $b$'s cycle ($s = I$ if $i = 0$, $s = (b, i)$ if $1 \le i \le L-1$, $s = P(b)$ if $i = L$). After reading the common prefix $b^{m_1}$, both $u$ and $v$ arrive at state $I$ having emitted the same prefix $b^K$. On the $(m_1+1)$-st input letter, $v$ reads $b$ from $I$ and emits $b$, whereas $u$ either terminates (so $|\lambda(s, u)| < |\lambda(s, v)|$) or reads $d_1 \ne b$ from $I$ and emits $d_1 \ne b$. Either way $\lambda(s, u) \ne \lambda(s, v)$, contradiction. Hence $m_1 = m_2$, and since $u$ and $v$ have identical $(\delta(s, \cdot), \ell(s, \cdot))$ for all $s$, their two-track exits $(A, B)$ and counters $(N, D)$ also match: $\mathrm{nf}(u) = \mathrm{nf}(v)$. $\square$

### Theorem 3: Exact kernel of $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$

**Claim.** Two cut-cocycle normal forms in $\widehat{M}_{q,L}$ induce the same full $(Lq+1)$-state-and-length map $E(w) : s \mapsto (\delta(s, w), \ell(s, w))$ if and only if they have the same canonical form under the following three reductions (for break forms $(\mathrm{brk}, b, r, A, B, N, D)$):
1. **Step-Shift Identity:** Whenever $A = B$ and $D = b - 1$:
   - if $0 \le r \le L - 1$, $(\mathrm{brk}, b, r, A, A, N, b - 1) \equiv_E (\mathrm{brk}, b, r + 1, A, A, N, 0)$;
   - if $r = L$, $(\mathrm{brk}, b, L, A, A, N, b - 1) \equiv_E \mathrm{const}(A, N + b - 1)$ (identical to $(\mathrm{brk}, b', 0, A, A, N + b - 1, 0)$ for any $b'$).
2. **$r = 0$ Head-Forgetting:** For any $b, b' \in A$ and any $A, B, N, D$, $(\mathrm{brk}, b, 0, A, B, N, D) \equiv_E (\mathrm{brk}, b', 0, A, B, N, D)$ (all non-pending states get $(A, N)$ and all pending states get $(B, N + D)$).
3. **Unit-Byte Constant Collapse:** Whenever $b = 1$, $A = B$, and $D = 0$, $(\mathrm{brk}, 1, r, A, A, N, 0) \equiv_E \mathrm{const}(A, N)$ for all $r \in \{0, \dots, L\}$.

*Proof.*
- **Soundness:** In a break form, $\ell_i = N + (b - 1)\mathbf{1}[i \ge L + 1 - r] + D\mathbf{1}[i = (L - r)\bmod(L+1)]$ for $i \in \{0, \dots, L\}$. When $A = B$ and $D = b - 1$, the spike at $i^* = L - r$ extends the step function by one position to the left: $\mathbf{1}[i \ge L + 1 - r] + \mathbf{1}[i = L - r] = \mathbf{1}[i \ge L - r]$ for $0 \le r \le L - 1$, and equals $1$ for all $i \in \{0, \dots, L\}$ when $r = L$. When $r = 0$, $i^* = L$ and $r + i \le L < L + 1$ for all $i$, so $\ell_i$ and $\delta_i$ depend only on whether $s$ is pending. When $b = 1, A = B, D = 0$, both $(b-1)$ and $D$ vanish identically.
- **Completeness:** The state image size separates single-run ($L + 1$), rank-2 break ($2$), and rank-1 break ($1$) forms.
  - *Single-run:* The image $\{I, (b, 1), \dots, (b, L)\}$ fixes $b$; $\delta(I, b^m)$ fixes $m \bmod (L+1)$; and adding $L + 1$ to $m$ adds $L + b \ge L \ge 2$ to $\ell(I, b^m)$, fixing $m$ uniquely.
  - *Rank-2 break ($A \ne B$):* The $B$-fibre is $\{(c, L)\}$ if $r = 0$ (which collapses only across $b$, covered by Reduction 2, while $(A, B, N, D)$ are recovered from $I$ and $P(0)$); singleton $\{(b, L-r)\}$ if $1 \le r \le L-1$ (uniquely fixing $b, r, A, B, N, D$); and $\{I\} \cup \{(c, k) : c \ne b, k < L\}$ if $r = L$ (whose non-pending complement $\{(b, 1), \dots, (b, L-1)\}$ is nonempty since $L \ge 2$, uniquely fixing $b, r = L, A, B, N, D$).
  - *Rank-1 break ($A = B$):* Apply Reduction 1 first so no form has $D = b - 1$, and apply Reductions 2–3 to any form whose non-pending states all receive the same length $\ell_0$ (a direct check over $r = 0$, $r = 1$, $2 \le r \le L-1$, and $r = L$ shows $\ell_1 = \dots = \ell_{L-1} = \ell_0$ holds precisely in the reduced cases $r = 0$, $(r = 1, D = 0)$ which reduces via Reduction 1 from $r = 0$, $(b = 1, D = 0)$, and $(r = L, D = b - 1)$). For every remaining form, $\{s \text{ non-pending} : \ell(s) \ne \ell(I)\}$ is a nonempty subset of $\{(b, 1), \dots, (b, L-1)\}$; since $q \ge 2$, every $(c, 1)$ with $c \ne b$ has $\ell((c, 1)) = \ell(I)$, uniquely fixing $b$. With $b$ fixed and $D \ne b - 1$, compare two distinct residues $1 \le r_1 < r_2 \le L$ via $\Delta_i := \ell_i - \ell_0$:
    - If $r_2 = L$, then $\Delta_1 = \dots = \Delta_L = (b - 1) - D_2 \ne 0$. For $r_1 \le L - 2$, $\Delta_1 = 0$ (contradiction); for $r_1 = L - 1$, $\Delta_1 = D_1$ and $\Delta_2 = \dots = \Delta_L = b - 1$, forcing $D_1 = b - 1$ (already eliminated by Reduction 1).
    - If $r_2 \le L - 1$, then $1 \le L - r_2 < L - r_1 \le L - 1$; evaluating at $i = L - r_1$ gives $\Delta^{(1)}_{L-r_1} = D_1$ and $\Delta^{(2)}_{L-r_1} = b - 1$, again forcing $D_1 = b - 1$, contradiction.
    Finally, for fixed $(b, r)$, $N$ and $D$ are uniquely recovered from $\ell_0$ and $\ell_{i^*}$. $\square$

---

## 3. Minimal distinguishing witnesses (general $(q, L)$ and worked $(2, 2)$)

Let $p_0 := 010^L$ (synchronises all $Lq + 1$ states to $P(0)$) and $p_I := p_0 0 = 010^{L+1}$ (synchronises all states to $I$). Every strict relation and incomparability in the lattice is witnessed uniformly for all $q \ge 2, L \ge 2$:

| Relation proved | General $(q, L)$ witness $(u, v)$ | Concrete $(q=2, L=2)$ witness | Why it separates |
|---|---|---|---|
| $=_{A^*} \subsetneq \sim_{f^{\mathrm{word}}}$ | $(p_0 11,\; p_0 001)$ | `(010011, 0100001)` | $p_0$ syncs all states to $P(0)$; from $P(0)$, `11` and `001` both emit `01` and exit at `(1, 1)` |
| $\sim_{f^{\mathrm{word}}} \subsetneq \ker(\mathrm{nf})$ | $(p_I 0^L 1,\; p_I 1^L 1)$ | `(01000001, 01000111)` | Same $\mathrm{nf}$ (both add length $L+1$ from $I$ and exit at $I$), different emitted suffixes ($0^{L+1}$ vs $1^{L+1}$) |
| $\ker(\mathrm{nf}) \subsetneq \ker(E)$ and $\ker(E) \not\subseteq \ker(\pi_{\mathrm{tag}})$ | $(1^{L+1} 01,\; 010^{L+1} 1)$ | `(11101, 010001)` | Step-shift collapse: $\mathrm{nf}$ is `(1,0,(1,1),(1,1),L+3,-1)` vs `(0,1,(1,1),(1,1),L+3,0)`, identical $E$, distinct tags |
| $\ker(E) \subsetneq \sim_{f^{\mathrm{len}}}$ and $\sim_{f^{\mathrm{len}}} \not\subseteq \ker(\tau_{M^{\mathrm{state}}})$ | $(p_I 0^L,\; p_I 1^L)$ | `(0100000, 0100011)` | Identical length from all states and both exit at $P$ in $Q^{\mathrm{len}}$, but exit at $P(0) \ne P(1)$ in $Q^{\mathrm{word}}$ |
| $\ker(\pi_{\mathrm{tag}}) \subsetneq \ker(\tau_{M^{\mathrm{state}}})$ (in $D_2$) | $(0^{L+1} 1,\; 1^{L+1} 0^{L+1} 1)$ | `(0001, 1110001)` | Same rank-2 map (`pending -> I`, `non-pending -> (1,1)`), distinct head letters $0 \ne 1$ in $T_{q,L}$ |
| $\ker(\pi_{\mathrm{tag}}) \subsetneq \ker(\tau_{M^{\mathrm{state}}})$ (in $K$) | $(010,\; 1010)$ | `(010, 1010)` | Same constant map to `(0, 1)`, distinct head letters $0 \ne 1$ in $T_{q,L}$ |
| $\ker(\tau_{M^{\mathrm{state}}}) \subsetneq \ker(\tau_{M^{\mathrm{len}}})$ | $(010^L,\; 101^L)$ | `(0100, 1011)` | Constant maps to $P(0) \ne P(1)$, merged to constant $P$ in $M^{\mathrm{len}}_{q,L}$ |
| $\sim_{f^{\mathrm{len}}} \subsetneq \ker(\tau_{M^{\mathrm{len}}})$ and $\ker(\tau_{M^{\mathrm{state}}}) \not\subseteq \sim_{f^{\mathrm{len}}}$ | $(010,\; 01010)$ | `(010, 01010)` | Same constant state map to `(0, 1)`, lengths $3 \ne 5$ from $I$ |
| $\ker(\pi_{\mathrm{tag}}) \not\subseteq \ker(E)$ | $(0,\; 0^{L+2})$ | `(0, 0000)` | Same single-run tag $(\mathrm{run}, 0, 1)$, lengths $1 \ne L + 1$ from $I$ |
| $\equiv_R^{\mathrm{word}}, \equiv_R^{\mathrm{len}}$ not left-compatible | $(1,\; 01)$ with left context $1^{L-1}$ | `(1, 01)` with left `1` | Both reach `(1, 1)` from $I$, yet $1^{L-1}\cdot 1 = 1^L$ is invalid ($P(1)$) while $1^{L-1}\cdot 01$ is valid |

**Consequence for minimal representations.** The three classical objects of Question 4 (`docs/REMIT.md`) answer three genuinely different questions on $R_{q,L}$:
- The **minimal sequential/subsequential transducer** ($\equiv_R$) gives the smallest *left-to-right* state when the entering state is known ($Lq + 1$ for bytes, $(L-1)q + 2$ for length/validity), and is not a two-sided congruence.
- The **transition monoid** ($M^{\mathrm{state}}_{q,L}$ or $M^{\mathrm{len}}_{q,L}$) is the smallest *two-sided* state-summary monoid (and equals the syntactic monoid of the validity language $V_{q,L}$ in the length case), with rich non-aperiodic Green structure ($C_{L+1}$ and $C_2$).
- The **syntactic congruence of the output function** ($\sim_{f^{\mathrm{word}}}$ or $\sim_{f^{\mathrm{len}}}$) is infinite and $\mathcal{J}$-trivial because additive/concatenative output accumulates across cuts; for length it is strictly coarser than the cut-cocycle normal form $\widehat{M}_{q,L}$ (via the Step-Shift, $r=0$, unit-byte, and pending-letter collapses), while for bytes it is strictly coarser than word equality (via synchronising into $P(c)$) and strictly finer than $\widehat{M}_{q,L}$.
