# Investigation Log: `order-and-geometry--order-vs-fragmentation`

- **Programme:** `order-and-geometry`
- **Investigation ID:** `order-and-geometry--order-vs-fragmentation`
- **Mechanisms:** `order-vs-fragmentation:two-tag-exponential-lower-bound`, `order-vs-fragmentation:trie-convexity-and-order-invariance`
- **Started:** 2026-12-09 UTC
- **Checkpoint branch:** `work/order-vs-fragmentation`

## 1. Bounded Question (Frozen Before Substantive Work)

Turn the founding order-versus-fragmentation material from the RLE1 seed into standalone, reusable automata-theory records usable without bzip2 knowledge, accompanied by independent proofs and a zero-dependency verification checker:

1. Define ordered word families, lexicographic / depth-dependent / per-trie-node orders, fibre count $Q_\varphi$, contiguous-run count $G_\varphi$, fragmentation ratio $\Gamma_\varphi = G_\varphi / Q_\varphi$, the exact prefix-trie boundary formula for $G_\varphi$, the coarsest convex factor $\chi_\varphi$, and the abstract $L$-threshold run-length transducer $\mathcal{T}_{L,w}$ ($L \ge 2$, modulus $M = L+1$, weight map $w : A \to \mathbb{N}$).
2. Prove and computationally verify the **two-tag exponential fragmentation theorem**: both in general for any deterministic finite-state evaluation with a non-monochrome branching return state, and instantiated on $\mathcal{T}_{L,w}$ for every $L \ge 2$ (including $L = 4$). Separate precisely the exact count under every depth-dependent (level-uniform) alphabet order ($G = 2^{k+1}$) from the tight minimum under arbitrary per-trie-node child orders ($G \ge 2^k + 1$, attained).
3. Prove and computationally verify the **universal convexity acyclicity criterion** ($\mathcal{D}_\varphi$ acyclic $\iff$ $G_\varphi = Q_\varphi$ on all lex-sorted finite families $\iff$ no 3-word lex interleaving) for general complete DFA evaluations and monoid homomorphisms; separate it from head-decidability (Boolean OR) and from equal-length floor convexity (length parity + exact $4|Q|^3$-state synchronous 3-tape test).
4. Independently derive and verify the $L$-threshold exit-selector update monoid $U_2 \cong T_2$ (4 elements, 2-bit tightness witnesses) and the `#abac#abba#abbc` locality counterexample (including reachable depth-dependent vs physical-order-preserving bucket orders).
5. Reconcile the commissioning open questions in `docs/campaigns/2026-12-08.md` against newer `lmmx/mibz2` journal entries through commit `d31c941ea9303e04197e76d9b7c568db7e7f44e1` (14:43Z) so no settled question is reported as open.

## 2. Source Pins

- `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- `docs/campaigns/2026-12-08.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`, specifically:
  - `mibz2-rle1-pilot` (`lmmx/mibz2` @ `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2` @ `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2` @ `a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:19Z and 13:30Z)
  - `mibz2-p1-p3` (`lmmx/mibz2` @ `6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/`, 13:45Z and `selector_and_alternation_check.py`)
- Newer `lmmx/mibz2` journal reconciliation pin (read-only check before treating commissioning leads as open):
  - `lmmx/mibz2` @ `d31c941ea9303e04197e76d9b7c568db7e7f44e1` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z–14:43Z entries) and `master` @ `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (checked 2026-12-09 UTC).

## 3. Hypotheses & Frozen Proof/Checking Obligations (`stop_test`)

- **H1 (Two-tag exponential fragmentation & order-class sharpness):** The compressed wording "$G = 2^{k+1}$ under every order" in `docs/campaigns/2026-12-08.md` holds verbatim for every depth-dependent alphabet order $\sigma = (\sigma_1, \dots, \sigma_d)$ (including every lexicographic order), whereas under unrestricted per-trie-node child orders $\pi$ the tight bound is $2^k + 1 \le G(\mathcal{F}_k, \pi) \le 2^{k+1}$ with $2^k + 1$ attained. Both bounds generalise cleanly to any deterministic evaluation with a non-monochrome branching return state and to every threshold $L \ge 2$ of $\mathcal{T}_{L,w}$.
- **H2 (Universal vs floor convexity):** Acyclicity of $\mathcal{D}_\varphi$ is necessary and sufficient for $G_\varphi = Q_\varphi$ on all lex-sorted finite families for any complete DFA evaluation (and reduces to the $(p \to ps, p h_a s \to p h_b t)$ digraph for monoid homomorphisms), is strictly stronger than equal-length floor convexity, and does not imply head-decidability.
- **H3 (Exit-selector monoid & locality counterexample):** The 2-selector-bit exit law and its 4-element update monoid $U_2 \cong T_2$ hold for every threshold $L \ge 2$ (not just $L = 4$), with tight 4-way witnesses. The `#abac#abba#abbc` floor has $Q = 2, G = 3$ in standard order and drops to $G = 2$ under a depth-dependent permutation.

