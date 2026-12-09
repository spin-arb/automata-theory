# Investigation Log: `automata-foundations--wheeler-prefix-acq-and-mark-sync`

- **Claim / Programme:** `automata-foundations--wheeler-prefix-acq-and-mark-sync`
- **Mechanisms:** `wheeler-prefix-class:lf-terminal-acquisition-and-class-count-bound`, `wheeler-prefix-class:sparse-writer-mark-sufficiency-and-rle1-shadow-certificate`
- **Owned paths:** `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/`, `library/constructions/wheeler-prefix-acq-and-mark-sync/`, `library/laws/wheeler-prefix-acq-and-mark-sync/`
- **Draws on (pinned):**
  - `docs/REMIT.md@0b606e61a87e454d6ec5c3074a372b8ba79f423b`
  - `sources/registry.tsv@0b606e61a87e454d6ec5c3074a372b8ba79f423b`
  - `library/README.md@0b606e61a87e454d6ec5c3074a372b8ba79f423b`
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, `#post-9`)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-{chatgpt,claude}.md`, `k_local_emitter_witnesses.py`)
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-{chatgpt,claude}.md`, `gap_activation_check.py`, `lcp_interface_graph_check.py`)

## Frozen Question, Completeness Rule, and Effort Budget

- **Question:** For a primitive cyclic word $T \in \Sigma^n$ at fixed copy length $L$, derive and verify a Wheeler-coherent length-$L$ prefix-class acquisition from clipped terminal residuals (without full SA/LCP, suffix index, or chart overlays) with an exact class-count law; prove the active-class global gap-end theorem ($|\mathcal{A}_L| \le r$) and passive copy-landing obstruction; characterize exact necessary and sufficient sparse writer-mark sufficiency conditions across distinct grammar boundaries with explicit primary-seam handling and minimal failure witnesses for run-end, grammar-boundary, and periodic marks; determine the exact extra RLE1 output-byte certificate ($4\zeta$ count-shadow effective entry tag, decoded length, cumulative offset, and exit-state separation); and compare acquisition against the $k$-local run-boundary neighbour sweep.
- **Completeness & accuracy rule (frozen before checking):** Every theorem must carry both a self-contained mathematical proof and an exhaustive finite verification across all primitive cyclic words over $\Sigma = \{0, 1\}$ ($n \le 11$) and $\Sigma = \{0, 1, 2\}$ ($n \le 7$) and all canonical RLE1 streams generated from raw strings over $\{0, 1\}$ (length $4..10$) and $\{0, 1, 2\}$ (length $4..7$) plus the `22:25` witness `1112222112`. Every obstruction must report the exact minimal witness found by exhaustive search and pass deterministic assertions in `verify_wheeler_prefix_acq.py` matching `report.txt` byte for byte.
- **Effort budget:** One bounded session, standard-library Python checker running in $< 15$ s.

## Method and Verification Summary

1. **Suite 1 (`verify_wheeler_prefix_acq.py`):** Verified $|\mathcal{E}| = r - 1$, the disjoint backward $\mathrm{LF}$-chain partition of $\{1, \dots, n-1\}$, exact recovery of $B_L$ without full SA/LCP, and $K_L(T) = 1 + \sum_{e \in \mathcal{E}} \min(c(e), (L - Y_e)_+) \le \min(n, 1 + (r-1)L)$ on **7,232 primitive cyclic words** and **61,324 $(T, L)$ instances**. Confirmed exact tightness $K_L = 1 + (r - 1)L$ on $T_{k,L} = \prod_{j=1}^k (0^L c_j)$ and binary $\Theta(rL)$ ratio $K_L/(rL) \to 1/2$ on $T_{k,L}^{\mathrm{bin}} = \prod_{j=1}^k (0^L 1^j)$.
2. **Suite 2:** Verified primary-seam source safety on all 61,324 instances, minimal destination-clipping witness `0010` ($n=4, L=2$), $|\mathcal{A}_L| \le r$ identically, and inclusion of all **32,092 overlap** and **24,824 ordinary** global gap-ends in $\mathcal{A}_L$. Located minimal passive copy-landing witness `0010001` ($n=7, L=2$) and minimal passive $\mu$-jump witness `000100001` ($n=9, L=2$).
3. **Suite 3:** Verified both sparse writer-mark sufficiency IFF laws across **123,312 exhaustive subset checks** (all $2^n$ subsets on binary $n \le 7$, ternary $n \le 5$). Located minimal active-class run-end failure witness **`0101101`** ($n=7, r=2, L=2$, both overlap and ordinary, also missed by $k=1$ sweep), passive-class run-end failure witness `0001001` ($n=7, L=2$), grammar-crossing recovery witness `1001|1010|0110|0011|0101` ($n=20, L=4$), and periodic stride-$B$ sharp synchronization threshold $L + B - 1$ for $B, L \in \{2..5\}$.
4. **Suite 4:** Verified the $4\zeta$ count-shadow theorem, effective entry tag $\tau_w$ output-byte sufficiency, automatic exit-state preservation for $L \ge 4$ or non-monochromatic $w$, decoded length/offset formulas, and encoded-ordinary $\implies$ decoded-ordinary monotonicity across **5,038 canonical RLE1 streams**, **81,868 matched pairs**, and **29,826 shadow checks**. Located minimal witnesses `00000` (encoded=decoded!=), `0001` (`FRESH` output=exit!= at $L=1$), `11111` ($L=4$ output=exit!= without tag matching), `1111000000` ($L=4$ encoded overlap shift 2 vs decoded shift 1), and verified `1112222112`.
5. **Suite 5:** Measured ordinary-copy acquisition and coverage on `22:25` `rank_obstruction` ($n=1027, r=186, L=16$: Wheeler full uses 89 LF-steps and hits 844 vs $k=4$ stuck at 716) and structured JSON proxy ($n=1947, r=270, L \in \{8, 16\}$: Wheeler full fixed-$L$ beats $k=4$ at $L=8$, and active-only $|\mathcal{A}_{16}| = 38$ beats $k=4$ at $L=16$).

## Artifacts

- `library/constructions/wheeler-prefix-acq-and-mark-sync/README.md`
- `library/laws/wheeler-prefix-acq-and-mark-sync/README.md`
- `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/verify_wheeler_prefix_acq.py`
- `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/report.txt`
- `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/findings.tsv`
