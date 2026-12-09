# Investigation: Shared-Prefix Rank Spectrum, Rank Ideals, and RLE1 Synchronization

- **Investigation ID:** `automata-foundations--shared-prefix-rank-spectrum`
- **Programme:** `automata-foundations`
- **Status:** active (frozen plan before computation)
- **Branch / checkpoint:** `work/shared-prefix-rank-spectrum`

## Bounded Question

For a complete deterministic weighted sequential transducer $\mathcal{T} = (Q, A, M, \delta, \omega)$ acting on a shared-prefix family $U \cdot V_1, \dots, U \cdot V_k$ (a same-winner phase $\langle U; V_1, \dots, V_k \rangle$), characterise the reachable-exit payload reduction $r(U) = |\operatorname{Im}(\delta_U)|$ through the two-sided rank ideals $I_k = \{t \in T : |\operatorname{Im}(t)| \le k\}$ and minimal ideal (Suschkewitsch kernel) $K(T)$ of the transition monoid $T = \delta(A^*)$:

1. **General Monoid Laws:** Establish how shared-prefix child-payload equivalence $\equiv_U$ and payload width $r(U)$ behave under left-prepends $W \cdot U$, right-appends / nested winners $U \cdot V$, synchronizing collapse ($I_1$), minimal-kernel rank floors $r_{\min}(T)$, and local subgroup floors $|C|$; and determine the exact boundary between image inclusion $\operatorname{Im}(\delta_{U_1}) \subseteq \operatorname{Im}(\delta_{U_2})$ and Green's $\mathcal{L}$-preorder $\delta_{U_1} \le_{\mathcal{L}}^T \delta_{U_2}$ inside a proper transition submonoid $T \subsetneq \mathcal{T}_Q$.
2. **Exact RLE1 Rank Spectrum:** Determine the exact rank spectrum $\{|\operatorname{Im}(\delta_U)| : U \in \Sigma^+\}$, regular language characterization of each rank stratum, reachable image count, reset threshold, and shared-prefix child-payload collapse for both minimal RLE1 automata ($3q+2$ length states and $4q+1$ byte states) over every alphabet size $q \ge 2$.
3. **Synchronizing Decoder Collapse vs. Construction-Move Separation:** Determine whether even maximal (rank-1, synchronizing) decoder-action collapse on equal-word, equal-width bands determines future construction moves in right-end induction, and find the minimal explicit witness.

## Pinned Sources

- `docs/REMIT.md` (commit `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`)
- `sources/registry.tsv` (commit `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`), specifically:
  - `mibz2-rle1-pilot`: `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/pilot.py` (exact RLE1 transition rules and $4q+1$ / $3q+2$ state spaces)
- Commissioning exchange: `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md` (same-winner phases, shared-prefix phase rules $\langle U; V_1, \dots, V_k \rangle$, and the $W = \texttt{a}(\texttt{bc})^8$, $T = \texttt{a}WW\texttt{a}$ equal-word/equal-width witness).
- Sibling live investigations drawn on for provenance only (no write overlap): `composition-and-summaries--shared-prefix-transducer-actions`, `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`.

## Frozen Hypotheses and Proof / Checking Obligations

Before running any script or search, we freeze the following obligations and acceptance rules:

- **O1 (Rank-Ideal & Kernel-Floor Laws):**
  - Prove algebraically: (i) for left-cancellative $M$, $R(U_1) \subseteq R(U_2) \implies \equiv_{U_2} \subseteq \equiv_{U_1}$; (ii) $I_k$ is a two-sided ideal of $T$, so $r(WU) \le r(U)$ with $\equiv_U \subseteq \equiv_{WU}$ (left-prepend survival), while $r(UV) \le \min(r(U), r(V))$ (right-append rank monotonicity) without requiring $\equiv_U \subseteq \equiv_{UV}$; (iii) $K(T^+)$ has constant rank $r_{\min}(T)$, yielding an unbreakable global payload floor $r_{\min}(T)$ and absorbing rank-1 collapse iff $r_{\min}(T) = 1$; (iv) any subgroup $G \le T$ acting faithfully on $C \subseteq Q$ enforces $r(U) \ge |C|$ for all $U$ mapping into $G$.
  - Prove and exhaustively verify over all submonoids of $\mathcal{T}_2$ (every subset of the 4 transformations closed under composition and containing $\mathrm{id}$) that $\operatorname{Im}(t_1) \subseteq \operatorname{Im}(t_2) \iff t_1 \le_{\mathcal{L}}^T t_2$ holds unconditionally at $|Q| \le 2$, and exhibit an explicit minimal counterexample at $|Q| = 3$ (a 4-element aperiodic submonoid $T \subsetneq \mathcal{T}_3$ where $\operatorname{Im}(a) = \operatorname{Im}(b)$ yet $b \not\le_{\mathcal{L}}^T a$).
  - Construct a small explicit counterexample showing that right-appending $V$ can fail $\equiv_U \subseteq \equiv_{UV}$ even though $r(UV) \le r(U)$.
