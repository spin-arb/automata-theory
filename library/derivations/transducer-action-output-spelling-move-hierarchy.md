# Strict four-level hierarchy separating decoder actions, output functions, spellings, and construction moves

- **id:** `transducer-action-output-spelling-move-hierarchy`
- **kind:** `derivation` (with minimal separating witnesses)
- **notation:** $\mathcal{T} = (Q, A, \delta, \omega)$ deterministic sequential string transducer with $\omega : Q \times A \to B^*$ and output-length weight $\lambda_X(q) = |\omega(q, X)|$; length-and-state action $\alpha_{\mathrm{len}}(X) = (\delta_X, \lambda_X) \in \mathbb{Z}_{\ge 0} \wr \mathcal{T}_Q$; output-string action $\alpha_{\mathrm{out}}(X) = (\delta_X, \omega_X) \in B^* \wr \mathcal{T}_Q$; right-end Rauzy–Veech induction on a primitive cyclic word $T \in A^n$ with live bands carrying word $W \in A^+$ and width $w \ge 1$.
- **standing:** proved; every strict separation witness verified computationally in `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py` (Suite 5), including exhaustive search over primitive binary cyclic words up to length 10 and verification of the ternary family $W_m = \texttt{a}(\texttt{bc})^m$, $T_m = \texttt{a} W_m W_m \texttt{a}$ for $m = 1, \dots, 8$.
- **statement:** For rules and live bands arising under a sequential transducer $\mathcal{T}$ and right-end induction, four distinct notions of equivalence form a strictly refining hierarchy:
  $$\text{next-parent construction move } (\equiv_{\mathrm{move}}) \;\subsetneq\; \text{word spelling + band width } (\equiv_{\mathrm{word}, w}) \;\subsetneq\; \text{output-string action } (\equiv_{\alpha_{\mathrm{out}}}) \;\subsetneq\; \text{length-and-state action } (\equiv_{\alpha_{\mathrm{len}}}) \;\subsetneq\; \text{prefix-conditioned right congruence } (\equiv_{U, S}).$$
  In particular:
  1. $\equiv_{\alpha_{\mathrm{out}}}$ and $\equiv_{\alpha_{\mathrm{len}}}$ are two-sided congruences on $A^*$ (homomorphism kernels), whereas $\equiv_{U, S}$ is in general only a right congruence.
  2. Equal length-and-state action does not permit copying output bytes ($\equiv_{\alpha_{\mathrm{out}}} \subsetneq \equiv_{\alpha_{\mathrm{len}}}$).
  3. Equal output-string action on all states does not determine the input spelling ($\equiv_{\mathrm{word}} \subsetneq \equiv_{\alpha_{\mathrm{out}}}$ for non-injective transducers).
  4. Equal word spelling, canonical Lyndon split, and band width together still do not determine the next parent in right-end induction: witnessed by the binary primitive word $T = \texttt{aabb}$ (length 4, minimal over all binary words, equal width-1 bands spelling $\texttt{a}$ receiving next parents $\texttt{ab}$ and $\texttt{aabb}$), by the ternary multi-letter family $W_m = \texttt{a}(\texttt{bc})^m$ in $T_m = \texttt{a} W_m W_m \texttt{a}$ already at $m = 1$ ($W_1 = \texttt{abc}$, $|T_1| = 8$, next parents $\texttt{aabc}$ and $\texttt{aabcabc}$), and at the 17-byte W16 boundary $m = 8$ ($W_8 = \texttt{a}(\texttt{bc})^8$, $|T_8| = 36$, from `0212-chatgpt.md` §1).
