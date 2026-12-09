# Executable reference checker for shared-prefix weighted transducer laws and decoder-vs-construction separation

- **id:** `shared-prefix-transducer-checker`
- **kind:** `realisation`
- **notation:** Python 3 standard-library reference implementation of `WeightedTransducer(states, alphabet, delta, lam, op, zero)`, exact RLE1 byte ($4q+1$) and length ($3q+2$) transducers, flat / unflattened / fused shared-prefix DAG evaluators, and exact marked/unmarked right-end interval-exchange induction with macro-splice verification.
- **standing:** **Checked** — deterministic, zero external dependencies, passes all 6 suites with exit code 0 in ~3 s on Python 3.12.
- **statement:** Provides a self-contained, reusable oracle script at `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py` that exhaustively verifies every theorem, obstruction, minimal counterexample, RLE1 rank classification, and right-end induction separation stated in `library/laws/shared-prefix-action-obstructions.md` and `library/derivations/decoder-action-vs-construction-move-separation.md`.
- **hypotheses:** Python 3.10+ standard library only.
- **sources:**
  - `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py` (this investigation).
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`).
  - `lmmx/mibz2` commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/cells_duplicate_birth_checks/cells_birth_geometry_check.py`.
- **dependencies:** `library/laws/shared-prefix-action-obstructions.md`, `library/derivations/decoder-action-vs-construction-move-separation.md`.

---

## Usage

From the repository root:

```sh
python3 research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py
```

Exits with code `0` and prints `ALL 6 SUITES PASSED.` only when every exhaustive assertion holds.

## Verification coverage

| Suite | Mathematical target | Scope & exact counts verified |
|---|---|---|
| **Suite 1** | Law 1 (minimal child payload & left-cancellativity dichotomy) | 47,250 $(S, U, V_1, V_2)$ checks on 3-state transducers over $(\mathbb{N}, +, 0)$ and $(B^*, \cdot, \varepsilon)$; 1-state/2-weight minimal non-left-cancellative witness over $(\{0,1\}, \max, 0)$; 10,125 general-monoid left-translation fibre checks on a 2-state saturating-at-2 transducer (1,632 strict collapses below $R_S(U)$). |
| **Suite 2** | Law 2 (prepend-survival exact criterion) | Minimal 2-state left-cancellative context-failure witness ($S = \{0\}, U = b, P = a, V_1 = \varepsilon, V_2 = b$); 2,401 exhaustive iff checks on a 3-state transducer; minimal 2-state non-left-cancellative witness where $R_S(U) = R_S^{\mathrm{pre}}(U)$ yet prepending breaks collapse; 17,655 associativity-survival checks when $S = \mathrm{Reach}(S)$. |
| **Suite 3** | Law 3 (bijective zero-savings obstruction) | 2-state parity weighted transducer: all 511 words of length $\le 8$ checked to have $|R_Q(U)| = 2 = |Q|$, preserving all 25 distinct child actions of length $\le 4$. |
| **Suite 4** | Law 4 (nested shared-prefix DAGs) | 1,600 left-child rank-monotonicity checks; 2-state right-child rank-expansion witness at 2-hop dispatch; associative fusion $W(UV) = (WU)V$; depth-$D$ unflattened hop scaling verified to equal $D + 1$ for $D \in \{1, 2, 4, 8, 16, 32\}$ against 2-hop flattened evaluation. |
| **Suite 5** | Law 5 (RLE1 exact rank classification & action witnesses) | Cross-check of $4q+1$ byte and $3q+2$ length RLE1 transducers against scalar `unrle` for all words up to length 10 ($q = 2$) and length 6 ($q = 3$); exhaustive verification of the closed-form $\{1, 2, 5\}$ rank theorem across all 2,046 ($q = 2$) and 1,092 ($q = 3$) non-empty words; 7 witnesses at $q = 256$ ($|Q| = 1{,}025$ / $770$); RLE1 right-child expansion witness ($W = \texttt{0}, U = \texttt{010}$); shortest equal-full-action pair (`01001` vs `01101`) and shortest $R_Q(\texttt{010})$-only pair (`001` vs `101`). |
| **Suite 6** | Separation theorem & same-winner splice lemma | All 14,464 primitive marked and unmarked traces ($q = 2, n \le 11$; $q = 3, n \le 7$); 1,719 maximal same-winner phases (3,542 cuts) verified identically against step-by-step scalar cuts; exact minimal witnesses for every strict inclusion in the 6-level hierarchy (`aabb`, `aaabab`, `aababa`, `aaabb`); all 21 witnesses of the 02:12 family ($W = \texttt{ab}$ and $W_k = \texttt{a(bc)}^k$ for $k = 1 \dots 20$). |

## Reusable components

Downstream investigations can import directly from `checker.py`:
- `WeightedTransducer`: arbitrary deterministic weighted sequential transducer over any associative monoid `(op, zero)`, with `run_word`, `action_on`, `reachable_exits`, and `forward_closure`.
- `make_rle1_byte_transducer(q)` and `make_rle1_length_transducer(q)`: exact $4q+1$ and $3q+2$ RLE1 transducers verified against `unrle_reference`.
- `trace_right_end(text, marked)`: exact right-end interval-exchange tracer recording canonical splits, first parents, simultaneous equal-word bands, and verifying maximal same-winner suffix splices.
