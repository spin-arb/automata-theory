# Wheeler Prefix-Class Copy Discovery (Record Set)

- **id:** `wheeler-prefix-class-copy-discovery`
- **kind:** `construction` (with companion `derivation` and `counterexample` records)
- **standing:** `proved + exhaustively checked` (via [checker.py](checker.py), 0 failures)
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (post-9 / Fig. 8 on thresholding PLCP to define length-$\ell$ prefix classes along the $\Phi^{-1}$ cycle; Figs. 6–9 on weighted Rauzy induction and accelerated phases, explaining Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md` and `2225-claude.md` (cyclic $k$-local sweep, primary-seam neighbourhood, RLE1 seam `1112222112`, locality-loss witness $M_k(L)$ at $k=4, L=16$)
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508:docs/journal/2026-12-08-exchange/0029-chatgpt.md` and `0029-claude.md` (exact forward-LCP residual equations $h[x] = a(x) + Y_{e(x)}$, low-end clipped residuals $\min(L, Y_e)$ in $O(gL/w)$ sequential work)
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/`)
- **dependencies:** none (self-contained)

## Contents

1. **[resetting-tropical-phi-inv.md](resetting-tropical-phi-inv.md)** — Exact primary-seam encoded-byte copy-discovery theorem, unique minimality of the class minimum $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$, the tight $r$-class activation bound, the sparse linear $\Phi^{-1}$ IET construction from run-tail SA pairs and clipped terminal residuals ($\le 2r + 4$ pieces, zero full SA/LCP), the 4-integer resetting tropical monoid $\mathcal{M}_{\mathrm{reset}}$ over doubly-accelerated Rauzy induction with cyclic mark-tree extraction, and an acquisition comparison against the $k$-local run-boundary neighbour sweep.
2. **[../../derivations/wheeler-prefix-class-copy-discovery/run-end-obstruction-and-rle1-certificate.md](../../derivations/wheeler-prefix-class-copy-discovery/run-end-obstruction-and-rle1-certificate.md)** — Minimal binary obstructions proving prefix classes + run-end/primary SA positions do not suffice (`0001001`, `0101101`, `0110111011`), parametric arbitrary-$k$ double obstruction with mismatched grammar boundaries, and the exact RLE1 output-byte certificate ($4\zeta$-sparse defect theorem, defect-excluding $\mathcal{M}_{\mathrm{reset}}$ query $q^*_{\mathrm{RLE1}}(C)$, output-buffer coordinate translation, and four explicit RLE1 witnesses).
3. **[checker.py](checker.py)** — Zero-dependency Python 3 checker verifying every algebraic axiom, sparse builder, doubly-accelerated Rauzy query, minimality proof, grammar-mismatch witness, and RLE1 theorem (`python3 library/constructions/wheeler-prefix-class-copy-discovery/checker.py`).
