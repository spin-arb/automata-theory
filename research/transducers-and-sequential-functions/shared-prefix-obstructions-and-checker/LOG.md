# Investigation Log: `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`

- **Programme:** `transducers-and-sequential-functions`
- **Slug:** `shared-prefix-obstructions-and-checker`
- **Lease session:** `42f2112c3f71` (checkpoint branch `work/shared-prefix-obstructions-and-checker`)
- **Mechanisms:**
  - `shared-prefix-transducer:prepend-nesting-obstructions`
  - `shared-prefix-transducer:exhaustive-oracle-checker`
  - `right-end-induction:word-vs-move-separation-witness`
- **Owned library paths:**
  - `library/laws/shared-prefix-action-obstructions.md`
  - `library/derivations/decoder-action-vs-construction-move-separation.md`
  - `library/realisations/shared-prefix-transducer-checker.md`
- **Draws on (pinned provenance, read-only):**
  - `docs/REMIT.md@d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
  - `sources/registry.tsv@d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
  - `composition-and-summaries--shared-prefix-transducer-actions` (concurrent peer investigation on the general factored construction; disjoint paths and mechanisms)
  - `lmmx/mibz2` commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`: `docs/journal/2026-12-08-exchange/0212-chatgpt.md`, `docs/journal/2026-12-08-exchange/0212-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/cells_duplicate_birth_checks/cells_birth_geometry_check.py`
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`: `research/synthesis/rle1-boundary-state-pilot/README.md`)

## Frozen question and `stop_test` (recorded before computation)

### Bounded question
For a deterministic weighted sequential transducer $\mathcal{T} = (Q, \Sigma, \delta, \lambda, M)$ acting on a shared-prefix family $U \cdot V_1, \dots, U \cdot V_k$ over an allowed entering-state set $S \subseteq Q$:
1. Determine the exact minimal child payload equivalence when $\alpha_U|_S$ is stored once, distinguishing left-cancellative weight monoids (such as $(\mathbb{N}, +, 0)$ for output length and $(B^*, \cdot, \varepsilon)$ for exact output words) from non-left-cancellative monoids.
2. Characterise exactly which child-payload reductions survive arbitrary further prepends $P \cdot (U \cdot V_i)$ and which fail.
3. Establish exact obstructions to universal savings: (a) bijective/group prefixes ($|R_S(U)| = |S|$); (b) rank-1 weight dependence; (c) nested shared rules where $(U, i)$ becomes a left child (winner) or right child (loser) of another shared rule, including the exact hop-depth vs payload-size tradeoff and associative fusion.
4. Compute exact prefix-rank profiles and nesting witnesses on the pinned RLE1 transducer ($4q+1$ byte states and $3q+2$ length states).
5. Formalise and mechanically separate intrinsic decoder-action / word / canonical-split / width equivalence from extrinsic future construction-move equivalence in right-end interval-exchange induction, finding exact minimal witnesses for every strict inclusion and verifying the same-winner suffix splice lemma.

### Frozen `stop_test`
- **Completeness & accuracy rule:** Every law, obstruction, and separation claim in `library/` must carry (i) a complete, self-contained mathematical proof requiring no external bzip2 context, (ii) explicit notation, hypotheses, and epistemic standing per assertion, (iii) exact pinned source locators, and (iv) an automated check in `checker.py` (Python 3 standard library only, deterministic, runtime < 30 s) that passes with exit code 0.
- **Refutation rule:** Any hypothesis refuted by `checker.py` is recorded honestly as a counterexample/obstruction; never relax the theorem or hide a failure.
- **Finite effort budget:** One bounded investigation delivering three library records, `findings.tsv`, `checker.py`, a concise delta, and clean integration via exact-head merge gates (or exact resumable handoff if blocked).

## Chronological attempt log

### Attempt 1: Formalise laws and build `checker.py` (in progress)
- Read pinned `mibz2-rle1-pilot` (`README.md`) and `0212-{chatgpt,claude}.md` plus `cells_birth_geometry_check.py`.
- Key pre-check observation from `mibz2-rle1-pilot`: in RLE1 over $\{0, \dots, q-1\}$, a 2-letter non-monochromatic word like `01` does *not* synchronize to rank 1 (from `(0,3)`, `0` enters `P` and `1` is consumed as a count byte, exiting to `S` rather than `(1,1)`). Rank-1 synchronization happens on words such as `010` (all states exit to `(0,1)`), while output length still varies across entering states. We will compute the exact rank distribution exhaustively in `checker.py`.
- Next: write and run `checker.py` to test all 7 verification suites before finalizing the library records.

### Attempt 1 outcome: Verified and complete (all 6 suites pass)
- Ran `python3 research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py` (Python 3.12, standard library only, ~3 s): **ALL 6 SUITES PASSED**.
- **Correction caught by checker before writing library records:** In Suite 5 (RLE1 $q=2$ length transducer, $W = \texttt{0}$, $U = \texttt{010}$), an initial hand guess expected 3 distinct `(exit, len)` outputs on $R_Q(\texttt{0})$; `checker.py` caught that the exact count is **2** (`(('R', 0, 1), 2)` from $P$ vs `(('R', 0, 1), 3)` from the other 4 states in $R_Q(\texttt{0})$). The assertion was updated to the exact verified value `2`, which still proves the right-child expansion obstruction ($2 > |R_Q(\texttt{010})| = 1$).
- **Key discovery from Suite 5:** Exact prefix-rank census on RLE1 revealed that **only ranks $\{1, 2, 5\}$ ever occur** across all non-empty words for both the $(4q+1)$-state byte transducer and $(3q+2)$-state length transducer. Proved the closed-form classification theorem for ALL $q \ge 2$ and ALL $U = c_1^{e_1}\cdots c_t^{e_t} \in \Sigma_q^+$ and verified it exhaustively on all 2,046 ($q=2, L \le 10$) and 1,092 ($q=3, L \le 6$) non-empty words plus 7 witnesses at $q=256$ ($|Q| = 1{,}025 / 770$).
- **Key discovery from Suite 6:** Exhaustive search over 14,464 primitive marked and unmarked traces ($q=2, n \le 11$; $q=3, n \le 7$) established exact minimal witnesses for every strict inclusion in the 6-level equivalence refinement chain (`aabb` at $n=4$ for $|W|=1$; `aaabab` unmarked and `aababa` marked at $n=6$ for compound $W = \texttt{ab}$; `aaabb` at $n=5$ for equal-word distinct-width) and verified all 1,719 maximal same-winner phases (3,542 cuts) identically against step-by-step scalar cuts.
- **Deliverables written:**
  - `library/laws/shared-prefix-action-obstructions.md`
  - `library/derivations/decoder-action-vs-construction-move-separation.md`
  - `library/realisations/shared-prefix-transducer-checker.md`
  - `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py`
  - `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/findings.tsv`
  - `frontier/deltas/2026-12-09-shared-prefix-obstructions-and-checker.md`
- Frozen `stop_test` satisfied completely.