- **O2 (Exact RLE1 $\{1, 2, 5\}$ Rank Spectrum):**
  - Prove for all $q \ge 2$ and both RLE1 automata ($3q+2$ length and $4q+1$ byte) that:
    - $|R(U)| \in \{1, 2, 5\}$ for all $U \in \Sigma^+$;
    - $R(U)$ has rank $5$ iff $U \in \bigcup_{a \in \Sigma} a^+$ (monochromatic; $\mathbb{Z}_5$ cycle on $C_a$);
    - $R(U)$ has rank $2$ iff $U$ is non-monochromatic and every internal run length $m_j$ ($1 \le j \le t-1$) satisfies $m_j \equiv 0, 4 \pmod 5$;
    - $R(U)$ has rank $1$ (synchronizing) iff $U$ is non-monochromatic and some internal run length satisfies $m_j \equiv 1, 2, 3 \pmod 5$;
    - Exact reachable image counts over $\Sigma^+$: $8q+3$ (length) and $10q+1$ (byte); exact reset threshold $= 3$ for all $q \ge 2$;
    - Determine the exact weight-vector variability of $\omega_U : Q \to \mathbb{Z}_{\ge 0}$ for synchronizing prefixes $U \in L_1$ (checking whether $\omega_U$ stays non-constant even after state synchronization!).
  - Verify O2 exhaustively via:
    1. Complete BFS of the reachable image-subset automaton over $\Sigma^+$ for $q \in \{2, 3, 4, 5\}$ (exact, covering words of *all* lengths!).
    2. Exhaustive word-by-word verification of the regular characterization against direct automaton execution for $q = 2$ (all lengths $1 \le |U| \le 11$), $q = 3$ ($1 \le |U| \le 7$), and $q = 4$ ($1 \le |U| \le 5$).
    3. Exhaustive check of left-prepend, right-append, and 2-level nested shared-prefix composition exactness on RLE1 length and byte transducers.
- **O3 (Synchronizing Decoder Collapse vs. Construction-Move Separation):**
  - Implement exact right-end induction on cyclic words (matching the marked/unmarked BWT-run induction), verify the pinned $T = \texttt{a}(\texttt{a}(\texttt{bc})^8)^2\texttt{a}$ witness and confirm its band word $W = \texttt{a}(\texttt{bc})^8$ is rank-1 synchronizing in RLE1, and find a minimal-length cyclic text $T$ (exhaustively checking short lengths over $q=2$ and $q=3$) exhibiting two simultaneous equal-word, equal-width, rank-1 synchronizing RLE1 bands with distinct next parents.

## Finite Effort Budget

- Single self-contained standard-library Python verifier (`verify_rank_spectrum.py`) running in under 15 seconds total.
- Two reusable library records (`library/laws/shared-prefix-rank-ideals-and-kernel-floor.md` and `library/derivations/rle1-rank-spectrum-and-shared-prefix-collapse.md`), one append-only `findings.tsv`, one investigation log update, one delta, and exact-head integration.

## Verified Execution Log (2026-12-09)

All three frozen obligations (O1, O2, O3) were proved algebraically and verified exhaustively by `verify_rank_spectrum.py` (Python 3 standard library only, runtime 1.26 s, 0 assertion failures):

