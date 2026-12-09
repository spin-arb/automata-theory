# Investigation: Reduced Holonomy, Spanning-Tree Birkhoff Normal Forms, and Run-Record Collapse for Weighted Finite-State Transducers

- **Claim ID:** `transducers-and-sequential-functions--wfst-birkhoff-and-run-record-collapse`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `wfst-reduced-holonomy:imprimitivity-integrality-and-cotree-birkhoff-rank`
  - `wfst-reduced-holonomy:run-record-collapse-and-rle1-holonomy-reduction`
- **Owned paths:**
  - `research/transducers-and-sequential-functions/wfst-birkhoff-and-run-record-collapse/`
  - `library/laws/wfst-reduced-holonomy-birkhoff-normal-form.md`
  - `library/constructions/wfst-run-record-cocycle-evaluation.md`
  - `library/realisations/wfst_reduced_holonomy_birkhoff_check.py`

## Source Pins

- `sources/registry.tsv` (at `280333654aadf81612c01f49ff45d167b223550c`):
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
- `docs/REMIT.md` (at `280333654aadf81612c01f49ff45d167b223550c`)
- `library/laws/weighted-transducer-affine-sampling.md` (at `280333654aadf81612c01f49ff45d167b223550c`, merged via PR #7)
- Upstream mibz2 journal provenance for reduced holonomy and run-record collapse: `lmmx/mibz2@8d523eaef2624d1f7139c449a902b1e0a41f30ac` (`docs/journal/2026-12-08-exchange/1538-claude.md`, `1600-chatgpt.md`, `1621-chatgpt.md`, `1621-claude.md`, and `docs/journal/2026-12-08-routing-and-spelling/README.md` §§15:51Z–16:21Z).

## Frozen Bounded Question

For deterministic additive-weight finite-state transducers $M = (Q, A, \delta, w)$ valued in $(\mathbb{Z}, +)$ (with general $(q, k, v)$ run-length escape transducers and bzip2 RLE1 as the worked example), settle four questions complementary to periodic-stretch affine sampling (`weighted-transducer-affine-sampling`) and closed-walk-union localisation:

1. **Imprimitivity-period integrality & cyclic-class potential cost:** When an SCC $C$ of the pair automaton $M \times M$ has uniform cycle mean $\lambda \in \mathbb{Q}$, what constrains the denominator of $\lambda$ and the vertex potential $h$, and when does evaluating $h(v_j) - h(v_0)$ on an aperiodic walk require tracking the endpoint pair state $v_j$ vs only $j \bmod d$?
2. **Spanning-tree co-tree Birkhoff normal form & cohomological rank collapse:** On an arbitrary SCC $C$ (including Tier 2 with nonzero reduced holonomy), prove the exact spanning-tree gauging identity reducing any walk's relative offset to $\lambda_0 j + h_F(v_j) - h_F(v_0) + \sum_{e \in E_C \setminus (F \cup \{e_0\})} \kappa'_F(e) N_e(w)$ (at most $\beta_1(C) - 1$ co-tree terms), prove generic tightness, and characterise the minimal weight-independent counter rank $r_{\mathrm{red}}(C, \Theta) \le \beta_1(C) - 1$ across a parameterised weight family $\Theta$.
3. **Worked example — general $(q, k, v)$ RLE1 pair-automaton SCC topology & quadratic holonomy collapse:** Determine the exact vertex count $|V|$, edge count $|E|$, first Betti number $\beta_1$, imprimitivity period $\mathrm{per}(C_{\mathrm{RLE}}(q, k))$, and exact reduced-holonomy rank of the unique non-diagonal recurrent SCC of the minimal $(q, k, v)$ length transducer $T_{\mathrm{len}}(q, k, v)$ for all $q \ge 2, k \ge 2$.
4. **Run-record / interval-exchange collapse beyond grammar lower bounds:** Prove that on the Tier-2 four-BWT-run Fibonacci family $T_m = V_m \# V_m \$$ with injective non-constant second-state weights $1 + c(a)$ (which forces $\Omega(m)$ bounded-period affine segments and $\Omega(\log m)$ rules in every RLSLP spelling $c(V_m)$), the run-record (interval-exchange) model collapses both relative offsets $D(j)$ and absolute offsets $Z(p)$ (under both Model A text-position queries and Model B BWT-row queries) to $O(1)$ words of space and $O(\log m)$ arithmetic operations via the Euclidean Beatty floor-sum recursion; then extend this to general WFSTs over a right-end Rauzy–Veech induction SLP of $S_{\mathrm{Rauzy}}$ rules ($O(|Q| S_{\mathrm{Rauzy}})$ space, no separate $g_B$) with explicit accounting for cut/stretch/lap/state access costs across all four representation models.

## Hypotheses (Frozen Before Computation)

- **H1 (Imprimitivity integrality):** On any SCC $C$ with imprimitivity period $d = \mathrm{per}(C)$, uniform cycle mean $\lambda$ satisfies $d \lambda \in \mathbb{Z}$ and $d h(v) \in \mathbb{Z}$ (so $d = 1 \implies \lambda \in \mathbb{Z}$), sharp for every $d \ge 1$.
- **H2 (Co-tree normal form & rank collapse):** Spanning-tree gauging + choosing $\lambda_0 = \Delta(\gamma_0)/L_0$ zeros all edges of $F \cup \{e_0\}$, leaving at most $\beta_1(C) - 1$ co-tree terms; generic weights realise $\beta_1(C) - 1$ independent coordinates, whereas structured transducer families can exhibit strict rank collapse.
- **H3 (RLE1 SCC topology & parity):** For the minimal length transducer $T_{\mathrm{len}}(q, k, v)$ ($q \ge 2, k \ge 2$), the non-diagonal recurrent pair graph has a single SCC $C_{\mathrm{RLE}}(q, k)$ whose imprimitivity period is $1$ for even $k$ and $2$ for odd $k$, whose Betti number grows as $\Theta(q^2)$ (specifically $2q^2 - 1$ for $k = 4$), and whose reduced holonomy collapses quadratically from $\Theta(q^2)$ co-tree edges to at most $|\mathrm{im}\, v|$ signed letter counts (rank $|\mathrm{im}\, v| - 1$ modulo length, collapsing to $0$ iff $v$ is constant). (Exact $|V|, |E|, \beta_1$, and rank formulas will be verified computationally for $q \in \{2..5\}, k \in \{2..6\}$ before proving in general.)
- **H4 (Run-record collapse):** On $T_m = V_m \# V_m \$$ for Fibonacci words of order $n \ge 5$, the Euclidean floor-sum recursion recovers exact $N_b(j)$, $D(j)$, and $Z(p)$ from both Model A ($p$) and Model B (BWT row $i$) in $O(1)$ space and $O(\log m)$ arithmetic steps, matching brute-force decoding at every single cut; and on general texts, right-end Rauzy–Veech SLP annotation with single-state actions $(f_U, g_U)$ matches brute-force decoding at every cut in $O(|Q| S_{\mathrm{Rauzy}})$ words.

## Finite Effort Budget & Proof/Checking Obligations

- **Budget:** Single coherent contribution within one 3-hour hold; standard-library Python 3 verification script executing in $< 10$ s.
- **Proof obligations:** Complete, self-contained mathematical proofs of Theorems 1–5 without relying on bzip2-specific background; every hypothesis, access model, and lower-bound assumption explicitly stated.
- **Checking obligations (`library/realisations/wfst_reduced_holonomy_birkhoff_check.py`):**
  - Check C1: Imprimitivity-period integrality sharpness for $d = 1 \dots 8$ plus 500 random uniform-mean SCCs (verifying $d\lambda \in \mathbb{Z}$, $dh \in \mathbb{Z}$, and cyclic-class vs within-class potential witness).
  - Check C2: Spanning-tree co-tree Birkhoff normal form on 500 random multi-mean SCCs (exact match against walk weights on random walks up to length 200, verifying $\le \beta_1 - 1$ active co-tree terms and generic rank tightness).
  - Check C3: Exhaustive SCC extraction, imprimitivity period, $|V|$, $|E|$, $\beta_1$, and exact reduced-holonomy rank computation on minimal $T_{\mathrm{len}}(q, k, v)$ for all $(q, k) \in \{2, 3, 4, 5\} \times \{2, 3, 4, 5, 6\}$ plus walk reconstruction on random words (verifying exact closed-form formulas and quadratic collapse).
  - Check C4: Four-BWT-run Fibonacci family $T_m = V_m \# V_m \$$ across Fibonacci orders $m = F_5 \dots F_{15}$ ($m = 5 \dots 610$), verifying $r = 4$, 4th-power-freeness of $V_m$, exact $O(1)$-space modular-inverse BWT-row $\leftrightarrow$ text-position map, and exact $O(\log m)$ Euclidean Beatty floor-sum recovery of $N_b(j)$, $D(j)$, and $Z(p)$ at **every** cut and **every** BWT row against brute-force decoding.
  - Check C5: Explicit right-end Rauzy–Veech induction SLP builder + single-state WFST action annotator `(f_U, g_U)` verified exact at **every** text cut on Fibonacci, Thue-bridge RLE1, random, and run-heavy texts for both generic 2-state WFSTs and RLE1.
- **Stop rule:** Stop and report an obstruction/revision if any hypothesis fails computationally; do not relax a failed hypothesis silently.

## Results & Hypothesis Verdicts (Appended After Execution)

Executed `python3 library/realisations/wfst_reduced_holonomy_birkhoff_check.py` (runtime `1.19 s`, standard library only, exit 0):

```text
C1 PASS: d=1..8 sharpness + within-class witness + 500 random uniform-mean SCCs verified
C2 PASS: 500 SCCs, 2500 walks (246731 steps) exact; 432 tight instances hitting all beta_1 - 1 active co-tree terms
C3 PASS: all 20 (q,k) pairs in {2..5}x{2..6} match exact |V|=2kq+2, |E|=2q^2+2kq, beta_1=2q^2-1, per in {1,2}, coboundary Phi, rank=q-1, and (k-2)q isolated Tier-0 unary cycles
C4 PASS: Fibonacci T_m for m=F_5..F_15 (8..987), r=4 at every scale, 4th-power-free checked through m=610, 5142 BWT rows & Model A/B Beatty floor-sum queries exact
C5 PASS: Rauzy-Veech SLP + single-state WFST annotation exact on Fibonacci [(34, 67, 4, 18), (55, 109, 4, 20), (89, 177, 4, 22), (144, 287, 4, 24)] (m, len, r, S_Rauzy), RLE1 bridge text (len=265, r=17, S_Rauzy=83), and 25 random WFSTs (1009 cuts)
ALL 5 CHECKS PASSED.
```

### Hypothesis Dispositions

- **H1 (Confirmed & Proved — Theorem 1):** `d*lambda in Z` and `d*h in Z` proved for every nontrivial SCC of imprimitivity period `d`, sharp for all `d >= 1` via the `(2d+1)`-state witness `M_d`; cyclic-class constancy iff `O(1)` endpoint-potential recovery from `j mod d` proved and separated via `M'_d`.
- **H2 (Confirmed & Proved — Theorem 2):** Spanning-tree co-tree Birkhoff normal form with `<= beta_1 - 1` active terms proved and verified on 500 random SCCs (2,500 walks, 246,731 steps; 432 generic tight hits); parameterised reduced-holonomy rank `r_red(C, Theta)` established.
- **H3 (Refined & Proved — Theorem 3):** Computation immediately refined the initial "single SCC" wording of H3: for all `q >= 2, k >= 2`, the non-diagonal recurrent pair graph of `T_len(q, k, v)` has **exactly `1 + (k - 2)q` nontrivial SCCs** — the unique coupled adjacent-phase SCC `C_1(q, k)` (`|V| = 2kq + 2`, `|E| = 2q^2 + 2kq`, `beta_1 = 2q^2 - 1` independent of `k`, `per = 1` for even `k` and `2` for odd `k`, exact coboundary `I_1 - I_0 = d Phi` collapsing reduced holonomy quadratically from `2q^2 - 1` to exact rank `q - 1`) **plus `(k - 2)q` isolated Tier-0 unary `(k + 1)`-cycles** `U_{x, delta}` (`delta in {2..k-1}`) that permanently exit to the diagonal or `C_1` upon reading any `y != x`. Only `k = 2` has a single SCC (`(k - 2)q = 0`).
- **H4 (Confirmed & Proved — Theorems 4 & 5):** Exact `O(1)`-space, `O(log m)`-time Beatty floor-sum collapse proved and checked across `m = F_5..F_15` (`5,142` BWT rows, Model A & B exact, 4th-power-freeness checked through `m = 610`, with an explicit self-contained `g_RLSLP >= 1 + ceil(log_4(m - 1))` lower bound); right-end Rauzy–Veech SLP single-state annotation (`O(|Q| S_Rauzy)`) proved and verified across Fibonacci, RLE1 multi-bridge, and 25 random WFSTs (`1,009` cuts).

## Delivered Library Records

- `library/laws/wfst-reduced-holonomy-birkhoff-normal-form.md` (Theorems 1–3)
- `library/constructions/wfst-run-record-cocycle-evaluation.md` (Theorems 4–5 + Four-Model Separation Table)
- `library/realisations/wfst_reduced_holonomy_birkhoff_check.py` (Checks C1–C5)

## Independent Second-Reading Audit (Appended)

An independent second reading audited all five theorems, proofs, and executable checks (Checks C1–C5) at `782e4a0c0454ca47105653775575dadd2c902819`:

- **Core soundness confirmed:** Theorems 1, 2, 3, 4, and 5 (imprimitivity-period integrality, co-tree Birkhoff normal form, $(q, k, v)$ RLE1 pair-SCC classification and exact $\{0, 1\}$-coboundary quadratic rank collapse $2q^2 - 1 \to q - 1$, $O(1)$-space Beatty floor-sum collapse with simultaneous $\Omega(m)$ affine and $1 + \lceil \log_4(m - 1) \rceil$ RLSLP lower bounds, and right-end Rauzy–Veech SLP single-state WFST annotation) are mathematically sound.
- **Minimal repairs applied during second reading:**
  1. **Theorem 3 proof ($2k$-cycle start vertex, Steps 2–3):** Fixed the cyclic shift slip where $x^k y^k$ (and $\gamma_b = a_0^k b^k$) was stated as starting at $(\mathrm{fresh}, (x, 1))$ (where it does not close); the exact $2k$-cycle from $(\mathrm{fresh}, (x, 1))$ is $x^{k-1} y^k x$ (equivalently $x^k y^k$ from $(\mathrm{pending}, (y, k - 1))$), matching the explicit transition trace and yielding $\eta_a(\gamma_b) = \delta_{a, b}$.
  2. **Theorem 3 setup (minimality edge case):** Noted explicitly that $T_{\mathrm{len}}(q, k, v)$ is minimal whenever $v \not\equiv 1$ (for $v \equiv 1$ every edge has weight $1$, collapsing the minimal transducer to $1$ state while this $((k-1)q+2)$-state automaton still satisfies Theorem 3 with $\Delta \equiv 0$).
  3. **Theorem 4 setup/statement/Check C4 (Fibonacci indexing):** Reconciled the 1-indexed Setup ($F_1 = 1, F_2 = 1, \dots, F_5 = 5$) with Check C4 (previously 0-indexed `m = 8..987`), extending Check C4 to the full 1-indexed range $m = F_5 \dots F_{16}$ ($m = 5 \dots 987$, `5,152` BWT rows).
- **Durable regressions added to `wfst_reduced_holonomy_birkhoff_check.py`:**
  - Check C1: full $(2d + 1)$-state pair automaton $M_d \times M_d$ construction and Tarjan SCC extraction confirming $C_d$ is an exact SCC for $d = 1 \dots 8$.
  - Check C3: explicit trace verification of $\gamma_0 = a_0^{k+1}$ from $(\mathrm{pending}, \mathrm{fresh})$ and $\gamma_b = a_0^{k-1} b^k a_0$ from $(\mathrm{fresh}, (a_0, 1))$ (plus cyclic shift $a_0^k b^k$ from $(\mathrm{pending}, (b, k - 1))$) checking cycle closure and $\eta_a(\gamma_b) = \delta_{a, b}$ across all 20 $(q, k)$ pairs.
  - Check C4: 1-indexed $F_5 = 5 \dots F_{16} = 987$ (`5,152` BWT rows) plus direct verification that $V_m$ occurs as a factor of the infinite Fibonacci Sturmian word for all checked orders.
  - Check C5: exhaustive short-word `build_rauzy_veech_slp` expansion check across all 511 binary words of length $0 \dots 8$ and unary words $a^1 \dots a^{16}$.


