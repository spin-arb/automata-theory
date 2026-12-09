# Shared-Prefix Left-Multiplier Kernels and RLE1 Rank Collapse

Investigation ID: `monoids-and-congruences--shared-prefix-left-kernel-rank-collapse`
Programme: `monoids-and-congruences`
Mechanisms:
- `shared-prefix-monoid:fibrewise-left-multiplier-kernel`
- `shared-prefix-monoid:rle1-rank-trichotomy-payload-collapse`
- `shared-prefix-monoid:non-cancellative-prepend-and-nesting-laws`

## Bounded Question

Given a deterministic weighted sequential transducer $T = (Q, A, \delta, \omega)$ with output weights in an arbitrary monoid $(M, \cdot, 1)$ (not assumed left-cancellative, commutative, or finite) and a shared-prefix family $\{U V_1, \dots, U V_k\}$ evaluated on an allowed entering-state set $E \subseteq Q$:

1. **Exact minimal child congruence (general monoid $M$).** When $\Phi_U|_E$ is stored once, what is the exact quotient $\ker(L_{U,E})$ of child actions $\Phi_{V_i}$ needed to recover $\Phi_{U V_i}|_E$ (exact exit state and output weight for every $q \in E$)? How does left-cancellativity of $M$ versus weight-annihilation in non-cancellative monoids (saturating length, absorbing error $\bot$, tropical $\min$) govern the minimal payload?
2. **Prepend survival and nested shared-rule asymmetry.** Which payload reductions survive arbitrary further prepends $P \cdot (U V_i)$, what is the exact necessary and sufficient survival condition, and what happens when a shared-prefix rule $(U, i)$ becomes a child (loser) or winner of another shared-prefix rule $\langle P; \dots, (U, i), \dots \rangle$?
3. **Parameterized RLE1 rank trichotomy and $O(1)$ payload collapse.** For the founding seed RLE1 decoding transducer over an alphabet $\Sigma = \{0, \dots, q-1\}$ ($q \ge 2$) in both its $4q+1$-state byte-output model $T_{\mathrm{RLE1}}^{\mathrm{byte}}(\Sigma)$ and its $3q+2$-state length-output model $T_{\mathrm{RLE1}}^{\mathrm{len}}(\Sigma)$, what is the exact transformation rank $r(U) = |\delta(Q, U)|$ of every non-empty word $U \in \Sigma^+$, what is the exact distribution of ranks by word length $L$, and what child-payload savings and nesting collapse does this yield?
4. **Separation from construction moves.** How does the algebraic hierarchy of equivalences — formal run-itinerary identity, right-end induction next-parent equivalence, byte-word equality, unconditional decoder action equivalence $\ker(\Phi)$, and prefix-conditioned child equivalence $\ker(L_{U,E})$ — separate in both directions?

## Source Pins

