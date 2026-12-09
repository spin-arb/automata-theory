# Construction: Exact checker for the threshold-$r$ run-length summary monoid family

- **id:** `rle-summary-monoid-check`
- **kind:** `construction`
- **notation:** Threshold $r \ge 2$, cycle length $L = r + 1$, finite alphabet $A$ with $|A| = q \ge 2$, symbol weights $w : A \to \mathbb{Z}_{\ge 0}$; monoids $M_r^{\text{tag}}(A)$, $M_r^{\text{wtag}}(A)$, $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$, $M_r^{\text{wtag-len}}(A)$, $T(\mathcal{A}_{\text{len}}^{(r)}(A))$; Rees matrix semigroup $\mathcal{M}^0(C_2; I, \Lambda; P)$; idempotent-generated submonoid $\langle E(M) \rangle$; selector monoid $T_2^{\text{sel}}$.
- **standing:** `computational-evidence` (exhaustive bounded verification over $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$, plus $D_2$ idempotent generation for $r = 5$, and all broken words of lengths $2 \le |w| \le 7$ over $q = 3$; supports independently proved general theorems in the linked records).
- **statement:** `check.py` is a self-contained Python 3 standard-library checker that builds all five canonical finite monoids by generator closure, computes their complete multiplication-table Green's decompositions and diamond surjections, verifies the Rees matrix isomorphism for $D_2^0$ and the idempotent-generation parity dichotomy across all pairs, tests the exact $m \equiv 0 \pmod L$ weighted congruence and all seven-representation separation witnesses, and exhaustively checks the closed-form three-action prepend-cascade law and two-bit selector tightness witnesses.
- **hypotheses:** Python 3.10 or newer, standard library only.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/selector_and_alternation_check.py`)
  - Newer journal reference reconciled independently: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md` (14:01Z, 14:28Z, 14:43Z) and `rle1_prepend_cascade_check.py`
- **dependencies:**
  - `library/structures/run-length-summary-monoid.md`
  - `library/laws/rle-summary-monoid-greens-structure.md`
  - `library/derivations/rle-syntactic-transition-transducer-comparison.md`

---

## Reproducing the report

From the repository root:

```bash
python3 library/constructions/rle-summary-monoid-check/check.py | diff -u library/constructions/rle-summary-monoid-check/report.txt -
```

Runtime is about 23 CPU seconds on standard hardware; exit status 0 confirms byte-identical reproduction of `report.txt`.

## Checks verified

1. **Check 1 (Five-monoid generator closure and exact cardinalities):** Generates $M_r^{\text{tag}}$, $M_r^{\text{wtag}}$, $T(\mathcal{A}_{\text{byte}}^{(r)})$, $M_r^{\text{wtag-len}}$, and $T(\mathcal{A}_{\text{len}}^{(r)})$ from the $q$ single-letter generators for $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ and asserts equality with the closed-form quadratic formulas in $q$.
2. **Check 2 (Full Green's decomposition and diamond surjections):** Computes $\mathcal{J}$, $\mathcal{D}$, $\mathcal{R}$, $\mathcal{L}$, $\mathcal{H}$, group $\mathcal{H}$-cells, total idempotents, and regularity directly from each multiplication table, and verifies all five surjections in the commutative diamond on every ordered pair of elements.
3. **Check 3 (Rees matrix isomorphism for $D_2^0$):** Exhaustively checks $D_2^0 \cong \mathcal{M}^0(C_2; I, \Lambda; P)$ with $P_{\lambda, i} = \mathbf{1}[v_\lambda \in E(i)] - \mathbf{1}[u_\lambda \in E(i)]$ on all $D_2 \times D_2$ pairs for both byte-exit and length-exit variants across $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ (476,316 ordered pairs in total).
4. **Check 4 (Idempotent-generation parity dichotomy):** Generates $\langle E(M) \rangle$ directly for all five monoids over $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ and $\langle E(D_2) \rangle \cap D_2$ over $(r, q) \in \{2, 3, 4, 5\} \times \{2, 3\}$, verifying aperiodicity ($\mathbf{EA}$ membership) and half-size ratio $1/2$ if and only if $r$ is odd ($L$ even).
5. **Check 5 ($m \equiv 0 \pmod L$ weighted congruence and separation witnesses):** Verifies $0^L 1^L 0 \equiv_{\text{byte+len}} 1^L 0^{L+1}$ on every entering state and 225 bounded contexts for $r \in \{2, 3, 4\}$, plus explicit witnesses separating all seven representations and the $w(a) = 1$ unit-weight edge case.
6. **Check 6 (Closed-form prepend-cascade law and selector tightness):** Exhaustively tests the three-action affine prepend-cascade formula (`keep`, `swap`, `copyA`) on all 29,322 `(letter, broken word)` transitions of lengths $2 \le |w| \le 7$ ($q = 3$, weights $\{0, 1, 5\}$) across $r \in \{2, 3, 4\}$, verifies $T_2^{\text{sel}} \cong \mathbb{Z}_2 \cup \{\kappa_0, \kappa_1\}$, confirms the four 22-symbol $r = 4$ seed witnesses, and extracts minimal-length (max length 8) four-witnesses for $r = 2$.
