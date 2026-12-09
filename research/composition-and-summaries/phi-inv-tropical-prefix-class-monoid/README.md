# Investigation: Tropical Prefix-Class Reset Monoid over $\Phi^{-1}$ Weighted Rauzy Induction

- **Claim / investigation ID:** `composition-and-summaries--phi-inv-tropical-prefix-class-monoid`
- **Programme:** `composition-and-summaries` (P2)
- **Mechanisms:**
  - `phi-inv-monoid:tropical-prefix-class-reset-cocycle`
  - `phi-inv-monoid:rle1-output-certificate-and-sweep-comparison`
- **Owned library paths:**
  - `library/constructions/phi-inv-tropical-prefix-class-monoid.md`
  - `library/laws/wheeler-prefix-class-copy-and-rle1-certificate.md`
  - `library/realisations/phi_inv_tropical_prefix_class_checker.py`

## Bounded question

Start from the Wheeler length-$L$ prefix classes obtained by counting $\mathrm{PLCP} < L$ cutoffs along the $\Phi^{-1}$ cycle (`appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md`, `#post-9`) and the `mibz2` cyclic-seam / forward-match entries (`lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` 22:25Z and `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` 00:29Z).

At one fixed copy length $L$ and a sparse set of writer marks $M \subseteq [0, n)$ on a primitive cyclic word $T \in \Sigma^n$:
1. Solve the **encoded-byte copy-discovery query** with the primary seam $n-1 \to 0$ explicit: prove when a length-$L$ prefix class $I_L(p)$ contains an earlier usable non-wrapping source $q < p$ (overlap-allowing) or $q \le p - L$ (ordinary non-overlapping), even when $q$ and $p$ have incompatible grammar boundaries.
2. Test whether **prefix-class IDs plus BWT run-end SA positions** suffice; if not, produce minimal primitive witnesses for each failure mode and identify the exact missing aggregate ($\mu_L(p) = \min_{x \in I_L(p)} \mathrm{SA}[x]$, or masked $\mu_L^A(p)$ for an eligible source subset $A$).
3. Construct an **exact composable 4-integer monoid** $\mathcal{M}_{\mathrm{trop}} = (\mathbb{Z} \times \mathbb{Z}_{\ge 0} \times (\mathbb{Z}\cup\{\infty\})^2, \otimes, \mathbf{1})$ with $O(1)$ closed-form powers $s^{\otimes t}$ over the $\Phi^{-1}$ interval exchange refined by the exact cutoff set $Y_L = \{p : \mathrm{PLCP}_{\mathrm{cyclic}}[p] < L\}$ (built solely from the $O(r)$ run-boundary SA pairs and low-end clipped residuals $\min(L, Y_e)$ of 00:29Z — no full SA, no full LCP, no suffix index, no chart overlays), plus two-sided mark-tree extraction recovering $(\mathrm{cid}_L(p), \mu_L^A(p))$ at every writer mark $p \in M$.
4. Determine **exactly what extra RLE1 information** an output-byte copy certificate needs beyond the encoded-byte query: characterise the exact entering-state equivalence classes, prove the unbounded-context mod-5 and Wheeler non-convexity obstructions, and test the universal $4\zeta$-support RLE1 hazard mask $H_{\mathrm{RLE1}}(T) = \bigcup_{k \in K}\{k-3, k-2, k-1, k\}$ inside $\mathcal{M}_{\mathrm{trop}}$ (still 4 integers, $\le 2\zeta$ extra $\Phi^{-1}$ cuts).
5. Compare acquisition and query costs directly against the 22:25Z $2k$-neighbour run-boundary sweep and 00:29Z clipped-residual baseline, including an exact empirical comparison on primitive cyclic words and structured repetitive families.

## Frozen hypotheses

