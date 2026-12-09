# Separation of decoder-action equivalence from future construction-move equivalence in right-end interval-exchange induction

- **id:** `decoder-action-vs-construction-move-separation`
- **kind:** `derivation`
- **notation:**
  - $T \in \Sigma^n$: a primitive cyclic word of length $n$ (no non-trivial period: $(T \cdot T).\mathrm{find}(T, 1) = n$).
  - Right-end interval-exchange induction (marked or unmarked): the BWT last-column runs partition $[0, n)$ into initial bands $b$ carrying a width $w(b) \ge 1$, a byte word $\mathrm{word}(b) \in \Sigma^+$, an optional primary-row mark $\mathrm{mark}(b) \in \{\bot, \top\}$, a position in the source order $\mathrm{src}$, and a position in the image order $\mathrm{img}$ (initially stably sorted by byte). At each elementary cut while $\mathrm{src}[-1] \neq \mathrm{img}[-1]$, let $L = \mathrm{src}[-1]$ and $R = \mathrm{img}[-1]$, form the joined word $W = \mathrm{word}(L)\cdot \mathrm{word}(R)$ with canonical split $(\mathrm{word}(L), \mathrm{word}(R))$, remove $\min(w(L), w(R))$ lanes from the active front, and relink the shorter band immediately after the longer band in the losing order (or merge on tie).
  - $\mathrm{next}(b)$: the first joined parent word formed using physical band $b$ as an operand after a given live configuration.
  - $\alpha_W|_S$: the action of $W$ under a deterministic weighted sequential transducer $\mathcal{T} = (Q, \Sigma, \delta, \lambda, M)$ on entering states $S \subseteq Q$; $R_S(U) = \delta(S, U)$.
