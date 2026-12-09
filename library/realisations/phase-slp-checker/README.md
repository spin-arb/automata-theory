# Phase-SLP and Right-End Induction Reference Checker

- **id:** `phase-slp-checker`
- **kind:** `realisation`
- **notation:** Python 3 standard-library reference implementation `check_phase_slp.py` implementing `PhaseSLP`, `reverse_scan_evaluate`, `run_right_end_induction`, `build_phase_width_word`, and `build_general_phase_word`.
- **standing:** `checked` (all deterministic, exhaustive, and seeded randomized checks executed and passed with 0 assertion failures).
- **statement:** Executable reference checker verifying all five laws in `phase-slp-reverse-scan-and-inlining-laws` and all three theorems plus the adversarial $\Omega(k)$ family in `right-end-induction-births-and-phase-widths`.
- **hypotheses:** Python 3.10+ standard library only; no third-party dependencies or external data files required.
- **sources:**
  - `library/structures/phase-native-shared-prefix-slp.md`
  - `library/laws/phase-slp-reverse-scan-and-inlining-laws.md`
  - `library/derivations/right-end-induction-births-and-phase-widths.md`
- **dependencies:** `phase-native-shared-prefix-slp`, `phase-slp-reverse-scan-and-inlining-laws`, `right-end-induction-births-and-phase-widths`.

---

## Running the Checker

```bash
python3 library/realisations/phase-slp-checker/check_phase_slp.py
```

## Verified Scope (Deterministic Seed `20261209`)

1. **Law 1 (Reverse-scan balance & tightness):**
   - Squaring chain ($n \in \{2, 3, 5, 10\}$): exact $Q = s$ at every intermediate step $s = 1 \dots n - 1$, $Q_{\text{total}} = n - 1$.
   - Minimal $k = 2$ non-consecutive left-operand witness (`abcdabcabd`): verifies non-consecutive left references `[8, 6, 5]` to shared prefix `U` and exact first-encounter reconstruction.
2. **Law 2 (Multiplicity copy-delta):**
   - Exact $\Delta Q = (m - 1)(1 - d)$ across all $m \in \{2, \dots, 6\}$ and $d \in \{0, 1, 2\}$.
3. **Law 3 (Storage-capacity separation):**
   - Single-phase $2k$ local deferred-copy burst for $k \in \{1, 2, 3, 5, 8\}$ while global $Q \le s$ holds throughout.
4. **Law 4 ($L$-threshold inlining trichotomy):**
   - Exact zero-copy prefix for $|U| = 3 < L = 6$ (mixed split) and $|U| = 6 = L$ (boundary), vs. $m - 1 = 2$ prefix copies for $|U| = 7 > L$ ($m = 3$).
5. **Laws 1–3 randomized stress:**
   - 2,000 randomized phase-SLPs (6,126 virtual node expansions): checks $Q = s + 1 - F - A \le s$, open-interval partition disjointness, non-overlapping copy spans, LIFO exact string reconstruction, and `dispatch_ops == s_total` at every single step.
6. **Law 5 (Dispatch dichotomy):**
   - Depth-50 nested phase-SLP reverse-scan expansion uses exactly `s_total` $O(1)$ dispatches.
   - Depth-$d$ nested 2-state parity transducer chain ($d = 1 \dots 20$): flipping any single level $t \in \{0, \dots, d - 1\}$ flips the exit state for both entering states $q \in \{0, 1\}$.
7. **Derivations 1–2 (Formal births & live-twin adjacency):**
   - All 2,044 binary sentinel words of length $2 \dots 10$, all 3,276 ternary sentinel words of length $2 \dots 7$, and 500 random sentinel words of length $10 \dots 40$ over alphabets of size $2 \dots 5$ (5,820 words, 50,233 formal births with 0 duplicates, 2,636 live-twin births with 100% strict left-order and image-order contiguity).
8. **Derivation 3 (Universal phase-width realisability & $\Omega(k)$ lower bound):**
   - 339 explicit 5-symbol BWT constructions over $\{\$, a, b, c, d\}$ verifying exact winner width $W$ and absorbed loser-width sequences across $W < M$, $W = M$, $W = M + 1$, and $W > M + 1$, plus full fixed-$W$ adversarial witness families for $k = 6$ and $k = 10$ across every probe index $t \in \{0, \dots, k - 1\}$.
