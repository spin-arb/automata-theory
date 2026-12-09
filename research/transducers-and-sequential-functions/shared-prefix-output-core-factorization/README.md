# Shared-Prefix Output-Core Factorization and Output-Copy Multiplicity for Stateful Transducers

**Investigation ID:** `transducers-and-sequential-functions--shared-prefix-output-core-factorization`
**Programme:** `transducers-and-sequential-functions`
**Mechanisms:**
- `shared-prefix-transducer:output-copy-multiplicity-and-rank-separation`
- `shared-prefix-transducer:head-core-lcs-cosynchronization-dichotomy`

## 1. Bounded Question

Let $T = (Q, \Sigma, \Gamma, \delta, \omega)$ be a complete deterministic sequential transducer with finite state set $Q$, input alphabet $\Sigma$, output alphabet $\Gamma$, transition map $\delta : Q \times \Sigma \to Q$, and word-valued output cocycle $\omega : Q \times \Sigma^* \to \Gamma^*$ ($\omega(q, \varepsilon) = \varepsilon$, $\omega(q, UV) = \omega(q, U)\,\omega(\delta(q, U), V)$).

Given a shared-prefix family $W_i = U \cdot V_i$ ($i = 1, \dots, k$) entered across a non-empty set of allowed entering states $S \subseteq Q$:

1. **Atomic output-copy multiplicity vs. exit-state rank:** What is the exact minimum number $\kappa_S(U)$ of distinct transduced copies of $U$ required if $U$'s transduced output $\omega_U(q)$ is shared atomically across $S$, compared to the exit-state rank $r_S(U) = |\delta_U(S)|$ governing the suffix payload for $V_i$? Are $r_S(U)$ and $\kappa_S(U)$ algebraically independent on minimal transducers?
2. **Optimal head-core suffix factorization:** If atomic whole-word sharing fails ($\kappa_S(U) > 1$), what is the optimal factorization $\omega_U(q) = h_U(q) \cdot c_U$ extracting a single state-independent shared output core $c_U \in \Gamma^*$? How does the unshared head width $H_S(U) = \max_{q \in S} |\omega_U(q)| - |c_U|$ behave relative to synchronizing prefixes of $U$?
3. **Exact boundedness dichotomy:** What is the exact, decidable necessary and sufficient condition on $(T, S)$ for $\sup_{U \in \Sigma^*} H_S(U) < \infty$ (uniformly bounded unshared head) versus $\sup_{U \in \Sigma^*} H_S(U) = \infty$ (arbitrarily large unshared head defeating suffix-core sharing)? When bounded, what is an exact upper bound on the worst-case witness length?
4. **Prepend survival and nested shared rules:** Which reductions (exit rank $r_S(U)$, whole-output multiplicity $\kappa_S(U)$, shared core $c_U$, unshared head $H_S(U)$) survive arbitrary further prepends $P \cdot U$, and what happens when a shared-prefix rule $U \cdot V_i$ becomes a child (winner or loser) of another shared-prefix rule $U_2 \cdot (U \cdot V_i)$? Specifically, is suffix-only head-core factorization closed under appending non-constant children?
5. **Worked instantiation on the pinned RLE1 transducer:** Evaluate $r_S(U)$, $\kappa_S(U)$, $c_U$, $H_S(U)$, and the co-synchronization dichotomy on the $q$-symbol run-length escape transducer $\mathrm{RLE1}(q)$ pinned in `sources/registry.tsv` (`mibz2-rle1-pilot`).

## 2. Source Pins and Provenance