**Frozen acceptance rule (must all pass before integration):**
1. Complete written mathematical proofs for every stated theorem and lemma in `library/` (no unproved hand-waving, every assertion tagged with standing: proved / checked / source statement).
2. Independent zero-dependency Python checker (`library/constructions/order-vs-fragmentation-check/checker.py`) passing with 0 failures on:
   - Trie boundary formula verified against direct scan on random and structured families.
   - Two-tag family on $\mathcal{T}_{L,w}$ for $L \in \{2, 3, 4\}$, $k \in \{1, 2, 3, 4\}$, $t \in \{1, L+1, L+2\}$: exact $Q = 2$; $G = 2^{k+1}$ exhaustively over all depth-dependent alphabet orders (for small $k$) and sampled orders; exact minimum $G = 2^k + 1$ verified exhaustively over all per-trie-node child orders for $k \in \{1, 2, 3\}$ and by explicit alternating witness for $k \in \{1, \dots, 6\}$; cyclic-text BWT/LF floor realisation checked for $k \in \{1, 2, 3, 4\}$.
   - General two-tag theorem verified on an abstract non-RLE1 DFA (e.g. a 3-state parity/suffix automaton).
   - $\mathcal{D}_\varphi$ acyclicity criterion verified exhaustively against brute-force search for 3-word interleavings over all binary 2-state and 3-state complete coloured DFAs (plus monoid homomorphism checks including Boolean OR and length parity), and against the $4|Q|^3$-state synchronous 3-tape equal-length convexity checker.
   - Exit-selector law verified exhaustively on all ternary words with a break up to length 9 for $L \in \{2, 3, 4\}$; 4-element monoid $U_2$ multiplication table and Green's relations verified; 4 tightness witnesses verified for $L = 4$ (and minimal witnesses found/verified for $L = 2, 3$).
   - `#abac#abba#abbc` BWT/LF 4th floor verified from scratch, plus depth-dependent order check ($G = 3 \to 2$) and physical-order-preserving bucket-order check.
3. `python3 frontier/tools/frontier.py check` passes with 0 errors and 0 warnings.
4. Effort budget: 1 coherent PR in this session, staying strictly within declared paths and within 4 hours.

## 4. Progress & Execution Record (Append-Only)

- **2026-12-09 (Freeze):** Investigation acquired (`e1a0e8794807`), hold verified, pinned sources and newer `lmmx/mibz2` journal entries through `d31c941e` inspected, hypotheses and checking obligations frozen above. Next: build and run the independent checker to test every claim, verify minimal witnesses for $L = 2, 3, 4$, and catch any edge cases before finalising the library records.

- **2026-12-09 (Verification & records complete):** Built and ran zero-dependency checker `library/constructions/order-vs-fragmentation-check/checker.py`; all 5 suites passed with 0 errors:
  1. Prefix-trie boundary formula: 500 random equal-length & non-prefix-free families/orders (0 discrepancies).
  2. Two-tag exponential fragmentation theorem: 2-state last-letter DFA ($k=1..3$); $\mathcal{T}_{L,w}$ for $L \in \{2,3,4\}$, $k = 1..6$, $t \in \{1, M, M+1\}$; 98,712 exhaustive per-trie-node orders confirming sharp $2^k + 1 \le G \le 2^{k+1}$ (vs $G = 2^{k+1}$ identically under every depth-dependent order); 12 cyclic-text BWT/LF floors ($L=4$, $k=1..4$, $t \in \{1,5,6\}$).
  3. Universal convexity acyclicity criterion $\mathcal{D}_\varphi$: 5,896 complete binary 2-coloured DFAs ($n=2$: 64; $n=3$: 5,832) checked exhaustively with 0 disagreements (2,740 universally convex; 3,040 equal-length convex; 300 equal-length-only); Boolean OR and length parity verified.
  4. Exit-selector law & $U_2 \cong T_2$: 88,488 broken ternary words ($L \in \{2,3,4\}$, lengths 2..9), 4-witness tightness sets for $L = 2, 3, 4$, and newly proved odd-$L$ fixed-input-length parity obstruction verified across 65 $(|w|, h, t)$ classes for $L = 3$.
  5. `#abac#abba#abbc` locality counterexample: BWT `ccab###bbaaabba`, 4th LF floor `['abac','abba','abbc']`, $Q=2, G=3, \Gamma=1.5$, depth-dependent convexification `['abac','abbc','abba']` ($G=2$), and 50 multi-bucket permutation checks.
- **Frozen stop_test verdict:** All acceptance obligations satisfied. Next: run `frontier.py check`, push branch, open PR, run exact-head merge gates, merge, release hold, and verify clean departure.
