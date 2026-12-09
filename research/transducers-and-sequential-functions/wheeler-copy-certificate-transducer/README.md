# Investigation: Wheeler Copy-Certificate Transducer (`transducers-and-sequential-functions--wheeler-copy-certificate-transducer`)

## Frozen Plan (written before substantive computation)

- **Claim ID:** `transducers-and-sequential-functions--wheeler-copy-certificate-transducer`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `wheeler-copy-cert:exact-transducer-equivalence-hierarchy-and-past-obstruction`
  - `wheeler-copy-cert:prefix-class-vs-k-local-sweep-acquisition-and-seam-laws`
- **Owned library paths:**
  - `library/constructions/wheeler-copy-certificate-transducer.md`
  - `library/derivations/rle1-output-certificate-hierarchy.md`
  - `library/realisations/wheeler_copy_cert_check.py`

### Bounded Question

For a primitive cyclic word $T \in A^n$ with explicit primary seam at physical position $0$, fixed copy length $L \in \{1,\dots,n-1\}$, and a sparse set of writer marks $M \subseteq \{0,\dots,n-1\}$:

1. **Encoded-byte copy discovery via Wheeler prefix classes:** When does a Wheeler length-$L$ prefix class $I_L(w)$ plus sparse orbit-position information produce one earlier usable encoded-byte source $q < p$ (overlap-allowing) or $q \le p - L$ (ordinary) even when $q$ and $p$ have incompatible grammar boundaries? Specifically:
   - Formalise the primary-seam splitting law ($I_L^{\mathrm{lin}}$ vs $I_L^{\mathrm{wrap}}$) and automatic seam safety of $q_{\min}(I_L(w))$.
   - Characterise exact sparse-mark completeness ($M_{\min}(L)$), prove minimal witnesses showing that prefix class plus BWT run-end and primary positions alone fail (both empty-intersection and branching-class interior-minimum obstructions), and identify the exact missing aggregate $q_{\min}(I_L(w))$.
   - Compare acquisition of length-$L$ prefix classes + $q_{\min}(I_L(w))$ (via low-end clipped terminal residuals $\min(L, Y_e)$ and the resettable tropical monoid over $\Phi^{-1}$ Rauzy induction, without full SA/LCP, suffix indices, or chart overlays) against the 22:25/00:29 run-boundary $k$-local neighbour sweep.
2. **Transducer output-byte copy certificate (worked on bzip2 RLE1):** Beyond encoded-byte prefix equality $T[q..q+L) = T[p..p+L) = w$, what exact extra finite-state RLE1 information does an **output-byte** copy certificate require?
   - Determine the exact containment and incomparability lattice among all eight natural certificate predicates ($E_0$ encoded, $E_1$ BWT letter, $E_2$ count-flag + prev byte, $E_3$ output length, $E_4$ exact output bytes, $E_5$ per-step outputs, $E_6$ composable output + exit state, $E_7$ equal entering state), with canonical bzip2 RLE1 witnesses for every strict separation and incomparability.
   - Prove the exact literal-phase collapse formula on $I_L(w)$ ($1 + \min(3, \min(k_0, L-1)) \le 4$ literal classes, independent of alphabet size $\sigma$), the unbounded-past Wheeler-coherence obstruction on canonical bzip2 blocks (`255^{5k}`), and the exact sufficiency and sharpness of marking the $\zeta$ count bytes plus 3 preceding bytes.

### Source Pins

- `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, lines 52–55 / `#post-9`, citing Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
- `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py`)
- `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-chatgpt.md`, `0029-claude.md`)
- `sources/registry.tsv` seeds: `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`), `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`), `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`).

### Finite Effort Budget and Stop Test

- **Budget:** Single bounded session; all verification runs in standard-library Python 3 under 10 seconds total.
- **Frozen completeness and accuracy rule:**
  1. Every positive theorem has a complete mathematical proof AND an executable verification suite checking exhaustive small domains (all primitive binary words $n \le 10$ or $11$, ternary $n \le 6$, and RLE1 entering-state spaces for $\sigma \in \{2,3,4\}$) with **zero mismatches**.
  2. Every claimed obstruction, strict containment, or incomparability has an explicit small witness verified by the checker (and for RLE1, verified to be a **canonical** bzip2 RLE1 encoding).
  3. No full SA/LCP assumption, suffix index, or chart overlay is used in the constructive acquisition; any extra assumption or cost is accounted explicitly in the comparison ledger.
  4. `python3 frontier/tools/frontier.py check` passes with 0 errors and 0 warnings before PR integration.

