# Reference verifier for threshold run-length summary monoids and congruences

- **id:** `rle1-summary-monoid-checker`
- **kind:** `realisation`
- **notation:** Python 3 standard-library verifier for $R_{q,L}$, $T_{q,L}$, $M^{\mathrm{state}}_{q,L}$, $M^{\mathrm{len}}_{q,L}$, $\widehat{M}_{q,L}$, $E_{q,L}$, and the congruence hierarchy of `threshold-rle-summary-monoid`, `rle1-summary-monoid-greens-relations`, and `rle1-syntactic-congruence-vs-transition-monoid`.
- **standing:** `computational-evidence` (reproducible with Python 3 standard library only, 0 failures across all assertions).
- **statement:** The standalone script `research/monoids-and-congruences/rle1-summary-monoid-and-congruences/check_rle1_monoid.py` constructs $T_{q,L}$, $M^{\mathrm{state}}_{q,L}$, and $M^{\mathrm{len}}_{q,L}$ from first principles by breadth-first search over $A^*$, computes their complete Green's decompositions ($\mathcal{R}, \mathcal{L}, \mathcal{H}, \mathcal{D} = \mathcal{J}$, idempotents, cyclic maximal subgroup orders, and height-4 $\mathcal{J}$-poset) directly from the generated multiplication tables, checks the quotient surjections $T_{q,L} \twoheadrightarrow M^{\mathrm{state}}_{q,L} \twoheadrightarrow M^{\mathrm{len}}_{q,L}$, checks the 4-element selector monoid $T_2$, verifies minimality of $Q^{\mathrm{len}}_{q,L}$ as a DFA for $V_{q,L}$, checks every general-$(q, L)$ separation witness in the congruence lattice, reproduces the bounded-horizon seed counts from `mibz2-rle1-pilot` and `mibz2-cut-cocycle`, and exhaustively verifies the canonical-form kernel $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$.
- **hypotheses:** Python 3.10 or newer, standard library only.
- **sources:**
  - `research/monoids-and-congruences/rle1-summary-monoid-and-congruences/check_rle1_monoid.py` (this repository).
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`).
  - `mibz2-cut-cocycle` (`lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`).
- **dependencies:** `threshold-rle-summary-monoid`, `rle1-summary-monoid-greens-relations`, `rle1-syntactic-congruence-vs-transition-monoid`.

---

## Scope of checks and observed output

Run:

```sh
python3 research/monoids-and-congruences/rle1-summary-monoid-and-congruences/check_rle1_monoid.py
```

Observed runtime: ~10 s on CPU (Python 3.12, standard library only), 0 failures:

1. **Full BFS + full $O(|M|^2)$ Green's decomposition + quotient surjections + $T_2$ selector monoid + validity-DFA minimality + all 9 congruence-separation witness families** across all 9 parameter pairs $(q, L) \in \{2, 3, 4\}^2$:
   - `(2, 2)`: $|T|=109$ (diam $11$), $|M^{\mathrm{state}}|=72$ (diam $10$), $|M^{\mathrm{len}}|=61$ (diam $9$).
   - `(2, 3)`: $|T|=193$ (diam $15$), $|M^{\mathrm{state}}|=128$ (diam $14$), $|M^{\mathrm{len}}|=113$ (diam $13$).
   - `(2, 4)`: $|T|=301$ (diam $19$), $|M^{\mathrm{state}}|=200$ (diam $18$), $|M^{\mathrm{len}}|=181$ (diam $17$).
   - `(3, 2)`: $|T|=235$ (diam $9$), $|M^{\mathrm{state}}|=143$ (diam $8$), $|M^{\mathrm{len}}|=113$ (diam $8$).
   - `(3, 3)`: $|T|=421$ (diam $12$), $|M^{\mathrm{state}}|=263$ (diam $11$), $|M^{\mathrm{len}}|=221$ (diam $11$).
   - `(3, 4)`: $|T|=661$ (diam $15$), $|M^{\mathrm{state}}|=419$ (diam $14$), $|M^{\mathrm{len}}|=365$ (diam $14$).
   - `(4, 2)`: $|T|=409$ (diam $9$), $|M^{\mathrm{state}}|=238$ (diam $8$), $|M^{\mathrm{len}}|=181$ (diam $8$).
   - `(4, 3)`: $|T|=737$ (diam $12$), $|M^{\mathrm{state}}|=446$ (diam $11$), $|M^{\mathrm{len}}|=365$ (diam $11$).
   - `(4, 4)`: $|T|=1{,}161$ (diam $15$), $|M^{\mathrm{state}}|=718$ (diam $14$), $|M^{\mathrm{len}}|=613$ (diam $14$).
2. **Exact seed-horizon reconciliation:**
   - $(q=2, L=4, |w| \le 12)$: $154 / 200$ state maps and $228 / 290$ break tags.
   - $(q=3, L=4, |w| \le 8)$: $215 / 419$ state maps and $354 / 645$ break tags.
3. **Exhaustive kernel verification for $\widehat{M}_{q,L} \twoheadrightarrow E_{q,L}$** (Step-Shift, $r=0$ head-forgetting, and unit-byte constancy):
   - $2{,}046$ words each for $(2, 2)$, $(2, 3)$, $(2, 4)$ ($|w| \le 10$) and $3{,}279$ words each for $(3, 2)$, $(3, 3)$ ($|w| \le 7$), totaling $12{,}696$ words, $0$ mismatches.
