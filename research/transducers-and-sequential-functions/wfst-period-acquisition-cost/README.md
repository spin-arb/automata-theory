# Acquiring minimal affine parameters: transient and cycle costs

- **id:** `wfst-period-acquisition-cost`
- **kind:** counterexample and corrected acquisition bound
- **standing:** independently proved; computational evidence below
- **source pin:** PR #25, `de5ecd5cf954ed9ec80d76e040d4cda1c030e87f`, `library/laws/wfst-affine-period-collapse-and-minimal-cover.md`, statement (3), Theorem 2(2), and section 5's minimal-parameters row; accompanying `library/realisations/wfst_affine_period_collapse_check.py`, `minimal_affine_params_via_quotient`.
- **scope:** only the time to acquire the exact minimal affine representation from a known period word and an available relative-increment quotient. This does not reconsider PR #26's completed Theorem 1 review, PR #25's rank bound or cover theorems, or PR #27's offset inversion.
- **hypotheses:** deterministic finite transducer with integer additive weights; nonempty explicitly given period word `u`; constant-time quotient-transition lookup, addition, equality and table operations. Integer bit complexity is not included in this unit-cost accounting.
- **dependencies:** `check.py` in this directory and the pinned source commit available to Git.

## Frozen investigation rule (2026-12-10)

Finite budget: 45 minutes; one exact unary-tail family, all tail lengths 1 through 32 plus 64, at most one corrected algorithm-cost derivation. Accept a counterexample only if direct output evaluation, the source quotient extractor, and a proof of minimal transient agree. Instrument source transition/output-table reads, rather than timing. Preserve the original source unchanged. Completion requires the correction, regression output, independent scrutiny of the material objection, and ordinary integration or an exact gated handoff.

## Located discrepancy

The source summary and section 5 claim extraction of the full representation `(tau_min, p_min, K_min, T_pref, C_cyc)` in `O(h_D * ell)` time. Theorem 2(2) correctly gives cyclic KMP time `O(h_D * ell)` and *separately* gives backward transient trimming `O(mu_D * ell)`. The executable also discovers and emits every lap before the first repeated quotient state. These operations cannot collectively have the cycle-only bound when `mu_D` is unbounded relative to `h_D`.

## Unary-tail counterexample

For any integer `N >= 1`, use states `{z, 0, ..., N}` and alphabet `{a}`. The reference state `z` is absorbing with weight zero. State `i < N` emits weight one and transitions to `i+1`; state `N` is absorbing with weight zero. Start the relative track pair at `(z, 0)` and take `u=a`.

The increment stream is exactly `1^N 0^infinity`. Its quotient lap preperiod is `mu_D=N` and cycle length is `h_D=1`: the residual streams `1^(N-i) 0^infinity`, for `i=0,...,N`, are pairwise distinct. Its least eventual period is `p_min=1`, drift is `K_min=0`, and its least affine transient is `tau_min=N`. Indeed any earlier suffix contains a one followed by a permanently zero tail, and therefore is not periodic for any positive period. Its offset is `D(j)=min(j,N)` when anchored at zero.

The requested explicit prefix table is `[0,1,...,N]`, of length `N+1`. Merely writing this output takes `Omega(N)` time, while `h_D*ell=1`. Thus the headline bound is false even with the quotient already supplied for free, constant-sized weights, and a one-letter known input period. The obstruction does not depend on the cost of finding the quotient, finding a period in raw text, or any claim about arithmetic on large integers.

## Corrected bound and access ledger

Let `mu_D,h_D` denote the initial quotient class's orbit parameters under a full lap of the **given** word `u`, with `ell=|u|`.

1. With an explicit quotient, the initial class, and `u` supplied, follow full laps until a quotient class repeats. This visits exactly `mu_D+h_D` laps, reads `(mu_D+h_D)*ell` symbol transitions and increments, and records the transient and one cycle.
2. Apply KMP to the cycle of length `h_D*ell`, obtaining its primitive cyclic period `p_min`.
3. Compare the transient backwards against the periodic extension, stopping at the last mismatch. This uses at most `mu_D*ell` comparisons. Form the prefix-sum tables and cycle drift in `O(tau_min+p_min)` additional operations.

The full extraction therefore costs **`O((mu_D+h_D)*ell)` time and working space**, excluding the quotient's storage and construction. Its explicit output has `O(tau_min+p_min)` words. The unary-tail family proves the transient term necessary for this output contract. The cycle-only `O(h_D*ell)` bound is correct for primitive-period extraction once a cycle block is already available; it also bounds the full procedure under an additional `mu_D=O(h_D)` promise, but that promise is absent in the general theorem.

Quotient construction must be charged separately. The source `build_relative_increment_moore_quotient` enumerates all `|Q|^2` ordered pairs and repeatedly refines their signatures. That global preprocessing is not covered by the per-orbit bound. The given period word is likewise an input certificate; finding a periodic stretch in raw text, obtaining its entering pair, or locating a requested text coordinate are distinct acquisition problems. No fast algorithm for any of those problems follows merely from KMP on an already-generated cycle block.

No claim is made that every algorithm returning only three scalar parameters must enumerate the whole transient: a stronger preprocessed oracle or a compressed input/output contract could change that problem. The disproved claim explicitly includes the full prefix and cycle tables.

## Verification and disposition

`python3 research/transducers-and-sequential-functions/wfst-period-acquisition-cost/check.py` passes for all 33 frozen instances (`N=1,...,32,64`). For every instance, the pinned source extractor gives `mu_D=tau_min=N`, `h_D=p_min=1`, and `K_min=0`; it reads each quotient table `N+1` times and writes `N+1` prefix words. Direct transition execution and the independent formula `D(j)=min(j,N)` agree with the reconstructed offsets through `3N+3`. The complete output is in `report.txt`.

The checker loads the exact source from Git without modifying it. If that commit is absent from a checkout, first run `git fetch origin de5ecd5cf954ed9ec80d76e040d4cda1c030e87f`. It deliberately checks the source extractor, not a replacement implementation that merely follows the corrected accounting.

Independent scrutiny and integration disposition are recorded below when completed. The original source assertions and the frozen investigation rule remain unchanged.

### Independent second reading (2026-12-10)

A separate participant read this record through verification and compared it with the pinned source's statement (3), Theorem 2(2), and summary row. The reader independently confirmed that the residual streams prove `mu_D=tau_min=N`, `h_D=p_min=1`, `K_min=0`; that the explicit prefix needs `N+1` words; and that the corrected total bound and separate acquisition ledger have the stated scope. No correction was requested. The executable measurements remain computational evidence from this investigation, rather than a claimed independent rerun.
