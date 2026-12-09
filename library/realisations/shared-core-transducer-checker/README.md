# Shared-Core Transducer Factorization Reference Checker

- **id:** `shared-core-transducer-checker`
- **kind:** `realisation`
- **standing:** `checked` (executable standard-library Python 3 reference implementation and exhaustive/random verification suite)
- **sources:** `library/laws/shared-prefix-output-core-factorization.md`, `library/constructions/shared-core-transducer-factorization.md`, `mibz2-rle1-pilot` (`a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`).
- **dependencies:** Python 3.10+ standard library only.

## Reproduce

```sh
python3 -W error library/realisations/shared-core-transducer-checker/checker.py
```

## What It Checks

1. **Full $(r, \kappa)$ independence (Law 1):** Constructs $T_{n, r, \kappa}$ for all $n \in \{2, 3, 4, 5\}$ and all $(r, \kappa) \in \{1, \dots, n\}^2$ (54 transducers), verifying $r_Q(0) = r$, $\kappa_Q(0) = \kappa$, and minimality (explicit separating word for every state pair).
2. **Exact pairwise identity (Law 2):** Verifies $H_S(U) = \max_{q_1, q_2 \in S} H_{\{q_1, q_2\}}(U)$ across 1,000 random $(T, U)$ instances.
3. **Adversarial witnesses and obstructions (Laws 2–5):**
   - Rotated-cycle Type I witness ($ab$ agrees at $p_0$, $ba$ disagrees at rotated pair);
   - Non-trivial cyclic-potential bounded transducer ($\Delta \neq 1$, $\widetilde{\Delta} \in \langle \texttt{01} \rangle$, $\sup H = 2$);
   - Periodic-tail aligned bounded ($\sup H = 2$) vs misaligned Type II ($\Omega(m)$);
   - Swap-commuting ordered-pair sharpness witness ($\sup H = 1$ achieved at length $1$, showing $|R_2 \setminus \Delta_Q|$ rather than unordered pairs is required);
   - Output-synchronization without state-synchronization ($r_Q(0^m) = 2$, $c_{0^m} = \texttt{0}^m$) and interior-core nesting collapse ($c_{0^m 1} = \varepsilon$);
   - Prepend survival of $c_U$ with strict growth $H_Q(P U) = 2 > 1 = H_Q(U)$.
4. **Co-synchronization dichotomy stress test (Law 3):** Cross-checks `decide_bounded_unshared_head` against brute-force enumeration across 1,500 deterministic seeded random transducers (`seed = 20261209`, 2–3 states, mixed sparse/rich output alphabets): 407 bounded, 940 Type I, 153 Type II, 0 discrepancies; verifies 2,035 cycle deletions $H_{\{q_1, q_2\}}(P C Z) = H_{\{q_1, q_2\}}(P Z)$ and explicit unbounded growth $H_S(P C^m Z)$ on every unbounded instance.
5. **Pinned $\mathrm{RLE1}(q)$ instantiation (Law 6):** For $q \in \{2, 3, 4\}$ ($|Q| = 9, 13, 17$), verifies minimality, exact minimum synchronizing length $3$ ($010$: $r_Q = 1, \kappa_Q = 3, c = \texttt{0}, H_Q = 2$), $(2, 0, 0, 1)$ ($r_Q = 1, \kappa_Q = q + 2, c = \texttt{01}, H_Q = 3$ for $q \ge 3$), equal-length Type I cycle $(0^4 1^5)^2$ ($17$ vs $17$), Type II family $0^{5m} 1$, and $S_{\mathrm{lit}}$ prepend collapse ($H_{S_{\mathrm{lit}}}(0^{5m} 1) = 0 \to H_{S_{\mathrm{lit}}}(0^{5m+1} 1) = 4m + 2$).
