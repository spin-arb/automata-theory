# Floor Fragmentation Trichotomy and Coloured Convexity Reference Checker

- **id:** `floor-fragmentation-trichotomy-checker`
- **kind:** `construction`
- **notation:** Standard Python 3 (`stdlib` only) implementation of deterministic coloured automata (`delta: list[tuple[int, ...]]`, `colours: list[int]`), the abstract 4-run escape transducer $\mathrm{RLE}_4$ on $A = \{0, \dots, q-1\}$, and finite prefix-trie Wheeler verification.
- **standing:** `computational-evidence` (all assertions pass with 0 disagreements in ~19 seconds on a single CPU core).
- **statement:** Standalone executable verification suite (`check_all.py`) independently validating:
  1. `coloured-finite-convex-refinement`: Moore minimisation, Tarjan SCC, the mixed-length adjacent-pair oracle $\mathcal{G}_{\mathrm{mix}}$, the coloured minimal-automaton structural iff test, and the exact $O(|Q|\cdot|A|)$ DP for $|\chi_\varphi|$ against direct prefix-first lex sorting of $A^{\le d}$.
  2. `floor-fragmentation-trichotomy`: exact boundary-pair defect classification $(D_{\mathrm{ever}}, D_{\mathrm{rec}})$, productive subgraph $G_{\mathrm{prod}}$, exact polynomial degree $m$ and $H_{\max}$, exact matrix recurrence $g(d) = \sum_{j=0}^{d-1} (M^j b(d-j))_{q_0}$ against direct floor sorting, and order-invariance across all $|A|!$ alphabet permutations.
  3. `rle-convex-coarsening-and-head-spine`: general-$q \ge 3$ three-pair and binary $q = 2$ four-pair $d = 8$ full-evaluation certificates, exhaustive floorwise coarsening ($q + 2$ for tag at $d \ge 7$; $2q + 1$ for full evaluation at $d \ge 8$), linear palindromic head spine $2(q-1)d - q + 2$, five-way residual, and order-invariant exponential lower bounds.
  4. `fragmentation-vs-colex-width`: Wheeler trie certification and exponential floor $\Gamma = 2^{d-1}$ for $L_d$ ($d = 1..8$), and width $m$ with trivial floor $\Gamma = 1$ for $M_m$ ($m = 2..8$).
- **hypotheses:** Python 3.10+ standard library only; no external packages or repository-external code required.
- **sources:** Self-contained independent implementation cross-checking `library/laws/coloured-finite-convex-refinement.md`, `library/laws/floor-fragmentation-trichotomy.md`, `library/derivations/rle-convex-coarsening-and-head-spine.md`, and `library/laws/fragmentation-vs-colex-width.md`.
- **dependencies:** None.

## Usage

```bash
python3 library/constructions/floor-fragmentation-trichotomy-checker/check_all.py
```

Exit status `0` confirms all exhaustive, random, permutation, and witness checks passed with zero disagreements.