---

## Execution Log & Verified Results

Command run: `python3 library/realisations/wheeler_copy_cert_check.py` (standard library Python 3, 4.68 s, exit 0).

1. **Suite S1 (`Primary-seam & q_min safety`):** Verified Theorem 1 on **54,092** primitive `(word, L)` pairs (**299,098** linear targets; binary $n \le 11$, ternary $n \le 7$, all $1 \le L < n$) with 0 mismatches. Verified minimal seam-wrapping false-class witness `aaba` ($n = 4, L = 2$, $p = 3 > n - L$) and cross-grammar-boundary witness `abacabaabac` ($n = 11, L = 4$, grammar cuts $\{0, 2, 7, 11\}$).
2. **Suite S2 (`Sparse writer-mark completeness & run-end obstructions`):** Verified Theorem 2 (unique minimal overlap-complete set $M_{\min}(L)$ and ordinary-mode sufficiency) on **5,934** binary instances. Exhaustively proved no binary witness exists for $n \le 6$, and verified both exact-shortest $n = 7, L = 2$ witnesses:
   - Obstruction A (empty run-end + primary intersection): `0001001` ($I_2(\mathtt{01}) = [3, 4]$, $\mathrm{BWT} = \mathtt{1100000}$).
   - Obstruction B (branching class, all run-end + primary marks $\ge p$): `0101101` ($I_2(\mathtt{10}) = [3, 4, 5]$, $\mathrm{BWT} = \mathtt{1111000}$, marks $\{4, 6\}$, target $p = 4$, interior source $q_{\min} = 1$).
3. **Suite S3 (`Low-end clipped Y_L, tropical Phi^-1 Rauzy oracle & k-local separation`):** Verified exact $Y_L$ reconstruction from low-end clipped terminal residuals $\min(L, Y_e)$ and exact $(\mathrm{ISA}[p], C_L(p), q_{\min}(C_L(p)))$ recovery via the 4-integer resettable tropical monoid on **23,530** primitive `(word, L)` pairs (binary $n \le 10$, ternary $n \le 6$, 0 mismatches). Verified single-word 7-bit high-end clipping obstruction `0010001` at $L = 2$. Verified ternary canonical-RLE1-safe separation family $F_{k, L, m}$ at $(k, L, m) \in \{(1, 4, 16), (2, 4, 20), (4, 8, 32), (8, 8, 32)\}$: 0 $k$-local hits vs $m - L + 1$ Wheeler prefix-class hits in every case.
4. **Suite S4 (`8-level RLE1 output-byte certificate lattice`):** Verified all universal inclusions across **98,260** state-word pairs ($\sigma = 4, L \le 4$) and verified all 9 canonical bzip2 RLE1 separation & incomparability witnesses (including the binary 13-byte canonical block `[1,1,1,1,0,0,1,0,0,0,0,0,1]` witnessing both $E_6 \setminus E_5$ at $L = 3$ and $E_4 \setminus (E_5 \cup E_6)$ at $L = 2$).
5. **Suite S5 (`Exact Mod-5 Literal-Phase Collapse`):** Initial hypothesis predicted up to 4 literal-phase decoded output classes; exhaustive check refuted 4 and revealed the exact universal ceiling **3** governed by $k_0 \bmod 5$. Verified the exact mod-5 theorem across **829** exhaustive words ($\sigma \in \{2,3,4\}$) and **720** longer words ($k_0 \le 15$): sharp non-unary ceilings `{0: 1, 1: 2, 2: 3, 3: 3, 4: 2}`, sharp unary ceilings `{0: 1, 1: 1, 2: 2, 3: 2, 4: 2}` (composable equivalence reaches 4 iff $w$ is unary), and 612 count-to-literal accidental collisions.
6. **Suite S6 (`Unbounded-past obstruction & Z_cnt + 3-byte law`):** Verified canonical bzip2 `255^{5k}` unbounded-past obstruction at left-context depths $d \in \{5, 10, 25, 50, 100\}$. Verified exact $Z_{\mathrm{cnt}} + 3$-byte entering-state reconstruction on **149,024** positions across **5,004** canonical RLE1 blocks (0 mismatches) and verified 3-byte sharpness on the 11-byte canonical block `[0, 1, 1, 1, 2, 0, 1, 1, 1, 1, 2]`.