- **H1 (Primary-seam exactness):** For $p \le n - L$, $\mu_L(p) \le p \le n-L$, so an earlier non-wrapping source exists iff $\mu_L(p) < p$ (overlap) or $\mu_L(p) \le p-L$ (ordinary), independent of grammar parse boundaries.
- **H2 (Run-end insufficiency):** Prefix-class IDs plus all BWT run-head/run-tail SA positions (and primary position $0$) fail in two distinct ways: (a) interior-of-run prefix classes containing zero run ends, and (b) run-boundary-crossing prefix classes whose run ends all have $\mathrm{SA} > p$ while an earlier source $q < p$ lies strictly inside a run.
- **H3 ($\Phi^{-1}$ IET + clipped-residual $Y_L$ exactness):** On $[0, n)$, $\Phi^{-1}$ is an exact integer-translation IET with at most $r + 2$ pieces determined by the $r$ run-boundary SA pairs plus $\Phi(0)$; and $Y_L = \{p : \mathrm{PLCP}_{\mathrm{cyclic}}[p] < L\}$ is an exact union of $\le r$ cyclic intervals determined solely by the $r$ terminal gaps' text positions and their low-end clipped residuals $\min(L, Y_e)$.
- **H4 (Tropical reset monoid & phase powers):** $\mathcal{M}_{\mathrm{trop}}$ is an associative monoid with identity $(0, 0, +\infty, +\infty)$, exact $O(1)$ powers $s^{\otimes t}$, and two-sided mark-tree extraction on weighted (and phase-accelerated) Rauzy induction of $\Phi^{-1}$ recovers exact $(\mathrm{cid}_L(p), \mu_L^A(p))$ for every mark $p \in M$ and every interval-union eligibility mask $A$.
- **H5 (RLE1 output-byte certificate & $4\zeta$ hazard mask):** Beyond the encoded certificate, output-byte copying requires entering-state compatibility, decoded source offset $\mathrm{out\_pos}(q)$, decoded length $|\lambda(s(q), w)|$, and exit state $\delta(s(p), w)$. Entering-state compatibility fails bounded backward context (mod-5 run parity) and Wheeler convexity inside a single prefix class; however, masking out $H_{\mathrm{RLE1}}(T) = \bigcup_{k \in K}\{k-3, k-2, k-1, k\}$ ($\le \zeta$ text intervals, $\le 2\zeta$ extra IET cuts) guarantees $\lambda(s(q), w) = \lambda(s(p), w)$ for ALL safe pairs $q, p \notin H_{\mathrm{RLE1}}$ (and $\delta(s(q), w) = \delta(s(p), w)$ for all $L \ge 3$).

## Source pins

- `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, `#post-6`–`#post-10`; Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
- `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `2225-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py`)
- `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-chatgpt.md`, `0029-claude.md`, `docs/journal/2026-12-08-routing-and-spelling/lcp_interface_graph_check.py`)
- `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
- `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`)

## Finite effort budget and frozen checking obligations