- **hypotheses:** Complete deterministic sequential string transducer $\mathcal{T}$; primitive cyclic word $T$ for right-end induction.
- **sources:**
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (§1, $W = \texttt{a}(\texttt{bc})^8$, $T = \texttt{a}WW\texttt{a}$ witness)
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-claude.md` (§1)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
- **dependencies:** `library/laws/shared-prefix-green-l-and-multiplier-congruences.md`, `library/constructions/state-partitioned-one-scan-transducer-emission.md`, `library/realisations/shared-prefix-green-l-and-emission-checker/checker.py`.

---

## 1. The five-tier equivalence chain and what each level licenses

In a shared-prefix construction coupled to a sequential transducer $\mathcal{T} = (Q, A, \delta, \omega)$, conflating *decoder-action equality* with *construction-move equality* (or conflating length-summary equality with byte-emission equality) produces unsound reductions. Each tier licenses a strictly different operation:

| Tier | Equivalence | Algebraic type | Operation licensed |
|---|---|---|---|
| 5 (coarsest) | $V_1 \equiv_{U, S} V_2$: $\alpha_{\mathrm{len}}(U V_1)\|_S = \alpha_{\mathrm{len}}(U V_2)\|_S$ | Right congruence on $A^*$ (not left-invariant) | Share reduced child action payload inside phase $U$ for entries in $S$ |
| 4 | $W_1 \equiv_{\alpha_{\mathrm{len}}} W_2$: $(\delta_{W_1}, \lambda_{W_1}) = (\delta_{W_2}, \lambda_{W_2})$ | Two-sided congruence ($\ker \alpha_{\mathrm{len}}$) | Share full state-transition & output-length summary under arbitrary prepends and appends |
| 3 | $W_1 \equiv_{\alpha_{\mathrm{out}}} W_2$: $(\delta_{W_1}, \omega_{W_1}) = (\delta_{W_2}, \omega_{W_2})$ | Two-sided congruence ($\ker \alpha_{\mathrm{out}}$) | Share emitted transducer output bytes via copy commands in one-scan emission |
| 2 | $(W_1, w_1) = (W_2, w_2)$: equal input spelling & band width | Equality of $(A^+, \mathbb{Z}_{\ge 1})$ | Share input grammar / inline arena spelling; still **cannot** predict future joins |
| 1 (finest) | Same next parent & future induction trajectory | Geometric (depends on full $(top, bottom)$ order & widths) | Replay or fuse future right-end induction moves |

Every inclusion is immediate:
- Equal spelling $W_1 = W_2$ implies $\alpha_{\mathrm{out}}(W_1) = \alpha_{\mathrm{out}}(W_2)$.
- Equal output strings $\omega(q, W_1) = \omega(q, W_2)$ imply equal lengths $|\omega(q, W_1)| = |\omega(q, W_2)|$, so $\alpha_{\mathrm{out}}(W_1) = \alpha_{\mathrm{out}}(W_2) \implies \alpha_{\mathrm{len}}(W_1) = \alpha_{\mathrm{len}}(W_2)$.
- Because $\alpha_{\mathrm{len}}$ is a homomorphism, $\alpha_{\mathrm{len}}(V_1) = \alpha_{\mathrm{len}}(V_2) \implies \alpha_{\mathrm{len}}(U V_1)|_S = \alpha_{\mathrm{len}}(U V_2)|_S$.

---

## 2. Minimal witnesses proving every inclusion is strict

### Boundary 5 vs 4 ($\equiv_{\alpha_{\mathrm{len}}} \subsetneq \equiv_{U, S}$, right-only vs two-sided)

Take $|Q| = 2$, $W = (\mathbb{Z}_{\ge 0}, +, 0)$, prefix $U$ resetting both states to $0$ ($\delta_U = (0, 0)$), and two suffixes $V_1, V_2$ with $\alpha_{\mathrm{len}}(V_1)(0) = \alpha_{\mathrm{len}}(V_2)(0)$ while $\alpha_{\mathrm{len}}(V_1)(1) \ne \alpha_{\mathrm{len}}(V_2)(1)$. Then $V_1 \equiv_{U, Q} V_2$ (identical child payload on $R_U = \{0\}$), yet $V_1 \not\equiv_{\alpha_{\mathrm{len}}} V_2$. Prepending a swap $P$ ($\delta_P = (1, 0)$) between $U$ and $V_i$ breaks equality ($U P V_1 \ne U P V_2$), whereas prepending $P$ to the *whole* child $U V_i$ preserves equality ($P (U V_1) = P (U V_2)$ by Theorem 1 of `shared-prefix-green-l-and-multiplier-congruences.md`).

### Boundary 4 vs 3 ($\equiv_{\alpha_{\mathrm{out}}} \subsetneq \equiv_{\alpha_{\mathrm{len}}}$)

Take the 1-state length-preserving transducer over $A = \{a, b\}$, $B = \{0, 1\}$ with $\delta(0, a) = \delta(0, b) = 0$, $\omega(0, a) = \texttt{0}$, $\omega(0, b) = \texttt{1}$. Then $\alpha_{\mathrm{len}}(a) = ((0,), (1,)) = \alpha_{\mathrm{len}}(b)$, so $a \equiv_{\alpha_{\mathrm{len}}} b$ (their length/exit summaries are identical in every context), yet $\omega(0, a) = \texttt{0} \ne \texttt{1} = \omega(0, b)$, so $a \not\equiv_{\alpha_{\mathrm{out}}} b$ (their outputs cannot be copied from one another in one-scan emission).

### Boundary 3 vs 2 (spelling $\subsetneq \equiv_{\alpha_{\mathrm{out}}}$)

Take the 2-state non-injective transducer over $A = \{a, b\}$, $B = \{0, 1\}$ with $\delta(0, a) = \delta(0, b) = 1$, $\delta(1, a) = \delta(1, b) = 0$, $\omega(0, a) = \omega(0, b) = \texttt{0}$, $\omega(1, a) = \omega(1, b) = \texttt{1}$. Then $a \ne b$ as words in $A^*$, yet $\alpha_{\mathrm{out}}(a) = \alpha_{\mathrm{out}}(b)$ on every state $q \in \{0, 1\}$.

### Boundary 2 vs 1 (equal word + equal width + equal Lyndon split $\not\Rightarrow$ equal next parent)

In right-end Rauzy–Veech induction on a primitive cyclic word $T \in A^n$:
- Sort the $n$ cyclic rotations of $T$ lexicographically and read the last-column (BWT) runs as initial bands $(w_i, \text{width}_i)$ in `top` order, with `bottom` stably sorted by word $w_i$.
- While `top[-1] != bottom[-1]`, let $a = \text{top}[-1]$, $b = \text{bottom}[-1]$ form new word $w_a w_b$: if $\text{width}_a > \text{width}_b$, decrement $\text{width}_a$ by $\text{width}_b$ and move $b$ right after $a$ in `bottom`; if $\text{width}_a < \text{width}_b$, symmetrically update $b$ and move $a$ in `top`; if $\text{width}_a = \text{width}_b$, merge $a, b$ into one band.

Three verified witnesses of increasing structure prove that identical spelling, identical canonical split, and identical width leave the next parent undetermined:

1. **Minimal binary cyclic witness ($|T| = 4$, exhaustive minimum over all binary words):**
   $T = \texttt{aabb}$. Its BWT column is $\texttt{baba}$, giving four width-1 initial bands: $0: (\texttt{b}, 1)$, $1: (\texttt{a}, 1)$, $2: (\texttt{b}, 1)$, $3: (\texttt{a}, 1)$, with `top` $= [0, 1, 2, 3]$ and `bottom` $= [1, 3, 0, 2]$. Bands $1$ and $3$ are simultaneous, both spell $\texttt{a}$, and both have width $1$.
   - Step 1 pairs $a = 3$ ($\texttt{a}, 1$) with $b = 2$ ($\texttt{b}, 1$) $\implies$ band $3$ receives next parent $\texttt{ab}$.
   - Step 2 pairs $2$ ($\texttt{ab}, 1$) with $0$ ($\texttt{b}, 1$) $\implies$ $\texttt{abb}$.
   - Step 3 pairs $1$ ($\texttt{a}, 1$) with $0$ ($\texttt{abb}, 1$) $\implies$ band $1$ receives next parent $\texttt{aabb} \ne \texttt{ab}$.

2. **Minimal multi-letter Lyndon-split witness ($|W_1| = 3$, $|T_1| = 8$):**
   Take $W_1 = \texttt{abc}$ and $T_1 = \texttt{a} W_1 W_1 \texttt{a} = \texttt{aabcabca}$. Right-end induction produces two simultaneous width-1 bands both spelling $W_1 = \texttt{abc}$ (with identical canonical Lyndon split $(\texttt{a}, \texttt{bc})$), whose next parents are $\texttt{aabc}$ and $\texttt{aabcabc}$.

3. **Full family $W_m = \texttt{a}(\texttt{bc})^m$, $T_m = \texttt{a} W_m W_m \texttt{a}$ ($m = 1, \dots, 8$, including the 17-byte `0212-chatgpt.md` witness):**
   Verified computationally for every $m \in \{1, \dots, 8\}$: two simultaneous width-1 bands spelling $W_m$ (of length $2m + 1$) receive distinct next parents $\texttt{a} W_m$ and $\texttt{a} W_m W_m$. At $m = 8$, $|W_8| = 17$ exceeds the 16-byte inline boundary while preserving the exact same separation.

---

## 3. Architectural consequence for shared-prefix transducers

1. **Decoder-side action sharing** operates at Tier 5 (inside a single phase $U$, modulo $\equiv_{U, S}$) and Tier 4 (globally across prepends/appends, modulo $\equiv_{\alpha_{\mathrm{len}}}$ or $\equiv_{U, \operatorname{Reach}(S)}$).
2. **Decoder-side output-byte copying** operates strictly at Tier 3 (modulo $\equiv_{\alpha_{\mathrm{out}}}$, or per-node $\equiv_H^{\mathrm{out}}$ on live entering states); Tier 4 equality never licenses byte copying.
3. **Construction-side move replay** operates strictly at Tier 1; no word-level or transducer-level equivalence (not even Tier 2 equality of spelling, Lyndon split, and band width) licenses merging or predicting future right-end construction joins.
