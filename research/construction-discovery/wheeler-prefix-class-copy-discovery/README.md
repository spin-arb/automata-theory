# Investigation: Wheeler Path Coherence and Prefix-Class Copy Discovery

**Claim:** `construction-discovery--wheeler-prefix-class-copy-discovery`
**Mechanisms:**
- `wheeler-prefix-class:encoded-copy-discovery-and-run-end-obstruction`
- `wheeler-prefix-class:rle1-output-byte-certificate-and-sweep-comparison`

**Status:** Active (frozen plan and checking obligations established prior to computational search and verification).

---

## 1. Bounded Question

Given a primitive cyclic word $T \in \Sigma^n$ (indexed $0, \dots, n-1$ from the explicit primary seam), a fixed copy length $L \in \{1, \dots, n-1\}$, a lag policy $\delta \in \{1, \dots, L\}$ ($\delta = 1$ overlap-allowing, $\delta = L$ ordinary non-overlapping), and a sparse set of writer marks $M \subseteq \{0, \dots, n-1\}$:

1. **Encoded-byte query with explicit primary seam:** What exact information on a Wheeler length-$L$ prefix class $C_L(\mathrm{ISA}[p])$ is necessary and sufficient to decide whether $p$ has an earlier $\delta$-usable linear length-$L$ source $q \le p - \delta$ (even when $q$ and $p$ have different grammar boundaries and arbitrarily many later occurrences intervene in suffix order) and to produce one such $q$?
2. **Obstruction for run-end positions alone:** Do length-$L$ prefix classes plus BWT run-end and primary SA positions ($S_{\mathrm{run}} = \mathcal{B}_{\mathrm{run}} \cup \{x_0\}$) suffice to produce an earlier usable source? If not, exhibit minimal witnesses (including run-head activations and backward $\mathrm{LF}$-transported ancestors) and identify the exact missing aggregate.
3. **Constructive acquisition without full SA/LCP, suffix index, or chart overlays:** Can the missing aggregate $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ be computed for a sparse set of writer marks $M$ directly from the same bare acquisition inputs as the clipped-residual sweep (run-end SA samples + clipped residuals $\min(L, Y_e)$) via a composable monoid over weighted Rauzy induction on the dual interval exchange $\Phi^{-1}$?
4. **RLE1 output-byte certificate:** What exact extra RLE1 information is needed to upgrade an encoded-byte length-$L$ certificate into an output-byte copy certificate (output equality, exit-state preservation, output-buffer offset/length, and positive output lag), and how does it compose with the $\Phi^{-1}$ tropical construction?
5. **Acquisition comparison:** Compare inputs, space, work, and coverage/exactness against the existing $k$-local run-boundary neighbour sweep.

---

## 2. Pinned Sources

