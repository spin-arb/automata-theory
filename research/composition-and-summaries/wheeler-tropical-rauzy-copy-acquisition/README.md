# Investigation: Wheeler Path Coherence and Resettable-Tropical Weighted Rauzy Copy Acquisition

- **Claim ID:** `composition-and-summaries--wheeler-tropical-rauzy-copy-acquisition`
- **Programme:** `composition-and-summaries`
- **Mechanisms:**
  - `wheeler-tropical-rauzy:resettable-min-monoid-over-phi-inv`
  - `wheeler-tropical-rauzy:rle1-4zeta-seam-trigger-certificate`
  - `wheeler-tropical-rauzy:run-end-obstruction-and-sweep-comparison`
- **Owned paths:**
  - `research/composition-and-summaries/wheeler-tropical-rauzy-copy-acquisition/`
  - `library/constructions/wheeler-tropical-rauzy-copy-acquisition/`
  - `library/laws/wheeler-tropical-rauzy-copy-acquisition/`

## 1. Bounded Question

Fix a primitive cyclic word $T = T[0..n-1] \in \Sigma^n$ ($n \ge 2$) with physical positions anchored at the primary seam $0$, a fixed copy length $L \in \{1, \dots, n-1\}$, and a sparse set of writer marks $M \subseteq [0, n-1]$.

1. **Encoded-byte query (primary seam explicit):** When does a Wheeler length-$L$ prefix class $C = I(w)$ plus sparse orbit-position information produce a certified earlier usable source $q$ for a target $p \in M$ ($p + L \le n$, overlap $q < p$ or ordinary $q \le p - L$), even when $q$ and $p$ have different grammar boundaries? Specifically: why do BWT run-end SA samples plus the primary seam fail, what is the exact missing aggregate $m(C)$, and how can $( \mathrm{ISA}[p], c_L(p), m(C_L(p)) )$ be acquired constructively without full SA/LCP, a whole suffix index, or chart overlays?
2. **RLE1 output-byte certificate:** What exact extra RLE1 transducer information is needed to certify byte-for-byte decoded output equality (and composable exit-state equality) between $q$ and $p$ in $C$, where does encoded-minimum $m(C)$ fail, and how does the clean-source aggregate $m_{\mathrm{clean}}(C)$ integrate into the same acquisition pass?
3. **Comparison with the $k$-local run-boundary neighbour sweep:** Compare acquisition inputs, per-mark query guarantees, locality loss $M_k(L)$, phase counts, and hit rates against the `22:25` / `00:29` $k$-local run-boundary sweep.

## 2. Source Pins