- Single-session budget: implement standalone Python 3 standard-library checker `library/realisations/phi_inv_tropical_prefix_class_checker.py` (runtime $\le 30$ s) covering 8 frozen checks:
  - **Check 1:** Monoid axioms (associativity, identity, $O(1)$ closed-form power $s^{\otimes t}$ vs iterated composition) over exhaustive small elements and random trials.
  - **Check 2:** Exact $\Phi^{-1}$ IET piece-boundary construction ($\le r + 2$ integer-translation pieces) and exact low-end clipped-residual $Y_L$ cutoff construction vs direct cyclic SA/PLCP oracle on ALL primitive binary words of lengths $n = 2..11$, all primitive ternary words of lengths $n = 2..7$, and random byte/alphabet words.
  - **Check 3:** Full weighted Rauzy induction AND phase-accelerated Rauzy induction with two-sided $\mathcal{M}_{\mathrm{trop}}$ mark tree recovering exact $(\mathrm{cid}_L(p), \mu_L(p), \mu_L^A(p))$ against direct cyclic oracle on exhaustive small primitive words and random structured words (including arbitrary sparse mark sets $M$, non-run-end marks, and cross-grammar-boundary pairs).
  - **Check 4:** Primary-seam encoded-byte query equivalence (overlap and ordinary modes) and exact discovery of minimal primitive witnesses for Run-End Obstructions 2a (zero run ends in class) and 2b (run ends present in class, all later than target while interior source is earlier), plus $k$-local blindness witness.
  - **Check 5:** Exhaustive check of RLE1 entering-state reduction ($\tau_a$ sufficiency, $h$-dependent SafeLit collapse, equal-length-different-bytes witness, equal-bytes-different-exit witness, zero-count-byte $\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p)$ edge case).
  - **Check 6:** Verification of RLE1 obstructions: unbounded-context mod-5 witness and minimal primitive cyclic witness for Wheeler non-convexity of RLE1 entering state inside a single length-$L$ prefix class.
  - **Check 7:** Exhaustive and random verification of the Universal $4\zeta$-Support RLE1 Hazard Mask Theorem ($H_{\mathrm{RLE1}}$ masked inside $\mathcal{M}_{\mathrm{trop}}$) across all valid RLE1 primitive words of small lengths ($q=2,3$) and random valid RLE1 byte blocks (verifying 0 output-byte mismatches for all $L \ge 1$ and 0 exit-state mismatches for all $L \ge 3$, plus exact match with the $\Phi^{-1}$ tropical monoid contraction).
  - **Check 8:** Acquisition & coverage comparison (number of IET pieces, Rauzy steps/phases, copy-eligible marks recovered vs $k$-local run-boundary neighbour sweep for $k = 1, 2, 4$) on structured repetitive and random families.
- **Decision rule (frozen):** Every check must pass with zero mismatches; any counterexample discovered to H1–H5 is preserved verbatim as a finding rather than hidden or relaxed.

## Independent second-reading audit (2026-12-09)

- **Scope:** Second-reader audit of all proofs, witnesses, and checker assertions on `work/phi-inv-tropical-prefix-class-monoid` (PR #24, initial head `041d09229b3bcb125c814e6f85befa2ca3220d2c`), with particular scrutiny of RLE1 copy-certificate equivalences against the canonical bzip2 RLE1 encoder.
- **Findings:**
  1. Propositions 1–3, Theorem 1, Laws 1–5, and the 8-check verifier contain **no** false implication between continuation (`output + exit`) and interior-cut per-step equality (unlike the narrowed claim in #22).
  2. Minor documentation typo fixed: `library/constructions/phi-inv-tropical-prefix-class-monoid.md` standing cited `Propositions 1–4` instead of `Propositions 1–3`.
  3. Law 3 sharpened to state separately what a **whole copy**, **continuation**, and **interior encoded cuts** each require, with canonical bzip2 witnesses `000001111001` (`q=3, p=9, w=001`: equal output+exit, unequal interior offsets) and `000` (`q=0, p=1, w=00`: equal per-step, unequal exits) plus canonical zero-progress `1111000000` (`raw = 1^4 0^4`) verified directly against `canonical_rle1_encode` in Check 5; Law 4's valid vs canonical boundary clarified with canonical `255^{5m}` verified in Check 6.
  4. Law 5's existing proof establishes **per-step emission equality** (hence identical interior decoded offsets at every cut $1 \le j < L$) for all safe pairs and all $L \ge 1$, plus exit-state equality for all $L \ge 3$ or non-monochromatic $w$; durable regressions added in Check 7 (108,249 safe pairs, 0 mismatches).
  5. PR #24's sole CI failure (`frontier` run `48216322867`, incident `2026-12-09T025800Z-f4a9c2.md`) was lowercase `claim:` on line 1 of the PR body; repaired to `Claim: composition-and-summaries--phi-inv-tropical-prefix-class-monoid`.