- **Pinned seed source (in `sources/registry.tsv`):** `mibz2-rle1-pilot`, `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md` (and `pilot.py`): definition of $\mathrm{RLE1}(q)$ with $4q+1$ byte-output states ($S$, $(c, 1..3)$, $P(c)$).
- **Motivating provenance (not a replacement for standalone definitions):** `lmmx/mibz2` commit `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md` (shared-prefix phase families $U \cdot V_i$ and the question of representing $U$'s action once across $k$ children).
- **Relationship to live sibling investigations:** Separate from and complementary to `composition-and-summaries--shared-prefix-transducer-actions` and `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker` (which treat scalar/monoid child payloads and decoder-vs-construction-move equivalence) and `construction-discovery--phase-native-shared-prefix-slp` (which treats identity-transducer phase-SLP reverse-scan ownership and birth geometry). This investigation treats word-valued ($\Gamma^*$) stateful transducer output sharing across multiple entering states.

## 3. Hypotheses Frozen Before Checking

- **H1 (Four-corner and full $(r, \kappa)$ independence):** For every $n \ge 2$ and every $(r, \kappa) \in \{1, \dots, n\}^2$, there exists a minimal complete deterministic sequential transducer on $n$ states over binary input and binary output alphabets and a word $U$ with $r_Q(U) = r$ and $\kappa_Q(U) = \kappa$.
- **H2 (Exact pairwise reduction of $H_S$):** For every word $U$ and non-empty $S \subseteq Q$, $H_S(U) = \max_{q_1, q_2 \in S} H_{\{q_1, q_2\}}(U)$ exactly.
- **H3 (Exact co-synchronization pair-cycle dichotomy):** $\sup_{U \in \Sigma^*} H_S(U) = \infty$ if and only if in the product automaton $A_2$ restricted to pairs $R_2$ reachable from $S \times S$, some reachable pair $(r_1, r_2)$ admits a cycle $C \in \Sigma^+$ with $|\omega(r_1, C)| + |\omega(r_2, C)| > 0$ satisfying either:
  - **(Type I)** $\omega(r_1, C) \neq \omega(r_2, C)$, or
  - **(Type II)** $\omega(r_1, C) = \omega(r_2, C) = u \neq \varepsilon$ and there exists $Z \in \Sigma^*$ such that ${}^\omega u \cdot \omega(r_1, Z) \neq {}^\omega u \cdot \omega(r_2, Z)$ (equivalently $\omega(r_1, Z)\,\omega(r_2, Z)^{-1} \notin \langle \mathrm{prim}(u) \rangle$ in the free group $F(\Gamma)$).
  Moreover, Type I and Type II are both decidable in polynomial time via SCC free-group potentials and cyclic-phase BFS, and when neither occurs, $\sup_{U \in \Sigma^*} H_S(U) = \max_{|U| \le |R_2 \setminus \Delta_Q|} H_S(U) \le |Q|(|Q|-1)\,L_{\max}$.
- **H4 (Prepend monotonicity and interior-core nesting obstruction):** Under any prepend $P \cdot U$ with $S = Q$, $c_U$ survives as a suffix of $c_{PU}$ ($|c_{PU}| \ge |c_U|$), whereas $H_Q(P \cdot U)$ can strictly increase if $P$ does not synchronize; under appending a non-constant suffix $V_i$ when $r_S(U) > 1$, $c_U$ ceases to be a suffix and becomes an interior shared factor (so suffix-only $(h, c)$ representations are not closed under nesting and lose linear shared length unless lifted to a 3-part / factored span representation).
- **H5 (RLE1 instantiation):** For $\mathrm{RLE1}(q)$ ($q \ge 2$), $\sup_{U \in \Sigma^*} H_Q(U) = \infty$ via Type II on monochromatic cycles $c^5$ followed by a differing byte $d \neq c$ (e.g. $U_m = 0^{5m} 1$ has $c_{U_m} = \varepsilon$ and $H_Q(U_m) = 4m+1$), while every word $U = U_1 U_2$ beginning with a synchronizing prefix $U_1$ (such as $010$ for $q = 2$, which has $r_Q(010) = 1$ and $\kappa_Q(010) = 3$) achieves $H_Q(U_1 U_2) \le \max_q |\omega(q, U_1)|$ independent of $|U_2|$.

## 4. Frozen Stop Test and Effort Budget

- **Completeness and accuracy rule:** Every stated law, equivalence, obstruction, and complexity claim must have a complete self-contained mathematical proof (no unproved gaps or hand-waved edge cases), verified against a self-contained standard-library Python checker (`library/realisations/shared-core-transducer-checker/checker.py`) that:
  1. Verifies H1 across all $(r, \kappa) \in \{1, \dots, n\}^2$ for $n = 2, 3, 4, 5$, including minimality of every constructed transducer (explicit distinguishing words for all state pairs).
  2. Cross-checks the exact polynomial-time Type I + Type II decision procedure (H3) against brute-force enumeration of $H_S(U)$ over at least 1,000 random and adversarial deterministic sequential transducers (2–4 states, including silent transitions, multi-symbol outputs, delayed/buffered outputs, cyclic-root SCCs, non-cyclic SCCs, and periodic-prefix-breaking tails), verifying zero discrepancies and verifying the exact cycle-deletion identity $H(PCZ) = H(PZ)$ and the $|R_2 \setminus \Delta_Q|$ length bound on all bounded instances.
  3. Verifies every counterexample and obstruction (strict output-sync without state-sync, prepend head growth, interior-core collapse on nesting, and non-simple-cycle Type I witness where every simple cycle at $p_0$ agrees yet a rotated/composed cycle disagrees).
  4. Verifies all $\mathrm{RLE1}(q)$ calculations for $q = 2, 3$ (synchronizing words, minimal synchronizing length, $r_Q$, $\kappa_Q$, $H_Q$, and Type II infinite family $0^{5m}1$).
- **Finite effort budget:** One bounded session; standard-library Python only; exhaustive/random test suite runtime under 30 seconds; no external software or workstation runs.
- **Deliverables:** Standalone mathematical records in `library/laws/shared-prefix-output-core-factorization.{md,toml}` and `library/constructions/shared-core-transducer-factorization.md`, verified checker and test suite in `library/realisations/shared-core-transducer-checker/`, this append-only investigation log and `findings.tsv`, and a concise delta in `frontier/deltas/`.

## 5. Investigation Log

- **2026-12-09 (init):** Claim acquired (`transducers-and-sequential-functions--shared-prefix-output-core-factorization`), hypotheses H1–H5 and stop test frozen prior to implementing the checker. Next: implement the exact decision algorithm and adversarial/exhaustive test suite to stress-test H1–H5.

- **2026-12-09 (verification and refinements):**
  - Implemented `library/realisations/shared-core-transducer-checker/checker.py` (stdlib Python 3) and ran `python3 -W error library/realisations/shared-core-transducer-checker/checker.py`: all checks passed in ~4 s with zero warnings and zero discrepancies.
  - **H1 confirmed:** Verified all 54 pairs $(r, \kappa) \in \{1, \dots, n\}^2$ for $n = 2..5$ on minimal binary-alphabet transducers $T_{n, r, \kappa}$.
  - **H2 confirmed:** Exact identity $H_S(U) = \max_{q_1, q_2 \in S} H_{\{q_1, q_2\}}(U)$ proved and verified on 1,000 random $(T, U)$ instances.
  - **H3 confirmed and sharpened:** Proved exact SCC free-group potential criterion (Type I) and cyclic-phase BFS criterion (Type II), plus exact cycle-deletion invariance $H_{\{q_1, q_2\}}(PCZ) = H_{\{q_1, q_2\}}(PZ)$ and the ordered-pair bound $|R_2 \setminus \Delta_Q|$. Discovered two sharp pitfalls caught and proved explicitly:
    1. Checking only simple cycles at a single SCC root $p_0$ is insufficient for Type I: in $T_{\mathrm{rot}}$, $ab$ agrees at $(0, 1)$ ($\texttt{010} = \texttt{010}$) while the rotated cycle $ba$ at $(2, 3)$ disagrees ($\texttt{100} \neq \texttt{001}$); the conjugated-potential commutation check $\widetilde{\Delta}(p) \in C_{F(\Gamma)}(H_0)$ catches it exactly.
    2. Ordered pairs $|R_2 \setminus \Delta_Q|$ (not unordered pairs) are needed for the finite-length realization bound: the 2-state swap-commuting transducer ($\omega(0, a) = \texttt{00}, \omega(1, a) = \texttt{0}$) is bounded with $\sup H = 1$ achieved at length $1$, whereas $|{\text{unordered}}| - 1 = 0$.
    Cross-checked across 1,500 seeded random transducers against brute-force enumeration: 407 bounded, 940 Type I, 153 Type II, 2,035 cycle deletions verified, 0 discrepancies.
  - **H4 confirmed:** Proved unconditional survival of $c_{U, Q}$ under prepends with strict head-growth witness ($H_Q(01) = 2 > 1 = H_Q(1)$), restricted-$S$ prepend collapse on $\mathrm{RLE1}(q)$ ($H_{S_{\mathrm{lit}}}(0^{5m}1) = 0 \to H_{S_{\mathrm{lit}}}(0^{5m+1}1) = 4m+2$), and interior-core nesting obstruction when $r_S(U) > 1$ (rescued by 3-part factored spans).
  - **H5 confirmed and strengthened:** Verified $\mathrm{RLE1}(q)$ for $q = 2, 3, 4$ ($|Q| = 9, 13, 17$): exact minimum synchronizing length $3$ ($010$: $r_Q = 1, \kappa_Q = 3, c = \texttt{0}, H_Q = 2$), $(2, 0, 0, 1)$ achieving $r_Q = 1, \kappa_Q = q + 2, H_Q = 3$ for $q \ge 3$, and discovered that $\mathrm{RLE1}(q)$ exhibits **both** Type I equal-length disagreeing cycles ($(0^4 1^5)^2$, length $17$ vs $17$) **and** Type II monochromatic-break families ($0^{5m}1$).
  - **Stop test satisfied:** Complete proofs landed in `library/laws/shared-prefix-output-core-factorization.{md,toml}` and `library/constructions/shared-core-transducer-factorization.md`; checker landed in `library/realisations/shared-core-transducer-checker/`.