- `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
- `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (specifically `mibz2-rle1-pilot` @ `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781` `research/synthesis/rle1-boundary-state-pilot/README.md`)
- Motivating exchange (provenance only; all theorems proved and checked independently here): `lmmx/mibz2` @ `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `docs/journal/2026-12-08-exchange/0212-claude.md`.
- Sibling live investigations drawn on as provenance (not modified): `composition-and-summaries--shared-prefix-transducer-actions@0b3feab634ad5c5fba66fef69eb5ca766f1199de`, `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`.

## Frozen Hypotheses and Proof / Checking Obligations (Stop Test)

Before running computational checks, we freeze the following obligations and acceptance bar:

1. **H1 (Fibrewise left-multiplier kernel).** $\Phi_{U V_1}|_E = \Phi_{U V_2}|_E$ iff for every $q' \in R_U(E) = \delta(E, U)$, $\delta(q', V_1) = \delta(q', V_2)$ and $\omega(q', V_1) \equiv_{W_U(q'; E)} \omega(q', V_2)$, where $W_U(q'; E) = \{\omega(q, U) : q \in E, \delta(q, U) = q'\}$ and $m_1 \equiv_W m_2 \iff \forall w \in W,\; w \cdot m_1 = w \cdot m_2$.
   - *Obligation:* Complete algebraic proof + exhaustive Python verification over finite weighted transducers on left-cancellative ($(\mathbb{N}, +)$, $B^*$) and non-cancellative (saturating $\oplus_K$, absorbing $\mathbb{N}\cup\{\bot\}$, tropical $\min$) monoids.
2. **H2 (Prepend-survival iff criterion & non-invariant weight-annihilation obstruction).** Given $\Phi_P|_E$ and $\Phi_U$, the payload $\pi_{U,E}(V)$ suffices to determine $\Phi_{PUV}|_E$ for all $V$ iff (i) $R_{PU}(E) \subseteq R_U(E)$ and (ii) for every $q' \in R_{PU}(E)$, $\equiv_{W_U(q'; E)}$ refines $\equiv_{W_{PU}(q'; E)}$. Both (i) and (ii) hold unconditionally for all $P \in A^*$ and all associative monoids $M$ whenever $\delta(E, P) \subseteq E$ (in particular when $E$ is $\delta$-invariant). When $E$ is not $\delta$-invariant, (ii) can fail even when $R_{PU}(E) = R_U(E)$!
   - *Obligation:* Complete proof + explicit minimal 2-state counterexample where $R_{PU}(E) = R_U(E)$ holds while (ii) fails, plus minimal 2-state counterexample where $R_{PU}(E) \not\subseteq R_U(E)$.
3. **H3 (Nesting rank/depth asymmetry & bijective obstruction).**
   - When $U$ acts bijectively on $E$ ($|R_U(E)| = |E|$) and $M$ is left-cancellative, shared-prefix storage saves zero child entries ($|E| + k|E| > k|E|$).
   - When a shared rule $(U, i)$ becomes a child of $\langle P; \dots, (U, i), \dots \rangle$ on $\delta$-invariant $E$: if $r_P = |R_P(E)| = 1$, flattening collapses $(U, i)$ to one pair in $O(1)$ space and $O(1)$ dispatch regardless of $r_U$; if $r_P \ge 2$ while $r_U = 1$, exit state is constant $q_i^*$ while weight $p' \mapsto \omega(p', U) \cdot c_i$ still varies over $R_P(E)$ (forcing either $r_P$ stored weights per child or $+1$ dispatch hop to $U$, compounding to depth $d$ across $d$ nested rank-$\ge 2$ levels).
   - *Obligation:* Proof + explicit 2-state witnesses for bijective zero savings, $r_P = 1$ collapse, and depth-$d$ unflattened spine with $r_{P_\ell} = 2$.
4. **H4 (RLE1 exact $\{1, 2, 5\}$ rank trichotomy & exact rank generating function).** For every $q \ge 2$ and every $U = a_1^{n_1} \cdots a_s^{n_s} \in \Sigma^+$ ($a_i \neq a_{i+1}$, $n_i \ge 1$), in both $T_{\mathrm{RLE1}}^{\mathrm{byte}}(\Sigma)$ ($4q+1$ states) and $T_{\mathrm{RLE1}}^{\mathrm{len}}(\Sigma)$ ($3q+2$ states):
   - $r(U) = 5 \iff s = 1$;
   - $r(U) = 2 \iff s \ge 2$ and $\forall i \in \{2,\dots,s-1\},\; n_i \equiv 0 \text{ or } 4 \pmod 5$;
   - $r(U) = 1 \iff s \ge 3$ and $\exists i \in \{2,\dots,s-1\},\; n_i \equiv 1, 2, \text{ or } 3 \pmod 5$;
   - Every state in $Q$ is achieved as a rank-1 constant map;
   - Exact count $N_2(L; q)$ of rank-2 words of length $L$ satisfies the rational generating function derived from run-length decomposition (verified exhaustively against brute-force enumeration for $q=2, L \le 12$ and $q=3, L \le 7$, plus randomized checks for $q=256$).
5. **H5 (Four-tier equivalence separation).** Formal itinerary $\subsetneq$ right-end induction next-parent equivalence $\subsetneq$ byte-word equality $\subsetneq$ unconditional decoder equivalence $\ker(\Phi)$ $\subsetneq$ prefix-conditioned child equivalence $\ker(L_{U,E})$ — with verified constructive witnesses for every strict separation (including an exact right-end induction trace verifying equal-word, equal-width bands with different next parents, and distinct same-length RLE1 words with identical unconditional $\Phi$ and distinct words collapsed only under $\ker(L_{U,Q})$).

## Effort Budget

Single coherent bounded session: one standalone Python verification script (`check_shared_prefix_kernels.py`, zero external dependencies, runtime under 15 seconds), two reusable library records (`library/laws/shared-prefix-left-multiplier-kernel.{md,toml}` and `library/derivations/rle1-rank-trichotomy-shared-prefix-collapse.{md,toml}`), an append-only `findings.tsv`, and one concise delta. No Cells implementation or T91 timing runs.

## Log

- **2026-12-09 (Entry):** Acquired `monoids-and-congruences--shared-prefix-left-kernel-rank-collapse` (session `bc7276257132`). Checked all live holds to ensure disjoint scope from `composition-and-summaries--shared-prefix-transducer-actions`, `transducers-and-sequential-functions--shared-prefix-obstructions-and-checker`, `construction-discovery--phase-native-shared-prefix-slp`, and the RLE1 Green's-relation investigations. Froze hypotheses H1–H5 and stop test above before executing computational checks.
- **2026-12-09 (Verification & Records):** All five frozen hypotheses H1–H5 proved from first principles and passed `check_shared_prefix_kernels.py` with zero failures:
  - **H1:** 6,480 exhaustive checks across 5 monoids (`N_plus`, `str_concat`, `sat_2`, `absorbing_error`, `min_2`) + explicit bijective-$U$ strict-quotient witnesses over `sat_2` and `absorbing_error`.
  - **H2:** 11,100 $\delta$-invariant prepend-survival checks + explicit 2-state non-invariant weight-annihilation obstruction with unchanged reachable exits ($R_{PU}(E) = R_U(E) = \{0\}$) and 2-state reachable-exit obstruction.
  - **H3:** Bijective zero-savings witness (36/36 distinct composites), rank-1 parent flattening to 1 entry, rank-2 parent over rank-1 child weight spread ($9$), and depth-6 rank-2 chain ($\omega(0) + \omega(1) = 63$).
  - **H4:** Exhaustive verification of the $\{1, 2, 5\}$ rank trichotomy, exact exit sets, full $|Q|$ constant-map reachability, shared-prefix reconstruction on both $3q+2$ and $4q+1$ RLE1 models, and exact rational generating function $G_2(x)$ over all 8,190 words ($q=2, L \le 12$; 4,024/70/2 at $L=12$) and 3,279 words ($q=3, L \le 7$; 2,112/72/3 at $L=7$), plus $q=256$ spot checks ($\rho(2) \approx 1.267168$, $\rho(3) \approx 1.423606$, $\rho(256) \approx 4.215308$).
  - **H5:** Step-by-step raw `LF` first-return oracle verified equal-word, equal-width next-parent divergence on both $W_1 = \texttt{abc}$ in $T_1 = \texttt{aabcabca}$ (step 4; next parents `aabc`, `aabcabc`) and $W_8 = \texttt{a}(\texttt{bc})^8$ in $T_8 = \texttt{a}W_8 W_8 \texttt{a}$ (step 12), plus RLE1 unconditional collision (`01001` vs `01101` on all 8 states) and prefix-conditioned-only collision ($U=\texttt{010}$, `001` vs `101`).
  - Landed standalone records [`library/laws/shared-prefix-left-multiplier-kernel.{md,toml}`](../../../library/laws/shared-prefix-left-multiplier-kernel.md) and [`library/derivations/rle1-rank-trichotomy-shared-prefix-collapse.{md,toml}`](../../../library/derivations/rle1-rank-trichotomy-shared-prefix-collapse.md), plus `findings.tsv`.
