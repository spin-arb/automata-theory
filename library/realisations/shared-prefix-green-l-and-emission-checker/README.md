# Shared-prefix Green's $\mathcal{L}$-preorder and state-partitioned emission checker

- **id:** `shared-prefix-green-l-and-emission-checker`
- **kind:** `realisation`
- **notation:** Standard Python 3 (`checker.py`, zero external dependencies); matches notation of `library/laws/shared-prefix-green-l-and-multiplier-congruences.md`, `library/constructions/state-partitioned-one-scan-transducer-emission.md`, and `library/derivations/transducer-action-output-spelling-move-hierarchy.md`.
- **standing:** executable oracle and exhaustive/randomised verification suite; all five suites pass with exit code 0.
- **statement:** Reproducibly verifies every algebraic characterisation, minimal counterexample, flat 2-lookup nested phase-rule action table, state-partitioned single-scan LIFO emitter, copy-balance invariant, and right-end induction separation witness recorded by investigation `monoids-and-congruences--shared-prefix-green-l-and-state-emission`.
- **hypotheses:** Python 3.10+ standard library only.
- **sources:**
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-{chatgpt,claude}.md`
- **dependencies:**
  - `library/laws/shared-prefix-green-l-and-multiplier-congruences.md`
  - `library/constructions/state-partitioned-one-scan-transducer-emission.md`
  - `library/derivations/transducer-action-output-spelling-move-hierarchy.md`

## Running

```sh
python3 library/realisations/shared-prefix-green-l-and-emission-checker/checker.py
```

## Suites verified

1. **Suite 1 (Green's $\mathcal{L}$-preorder, multiplier-profile iff, minimal ideal $K(M)$):**
   - Exhaustive check of Theorem 1(a–c) over all $3 \times 36 \times 36 = 3{,}888$ triples $(S, u_1, u_2)$ in $M_3 \wr \mathcal{T}_2$ (non-left-cancellative $M_3 = \{0, 1, a : a^2 = 0\}$), including right-congruence, universal prepend monotonicity, same-transformation/different-congruence witness, and identity-state strict-coarsening witness.
   - Minimal 2-state witness refuting left-congruence of $\equiv_{u, Q}$.
   - Exhaustive check of Green's $\mathcal{L}$-preorder on all $27 \times 27 = 729$ transformation pairs in $\mathcal{T}_3$.
   - Exhaustive check of $K(M) = \{f \in M : |\operatorname{im}(f)| = r_{\min}(M)\}$ on all 351 two-generator submonoids of $\mathcal{T}_3$ and 98 sampled two-generator submonoids of $\mathcal{T}_4$ ($|M| \le 120$).
2. **Suite 2 ($\operatorname{Reach}_{\mathcal{T}}(S)$ prepend closure):**
   - 3-state witness of $R_U(S) = \{0\} \subsetneq R_U^{\mathrm{pre}}(S) = \{0, 1\} \subsetneq R_U(Q) = \{0, 1, 2\}$ across all $P \in \{a, b\}^{\le 5}$.
   - 2-state $M_3$ witness of strict $\equiv_{U, \operatorname{Reach}(S)} \subsetneq \equiv_{U, S}^{\mathrm{pre}}$ across all $P \in \{a, b\}^{\le 6}$.
3. **Suite 3 (Prefix-vs-suffix output-sharing duality & concatenation refinement):**
   - Dual Witness I ($r = 1, o = n$) and Dual Witness II ($o = 1, r = n$) for $n \in \{2, 3, 4, 5\}$.
   - 3-state witness of $(=) \subsetneq (\equiv_A^{\mathrm{out}} \cap \delta_A^{-1}(\equiv_B^{\mathrm{out}})) \subsetneq \equiv_{AB}^{\mathrm{out}}$ (class counts $3 > 2 > 1$).
4. **Suite 4 (Flat 2-lookup actions & state-partitioned one-scan LIFO emitter):**
   - 600 randomised nested binary + $k$-ary phase-rule DAGs (max depth 12) over 4 transducers (`DualI(3)`, `DualII(3)`, `EscapeCounter4` with zero-length outputs, `Identity1`), totalling 1,650 emission runs in both `raw_state` and `output_class` modes.
   - Checks exact 2-lookup actions on every handle and state, exact $C = s + 1 - F - A$ at every expansion step, 0 uninitialised reads during LIFO replay, 100% byte-for-byte agreement with naive expansion, and controlled state-splitting copy deltas $\Delta C = (m - 1)(d - 1)$ for $d \in \{0, 1, 2\}$.
5. **Suite 5 (Four-level equivalence hierarchy & right-end induction separation):**
   - Minimal witnesses for every strict word-level boundary.
   - Exact right-end induction verification on $W_m = \texttt{a}(\texttt{bc})^m$, $T_m = \texttt{a} W_m W_m \texttt{a}$ for $m = 1, \dots, 8$ (including the 17-byte `0212-chatgpt.md` witness), plus exhaustive search over primitive binary cyclic words up to length 10 yielding the minimal length-4 witness $T = \texttt{aabb}$.