- `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (explaining Tomohiro I & Dominik Köppl, *Monotone Enumeration of Minimal Unique Substrings in Compressed Space*, arXiv:2612.07135v1; especially post-9 / Fig. 8 on thresholding PLCP to define length-$\ell$ prefix classes along the $\Phi^{-1}$ cycle, and Figs. 6–9 on weighted Rauzy induction and accelerated phases).
- `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8`:
  - `docs/journal/2026-12-08-exchange/2225-chatgpt.md` and `2225-claude.md` (cyclic $k$-local sweep, primary-seam neighbourhood, RLE1 seam witness `1112222112`, locality-loss counterexample $M_k(L)$ at $k=4, L=16$, and lazy $\Phi$-step cost table).
  - `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py` (reference oracles for cyclic order, `local_lengths`, and `rle_outputs`).
- `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508`:
  - `docs/journal/2026-12-08-exchange/0029-chatgpt.md` and `0029-claude.md` (exact forward-LCP residual equations $h[x] = a(x) + Y_{e(x)}$, low-end clipped residuals $\min(L, h[x]) = \min(L, a(x) + \min(L, Y_{e(x)}))$ in $O(g L / w)$ sequential work, activation list, and why full-LCP interface graphs are over budget).
  - `docs/journal/2026-12-08-routing-and-spelling/lcp_interface_graph_check.py`.
- `sources/registry.tsv` (`mibz2-rle1-pilot` at `lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `mibz2-cut-cocycle` at `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `mibz2-routing-spelling` at `a621a00bc5359c3001d306da8e421c226519dc4b`).

---

## 3. Hypotheses (Frozen Before Checking)

- **H1 (Primary-seam equivalence & universality of $q^*(C)$):** For every primitive $T \in \Sigma^n$, $L \in [1, n-1]$, $\delta \in [1, L]$, and $p \in [0, n-1]$, a $\delta$-earlier linear length-$L$ source exists iff $(p \le n - L) \land (q^*(C_L(\mathrm{ISA}[p])) \le p - \delta)$, where $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$. Furthermore, $q^*(C)$ is the unique minimal sufficient class aggregate (up to classes with $q^*(C) > n - L - \delta$), is invariant to grammar parsing, and eliminates $M_k(L)$.
- **H2 (Obstruction of prefix classes + run-end positions):** Knowing $\mathcal{C}_L$ and $\mathrm{SA}[S_{\mathrm{run}}]$ ($S_{\mathrm{run}} = \mathcal{B}_{\mathrm{run}} \cup \{x_0\}$) does not suffice: there exist small primitive words exhibiting (a) pure run-interior non-singleton classes ($C \cap S_{\mathrm{run}} = \emptyset$), (b) run-crossing classes containing a run-head activation $p \in S_{\mathrm{run}}$ where every run-end in $C$ has $\mathrm{SA} \ge p$ while an interior rank has $\mathrm{SA} \le p - L$, and (c) persistence of failure at the first left-maximal backward $\mathrm{LF}$-ancestor $\mathrm{LF}^t(C)$.
- **H3 (Resetting tropical monoid over Rauzy induction on $\Phi^{-1}$):** Splitting the $\le r$ pieces of $\Phi^{-1}$ by $Y_L = \{p : \mathrm{PLCP}[p] < L\}$ (from run-end SA samples and clipped residuals $\min(L, Y_e)$) yields $\le 2r + 1$ pure pieces. The 4-integer associative monoid $\mathcal{M}_{\mathrm{reset}} = \{(\text{count}, d, m_{\mathrm{pre}}, m_{\mathrm{suf}})\}$ is shift-equivariant on induced pieces, admits an $O(1)$ exact power law for accelerated Rauzy phases, and via mark-tree prefix/suffix products recovers BOTH exact $\kappa_L(p)$ AND exact $q^*(C_L(\mathrm{ISA}[p]))$ for all writer marks $p \in M$ in a single pass without full SA/LCP, suffix index, or chart overlays.
- **H4 (Activation-class bound):** Every activation $p$ has $C_L(\mathrm{ISA}[p]) \cap S_{\mathrm{run}} \neq \emptyset$, so at most $r + 1$ length-$L$ prefix classes carry activations.
- **H5 (RLE1 $4\zeta$-sparse defect theorem and output-byte certificate):** For a valid RLE1 block with count positions $\mathcal{K}$ ($|\mathcal{K}| = \zeta$), defining $D_{\mathrm{RLE1}}(L) = \bigcup_{c \in \mathcal{K}} \{c - t : 0 \le t < \min(4, L)\}$: for $L \ge 4$ and $p \in [0, n-L]$, the literal/count parse of $T[p..p+L)$ from $s(p)$ agrees with the reset parse from $\bot$ iff $p \notin D_{\mathrm{RLE1}}(L)$ (and off $D_{\mathrm{RLE1}}(L)$, both decoded output bytes and exit state match $\bot$). Excluding $D_{\mathrm{RLE1}}(L)$ inside $\mathcal{M}_{\mathrm{reset}}$ computes the exact defect-free RLE1-safe class minimum $q_{\mathrm{RLE1}}^*(C)$ with $\le 2\zeta$ extra initial pieces. Output-buffer emission additionally requires `out_pos(q)` and `out_len(q, L)` (exact from the $\zeta$-entry count prefix sum). Raw output-byte equality alone (without $\tau$-alignment or defect exclusion) fails both exit-state preservation and overlap lag positivity ($\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p)$ despite $q < p$ at a 0-count byte).
- **H6 (Acquisition comparison):** Quantify exact structural/cost trade-offs vs the $k$-local run-boundary neighbour sweep, including coverage on $M_k(L)$-type and grammar-boundary-mismatched families.

---

## 4. Effort Budget and Frozen Checking Obligations

- **Budget:** One bounded investigation (`take one`); complete mathematical proofs, minimal witnesses, standalone reusable library records in `library/constructions/wheeler-prefix-class-copy-discovery/` and `library/derivations/wheeler-prefix-class-copy-discovery/`, and a self-contained standard-library Python checker achieving zero mismatches before integration.
- **Frozen checking obligations (must all pass with 0 failures):**
  1. **Algebraic verification of $\mathcal{M}_{\mathrm{reset}}$:** Exhaustive / randomized associativity, identity, shift-equivariance, and $O(1)$ power-law checks ($k = 1..20$) against explicit sequence folding.
  2. **Exhaustive small-word verification of H1, H3, H4:** Test on **all** primitive binary words up to length $n = 11$ and **all** primitive ternary words up to length $n = 7$, plus randomized primitive words over alphabet sizes $2, 3, 4, 16, 256$ up to $n = 200$ (including periodic-prefix / grammar-mismatched instances and the 22:25 $M_k(L)$ witness!), verifying:
     - Exact primary-seam encoded-byte equivalence (H1) for every $(p, L, \delta \in \{1, L\})$,
     - Exact agreement of the $\Phi^{-1}$ Rauzy-induction resetting-tropical algorithm (both elementary and accelerated phases!) with the brute-force oracle for both $\kappa_L(p)$ and $q^*(C_L(\mathrm{ISA}[p]))$,
     - Exact verification of the $r + 1$ activation-class bound (H4),
     - Exact verification that $\Phi^{-1}$ has $\le r$ pieces and splitting by $Y_L$ from clipped residuals $\min(L, Y_e)$ yields $\le 2r + 1$ pieces.
  3. **Minimal obstruction search for H2:** Exhaustive search over primitive binary words (increasing $n$) to find the **shortest** witnesses for H2(a), H2(b), and H2(c) at $L = 2$ (and check $L = 3, 4$), plus a grammar-boundary-mismatched and $M_k(L)$-defeating witness where prefix-class $q^*(C)$ succeeds while both $k$-local sweep and run-end-only fail.
  4. **Exhaustive verification of H5 (RLE1):** Check on all valid RLE1-encoded words over $\{0, 1\}$ up to length $n = 12$ and $\{0, 1, 2\}$ up to length $n = 8$, plus randomized byte-alphabet valid RLE1 blocks (including 0-counts and 255-counts), verifying:
     - Exact if-and-only-if parse equivalence off $D_{\mathrm{RLE1}}(L)$ for $L \ge 4$ (and exact general formula for $L \in \{1, 2, 3\}$),
     - Exact output-byte equality, exit-state equality, output-length equality, and positive output lag for every pair $(q, p)$ certified by $q_{\mathrm{RLE1}}^*(C)$ via the defect-excluding $\Phi^{-1}$ Rauzy-induction algorithm,
     - Explicit verification of the three RLE1 obstruction witnesses (encoded match / output mismatch, output match / exit-state mismatch, and output match / zero output lag).

---

## 5. Observed Results (Append-Only Record)

All six frozen hypotheses (H1–H6) were proved and verified with zero mismatches by [checker.py](../../../library/constructions/wheeler-prefix-class-copy-discovery/checker.py) (`ALL CHECKS PASSED`, 10.44 s):

- **H1 & H4 refined and proved** ([resetting-tropical-phi-inv.md](../../../library/constructions/wheeler-prefix-class-copy-discovery/resetting-tropical-phi-inv.md)):
  - Primary-seam equivalence $(p \le n - L) \land (q^*(C_L(\mathrm{ISA}[p])) \le p - \delta)$ and unique minimality of $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$ verified across 7,352 primitive words (519,956 checks, 0 failures).
  - H4 sharpened from $r + 1$ to **$r$** (since $r$ linear BWT runs have $r - 1$ interior boundaries plus 1 primary rank $x_0$, and $h[0] = 0$ prevents crossing the cyclic wrap); tightness `act_classes == r` attained on `0101101` ($n=7, r=2, L=2, \delta=1$).
- **H2 obstructions proved minimal** ([run-end-obstruction-and-rle1-certificate.md](../../../library/derivations/wheeler-prefix-class-copy-discovery/run-end-obstruction-and-rle1-certificate.md)):
  - H2(a) pure run-interior class ($C \cap S_{\mathrm{run}} = \emptyset$): `0001001` ($n=7, L=2$), `0010010` ($n=7, L=3$).
  - H2(b) run-crossing class + run-end activation + simultaneous $k = 1$ sweep failure: `0101101` ($n=7, r=2$, works at both $L = 2$ and $L = 3$).
  - H2(c) persistence at first left-maximal $\mathrm{LF}$-ancestor: `0110111011` ($n=10, t=1$, works at both $L = 2$ and $L = 3$).
  - Parametric arbitrary-$k$ double obstruction with mismatched grammar boundaries verified at $k=4, L=8$ ($n=76, r=25$): $k$-local sweep fails, run-end-only fails (`min_run_end = 12 >= p = 12`), grammar rules do not align, yet $\mathcal{M}_{\mathrm{reset}}$ on $\Phi^{-1}$ recovers exact $q^* = 1$ from writer mark $M = \{12\}$ alone.
- **H3 constructive sparse acquisition proved & verified**:
  - Every cyclic piece end of $\Phi^{-1}$ maps to a terminal gap of `0029`, so only the $r$ run-tail SA pairs, $\Phi(0)$, and $\le r$ clipped terminal residuals $\min(L, Y_e)$ build the exact $\le 2r + 4$ pure linear pieces (observed $\max(\text{pieces} - 2r) = 1$, zero full SA/LCP access).
  - $\mathcal{M}_{\mathrm{reset}}$ verified across 5,000 random triples ($k = 1..20$) and 242,195 doubly-accelerated Rauzy queries (including `22:25` $M_k(L)$ witness $n=1027, L=16$: 192 pieces, 394 steps, exact $q^* = 32$ at blocked landing $p = 258$), 0 failures.
- **H5 RLE1 output-byte certificate proved & verified**:
  - 17,092 valid primitive RLE1 blocks (all valid binary $2 \le n \le 12$, all valid ternary $2 \le n \le 8$, plus 100 randomized byte-alphabet canonical blocks), 585,760 exact parse-IFF checks off $D_{\mathrm{RLE1}}(L)$, 1,394 full defect-excluding $\mathcal{M}_{\mathrm{reset}}$ output-byte certificates, and 4 explicit RLE1 witnesses (`1112222112`, `112111112`, `1111000000`, `0001`), 0 failures.
- **H6 acquisition comparison recorded** in Section 5 of [resetting-tropical-phi-inv.md](../../../library/constructions/wheeler-prefix-class-copy-discovery/resetting-tropical-phi-inv.md), noting honestly that $\mathcal{M}_{\mathrm{reset}}$ matches `mus-staircase/#post-9`'s single $\Phi^{-1}$ pass at zero asymptotic overhead while paying a $\Phi^{-1}$ contraction that the `22:25` $k = 1$ lazy sweep avoids.