- **O1 (General Monoid Laws — `library/laws/shared-prefix-rank-ideals-and-kernel-floor.md`):**
  - Exhaustive check over all 6 submonoids of $\mathcal{T}_2$ (38 pairs): $\operatorname{Im}(x) \subseteq \operatorname{Im}(y) \iff x \le_{\mathcal{L}}^T y$ holds unconditionally at $|Q| \le 2$.
  - Minimal $|Q| = 3$ counterexample verified: $T = \{\mathrm{id}, a, b, c_0\}$ with $a = (0,0,1)$, $b = (0,1,1)$ is a 4-element aperiodic submonoid where $\operatorname{Im}(a) = \operatorname{Im}(b) = \{0, 1\}$ (verified ${\equiv_a} = {\equiv_b}$ across all $27^2 = 729$ suffix pairs) and $a \le_{\mathcal{L}}^T b$ ($ab = a$), yet $b \not\le_{\mathcal{L}}^T a$.
  - Minimal $|Q| = 2$ right-append congruence non-inclusion witness verified: $u = (0,0)$, $v = (1,0)$, $uv = (1,1)$ satisfies $r(uv) = 1 \le r(u)$, yet $y_1 = (0,0) \equiv_u y_2 = (0,1)$ while $y_1 \not\equiv_{uv} y_2$.
- **O2 (Exact RLE1 $\{1, 2, 5\}$ Rank Spectrum & 3-Interval Input-Kernel Collapse — `library/derivations/rle1-rank-spectrum-and-shared-prefix-collapse.md`):**
  - Complete power-set image BFS over $\Sigma^+$ (exact across all word lengths) verified for $q \in \{2, 3, 4, 5\}$ on both $\mathcal{T}_{\mathrm{len}}(q)$ and $\mathcal{T}_{\mathrm{byte}}(q)$: rank set is exactly $\{1, 2, 5\}$, reset threshold is $3$, and reachable nonempty image counts match $8q + 3$ (length: $3q+2$ rank-1, $4q+1$ rank-2, $q$ rank-5) and $10q + 1$ (byte: $4q+1$ rank-1, $5q$ rank-2, $q$ rank-5).
  - Exhaustive word-by-word check on 8,737 words ($q=2, |U|\le 11$: 4,094 words; $q=3, |U|\le 7$: 3,279 words; $q=4, |U|\le 5$: 1,364 words) confirmed 100% agreement with the regular language rank formula and discovered/verified the **3-interval input-kernel theorem**: every non-monochromatic word splits all $3q + 2$ states of $\mathcal{T}_{\mathrm{len}}(q)$ into at most 3 distinct $(\delta_U, \omega_U)$ pairs ($\le 2$ when $m_0 \equiv 0, 4 \pmod 5$), tight even on the shortest synchronizing word $U = (2, 0, 1)$ (rank 1, constant exit $(1,1)$, 3 distinct weights $\{2, 3, 4\}$).
  - Nested shared-prefix composition verified across 7,776 state evaluations on $\mathcal{T}_{\mathrm{len}}(3)$ and $\mathcal{T}_{\mathrm{byte}}(3)$ (single phase, left-prepends, level-2 loser nesting, and level-2 winner promotion with $O(1)$ 2-lookup dispatch).
- **O3 (Synchronizing Decoder Collapse vs. Construction-Move Separation — `library/derivations/rle1-rank-spectrum-and-shared-prefix-collapse.md`):**
  - Confirmed the pinned length-36 witness $T = \texttt{a}(\texttt{a}(\texttt{bc})^8)^2\texttt{a}$ has rank-1 synchronizing $W = \texttt{a}(\texttt{bc})^8$.
  - Found and verified exact minimal synchronizing divergence witnesses in right-end induction: length **8** over $q = 3$ ($T = \texttt{aabcabca}$ marked / $\texttt{aaabcabc}$ unmarked, $W = \texttt{abc}$ of length 3 = reset threshold, rank 1, width 1, next parents $\texttt{aabc}$ and $\texttt{aabcabc}$) and length **12** over $q = 2$ ($T = \texttt{aaababaababa}$ marked / $\texttt{aaaababaabab}$ unmarked, $W = \texttt{aabab}$ of length 5, rank 1, width 1, next parents $\texttt{aaabab}$ and $\texttt{aaababaabab}$).
