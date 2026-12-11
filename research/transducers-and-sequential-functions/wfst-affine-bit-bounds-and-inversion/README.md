# Investigation: WFST Affine Bit-Complexity Lower Bounds, BWT-Suspension Band Cochains, and Output-Offset Inversion

- **Investigation ID:** `transducers-and-sequential-functions--wfst-affine-bit-bounds-and-inversion`
- **Programme:** `transducers-and-sequential-functions`
- **Checkpoint branch:** `work/wfst-affine-bit-bounds-and-inversion`
- **Mechanisms:**
  - `wfst-affine-bounds:multi-stretch-bit-and-comparison-lower-bounds`
  - `wfst-affine-bounds:bwt-suspension-boundary-cochain-and-zero-excess`
  - `wfst-affine-bounds:output-offset-inversion-and-rle1-floor-inverse`
- **Drawn-on provenance (read-only):**
  - `sources/registry.tsv@0502c66654e39bcc3bf8ecaaf550abd1c00a7507`
  - `docs/REMIT.md@0502c66654e39bcc3bf8ecaaf550abd1c00a7507`
  - `library/laws/weighted-transducer-affine-sampling.md@0502c66654e39bcc3bf8ecaaf550abd1c00a7507`
  - Upstream mibz2 journal provenance: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-exchange/1600-chatgpt.md`, `1652-chatgpt.md` §§1–2).

---

## Frozen Bounded Question, Hypotheses, and Stop Test

### Bounded Question
For deterministic additive-weight finite-state transducers $M = (Q, A, \delta, w)$ (with bzip2 RLE1 as the worked example), resolve three complementary facets of the affine-sampling and cut-offset recovery problem that remain open after `library/laws/weighted-transducer-affine-sampling.md`:

1. **Bit-complexity and comparison-model lower bounds charging stretch endpoints and stretch/lap location:** On a single forward chain of length $L$ crossing $M$ heterogeneous stretches (even of period $1$ or period $5$ with zero drift), what is the exact information-theoretic bit lower bound for reproducing exact cut offsets $D(j)$ and the exact comparison-model lower bound for locating the stretch $m(j)$? Does the same $\Omega(M \log(L/M))$-bit lower bound hold natively inside bzip2 RLE1?
2. **BWT-suspension Veech endpoint cycles, band boundary cochains, and independence from intra-run weighted excess:** For a single-cycle cyclic BWT with $r$ maximal runs over $q \ge 2$ occurring letters, prove the exact stratum bound $\kappa \le q - 1$ (and its sharpness via the $3q - 2$ surgery family), the zero-order formula $k_C = |C| - 1 - \mathbf{1}_{0 \in C} - \mathbf{1}_{r \in C}$, the letter-weight spanning theorem for the $(\kappa - 1)$-dimensional peripheral boundary space, the topological identity $\hat{r} - r = \|\partial' w_{\text{row}}\|_{0, \text{new}}$, and prove complete independence between peripheral cohomological obstruction ($\partial(w - \lambda \mathbf{1}) \neq 0$ for all $\lambda$) and intra-run weighted excess ($\hat{r} - r = 0$) via explicit RLE1 witnesses in both directions.
3. **Output-offset-to-cut inversion ($Z \mapsto (j, \rho, q_j)$):** Given a target cumulative output offset $Z$ on a single periodic stretch or $M$-stretch chain, establish exact inversion algorithms and plateau/multiplicity laws across three weight classes: strictly positive ($w \ge 1$), non-negative ($w \ge 0$, including bzip2 RLE1 count byte `0`), and signed ($w \in \mathbb{Z}$), including an exact $O(1)$ table-free closed-form inverse for RLE1 unary stretches $x^m$ ($x \ge 0$).

### Hypotheses and Proof/Checking Obligations
- **H1 (Bit & comparison lower bounds):** Prove $\lceil \log_2 \binom{L-1}{M-1} \rceil$ bits for a 2-state WFST and $\lceil \log_2 \binom{K-1}{M-1} \rceil$ bits ($L = 5K$, $H = 2M + 1$) natively inside bzip2 RLE1, plus $\lceil \log_2 M \rceil$ comparison probes for stretch location. Verify injectivity of $\mathbf{c} \mapsto D_{\mathbf{c}}$ exhaustively on small $(K, M)$ in the executable checker.
- **H2 (BWT-suspension cochains & cohomological separation):** Prove $\kappa \le q - 1$, $k_C = |C| - 1 - \mathbf{1}_{0 \in C} - \mathbf{1}_{r \in C}$, $2g = r + 1 - \kappa$ (checking parity!), sharpness at $n = 3q - 2$ for all $q \ge 2$, letter-weight spanning of $\mathbb{Z}^\kappa_0$, and $\hat{r} - r = \|\partial' w_{\text{row}}\|_{0,\text{new}}$. Construct and verify an explicit RLE1 single-cycle text with $\partial(w - \lambda \mathbf{1}) \neq 0$ for all $\lambda \in \mathbb{Q}$ yet $\hat{r} - r = 0$, and the converse witness with $\partial w = 0$ yet $\hat{r} - r = \Theta(n)$. Verify all identities exhaustively over small single-cycle cyclic BWTs and on $L_q$ for $q = 2, \dots, 20$.
- **H3 (Output-offset inversion & RLE1 unary closed form):** Prove exactness of positive-weight $O(\log(h_s \ell))$ single-stretch and $O(\log M + \log(h_m \ell_m))$ multi-stretch inversion, exactness of canonical $[j_{\min}(Z), j_{\max}(Z)]$ plateau inversion for $w \ge 0$ (including RLE1 plateau bound $\le 2$), exactness of the $O(1)$ closed-form RLE1 unary inverse for all $x \ge 0, \phi \in \{0..4\}, Z \ge 0$, and the $\Theta(n)$ preimage obstruction for signed weights. Exhaustively check the RLE1 unary inverse over all $x \in \{0, \dots, 20\} \cup \{255\}$, $\phi \in \{0..4\}$, $Z \in \{0..200\}$, and check general positive/non-negative/signed inversion on 500 seeded random WFSTs and multi-stretch chains.

### Finite Effort Budget and Stop Test
- **Budget:** One bounded investigation delivering:
  1. `library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md` (Pillars 1 and 2, stand-alone proofs and obstructions);
  2. `library/constructions/wfst-output-offset-inversion.md` (Pillar 3, stand-alone inversion algorithms, closed-form RLE1 unary inverse, and signed-weight obstruction);
  3. `library/realisations/wfst_affine_bit_bounds_and_inversion_check.py` (self-contained standard-library Python 3 verification suite, runtime $< 15$ s);
  4. Append-only `findings.tsv` and one delta.
- **Stop test:** Every theorem and obstruction has a complete proof with explicit hypotheses; every computational check passes with zero failures; `frontier.py check` passes; no unproved claims or silent gaps remain.

---

## Investigation Log

- **2026-12-09 (Entry):** Acquired hold after verifying zero overlap with merged PR #7 (`weighted-transducer-affine-sampling`) and live affine investigations (`wfst-localisation-and-uniform-mean`, `wfst-affine-grammar-separation`, `wfst-affine-period-collapse-and-cover`, `wfst-affine-slope-spectrum-and-covers`, `wfst-birkhoff-and-run-record-collapse`, `wfst-skip-monoid-and-rank-obstruction`). Froze scope, hypotheses, and checking obligations above before writing code or library records.
- **2026-12-09 (Verification & Completion):**
  - Implemented and ran [`library/realisations/wfst_affine_bit_bounds_and_inversion_check.py`](../../../library/realisations/wfst_affine_bit_bounds_and_inversion_check.py):
    - Pillar 1: 202 2-state WFST instances + 109 native RLE1 multi-stretch instances all injective ($\binom{K-1}{M-1}$ distinct profiles), with $r = 9$ constant across $K \in \{9, 10, 25, 50\}$ at $M = 3$; binary-search comparisons exact at $\lceil \log_2 M \rceil$. Note: caught and verified that copy 1 of $9^4 W(\mathbf{c}) \# W(\mathbf{c}) \$$ exits pending, so `#` is consumed as a count byte and copy 2 enters fresh state `(-1, 0)`.
    - Pillar 2: $3q - 2$ sharpness verified for $q = 2 \dots 20$ with explicit closed-form single-cycle LF and $\tau$ decomposition; 2,685 primitive cyclic BWTs exhaustively verified (commutator parity, $\kappa \le q - 1$, integral letter-weight spanning of $\mathbb{Z}^\kappa_0$, exact $\hat{r} - r = \|\partial' w_{\mathrm{row}}\|_{0,\mathrm{new}}$); 7-byte RLE1 separation witness `(2,2,2,2,5,3,3)` ($r = 5, \kappa = 2, g = 2, \partial w = (4,-4), \partial \mathbf{1} = (0,0), \hat{r} - r = 0$) and converse `2^(5m)5` ($\kappa = 1, \partial w = (0), \hat{r} - r = 2m - 1$) verified.
    - Pillar 3: 22,110 exhaustive $O(1)$ RLE1 unary floor inverse checks (incl. $x = 0$ plateaus of width $\le 2$); 27,549 general periodic inversion checks across 500 random WFSTs (35 zero-cycle); 150 exact multi-stretch RLE1 inversions; signed-weight $\Theta(n)$-preimage obstruction verified at $n = 20, 100, 500$.
  - Authored [`library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md`](../../../library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md), [`library/constructions/wfst-output-offset-inversion.md`](../../../library/constructions/wfst-output-offset-inversion.md), `findings.tsv`, and the session delta. All stop-test obligations satisfied.

