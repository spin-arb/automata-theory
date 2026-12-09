# Shared-prefix weighted transducer actions: minimal child payloads, prepend survival, nesting, and decoder-vs-construction separation

- **Investigation:** `composition-and-summaries--shared-prefix-transducer-actions`
- **Programme:** `composition-and-summaries`
- **Mechanisms:** `shared-prefix-weighted-transducer-payload`, `decoder-vs-construction-equivalence`
- **Base:** `origin/master` `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`

---

## Frozen protocol (written before running any checks)

### 1. Bounded question

Consider a deterministic weighted sequential transducer $\mathcal{T} = (Q, \Sigma, \delta, \lambda)$ with weights in a monoid $(M, \cdot, 1)$ (specialising to additive output length $(\mathbb{Z}_{\ge 0}, +, 0)$, free output monoid $\Gamma^*$, affine CRC monoids, and non-left-cancellative monoids such as Boolean OR $(\{0,1\}, \lor, 0)$). A shared-prefix family (such as a same-winner phase in right-end induction) consists of one shared prefix $U \in \Sigma^*$ concatenated with $k$ suffixes $V_1, \dots, V_k \in \Sigma^*$, yielding $k$ composite actions $\Phi(U \cdot V_i)|_E : E \to Q \times M$ on a set of allowed entering states $E \subseteq Q$.

If the action of $U$ is stored once in a shared header $H(U)$, this investigation settles five questions:

1. **Exact minimal child payload:** What is the smallest canonical payload $\pi_i$ each child $i$ requires to reconstruct $\Phi(U \cdot V_i)|_E$ (exact exit state and weight / output length for every $q \in E$), both for general monoids $M$ and for left-cancellative monoids? How does the universal bound $|R_E(U)| = |\delta(E, U)|$ compare with transducer-specific realisable-image compression (specifically for bzip2 RLE1)?
2. **Reachable-exit dependence and prepend survival:** Which payload reductions depend on $U$'s reachable exit set $R_E(U)$ and left-multiplier sets $A_E(U, s)$, and exactly which reductions survive arbitrary further prepends $P \cdot (U \cdot V_i)$?
3. **Nested shared rules:** What happens when a shared-prefix rule $W_i = U \cdot V_i$ later becomes a child (or winner) of another shared-prefix rule $U' \cdot W_i$? Specifically, contrast unmaterialised reference-only nesting against materialised restricted-action nesting, and determine whether inner-phase synchronisation survives outer non-synchronising prepends.
4. **Sharp RLE1 dichotomy:** For the pinned RLE1 transducer (`mibz2-rle1-pilot`, `mibz2-cut-cocycle`), characterise exactly when a shared prefix $U$ reduces the per-child counter rank from 2 to 1 (and when 2 counters remain necessary even for synchronising suffixes).
5. **Decoder-action equality vs construction-move equality:** Separate the algebraic congruence hierarchy on decoder actions from dynamical equivalence of future construction moves in right-end induction (including equal-word, equal-width bands having different next parents).

### 2. Hypotheses (to be proved or refuted)

- **H1 (Canonical child quotient):** For any monoid $M$, $\Phi(U V_1)|_E = \Phi(U V_2)|_E$ iff for every $s \in R_E(U)$, $\delta(s, V_1) = \delta(s, V_2)$ and $\lambda(s, V_1) \sim_{A_E(U, s)} \lambda(s, V_2)$, where $A_E(U, s) = \{\lambda(q, U) : q \in E, \delta(q, U) = s\}$. For left-cancellative $M$, this reduces identically to $\Phi(V_1)|_{R_E(U)} = \Phi(V_2)|_{R_E(U)}$. For general transducers of $r$ states, rank-$r$ lattices are achievable so $|R_E(U)|$ counters cannot be beaten in general.
- **H2 (Prepend survival via associativity):** Full-$Q$ reachable-exit and left-multiplier reductions ($E = Q$) survive arbitrary prepends $P \in \Sigma^*$ unconditionally (by $\delta(Q, P U) \subseteq \delta(Q, U)$ and associativity of $M$). Any entering-state restriction $E_0 \subsetneq Q$ can fail under prepends, either by exposing a new exit state outside $R_{E_0}(U)$ or (for non-left-cancellative $M$) by exposing a new left multiplier outside $A_{E_0}(U, s)$.
- **H3 (Nesting trade-off and re-expansion):** Unmaterialised pointer-only nesting loses $O(1)$ evaluation ($\Omega(D)$ sequential lookups at depth $D$). Materialised nesting keeps strictly $O(1)$ evaluation (2 lookups + 1 monoid product) and $O(|R_Q(U_{\mathrm{outer}})|)$ child construction, but an inner synchronising phase ($|R_Q(U_{\mathrm{inner}})| = 1$, 1-counter child) re-expands to rank $|R_Q(U_{\mathrm{outer}})|$ (rank 2 in RLE1) when nested under a non-synchronising outer prefix, even though exit states remain constant.
- **H4 (RLE1 sharp dichotomy):** In RLE1 ($q \ge 2$), $|R_Q(U)| \in \{1, 2, 5\}$ for nonempty $U$; homogeneous prefixes ($|R_Q(U)| = 5$) still collapse to rank 2 in the realisable image, and a shared prefix $U$ admits a 1-counter-plus-finite-tag exact child payload iff $U$ is synchronising ($|R_Q(U)| = 1$).
- **H5 (Decoder vs construction separation):** Full transducer action equality $\equiv_\Phi$ is a two-sided congruence on $\Sigma^*$ (safe for decoder sharing under all prepends/appends), whereas even byte-word equality + canonical-split equality + band-width equality does not determine the next parent in right-end induction.

