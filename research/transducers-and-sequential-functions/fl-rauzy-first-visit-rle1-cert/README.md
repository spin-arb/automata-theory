# Investigation: FL Endpoint-Refined Accelerated Rauzy First-Visit Cocycle and RLE1 Output-Byte Certificate

- **Claim ID:** `transducers-and-sequential-functions--fl-rauzy-first-visit-rle1-cert`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `fl-rauzy:endpoint-refined-first-visit-cocycle`
  - `fl-rauzy:rle1-total-step-trans-certificate-and-product-cocycle`
- **Owned paths:**
  - `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/`
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/`
  - `library/derivations/fl-rauzy-first-visit-rle1-cert/`
- **Status:** Completed (all checks C1–C5 passed; records ready for integration)

## Source Pins

- `docs/REMIT.md` (pinned at `d6e66f1831c042b629b4a7d541e1c39d7f100d4c`)
- `library/README.md` (pinned at `d6e66f1831c042b629b4a7d541e1c39d7f100d4c`)
- `sources/registry.tsv` (pinned at `d6e66f1831c042b629b4a7d541e1c39d7f100d4c`), specifically seed entries:
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8:research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b:docs/journal/2026-12-08-routing-and-spelling/README.md`)
- External primary references cited by exact repository commit and path:
  - `appendens/exp@c90ffe5222:2026/12/mus-staircase.md` (posts 4–10, especially `#post-9` on prefix-class equivalence and Figs 4–9 on accelerated weighted Rauzy induction over the FL interval exchange; exposition of Tomohiro I & Dominik Köppl, arXiv:2612.07135v1)
  - `lmmx/mibz2@3d8fbc10f0:docs/journal/2026-12-08-exchange/2225-chatgpt.md` and `2225-claude.md`, plus `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py` (cyclic $k$-local sweep, primary-seam exception, RLE1 `1112222112` witness, and $k=4, L=16$ rank-obstruction witness)
  - `lmmx/mibz2@e0ceb4319f:docs/journal/2026-12-08-exchange/0029-chatgpt.md` and `0029-claude.md`, plus `docs/journal/2026-12-08-routing-and-spelling/gap_activation_check.py` (2-lap cyclic mark-window contexts, clipped residuals, forward-LCP interface graph)

## Bounded Question

On a primitive cyclic word $T \in \Sigma^n$ (an RLE1-encoded block with physical coordinates $0, \dots, n-1$ numbered from the primary rotation at rank $x_0 = \mathrm{ISA}[0]$), fixed copy length $L \in \{1, \dots, n\}$, and a sparse set of writer marks $M \subseteq \{0, \dots, n-1\}$:

1. **Encoded-byte query and primary seam:** Does a Wheeler length-$L$ prefix interval $I_L(w)$ plus sparse orbit-position information suffice to decide and witness one earlier usable encoded source $q < p$ (overlap-allowing) or $q \le p - L$ (ordinary/disjoint) across distinct grammar boundaries, with the primary seam explicit?
2. **Obstructions and missing aggregate:** When do BWT run-end SA positions (even with primary $x_0$ and left-maximality) or an unrefined $r$-piece FL Rauzy orbit grammar fail? What exact class aggregate is missing?
3. **Constructive FL acquisition without full SA/LCP, PLCP, $\Phi^{-1}$ IET, or chart overlays:** Can the missing aggregate $\mu_L(I) = \min_{y \in I} \mathrm{SA}[y]$ be acquired directly on the FL ($\psi$) interval exchange (from the bare RLBWT + backward-search prefix intervals of $M$) via a single top-down $(\min, +)$ first-visit cocycle pass over an endpoint-refined accelerated Rauzy power-SLP $G'$?
4. **RLE1 output-byte certificate and product cocycle:** Exactly what extra RLE1 information is necessary and sufficient to upgrade an encoded-byte match into an output-byte copy certificate under total decoded equality (`E_total`), per-step equality (`E_step`), and state-preserving composable equality (`E_trans`)? How do decoded-buffer coordinates $(D(q^*), \ell_{\mathrm{dec}})$ behave under overlap/disjointness, why does RLE1 output fragment inside a single forward prefix class, and can an RLE1-state-annotated FL orbit-grammar product cocycle acquire $(q^*, D(q^*))$ in one pass using a bounded power-orbit expansion?
5. **Comparison against the $k$-local run-boundary neighbour sweep:** How do coverage (the locality regret term $M_k(L)$), grammar-boundary independence, and acquisition complexity compare?

## Frozen Stop Test and Effort Budget

- **Completeness & accuracy rule:**
  - Every positive construction (FL first-visit cocycle in both primary-shifted and unshifted primary-split forms; RLE1 minimal entry-state characterization; RLE1 product cocycle delivering $(q^*, D(q^*))$) must have a complete local proof AND pass exhaustive verification on all primitive binary words ($n \le 9$ or $10$), ternary words ($n \le 6$), and canonical bzip2 RLE1 blocks ($5 \le |T_{\mathrm{raw}}| \le 12$) against direct brute-force oracles, with zero mismatches.
  - Every negative claim / obstruction (primary-seam wrapping false positive, mono-run and left-maximal run-end insufficiencies, unrefined $r$-piece FL Rauzy false positive, RLE1 non-convexity inside one prefix class, `E_trans` $\subsetneq$ `E_step` $\subsetneq$ `E_total` separations in general and canonical RLE1, and overlap decoded-offset zero-count separation) must exhibit an explicit, checked minimal or canonical witness.
  - The comparison against the $k$-local run-boundary neighbour sweep must run both on the exact 22:25 `mibz2` rank-obstruction witness ($n = 1027, k = 4, L = 16$) and exhaustively on small primitive words, reporting both coverage gains and honest piece-count / SLP-size acquisition costs.
- **Finite effort budget:** Single cohesive session, standard-library Python 3 checker completing in $< 15$ seconds, standalone library records in our two declared subdirectories, `findings.tsv`, `report.txt`, and session delta; no external solver or non-stdlib dependencies.

## Deliverables

- `library/constructions/fl-rauzy-first-visit-rle1-cert/fl-endpoint-refined-first-visit-cocycle.md`
- `library/constructions/fl-rauzy-first-visit-rle1-cert/rle1-output-certificate-and-product-cocycle.md`
- `library/derivations/fl-rauzy-first-visit-rle1-cert/prefix-class-copy-obstructions.md`
- `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py`
- `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/report.txt`
- `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/findings.tsv`
- `frontier/deltas/2026-12-09-fl-rauzy-first-visit-rle1-cert.md`

## Execution Summary

See `report.txt` for the exact byte-for-byte checker output across suites C1–C5 (all passed with 0 failures). All five sub-questions were settled with proofs, minimal witnesses, and exact oracles.