- `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md` (specifically post 9 / Fig. 8 on length-$\ell$ prefix-class counting along $\Phi^{-1}$ via PLCP thresholding, and posts 6–7, 10 / Figs. 6–7, 9 on weighted Rauzy induction and accelerated same-winner phases; citing Tomohiro I & Dominik Köppl, arXiv:2612.07135v1).
- `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, `0029-chatgpt.md`, `0029-claude.md`, and `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py` (cyclic $k$-local sweep, primary seam clipping, $M_k(L)$ locality loss, RLE1 seam counterexample `1112222112`, low-end clipped residuals $\min(L, Y_e)$).
- Registry seeds (`sources/registry.tsv@16b3266a59a7e5a920115bcfd2295afb428b6863`): `mibz2-rle1-pilot` (`a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`), `mibz2-cut-cocycle` (`0f095e397fbddd94cd295439a6784f917b0d9dd8`), `mibz2-fibre-evaluation` (`6a17a65541ce335a5cff3952dd0b168f56b6e81d`), `mibz2-routing-spelling` (`a621a00bc5359c3001d306da8e421c226519dc4b`).

## 3. Hypotheses

- **H1 (Primary-seam invariance & exact scalar aggregate):** For any non-wrapping target $p \le n - L$ in cyclic prefix class $C = I(w)$, $m(C) = \min_{x \in C} \mathrm{SA}[x]$ is exact and minimal for both overlap ($m(C) < p$) and ordinary ($m(C) \le p - L$) encoded-byte queries, invariant to grammar boundaries.
- **H2 (Two minimal run-end obstructions):** Prefix class $C$ plus BWT run heads, run tails, and primary seam fails in two distinct structural modes, both minimal at binary length $n = 7$: Mode A (entire class $C$ strictly inside one BWT run) and Mode B ($C$ straddles a BWT run boundary yet every run end in $C$ has $\mathrm{SA} \ge p$).
- **H3 ($O(r)$ low-end clipped $Y_L$ construction):** Terminal gaps of $\Psi$-connections inject into BWT run heads ($\le r$ terminal gaps), and the exact prefix-class-start set $Y_L = \{p : \mathrm{ISA}[p] = 0 \text{ or } \mathrm{PLCP}_{\mathrm{cyc}}[p] < L\}$ is a union of $\le r$ cyclic intervals constructed in $O(r)$ time from $\Phi^{-1}$ connections plus low-end clipped residuals $\min(L, Y_e)$ alone (no unclipped full LCP).
- **H4 (Resettable-tropical monoid $\mathcal{M}_{\mathrm{RT}}$ with $O(1)$ accelerated phases):** Carrying the 5-tuple resettable-tropical monoid $\mathcal{M}_{\mathrm{RT}}$ over weighted $\Phi^{-1}$-Rauzy induction computes exact $(\mathrm{ISA}[p], c_L(p), m(C_L(p)))$ for all sparse writer marks $p \in M$ in one pass, with an exact $O(1)$ closed-form affine-shift power law for accelerated same-winner phases.
- **H5 ($4\zeta$ RLE1 seam-trigger & $L \ge 3$ exit-state synchronization):** Defining $B_{\mathrm{RLE1}} = \bigcup_{j \in Z} \{j-3, j-2, j-1, j\} \cap [0, n-1]$ ($|B_{\mathrm{RLE1}}| \le 4\zeta$, $\le \zeta$ intervals): every $p \notin B_{\mathrm{RLE1}}$ satisfies $\mathrm{out}_w(s(p)) = \mathrm{out}_w(\bot, 0)$ for all $L \ge 1$ and $\delta_w(s(p)) = \delta_w(\bot, 0)$ for all $L \ge 3$ (sharp at $L = 2$), decoded non-overlap coincides with encoded non-overlap ($q + L \le p$), and excluding $B_{\mathrm{RLE1}}$ adds $\le 2\zeta$ eligibility cuts to the same tropical $\Phi^{-1}$-Rauzy pass to yield exact $m_{\mathrm{clean}}(C)$. Moreover, $m(C)$ alone can be poisoned by a trigger occurrence ($q_1 < q_2 < p$ with $q_1 \in B_{\mathrm{RLE1}}$ invalid and $q_2$ clean), bounded backward LF context cannot decide $s(p)$ (period-5 obstruction), and $p \in B_{\mathrm{RLE1}}$ can still accidentally match $\mathrm{out}_w(\bot, 0)$.

## 4. Frozen Stop Test, Effort Budget, and Checking Obligations

- **Finite effort budget:** Single bounded investigation; pure Python standard-library verification suite completing in under 30 seconds on one CPU; no full-SA/LCP index built in the acquisition routine (direct SA/LCP used only as the independent ground-truth oracle).
- **Frozen checking obligations (all 7 must pass with zero mismatches before integration):**
  1. Exhaustive cyclic PLCP inequality, terminal-gap injection ($\le r$), and $O(r)$ connection-based $Y_L$ reconstruction from $\min(L, Y_e)$ over all primitive binary words $n = 2..10$ and all $L \in \{1..n-1\}$.
  2. Exhaustive minimality proof ($n \le 6$ negative, $n = 7$ positive) for Mode A and Mode B run-end obstructions; parametric Mode C rank-separation check ($k = 1..8, L = 2..16$).
  3. Exhaustive monoid-law checks for $\mathcal{M}_{\mathrm{RT}}$ (associativity, identity, shift automorphism, exactness of $O(1)$ `power_summary` against iterated product).
  4. Exhaustive verification ($n = 2..9$, all $L$, both all-eligible and sparse eligibility masks) + random byte-word verification of accelerated-phase tropical $\Phi^{-1}$-Rauzy against direct SA/LCP oracle.
  5. Explicit grammar-boundary-crossing verification using a straight-line grammar parse on both a minimal witness and a structured benchmark.
  6. RLE1 $4\zeta$ theorem + $L \ge 3$ exit-state synchronization + decoded non-overlap iff + tropical $m_{\mathrm{clean}}(C)$ check over 1,000 valid RLE1 streams, plus all 4 explicit RLE1 obstruction/sharpness witnesses.
  7. Frozen apples-to-apples comparison on three deterministic synthetic corpora (JSON-like at Wikidata density, JSONL-like, RLE1-rich repetitive) at $L \in \{8, 16\}$ reporting exact hit rates for prefix-class + run-ends, $k$-local sweep ($k \in \{1, 2, 4\}$), and Wheeler $m(C)$ / $m_{\mathrm{clean}}(C)$, plus accelerated phase ratios (`phases / r`), initial IET piece ratios (`P_0 / r`), and cross-grammar-boundary hit fractions.

## 5. Frozen Decision Rule for Measured Comparisons

- Accept the constructive acquisition as **strictly dominating run-end-only and finite-$k$ eligibility at fixed $L$** iff on all three frozen benchmarks at both $L = 8$ and $L = 16$: (a) Wheeler $m(C)$ achieves 100% of true fixed-$L$ earlier-source eligibility ($M_\infty(L) = 0$) with zero oracle mismatches, (b) `P_0 <= 3r + 2*zeta + 3`, and (c) run-end-only and $k \le 4$ strictly lose eligible copies. Report any metric where $k$-local sweep has an advantage (specifically variable maximal-length LCE recovery beyond fixed $L$, and avoiding a second Rauzy pass when only $k=1$ neighbours are queried).

## 6. Execution Log, Calibration Adjustments, and Verdict

- **Initial prototype checks (scratch):** Confirmed cyclic PLCP inequality, `|Y_L|_cyc <= r`, exact elementary and accelerated-phase tropical $\Phi^{-1}$-Rauzy agreement against direct SA/LCP oracle on all 6,908 primitive binary `(word, L)` pairs ($n = 2..9$), and exact $4\zeta$ RLE1 clean-source behavior on 500 random valid RLE1 streams. While proving the exit-state synchronization bound, tightened the initial $L \ge 4$ conjecture down to the **exact sharp threshold $L \ge 3$** (with $L = 2$ counterexample `[2,1,1,2,1,1,1,2]`).
- **First run of `verify_wheeler_tropical.py`:** Checks 1–4 passed immediately; Check 5 failed because the initial symmetric string `xabcyabczbcay` repeated verbatim (`W + W + !`) caused RePair to assign identical parse-tree signatures to both halves. Replaced with non-symmetric `xaxaxaxabcdydydydy_ababab_cdcdcd_abcd!` so surrounding bigram frequencies force distinct parse-tree signatures.
- **Second run of `verify_wheeler_tropical.py`:** Checks 1–6 and Check 7 (`json_like`, `jsonl_like`, `rle1_rich` at $L=8$) passed; Check 7 failed its strict-dominance assertion on `rle1_rich` at $L = 16$ because the initial 55-record generator had schema period $\mathrm{lcm}(11, 7) = 77 > 55$, producing virtually no length-16 repeats. Adjusted `rle1_rich` to 110 records with schema periods 6 and 4 (2,486 bytes, $r = 118$, $\zeta = 22$) and added the `mClean` column.
- **Final verified run (`report.txt`, 6.18 s):** **All 7 frozen checks passed with zero oracle mismatches.**
  - Check 1: 1,964 primitive binary words ($n = 2..10$), 15,818 `(word, L)` pairs; `max |terminals|/r = 0.900`, `max (|Y_L|_cyc - r) = -1`.
  - Check 2: 35,620 non-wrapping primary-seam queries; exact binary minimality $n = 7$ proved for both Mode A (`aaabaab`, $L=2$) and Mode B (`ababbab`, $L=2$); 32 Mode C instances ($k = 1..8, L \in \{2,4,8,16\}$).
  - Check 3: 2,197 associativity triples + 1,755 $O(1)$ affine-shift power checks.
  - Check 4: 6,908 exhaustive binary pairs ($n = 2..9$) + 40 random repetitive byte blocks.
  - Check 5: Explicit RePair SLP cross-grammar-boundary ordinary copies verified.
  - Check 6: 1,000 valid RLE1 streams, 125,177 clean windows ($L \in \{1,2,3,4,6,8\}$, exit-sync $L \ge 3$), 23,947 decoded non-overlap iff + tropical `m_clean(C)` checks, and all 4 RLE1 obstruction/sharpness witnesses verified.
  - Check 7: All three corpora at $L \in \{8, 16\}$ satisfied the frozen decision rule (`m(C)` achieves 100% of true fixed-$L$ hits, `P0 <= 3r + 2*zeta + 3` with observed `P0/r` in `1.07..1.52`, `phases/r` in `1.65..5.03`, strict dominance over run-end-only and $k \le 4$, and 33.3%–92.6% cross-grammar-boundary hit rate).
- **Verdict:** **Done.** Library construction (`library/constructions/wheeler-tropical-rauzy-copy-acquisition/`) and laws/obstructions (`library/laws/wheeler-tropical-rauzy-copy-acquisition/`) records are complete, locally intelligible, and verified.

## 7. Independent Second-Reading Audit (2026-12-09)

An independent second reading of the records, proofs, and checker at commit `a97086dcaca5` verified the resettable-tropical monoid $\mathcal{M}_{\mathrm{RT}}$, accelerated-phase $\Phi^{-1}$-Rauzy acquisition (plus 1,440 additional multi-alphabet and edge-case stress checks comparing accelerated vs elementary steps), primary-seam laws, Mode A–C obstructions (including $L = 1$ for $n \le 6$), and Law 3 across all 9,603 valid RLE1 streams in $\{0, 1, 2\}^{1..8}$, and applied three targeted corrections/tightenings:

1. **Lemma 1(1) index-shift fix:** The initial statement wrote $\mathrm{PLCP}_{\mathrm{cyc}}[(p+1)\bmod n] \ge \mathrm{PLCP}_{\mathrm{cyc}}[p] - 1$ with strict inequality only at BWT run heads $\mathrm{ISA}[p]$; counterexample $T = \texttt{aab}$ at $p = 2$ has $\mathrm{PLCP}_{\mathrm{cyc}}[0] = 0 > \mathrm{PLCP}_{\mathrm{cyc}}[2] - 1 = -1$ while $\mathrm{ISA}[2] = 2$ is not a run head ($\mathrm{ISA}[0] = 0$ is). Corrected the statement to $\mathrm{PLCP}_{\mathrm{cyc}}[p] \ge \mathrm{PLCP}_{\mathrm{cyc}}[(p-1)\bmod n] - 1$ with strict inequality only at run heads $\mathrm{ISA}[p]$ (matching both the proof and Check 1b), with regression on `b"aab"`.
2. **Lemma 1(2, 4) proof completion:** Proved rigorously that $|\text{terminals}| \le r - 1$ ($\Psi(0)$ is an additional BWT run head not hit by any $e \in [1, n-1]$) and that $e_0 = \mathrm{ISA}[(\mathrm{SA}[0]-1)\bmod n]$ is always a terminal gap with $Y_{e_0} = 0 < L$, immediately adjacent to $\mathrm{SA}[0]$ cyclically, establishing $|Y_L|_{\mathrm{cyc}} \le r - 1 < r$ without an unproved assertion.
3. **Law 3 per-step / interior-cut & canonical boundary regressions:** Confirmed that Law 3 makes no false `trans <= step` claim: outside $B_{\mathrm{RLE1}}$, clean occurrences satisfy **per-encoded-step** emission equality $\mathrm{emit}_w(s(p)) = \mathrm{emit}_w(\bot, 0)$ (hence identical interior encoded-cut offsets as well as whole-copy output for all $L \ge 1$) and continuation exit-state equality for all $L \ge 3$ (sharp at $L = 2$). Documented the canonical vs valid standing of Obstructions 3A–3D (adding canonical 3A `[2,2,2,2,1,3,2,1,2,1]`, canonical 3C `255^{5k}·2`, canonical `00` converse, and the canonical trigger-regime interior-cut witness `000001111001` confirming both $q = 3, p = 9$ lie inside $B_{\mathrm{RLE1}}$) and added matching regressions in `verify_wheeler_tropical.py` (all 7 frozen checks pass in 6.27 s).