### 3. Pinned sources

- `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
- `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`)
- `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `docs/journal/2026-12-08-exchange/0212-claude.md`
- `docs/REMIT.md` and `sources/registry.tsv` at `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`

### 4. Proof and checking obligations (completeness and accuracy rule)

Every theorem in the library record must carry a self-contained mathematical proof with explicit hypotheses and standing, and every computational claim, construction, rank lower bound and counterexample must be independently checked by a deterministic, standard-library-only Python script `verify_shared_prefix_actions.py` reproducing `report.txt` byte for byte:

1. **Check 1 (General quotient & non-left-cancellative witness):** Exhaustive verification of H1 on synchronising and non-synchronising additive transducers, a 2-state Boolean-OR transducer, and a 2-state tropical max transducer, including strictness of $\sim_{A_E(U, s)}$ when $M$ is not left-cancellative.
2. **Check 2 (General rank-$r$ tightness):** Explicit $r$-state deterministic additive transducer for $r \in \{2, 3, 4\}$ with $|R_Q(U)| = r$ whose child payloads realise a full rank-$r$ lattice with identical exit maps.
3. **Check 3 (RLE1 three-regime reconstruction & sharp rank-1/rank-2 dichotomy):** Transcription of RLE1 checked against the scalar rule; exhaustive check of $|R_Q(U)| \in \{1, 2, 5\}$ and exact shared-prefix reconstruction across all $4q+1$ entering states for $q=2$ ($|U|, |V| \le 6$) and $q=3$ ($|U| \le 3, |V| \le 4$); exact 2-counter collapse for homogeneous $U = b^m$; rank-2 lattice check for all non-synchronising exit pairs (and all $b \neq d \in \{0, \dots, 255\}$), including synchronising suffixes.
4. **Check 4 (Prepend survival & prepend-failure witnesses):** Exhaustive survival check for full-$Q$ payloads on RLE1 ($q = 2$, $|P|, |U|, |V| \le 4$) and Boolean OR; verification of the minimal RLE1 binary prepend-failure witness ($E_0 = \{I\}$, $U = 01$, $V_1 = 11100$, $V_2 = 0110$, $P = 000$) and the Boolean-OR multiplier-reveal witness ($R_{E_0}(U) = R_Q(U)$ yet $A_{E_0}(U, s) \subsetneq A_Q(U, s)$).
5. **Check 5 (Nested shared rules & re-expansion):** Verification of materialised $O(1)$-query nested composition up to depth $D = 12$ on RLE1 and a general 4-state transducer; verification of the RLE1 re-expansion family ($U_{\mathrm{inner}}^{(x,y)} = (11100001)^x (1^5)^y 0$ nested under $U_{\mathrm{outer}} = 01$); verification of the unmaterialised pointer-chain $\Omega(D)$ state-dependency family.
6. **Check 6 (Decoder congruence vs right-end induction next-move separation):** Independent verification of right-end induction on $T = \texttt{a}WW\texttt{a}$ with $W = \texttt{a}(\texttt{bc})^8$ (`0212-chatgpt.md`) plus an exhaustive small-string search for a minimal equal-word, equal-width next-parent divergence witness, and concrete witnesses separating every strict inclusion in the congruence chain.

### 5. Effort budget

One bounded session; checker runtime under 60 CPU seconds using Python standard library only; no Cells prototype, no decoder modification, no timing runs. If any hypothesis fails verification, preserve the exact counterexample in the log and revise the theorem statement honestly without relaxing the check.

