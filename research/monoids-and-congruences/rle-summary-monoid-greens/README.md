# Investigation: Green's-relation structure, Rees decomposition, and algebraic comparison of the threshold-$r$ run-length summary monoid

- **Investigation ID:** `monoids-and-congruences--rle-summary-monoid-greens`
- **Programme:** `monoids-and-congruences`
- **Mechanisms:**
  - `rle1:greens-structure-and-rees-decomposition`
  - `rle1:syntactic-vs-transition-vs-transducer-comparison`
- **Base commit:** `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (`origin/master`)
- **Library paths:**
  - `library/structures/run-length-summary-monoid.md`
  - `library/laws/rle-summary-monoid-greens-structure.md`
  - `library/derivations/rle-syntactic-transition-transducer-comparison.md`
  - `library/constructions/rle-summary-monoid-check/`

---

## Frozen protocol (established before running the formal checker)

### 1. Bounded question

Turn the founding RLE1 summary-monoid and syntactic-versus-transition-versus-transducer leads (`docs/REMIT.md` Questions 3–4; `docs/campaigns/2026-12-08.md` lines 11–15, 27–28, 38) into standalone, reusable automata-theory records usable without bzip2 knowledge, reconciled against newer `lmmx/mibz2` journal results through commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (specifically the 14:01Z, 14:28Z, and 14:43Z entries of `docs/journal/2026-12-08-routing-and-spelling/README.md`):

1. **Five-monoid structure and complete Green's-relation picture (general threshold $r \ge 2$, cycle length $L = r + 1$, alphabet size $q = |A| \ge 2$, specialising to RLE1 at $r = 4, L = 5$):**
   Prove and exhaustively check the exact cardinalities, $\mathcal{J} = \mathcal{D} / \mathcal{R} / \mathcal{L} / \mathcal{H}$ egg-box decompositions, idempotent counts, regularity, maximal subgroups, and canonical surjection diamond relating:
   - the literal normal-form tag monoid $M_r^{\text{tag}}(A)$,
   - the minimal byte-state weighted-tag monoid $M_r^{\text{wtag}}(A)$ obtained by collapsing the unobservable head letter $b$ at $m \equiv 0 \pmod L$,
   - the byte-state transition monoid $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$,
   - the minimal length-state weighted-tag monoid $M_r^{\text{wtag-len}}(A)$,
   - the length-state transition monoid $T(\mathcal{A}_{\text{len}}^{(r)}(A))$.
2. **Exact Rees matrix isomorphism and idempotent-generation parity dichotomy:**
   Establish the isomorphism $D_2^0 \cong \mathcal{M}^0(C_2; I, \Lambda; P)$ with the coboundary sandwich matrix $P_{\lambda, i} = \mathbf{1}[v_\lambda \in E(i)] - \mathbf{1}[u_\lambda \in E(i)] \in \{-1, 0, +1\}$, prove the exact group $\mathcal{H}$-cell counts in $D_2$ for all five monoids, and establish the parity theorem: $\langle E(M) \rangle$ is aperiodic (membership in $\mathbf{EA}$, with $|\langle E(D_2)\rangle \cap D_2| = |D_2|/2$) if and only if $r$ is odd ($L$ even), whereas for even $r$ ($L$ odd, including RLE1 $r = 4$) $D_2$ is idempotent-generated and $M \notin \mathbf{EA}$.
3. **Closed-form prepend-cascade law and Rees-coordinate factorisation:**
   Prove and check the exact closed-form three-action affine prepend-cascade law (`keep`, `swap`, `copyA`) on broken words $(i, A, B; N, D)$ for general $r \ge 2$ and arbitrary weight functions $w : A \to \mathbb{Z}_{\ge 0}$, reconciling the four-form linear convention observed in `lmmx/mibz2` 14:43Z (`rle1_prepend_cascade_check.py`).
4. **Comparison of minimal sequential transducer, transition monoid, finite-tag monoids, and syntactic congruence:**
   Separate all representations on the same worked example with explicit smallest witnesses, including the universal weighted-congruence identity $a^L b^L a \equiv_{\text{byte+len}} b^L a^{L+1}$ separating $M_r^{\text{tag}}$ from $M_r^{\text{wtag}}$, and independent verification of the two-bit exit-selector update monoid $T_2^{\text{sel}} \cong \mathbb{Z}_2 \cup \{\kappa_0, \kappa_1\}$ and tightness witnesses.

### 2. Source pins

Pinned seed sources in `sources/registry.tsv`:
- `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
- `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
- `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
- `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/`, 13:45Z and `selector_and_alternation_check.py`)

