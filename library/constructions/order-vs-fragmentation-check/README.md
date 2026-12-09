# Standalone order-versus-fragmentation verification checker

- **id:** `order-vs-fragmentation-check`
- **kind:** `construction`
- **notation:** Standard Python 3 (`checker.py`); zero external dependencies.
- **standing:** checked (all 5 suites pass with 0 failures on Python 3.12).
- **statement:** Executable reference checker independently verifying the prefix-trie and bucket boundary formulas, the general and $L$-threshold two-tag exponential fragmentation theorem (including exhaustive per-trie-node enumeration and cyclic-text BWT/LF floors), the universal convexity acyclicity criterion and $4|Q|^3$ equal-length 3-tape test across all 5,896 two- and three-state binary DFAs, the $L$-threshold exit-selector update monoid $U_2 \cong T_2$ and odd-$L$ parity obstruction across 88,488 broken ternary words, and the `#abac#abba#abbc` locality counterexample.
- **hypotheses:** Python 3.9+ standard library.
- **sources:** Independent implementation verifying [`ordered-family-fragmentation`](../../structures/ordered-family-fragmentation.md), [`order-vs-fragmentation-two-tag-lower-bound`](../../laws/order-vs-fragmentation-two-tag-lower-bound.md), [`convex-evaluation-acyclicity-criterion`](../../laws/convex-evaluation-acyclicity-criterion.md), and [`rle1-exit-selectors-and-locality-counterexample`](../../derivations/rle1-exit-selectors-and-locality-counterexample.md).
- **dependencies:** all four records listed above.

## Running the checker

```bash
python3 library/constructions/order-vs-fragmentation-check/checker.py
```

## Verification coverage

1. **Prefix-trie boundary formula:** 500 random equal-length and non-prefix-free families across standard lex and random per-trie-node child orders.
2. **Two-tag exponential fragmentation theorem:**
   - 2-state binary last-letter DFA ($k \in \{1, 2, 3\}$): all depth-dependent and all per-trie-node orders.
   - $\mathcal{T}_{L, w}$ $Z$-family for $L \in \{2, 3, 4\}$, $k \in \{1, \dots, 6\}$, $t \in \{1, M, M+1\}$: $Q = 2$, identical $(L+1)$-case length vectors, $G = 2^{k+1}$ across all depth-dependent orders, **98,712** exhaustive per-trie-node orders confirming exact bounds $2^k + 1 \le G \le 2^{k+1}$, explicit alternating witnesses attaining $2^k + 1$ through $k = 6$, and **12** cyclic-text BWT/LF floors ($L = 4, k = 1..4, t \in \{1, 5, 6\}$).
3. **Universal convexity acyclicity criterion & equal-length 3-tape test:** exhaustive check over all **5,896** complete binary 2-coloured DFAs ($n = 2$: 64; $n = 3$: 5,832) with **0 disagreements** between $\mathcal{D}_\varphi$ acyclicity and direct 3-word lex-interleaving search (2,740 universally convex; 3,040 equal-length convex; 300 strictly equal-length-only), plus Boolean OR and length parity.
4. **$L$-threshold exit-selector monoid $U_2 \cong T_2$ & tightness witnesses:** **88,488** broken ternary words (length $2..9$) across $L \in \{2, 3, 4\}$, full multiplication table of $U_2$, 4-witness tightness sets for $L = 2, 3, 4$, and exhaustive check of the odd-$L$ fixed-input-length parity obstruction across 65 $(|w|, h, t)$ classes for $L = 3$.
5. **Locality counterexample (`#abac#abba#abbc`) & bucket formula:** exact BWT (`ccab###bbaaabba`), 4th LF floor (`abac, abba, abbc`), 5-case $\mathcal{T}_{4,w}$ evaluations under both abstract and ASCII weights ($Q = 2, G = 3, \Gamma = 1.5$), depth-dependent permutation reducing $G$ to $2$, and 50 multi-bucket permutation checks.
