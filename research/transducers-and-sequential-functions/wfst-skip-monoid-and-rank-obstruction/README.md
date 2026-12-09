# Investigation: Stepwise-Agreement Partition Monoids, Same-Topology Two-Loop Obstructions, and Pre-Inversion Cut Acquisition for Weighted FSTs

- **Investigation ID:** `transducers-and-sequential-functions--wfst-skip-monoid-and-rank-obstruction`
- **Mechanisms:**
  - `wfst-affine-discovery:stepwise-agreement-partition-monoid`
  - `wfst-affine-obstruction:same-topology-two-loop-prefix-rank`
  - `wfst-affine-acquisition:rle1-candidate-count-recurrence`
- **Owned library paths:**
  - `library/laws/wfst-skip-monoid-and-rank-obstruction.md`
  - `library/realisations/wfst_skip_monoid_and_rank_obstruction_check.py`
- **Source pins:**
  - `mibz2-rle1-pilot`: `lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781` (`research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle`: `lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8` (`research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling`: `lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b` (`docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - Upstream mibz2 exchange notes consulted for problem provenance (not copied): `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-exchange/1636-dot.md`, `1652-chatgpt.md`).
  - Existing repository law drawn on (provenance only): `library/laws/weighted-transducer-affine-sampling.md@3db3af159eba169653ac0c216ec282725454514d`.

## Frozen Question (Rule C1)

Complementing the single-stretch affine-periodic law, one-sided transfer theorem, and stretch/lap lookup ledger in `library/laws/weighted-transducer-affine-sampling.md`, settle three distinct structural questions for deterministic additive-weight finite-state transducers $\mathcal{T} = (Q, A, \delta, w)$ (with bzip2 RLE1 as the worked example):

1. **Exact interior-cut skip discovery (Stepwise-Agreement Partition Monoid):**
   - For $u \in A^*$, define $f_u(q) = \delta(q, u)$ and the stepwise-agreement partition $\Pi_u \in \mathrm{Part}(Q)$ ($s \equiv_{\Pi_u} t \iff$ identical step weight at every index $0 \le j < |u|$).
   - Prove the exact monoid homomorphism $(f_u, \Pi_u) \cdot (f_v, \Pi_v) = (f_v \circ f_u, \Pi_u \wedge f_u^{-1}(\Pi_v))$, exact interior-cut certification ($D(j) = D(0)$ for all $0 \le j \le |u|$), and exact stabilisation of $\Pi_{u^k}$ in at most $|Q| - 1$ laps (with tightness witness and separation from $\Theta(|Q|^2)$ pair-orbit periods).
   - Prove strict separation from net-weight equality $\Sigma_u$ (explicit cancelling-disagreement witness in RLE1) and prove non-composability of $(f_u, \Sigma_u)$ (explicit right-congruence failure in RLE1).
   - Charge exact grammar-guided disagreement discovery cost $O(1 + k \cdot H_{\mathcal{G}})$ using $(f_X, \Pi_X)$ annotations on an SLP $\mathcal{G}$ of height $H_{\mathcal{G}}$ for a chain with $k$ marked disagreements.
2. **Exact RLE1 stepwise-agreement partition classification:**
   - Compute and prove the exact reachable partition set $\mathcal{P}_{\text{loc}}(\text{RLE1})$ on the 5 canonical entry phases $\{0=\text{other}, 1=(b,1), 2=(b,2), 3=(b,3), 4=\text{pending}\}$ (testing the conjectured count 9 out of $B_5 = 52$, i.e., 4 bits per piece instead of 10 pair counters).
   - Compute and prove the exact closed-form cardinality $|\mathcal{P}_{\text{glob}}(\text{RLE1}_A)|$ on the full $(3q + 2)$-state minimal length transducer as a function of alphabet size $q = |A|$ (separating alphabets containing byte `1` from those without byte `1`).
3. **Same-topology two-loop obstruction in RLE1 (Affine collapse vs. $\Omega(k)$-bit prefix rank):**
   - Using $U = a^4 b^4 e^4 f^4$ and $V = c^4 d^4 e^4 f^4$ embedded in $T(B) = W(B)\#x^4 W(B)\$$ ($B \in \{0, 1\}^k$, $\$ < \# < a < b < c < d < e < f < x$), prove that all $16k$ positions of $W(B)$ form a single unbroken forward LF-adjacency chain entered in `(not-pending, pending)`, and that two order-preserving byte assignments $(2,3,4,5,6,7)$ and $(2,3,4,6,7,8)$ produce the **identical** suffix array, BWT, LF permutation, Rauzy-induction path, and comparable-pair state trajectory while separating uniform affine drift ($\lambda = 1/8$, $O(1)$ block-cut space) from $D(16j) = D(0) + 2j + \#_V(B[0..j))$ ($\ge k$-bit worst-case prefix-rank lower bound across $B \in \{0, 1\}^k$).
4. **Pre-inversion RLE1 cut acquisition (Candidate-count recurrence & endpoint-marking bound):**
   - Prove the exact count-byte recurrence $C_t \iff A_t \land \neg(C_{t-1} \lor C_{t-2} \lor C_{t-3} \lor C_{t-4})$, prove exactness of disjoint candidate-chain greedy resolution (including count byte `1`), and establish the worst-case $O((r + H + m)\log^2 n)$ endpoint-marking acquisition bound when $|\mathcal{A}| = \sum_x |I(x^4)|$ is large.

## Frozen Completeness, Accuracy, and Budget Rule (Rule C1)

- **Proof standard:** Every theorem, lemma, formula, and obstruction in `library/laws/wfst-skip-monoid-and-rank-obstruction.md` must carry a complete self-contained mathematical proof and explicit epistemic standing (`independently-proved`, `computational-evidence`, `source-stated`).
- **Verification standard:** Every theorem, exact partition count, non-composability witness, periodic stabilisation bound, SLP discovery oracle, same-topology two-loop family, and RLE1 pre-inversion acquisition algorithm must be verified by a standalone, deterministic, zero-dependency Python checker (`library/realisations/wfst_skip_monoid_and_rank_obstruction_check.py`):
  - Random-machine tests of $(f_u, \Pi_u)$ homomorphism, interior-cut exactness, $|Q|-1$ stabilisation tightness, and separation from $\Theta(|Q|^2)$ pair-orbit period;
  - Exhaustive BFS closure computing RLE1's exact reachable stepwise-agreement partitions both on the 5 canonical entry cases and on the full $(3q+2)$-state minimal length transducer across multiple alphabet sizes $q$ (with and without byte `1`);
  - Minimal RLE1 witnesses for $\Pi_u \subsetneq \Sigma_u$ and non-composability of $(f_u, \Sigma_u)$;
  - Grammar-guided disagreement-discovery oracle checked against byte-by-byte scans across seeded chains;
  - Exact verification of the same-topology RLE1 two-loop family $T(B)$: identical SA/BWT/LF/pair-states across both order-preserving byte assignments, exact affine-plus-potential law for $(2,3,4,5,6,7)$, exact $2j + \#_V(B[0..j))$ and full bijection $B \leftrightarrow (D(16j))_{j=0}^k$ on all $2^k$ words for $k \le 6$ plus longer seeded $B$;
  - Exhaustive + seeded verification of the RLE1 count-byte recurrence, disjoint candidate-chain resolution (explicitly checking count bytes `0` and `1` and linked candidate chains), and endpoint-marking sweep against direct RLE1 decoding.
- **Finite effort budget:** One bounded investigation (1 law record, 1 standalone Python verifier, 1 investigation log + findings table, 1 delta), completed and integrated within this session's lease.

## Log

- **2026-12-09 (entry):** Acquired atomic hold (`session c4a0188995f7`), verified live ownership, and froze question, proof standard, and verification obligations prior to running experiments.
- **2026-12-09 (computation & proof):** Implemented and ran `library/realisations/wfst_skip_monoid_and_rank_obstruction_check.py`. All 5 suites passed with 0 failures:
  - Suite 1: 500 random WFSTs (41,882 cuts, 500 periodic stabilisations, max $m^* = 4$); $m^* = |Q| - 1$ tightness verified for $|Q| = 2 \dots 12$; coprime disjoint-cycle separation verified for $(2,3),(3,4),(3,7),(6,7)$ ($h = 6, 12, 21, 42 > |Q|$ while $m^* \le |Q| - 1$); rank-1 syntactic collapse verified in weight-minimal $\mathrm{RLE1}_{\{2,3\}}$ (`(2,3,2,2,2,2)` vs `(2,3,2,3)`); RLE1 $u = 2^5$ cancelling-disagreement witness ($\Pi < \Sigma$) and $u_1 = 3\,2^4\,3, u_2 = 3\,4^4\,3, v = 3^3\,2$ non-composability witness for $(f_u, \Sigma_u)$ verified.
  - Suite 2: 500 SLP traces (300 random WFST + 200 RLE1, 20,454 positions, 183 $O(1)$ root skips) verified exact with 0 false skips and `visited <= 1 + 2*k*H_G`.
  - Suite 3: Exact BFS closure on $(3q+2)$-state $\mathrm{RLE1}_A$ across 9 alphabets established the exact closed form $|\mathcal{P}_{\mathrm{glob}}| = 1$ ($A = \{1\}$), $3q + 2$ ($1 \notin A$, verified $q = 1 \dots 4 \to 5, 8, 11, 14$), and $3q + 3$ ($1 \in A, q \ge 2$, verified $q = 2 \dots 4 \to 9, 12, 15$), and proved why the local 5-case partition union has size exactly $9 = 4 + 6 - 1$ (4 from $b \neq 1$, 6 from invisible-count byte $b = 1$, overlap 1).
  - Suite 4: 146 two-loop $T(B) = W(B)\# x^4 W(B)\$$ instances (exhaustive $2^k$ for $k = 1 \dots 6$ plus seeded $k \le 32$, 16,306 interior cuts) verified identical SA, symbolic BWT, LF, and pair-state trajectories across $(2,3,4,5,6,7)$ and $(2,3,4,6,7,8)$, universal 25-state potential (range $-44 \dots 3$) for $\lambda = 1/8$ on Realisation 1, and exact $2j + \#_V(B[0..j))$ bijection across all $2^k$ strings on Realisation 2.
  - Suite 5: 11,470 exhaustive + 1,000 seeded RLE1 texts (2,610 linked candidate chains, 1,593 count-`0` texts, 2,434 count-`1` texts) verified the exact recurrence $C_t \iff A_t \land \neg(C_{t-1} \lor \dots \lor C_{t-4})$, BWT backward-search candidate-chain resolution, and $O(H)$ endpoint-marking phase sweep at every cut.
- **2026-12-09 (independent second reading, session `20e5b464ebaf`):** Audited all four theorems, proofs, witnesses, and checker suites at `ec671fb80e4f3c7d0cca517be435929ff68ec0f9`. All four theorems hold; landed four surgical precision fixes and regressions: (1) closed the unstated pre-inversion follower-byte acquisition step in Theorem 4(c) (`F[Psi^4(i)]` from each marked end row in `I(x^4) \ I(x^5)`, plus `O(m log m)` target-cut sorting before the `O(H + m)` linear merge) and removed the `text[hi]` read from Suite 5, adding 10 abutting/boundary-run regressions; (2) clarified that `(3q+2)`-state `RLE1_A` is weight-minimal iff `A != {1}` (1-state minimal quotient for `A = {1}`) and extended Suite 3 BFS closure from 9 to 15 alphabets (covering byte `0` and `q = 5`); (3) added the canonical bzip2 RLE1 equal-net-weight + equal-exit interior-cut witness (`000001111001`, factor `001` at positions 3 and 9, `D(1)-D(0) = -1`) to Theorem 1(d) and Suite 1; and (4) noted and verified in Suite 4 (30 canonical instances, `k = 1..4`) that appending trailing count byte `0` turns `T_1(B)` and `T_2(B)` into strictly canonical bzip2 RLE1 blocks with identical SA/BWT/LF and unbroken `16k`-edge adjacency. Promoted record standing to `second-reader-checked`.
- **Verdict:** Completed and second-reader checked; stand-alone law record landed in `library/laws/wfst-skip-monoid-and-rank-obstruction.md` with executable verifier `library/realisations/wfst_skip_monoid_and_rank_obstruction_check.py`.