Newer `lmmx/mibz2` journal material consulted for reconciliation (not copied; all claims re-derived and independently checked):
- `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md` (entries 14:01Z, 14:28Z, 14:43Z) and `rle1_prepend_cascade_check.py`.

### 3. Frozen completeness and accuracy rule

1. Every algebraic law must be stated and proved for general threshold $r \ge 2$ ($L = r + 1$) and alphabet size $q \ge 2$ without relying on bzip2-specific terminology, with $r = 4, L = 5$ highlighted as the founding pilot specialisation.
2. `library/constructions/rle-summary-monoid-check/check.py` (Python standard library only, deterministic) must generate `report.txt` byte-for-byte identically and pass six checks with zero discrepancies:
   - **Check 1:** Generator closure and exact closed-form cardinalities for all five monoids over $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$.
   - **Check 2:** Full multiplication-table Green's-relation computation ($\mathcal{J} = \mathcal{D}, \mathcal{R}, \mathcal{L}, \mathcal{H}$, group $\mathcal{H}$-cells, idempotents, regularity) and verification of all five canonical diamond surjections as exact monoid homomorphisms over $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$.
   - **Check 3:** Exhaustive verification of the Rees matrix isomorphism $D_2^0 \cong \mathcal{M}^0(C_2; I, \Lambda; P)$ over all ordered pairs in $D_2 \times D_2$ for $M_r^{\text{wtag}}$ and $M_r^{\text{wtag-len}}$ across $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$.
   - **Check 4:** Direct computation of $\langle E(M) \rangle$ and $\langle E(D_2) \rangle \cap D_2$ verifying the parity dichotomy ($\langle E(M) \rangle$ aperiodic iff $r$ is odd) across $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ (and $D_2$ for $r = 5$).
   - **Check 5:** Exhaustive verification over all entering states and bounded contexts of the $m \equiv 0 \pmod L$ weighted congruence identity $a^L b^L a \equiv_{\text{byte+len}} b^L a^{L+1}$, the unit-weight edge case $w(a) = 1$, and all explicit separation witnesses across the 7-object hierarchy.
   - **Check 6:** Exhaustive verification of the closed-form three-action affine prepend-cascade law on all broken words of lengths $2 \le |w| \le 7$ ($q = 3$, weights including $0, 1, 5$) for $r \in \{2, 3, 4\}$, plus independent verification of the two-bit exit-selector update monoid $T_2^{\text{sel}}$ and four tightness witnesses.
3. Every assertion in `library/` records carries explicit epistemic standing (`independently-proved`, `computational-evidence`, `source-stated`, etc.) and exact source locators.

### 4. Finite budget

One bounded working session; checker runtime under 60 CPU seconds on standard hardware; Python 3 standard library only; no modifications outside declared owned paths plus one append-only delta.

---

## Investigation results (all six frozen checks passed)

All six frozen obligations were proved for general $r \ge 2$ ($L = r + 1$), $q \ge 2$, and arbitrary weights $w : A \to \mathbb{Z}_{\ge 0}$, and verified with zero discrepancies by `library/constructions/rle-summary-monoid-check/check.py` (runtime 22.6 s; byte-identical reproduction of `report.txt` verified via `diff -u`).

### Summary of established findings