---

## Investigation log

### 2026-12-09 — Execution, bug caught and fixed, and full verification

1. **Initial run failure (preserved):** On the first execution of `verify_shared_prefix_actions.py`, Check 3b failed at `assert rle1_is_equal_or_adjacent(exits[0], exits[1])`. Root cause: the helper `rle1_is_equal_or_adjacent` checked linear phase gaps `(I, (c,1))` and `((c,k), (c,k+1))` for $k \in \{1, 2, 3\}$ (4 gaps per byte) and omitted the wrap-around cyclic gap `{(c, 4), I}` arising when `{(c, 3), (c, 4)}` reads another byte $c$.
2. **Fix and scope tightening:** Added the 5th cyclic gap `{(c, 4), I}` to `rle1_is_equal_or_adjacent` and extended Check 3d to test all $256 \times 5 = 1{,}280$ cyclic adjacent exit pairs via $c^{(3-k)\bmod 5} d (d^3 c^4 d)^x (d^5)^y c$. Also expanded Check 4a from $|P|, |U|, |V| \le 3$ to full $|P|, |U|, |V| \le 4$ ($29{,}791$ triples) and added a 4-state general transducer alternating child/winner nesting test to Check 5a so all six checks match the frozen protocol verbatim.
3. **Passing run & reproducibility:** `python3 verify_shared_prefix_actions.py > report.txt` completed in 2.64 s (well inside the 60 s budget) with all 6 checks passing, and a second run matched `report.txt` byte for byte (`cmp` exit 0).

### Summary of settled outcomes

- **H1 confirmed (Theorems 1–2):** Exact canonical child payload $\Pi_{E, U}(V_i)$ via reachable exits $R_E(U)$ and left-multiplier classes $\sim_{A_E(U, s)}$; collapses to $\Phi(V_i)|_{R_E(U)}$ for left-cancellative $M$, strictly smaller for Boolean OR / tropical max, and tight to full counter rank $r = |R_Q(U)|$ in general ($r = 2, 3, 4$ verified).
- **H2 confirmed (Theorem 3):** Full-$Q$ reachable-exit and left-multiplier reductions survive all prepends $P \cdot (U \cdot V_i)$ unconditionally by associativity ($29{,}791$ RLE1 triples + $13{,}392$ Boolean-OR tests). Entering-state restrictions $E_0 \subsetneq Q$ fail via two distinct modes: new exit state (RLE1 binary witness $U=01, V_1=11100, V_2=0110, P=000$) and new left multiplier with unchanged exit set (2-state Boolean-OR witness).
- **H3 confirmed (Theorem 4):** Reference-only nesting loses $O(1)$ query ($\Omega(D)$ lookup depth on 2-state parity chain); materialised nesting keeps strictly 2-lookup $O(1)$ query and $O(|R_Q(U_{\mathrm{outer}})|)$ child build (verified to depth 12 on RLE1 and 4-state transducers), but inner synchronisation ($|R_Q(U_{\mathrm{inner}})| = 1$) re-expands to rank 2 under non-synchronising outer prefix $U_{\mathrm{outer}} = 01$ despite constant exit state.
- **H4 confirmed (Theorem 5):** In RLE1 ($q \ge 2$), $|R_Q(U)| \in \{1, 2, 5\}$, homogeneous prefixes ($|R_Q(b^m)| = 5$) collapse to rank 2 in the realisable image, and a 1-counter-plus-finite-tag child payload exists iff $U$ is synchronising ($|R_Q(U)| = 1$); every non-synchronising $U$ requires 2 counters even for synchronising suffixes ($1{,}280$ cyclic adjacent pairs checked).
- **H5 confirmed (Theorem 6):** Full transducer action equality $\equiv_\Phi$ is a two-sided congruence strictly coarser than byte spelling ($01001 \equiv_\Phi 01101$ in RLE1 $q=2$), whereas even equal byte spelling + width fails to determine next construction parents in right-end induction (reproducing $T = \texttt{a}WW\texttt{a}$ with $W = \texttt{a}(\texttt{bc})^8$, plus minimal ternary $T = \texttt{aabcabca}$, $W = \texttt{abc}$ and binary $T = \texttt{001010}$, $W = \texttt{01}$).

### Library records landed

- `library/constructions/shared-prefix-transducer-actions.md`
- `library/constructions/shared-prefix-transducer-actions.toml`

### Reproduce

```sh
python3 research/composition-and-summaries/shared-prefix-transducer-actions/verify_shared_prefix_actions.py | cmp - research/composition-and-summaries/shared-prefix-transducer-actions/report.txt
```