- **standing:** Structural separation theorem and same-winner suffix splice lemma are **proved**; every strict inclusion in the 6-level equivalence refinement chain is **witnessed and checked exhaustively** across all 14,464 primitive marked and unmarked traces for $q = 2, n \le 11$ and $q = 3, n \le 7$, plus the infinite witness family $W_k = \texttt{a(bc)}^k$ for $k = 1 \dots 20$, by `research/transducers-and-sequential-functions/shared-prefix-obstructions-and-checker/checker.py` (Suites 5 and 6).
- **statement:** Equality of decoder actions (and even equality of byte words, canonical splits, and band widths simultaneously) does **not** determine equality of future construction moves in right-end interval-exchange induction. Formally, on live unmarked bands in a shared-prefix transducer setting, six natural equivalences form a **strict refinement chain**, and every strict inclusion is witnessed by a minimal finite example. Conversely, construction moves *do* collapse across a contiguous unmarked image suffix strictly narrower than the active source winner (the same-winner suffix splice lemma), producing a shared-prefix family $U \cdot V_1, \dots, U \cdot V_k$ without equating the children's later moves.
- **hypotheses:** Primitive cyclic words $T \in \Sigma^n$ ($n \ge 2$) under right-end interval-exchange induction (with or without primary-row mark isolation); deterministic weighted sequential transducer $\mathcal{T}$ (instantiated for the strict action-quotient witnesses by the pinned $3q+2$ RLE1 length transducer over $q = 2$).
- **sources:**
  - `lmmx/mibz2` commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (Section 1: `a(bc)^8` divergence witness; Section 2: suffix splice lemma), `docs/journal/2026-12-08-exchange/0212-claude.md`, and `docs/journal/2026-12-08-routing-and-spelling/cells_duplicate_birth_checks/cells_birth_geometry_check.py`.
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`).
- **dependencies:** `library/laws/shared-prefix-action-obstructions.md`, `library/realisations/shared-prefix-transducer-checker.md`.

---

## Theorem 1: Strict 6-level equivalence refinement chain

Consider live unmarked bands $b$ at a step of right-end interval-exchange induction, evaluated downstream by a weighted sequential transducer $\mathcal{T}$ (and optionally entering a shared-prefix phase with prefix $U$). Define six equivalence relations on bands (ordered from finest to coarsest):

1. $\equiv_{\mathrm{id}}$: same physical band handle (same slot identity).
2. $\equiv_{\mathrm{next}}$: same byte word $\mathrm{word}(b)$ **and** same next parent word $\mathrm{next}(b)$.
3. $\equiv_{\mathrm{wws}}$: same byte word $\mathrm{word}(b)$, same canonical split (when $|\mathrm{word}(b)| \ge 2$), and same band width $w(b)$.
4. $\equiv_{\mathrm{word}}$: same byte word $\mathrm{word}(b)$.
5. $\equiv_{\alpha}$: same full transducer action $\alpha_{\mathrm{word}(b)}|_Q$ on all states $Q$.
6. $\equiv_{R(U)}$: same restricted child action $\alpha_{\mathrm{word}(b)}|_{R_Q(U)}$ after a shared prefix $U$.

**Statement (Proved + Exhaustively Checked).** On live unmarked bands, each relation refines the next (except that $\equiv_{\mathrm{next}}$ and $\equiv_{\mathrm{wws}}$ are incomparable unless restricted to equal-width bands, where $\equiv_{\mathrm{next}} \cap \equiv_{\mathrm{width}}$ strictly refines $\equiv_{\mathrm{wws}}$), and in particular the chain
$$\equiv_{\mathrm{id}} \;\subsetneq\; (\equiv_{\mathrm{next}} \cap \equiv_{\mathrm{width}}) \;\subsetneq\; \equiv_{\mathrm{wws}} \;\subsetneq\; \equiv_{\mathrm{word}} \;\subsetneq\; \equiv_{\alpha} \;\subsetneq\; \equiv_{R(U)}$$
consists entirely of **strict** inclusions.

### Structural proof of the separation

The separation between construction-move equivalence ($\equiv_{\mathrm{next}}$) and all word/decoder equivalences ($\equiv_{\mathrm{wws}}, \equiv_{\mathrm{word}}, \equiv_{\alpha}, \equiv_{R(U)}$) is architectural:
- Every decoder equivalence ($\equiv_{\mathrm{word}}, \equiv_{\alpha}, \equiv_{R(U)}$) factors through the **intrinsic** monoid homomorphism $\Sigma^* \to M^Q \rtimes Q^Q$ mapping a word $W$ to its transducer action $\alpha_W$. It is completely invariant under where an occurrence of $W$ sits in the interval exchange.
- By contrast, the next elementary cut pairing a band $b$ with its partner depends on **extrinsic** order invariants: the positions of $b$ in the source order $\mathrm{src}$ and image order $\mathrm{img}$ relative to the active front $\mathrm{src}[-1], \mathrm{img}[-1]$ and the cumulative widths of intervening bands.
- Consequently, two physical bands can carry the exact same word $W$, the exact same canonical Lyndon split, and the exact same width $w$, yet sit at different ranks in $\mathrm{src}$ and $\mathrm{img}$, causing them to meet distinct partners at their next cuts.

Conversely, even knowing $\equiv_{\alpha}$ or $\equiv_{R(U)}$ allows strictly more merging for **decoding** than $\equiv_{\mathrm{word}}$ permits for **spelling**, because a finite-state weighted transducer homomorphism $\alpha : \Sigma^* \to M^Q \rtimes Q^Q$ is non-injective on $\Sigma^*$ (Law 1 and Law 5 of `library/laws/shared-prefix-action-obstructions.md`). Therefore, sharing decoder actions (by $\equiv_{\alpha}$ or $\equiv_{R(U)}$) and sharing construction moves must be kept strictly separate: merging bands by decoder equivalence or even by `(word, canonical split, width)` during induction corrupts subsequent cuts.

### Exact minimal verified witnesses for every strict inclusion

All witnesses below were verified mechanically by `checker.py` (Suites 5 and 6; exhaustive search over all 14,464 primitive marked and unmarked traces with $q = 2, n \le 11$ and $q = 3, n \le 7$, and all binary words up to length 10 in the 8-state $q = 2$ RLE1 length transducer):

| Strict inclusion | Minimal witness | Standing | Exact detail |
|---|---|---|---|
| $\equiv_{\mathrm{id}} \subsetneq (\equiv_{\mathrm{next}} \cap \equiv_{\mathrm{width}})$ | Marked $T = \texttt{aababa}$ ($n = 6$) | Exhaustively checked | Two distinct unmarked width-1 bands spelling `b` both receive the identical next parent `ab` (yet remain distinct physical bands with distinct later itineraries). |
| $(\equiv_{\mathrm{next}} \cap \equiv_{\mathrm{width}}) \subsetneq \equiv_{\mathrm{wws}}$ (any $|W| \ge 1$) | $T = \texttt{aabb}$ ($n = 4$, both unmarked & marked) | Exhaustively minimal ($n = 4$) | Unmarked: two width-1 bands spelling `b` receive next parents `abb` vs `ab`. Marked: two unmarked width-1 bands spelling `a` receive next parents `aabb` vs `ab`. |
| $(\equiv_{\mathrm{next}} \cap \equiv_{\mathrm{width}}) \subsetneq \equiv_{\mathrm{wws}}$ (compound $|W| \ge 2$, canonical split) | Unmarked $T = \texttt{aaabab}$ ($n = 6$); marked $T = \texttt{aababa}$ ($n = 6$) | Exhaustively minimal ($n = 6$) | Two simultaneous unmarked width-1 bands spelling `W = ab` (identical canonical split `(a, b)`) receive distinct next parents `aabab` vs `aab`. |
| Same, exceeding arbitrary inline width (02:12 family) | $W_k = \texttt{a(bc)}^k$, $T_k = \texttt{a} W_k W_k \texttt{a}$ ($k = 1 \dots 20$; $k = 8$ gives $|W_8| = 17$) | Checked ($k = 1 \dots 20$) | Two simultaneous unmarked width-1 bands spelling $W_k$ (identical canonical split) receive distinct next parents $\texttt{a} W_k$ and $\texttt{a} W_k W_k$. |
| $\equiv_{\mathrm{wws}} \subsetneq \equiv_{\mathrm{word}}$ | Marked $T = \texttt{aaabb}$ ($n = 5$) | Exhaustively minimal | Two simultaneous unmarked bands both spell `a`, with distinct widths `2` and `1`. |
| $\equiv_{\mathrm{word}} \subsetneq \equiv_{\alpha}$ | $q = 2$ RLE1 length transducer ($|Q| = 8$): `01001` vs `01101` (length 5) | Exhaustively minimal | Distinct words (and distinct RLE1 byte outputs) with the **exact same** `(exit_state, output_length)` action on all 8 entering states: both prefix `01` to $\{S, (1,1)\}$, from both of which `001` and `101` exit to `(1, 1)` with length `+3`. |
| $\equiv_{\alpha} \subsetneq \equiv_{R(U)}$ | $q = 2$ RLE1 length transducer, $U = \texttt{010}$ ($R_Q(U) = \{(0,1)\}$): `001` vs `101` (length 3) | Exhaustively minimal | Identical action on $R_Q(\texttt{010})$ (both map `(0,1)` to `((1,1), 3)`), yet distinct global actions on $Q$: from `(0,2)`, `001` triggers pending count and exits `S` whereas `101` exits `(1,1)`. |

---

## Theorem 2: Exact positive boundary — Same-winner suffix splice lemma

While equal words do not share future moves, consecutive cuts *do* collapse when the **extrinsic order condition** of a same-winner phase holds.

**Statement (Proved + Exhaustively Checked).** At a step of right-end induction, let $X = \mathrm{src}[-1]$ be the rightmost source band, unmarked, with word $U$ and remaining width $w = w(X)$. Suppose the rightmost $k \ge 1$ bands of the image order, $\mathrm{img}[-k], \dots, \mathrm{img}[-1]$, are all unmarked, do not include $X$, have words $V_k, \dots, V_1$ (reading left-to-right in $\mathrm{img}$), and have total width
$$M = \sum_{j=1}^{k} w(\mathrm{img}[-j]) < w.$$
Then the next $k$ elementary cuts have the **exact** combined effect:
1. $w(X)$ decreases to $w - M$; the source order $\mathrm{src}$ and all marks are unchanged;
2. the contiguous suffix $(\mathrm{img}[-k], \dots, \mathrm{img}[-1])$ is removed from the end of $\mathrm{img}$ and spliced, **in its existing left-to-right order**, immediately after $X$ in $\mathrm{img}$;
3. each band $b_j = \mathrm{img}[-j]$ in the suffix receives the new word $U \cdot V_j$ while preserving its width $w(b_j)$ and source position;
4. *(Equal-loser subcase)* if additionally all $V_j = V$ are equal, the $k$ cuts also build a single shared word $U \cdot V$ — though the resulting $k$ equal-word bands remain distinct physical handles whose subsequent construction moves may diverge by Theorem 1.

**Proof.** Proceed by induction on $j = 1, \dots, k$. Before cut $j$, $X$ remains at $\mathrm{src}[-1]$ because every previous cut had $X$ strictly wider than the loser band and therefore modified only $\mathrm{img}$, never $\mathrm{src}$. Its remaining width is $w - \sum_{r=1}^{j-1} w(b_r) > w - M > 0$, and in particular exceeds $w(b_j)$ because $\sum_{r=1}^{j} w(b_r) \le M < w$. Moreover $b_j$ is at $\mathrm{img}[-1]$ (since $b_1, \dots, b_{j-1}$ were popped from the right end of $\mathrm{img}$ and inserted strictly after $X$, and $X$ is not in the suffix). Thus cut $j$ pairs $(X, b_j)$, subtracts $w(b_j)$ from $w(X)$, updates $\mathrm{word}(b_j) \leftarrow U \cdot V_j$, pops $b_j$ from $\mathrm{img}$, and inserts $b_j$ **immediately after $X$** in $\mathrm{img}$ — i.e., immediately *before* $b_{j-1}, \dots, b_1$ which were previously inserted immediately after $X$. After all $k$ cuts, the inserted block immediately following $X$ is $(b_k, b_{k-1}, \dots, b_1)$, which is the original suffix in its exact left-to-right order. $\blacksquare$

**Connection to shared-prefix transducer actions.** A same-winner phase produces precisely the shared-prefix family $\langle U; V_1, \dots, V_k \rangle$ analysed in `library/laws/shared-prefix-action-obstructions.md`:
- *Geometrically*, the $k$ cuts collapse to 1 range splice without altering future construction moves.
- *Algebraically (for weighted transducer evaluation)*, storing $\alpha_U|_Q$ once compresses each child $V_j$'s action payload to $|R_Q(U)|$ entries (in RLE1, $\le 5$ entries unconditionally and $1$ entry for almost all $U$), surviving all further prepends, while keeping every child's physical band handle separate for future construction moves.

**Computational verification (Checked).** Suite 6 of `checker.py` verifies Theorem 2 by running a one-shot macro-splice predictor against step-by-step scalar right-end cuts on every maximal same-winner phase ($k \ge 2$) across all **14,464** primitive traces ($q = 2, n \le 11$ and $q = 3, n \le 7$, both marked and unmarked): all **1,719** phases (covering **3,542** elementary cuts) match in `(widths, sources, images, words, carries)` with zero discrepancies.