1. **Five-monoid commutative surjection diamond (`library/structures/run-length-summary-monoid.md`):**
   - $M_r^{\text{tag}}(A)$: $L(2L+r)q^2 + 2Lq + 1$ ($70q^2 + 10q + 1$ at $r = 4$; $4{,}590{,}081$ at $q = 256$).
   - $M_r^{\text{wtag}}(A)$ (collapsing unobservable head symbol $b$ at $m \equiv 0 \pmod L$): $(2rL+r^2)q^2 + (3L+2r)q + 2$ ($56q^2 + 23q + 2$ at $r = 4$; $3{,}675{,}906$ at $q = 256$, removing $914{,}175$ redundant byte tags with zero loss for the weighted summary).
   - $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$: $2rLq^2 + (3L+r)q + 2$ ($40q^2 + 19q + 2$ at $r = 4$).
   - $M_r^{\text{wtag-len}}(A)$: $(3r^2-r)q^2 + 8rq + 5$ ($44q^2 + 32q + 5$ at $r = 4$).
   - $T(\mathcal{A}_{\text{len}}^{(r)}(A))$: $2r^2q^2 + 6rq + 5$ ($32q^2 + 24q + 5$ at $r = 4$).
2. **Complete Green's-relation picture and Rees matrix isomorphism (`library/laws/rle-summary-monoid-greens-structure.md`):**
   - Every monoid in the diamond is regular with $\mathcal{J} = \mathcal{D}$ and $q + 3$ $\mathcal{D}$-classes ($D_\varepsilon > \{D_{\text{run}}(a) \cong C_L\}_{a \in A} > D_2 > K$).
   - $D_2^0 \cong \mathcal{M}^0(C_2; I, \Lambda; P)$ with the signed coboundary sandwich matrix $P_{\lambda, i} = \mathbf{1}[v_\lambda \in E(i)] - \mathbf{1}[u_\lambda \in E(i)] \in \{-1, 0, +1\}$, yielding exact group $\mathcal{H}$-cell counts $4q^2 + 2(r-1)q$ ($M_r^{\text{tag}}$), $2q^2 + 2rq$ ($M_r^{\text{wtag}}, T_{\text{byte}}$), and $q^2 + 2rq + 1$ ($M_r^{\text{wtag-len}}, T_{\text{len}}$). Exhaustively verified on 476,316 pairs in $D_2 \times D_2$.
3. **Idempotent-generation parity dichotomy (`library/laws/rle-summary-monoid-greens-structure.md`):**
   - $\langle E(M) \rangle$ is aperiodic ($M \in \mathbf{EA}$, with $P$ balanced and $|\langle E(D_2)\rangle \cap D_2| = |D_2|/2$) **if and only if $r$ is odd** ($L$ even, state bouquet $G_r(A)$ bipartite).
   - For even $r$ ($L$ odd, including RLE1 $r = 4$), $P$ has holonomy $-1$ around every $L$-cycle, $D_2$ is idempotent-generated, and $M \notin \mathbf{EA}$.
4. **Closed-form three-action prepend-cascade law (`library/laws/rle-summary-monoid-greens-structure.md`):**
   - Proved in minimal normal-form coordinates $(i, A, B; N, D)$ for all $r \ge 2$ and arbitrary $w$, with exactly three affine actions (`keep` $(0, 1)$, `swap` $(+1, -1)$, `copyA` $(0, 0)$). Reconciled with `lmmx/mibz2` 14:43Z (`rle1_prepend_cascade_check.py`), showing the fourth linear form $(-1, -1)$ arose from indexing $N$ by idle rather than ordinary track.
5. **Syntactic vs transition vs transducer comparison (`library/derivations/rle-syntactic-transition-transducer-comparison.md`):**
   - Proved $A^*/{\equiv_{E_{\text{byte}}}} \cong T(\mathcal{A}_{\text{byte}}^{(r)})$, $A^*/{\equiv_{E_{\text{len}}}} \cong T(\mathcal{A}_{\text{len}}^{(r)})$, and $A^*/{\equiv_{L_{\text{out}}}} \cong W_r^{\text{len}}(A, w)$ (infinite).
   - Proved the universal binary identity $a^L b^L a \equiv_{\text{byte+len}} b^L a^{L+1}$ separating $M_r^{\text{tag}}$ from $M_r^{\text{wtag}}$ and $\equiv_R$ from $\equiv_{E_{\text{byte+len}}}$ for every $r \ge 2$ and every $w$.
   - Established the $w(a) = 1$ edge case (extra collapse only on the slice $A = B, D = 0$) and independently verified $T_2^{\text{sel}} \cong \mathbb{Z}_2 \cup \{\kappa_0, \kappa_1\}$ with both the $r = 4$ 22-symbol seed witnesses and minimal length-8 witnesses at $r = 2$.
