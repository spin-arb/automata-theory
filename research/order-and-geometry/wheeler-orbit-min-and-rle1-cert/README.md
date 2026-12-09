# Investigation: `order-and-geometry--wheeler-orbit-min-and-rle1-cert`

## Bounded Question

For a primitive cyclic word $T \in \Sigma^n$ at one fixed copy length $L \in [1, n]$ and a sparse set of writer marks:
1. Determine whether a Wheeler length-$L$ prefix class $C = I_L(w)$ plus sparse orbit-position information (specifically BWT run-end SA positions and the primary rank $x_0$) suffices to certify and produce one earlier usable encoded source $q < p$ (both overlap-allowing and ordinary non-overlapping) even when the two occurrences lie across different grammar boundaries, with the primary seam explicit.
2. Where prefix class + run-end positions fail, exhibit minimal witnesses and identify the exact missing aggregate and how to acquire it without full SA/LCP, a whole suffix index, or chart overlays.
3. Determine the exact extra RLE1 transducer information required to lift an encoded-byte prefix-class certificate into a decoded output-byte copy certificate, prove its minimality and compressed rank-interval complexity, and compare acquisition against the `mibz2` $k$-local run-boundary neighbour sweep.

## Frozen Stop Test and Checking Rules

- **Sources pinned:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (lines 42–55, post-7 to post-9 on weighted Rauzy induction and thresholded-PLCP prefix classes; cites I & Köppl 2026, arXiv:2612.07135v1).
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, and `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py`.
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508:docs/journal/2026-12-08-exchange/0029-chatgpt.md` and `0029-claude.md`.
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/`).
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8:research/synthesis/cut-cocycle-decoder/`).
- **Acceptance criteria:** Every theorem carries an explicit proof and an automated verification against brute-force oracles (all primitive binary words up to $n = 12$ for encoded laws; $\sigma = 4, L = 1 \dots 5$ exhaustive for $\kappa_c$ sufficiency and minimality; parametric obstruction family for $(k, L) \in \{1,2,4,8\} \times \{2,4,8\}$; seam-rotated refined-IET top-down acquisition on $>3{,}000$ encoded instances and $>100$ canonical RLE1 blocks; repetitive low-$r$ acquisition comparison against $k$-local sweeps).
- **Effort budget:** One bounded contribution landing standalone library law and construction records, a zero-dependency Python 3 checker, structured findings, and a delta, integrated cleanly through exact-head checks.

## Summary of Results (Append-Only Log)

1. **Exact encoded query & boundary-class sufficiency (`wheeler-prefix-class-orbit-minimum.md`):**
   - With the primary-seam guard $p \le n - L$, $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ is exact and minimal for both overlap ($q^*(C) < p$) and ordinary ($q^*(C) \le p - L$) encoded queries, completely independent of grammar boundaries.
   - Every true unrestricted activation (gap end) $p$ falls in one of the $|\mathcal{C}_L^{\partial}| \le \min(K_L, r)$ boundary prefix classes (containing $x_0$ or straddling a BWT run boundary). Checked exhaustively on 4,011 primitive binary words ($n = 4 \dots 12$, 30,320 true activations).
   - Scope boundaries explicitly recorded: copy landings immediately after a previous copy can land in a monochromatic non-boundary class (`0010001`, $L = 2$), and $q^*(C)$ guarantees one length-$L$ source rather than the longest match beyond $L$ (`0001001`, $L = 2$).
2. **Run-end obstructions (`wheeler-prefix-class-orbit-minimum.md`):**
   - **Obstruction 1:** Interior prefix class with zero run-end or primary marks: `0001001` ($n = 7, r = 2, L = 2, C = [3, 4], q^* = 2, p = 5$).
   - **Obstruction 2:** True activation where $C \in \mathcal{C}_L^{\partial}$ contains run ends, yet every run-end and primary mark in $C$ has $\mathrm{SA} \ge p$, the $k = 1$ sweep fails, and the unrefined seam-rotated Rauzy grammar splits both occurrences across distinct rules: `0101101` ($n = 7, r = 2, L = 2, p = 4, q^* = 1$).
   - **Parametric family $T_{k,L}$:** Simultaneously defeats both arbitrary $k$-local neighbour sweeps and all run-end/primary marks for every $k \ge 1, L \ge 2$, while $q^*(C) = 1$ succeeds.
3. **Seam-rotated refined-IET top-down acquisition (`seam-rotated-orbit-min-and-rle1-certificate.md`):**
   - Refining $\mathrm{FL}$ at $\{x_0, x_0 + 1\}$ and the $\le 2r$ endpoints of $\mathcal{C}_L^{\partial}$, contracting by accelerated Rauzy induction to $G'$ (size $g'$, height $H'$), splitting the root at unique leaf $\{x_0\}$ into physical order $V \cdot U$, and running one top-down pass recovers $q^*(C)$ in $O(g' + H')$ with $\le 1$ class edge per leaf (zero $\sigma$-factor blowup). Verified on 3,408 $(T, L)$ instances and 8,047 boundary classes.
   - Repetitive low-$r$ benchmarks (`Fib-233`, `JSON-like`, `Mutated-copies`): $g'/g \in [1.00, 1.29]$ with 0 activation misses vs up to 100% misses for $k = 1$ and 35% misses for run-end marks.
4. **Exact RLE1 output-byte certificate & compressed LF-pullback partition (`seam-rotated-orbit-min-and-rle1-certificate.md`):**
   - First-letter-conditioned entry tag $\kappa_c : Q_{\mathrm{RLE1}} \to \mathcal{K}_c$ ($|\mathcal{K}_c| = \sigma + 4$ for $c \ge 1$, $|\mathcal{K}_0| = 5$ for $c = 0$) is sufficient for `(output, exit)` and strictly positive decoded offset ($\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$), exact-minimal for `(output, exit)` at all $L \ge 1$, and exact-minimal for `output-only` at all $L \ge 5$ (exact finite collapse for $1 \le L \le 4$, with `COUNT(1) ~ FRESH` at $c = 1, L \le 4$ separating on `11110` at $L = 5$).
   - Canonical bzip2 obstructions: equal decoded length fails (`1112222112`, $L = 3$); same BWT run + both literal (`is_count = 0`) fails non-overlappingly (`1122222`, $L = 2$); zero-offset decoded-overlap obstruction (`1111000000`, $L = 5, q = 4, p = 5$: identical encoded prefix and decoded output `0000`, yet $\mathrm{out\_pos}(4) = \mathrm{out\_pos}(5) = 4$), which $\kappa_0$ automatically forbids.
   - Exact LF-pullback identities $S_1 = \{B = F\}$, $S_2 = \mathrm{FL}(\mathrm{LF}(S_1) \cap S_1)$, $S_3 = \mathrm{FL}(\mathrm{LF}(S_1) \cap S_2)$ yield $|S_1|_{\mathrm{int}} \le r$, $|S_2|_{\mathrm{int}} \le 2r - 1$, $|S_3|_{\mathrm{int}} \le 3r - 2$, and at most $13r + 8\zeta$ maximal constant $(F, \kappa)$ rank intervals, constructible in $O(r \log r + \zeta \log(r + \zeta))$.
   - Refining $\mathrm{FL}$ by these cuts and the $\zeta$ count singletons yields constant per-leaf decoded length, recovering both $q^*(C, \kappa)$ and $\mathrm{out\_pos}(q^*(C, \kappa))$ in one $O(g_{\mathrm{RLE1}} + H_{\mathrm{RLE1}})$ pass (verified on 116 canonical RLE1 blocks, 2,093 $(C, \kappa)$ aggregates).

## Caveats and Next Questions

- **Endpoint acquisition cost:** Construction 1 assumes the $\le 2r$ endpoints of $\mathcal{C}_L^{\partial}$ (e.g. from `0029`'s clipped length-$L$ contexts or `mus-staircase` post-9 $\Phi^{-1}$ induction) are supplied; benchmarking the end-to-end wall-clock cost of computing those endpoints + refined contraction on real 900 kB bzip2 blocks belongs in downstream `mibz2` engineering.
- **Extension beyond $L$:** Because $q^*(C)$ certifies one length-$L$ match rather than the longest match in $C$, combining $q^*(C)$ (for zero-miss activation) with local extension or testing coverage loss from picking $q^*(C)$ vs longest earlier source remains an open empirical question.
