# Investigation: Independent Second Reading of the RLE1 Copy Certificate (#22 and #29)

- **Claim ID:** `transducers-and-sequential-functions--rle1-copy-cert-second-reading`
- **Programme:** `transducers-and-sequential-functions`
- **Mechanisms:**
  - `fl-rauzy:rle1-total-step-trans-certificate-and-product-cocycle`
  - `rle1-copy-cert:second-reading-and-incomparability-correction`
- **Owned paths:**
  - `research/transducers-and-sequential-functions/rle1-copy-cert-second-reading/`
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/`
  - `library/derivations/fl-rauzy-first-visit-rle1-cert/`
  - `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/`
- **Draws on (read-only provenance):**
  - PR #22 merged on `master` at `1e2228bfb4f16a0b3de39ecbd1ba249a2af8516d`
  - PR #29 merged on `master` at `f5bf424` (PR head `b6eb7bed1739602c4c9f10d622eb4568deff076f`; `library/derivations/rle1-output-certificate-hierarchy.md`, `library/realisations/wheeler_copy_cert_check.py`; not modified and hierarchy not redone)

## Bounded Question

Conduct an independent second reading of the RLE1 output-byte copy-certificate claims in PR #22 (`1e2228bfb4f16a0b3de39ecbd1ba249a2af8516d`), cross-checked against PR #29 (`b6eb7bed1739602c4c9f10d622eb4568deff076f`, read-only):

1. Verify against the actual canonical bzip2 RLE1 encoder (`rle1_canonical_encode`) whether PR #22's claimed linear inclusion $\equiv^{\mathrm{trans}}_w \subsetneq \equiv^{\mathrm{step}}_w$ is false, testing both canonical encoded `000001111001` (`001` at zero-based positions 3 and 9) and canonical encoded `00` (`0` at zero-based positions 0 and 1).
2. Audit every claim, proof, comment, and checker assertion across all records and `check.py` in PR #22 (plus sibling merged records on `master`) to determine exactly what depends on the false implication and what remains valid.
3. Establish and record the exact equivalence requirements for a **whole copy**, a **streaming continuation**, and an **interior encoded cut** (separating interior-cut decoded offsets from interior-cut inherited-state continuation), while preserving PR #22's valid sparse FL first-visit cocycle and RLE1 product-cocycle constructions.
4. Land the smallest transparent correction (per Rule B4: recording what is corrected beside the record, never rewriting append-only deltas/findings silently) and durable regression checks in `check.py`.

## Frozen Stop Test and Effort Budget

- **Completeness & accuracy rule:**
  - Every canonical witness (`000001111001`, `00` / primitive `001`, `01001`, `1111000000`) must round-trip through `rle1_canonical_encode(rle1_decode(enc)) == enc`.
  - Every inclusion, incomparability, and equivalence characterization (`step <=> tot + interior-cut decoded offsets`, `all_cuts <=> step-0 (next_state, emission)`, exact `5 | L` zero-count overlap condition under `tot` vs unconditional strictness under `step`/`trans`, and soundness of `rle1_canonical_entry_signature` on `total`/`step`/`trans`/`step_trans`) must have a local proof AND pass exhaustive verification over $|\Sigma| = 3, L \le 5$ (363 words, $13^2$ state pairs) plus direct `rle1_product_cocycle` regression checks.
  - All existing valid Suites C1–C5 in PR #22 must continue to pass without weakening any assertion, and `python3 frontier/tools/frontier.py check` must pass with 0 errors and 0 warnings.
- **Scope guard:** Soundness check and minimal correction on PR #22 only; do not redo PR #29's 8-level hierarchy or touch PR #29's branch; do not reopen the `mibz2` emission programme.
- **Finite effort budget:** One bounded session, standard-library Python 3, checker runtime $< 30$ s.

## Audit Matrix of PR #22 (`1e2228bfb4f16a0b3de39ecbd1ba249a2af8516d`)

| PR #22 artifact / section | Verdict | Depends on $\equiv^{\mathrm{trans}}_w \subseteq \equiv^{\mathrm{step}}_w$? | Findings & action |
|---|---|---|---|
| `library/constructions/fl-rauzy-first-visit-rle1-cert/fl-endpoint-refined-first-visit-cocycle.md` (primary-seam law, FL first-visit cocycle Variants A & B, $k$-local comparison) | **Valid (preserved intact)** | No | Purely encoded-byte construction. Re-verified via `check.py` C1, C5 (2,012 primitive words, 23,856 intervals, 69,708 queries, 22:25 witness). Left untouched. |
| `library/constructions/fl-rauzy-first-visit-rle1-cert/rle1-output-certificate-and-product-cocycle.md` — Title, Item 1, Evidence C3 | **Refuted / narrowed** | **Yes** | Falsely claimed linear hierarchy $\equiv^{\mathrm{trans}}_w \subsetneq \equiv^{\mathrm{step}}_w \subsetneq \equiv^{\mathrm{tot}}_w$. Actually $\equiv^{\mathrm{step}}_w \parallel \equiv^{\mathrm{trans}}_w$ (strictly incomparable), both strictly finer than $\equiv^{\mathrm{tot}}_w$, with strict meet $\equiv^{\mathrm{step}\cap\mathrm{trans}}_w$ strictly coarser than $\equiv^{\mathrm{all\text{-}cuts}}_w$. Corrected beside original text with canonical witnesses `000001111001`, `00` (and primitive `001`), and `01001`. |
| `rle1-output-certificate-and-product-cocycle.md` — Item 2 & Proof §1 (closed-form entry-state tag) | **Valid (minor prose tightening)** | No | `rle1_canonical_entry_signature` refines `total`, `step`, `trans`, and `step_trans` (with `mode="trans"`) across all 363 words ($|\Sigma|=3, L\le 5$). Minor wording gap in Item 2 line 19 omitted the boundary case $c + k = 4, k = L$ under `tot`/`step` (already handled in Proof §1 line 58 and `check.py` lines 449–452); tightened and noted that the tag does not separate differing interior states when $c + k < 4, k < L$. |
| `rle1-output-certificate-and-product-cocycle.md` — Item 3 & Proof §2 (extra RLE1 data & decoded-offset safety) | **Valid core; refined & sharpened** | No | Core R1–R4 preserved. Expanded to state exact requirements for whole copy, continuation, and interior encoded cuts. Proof §2 sharpened: under $\equiv^{\mathrm{tot}}_w$, overlap $D(q) = D(p)$ with $q < p$ occurs iff $p = q + 1, q \in Z_{\mathrm{cnt}}, w = 0^L$, and **$5 \mid L$** (not every $L \ge 5$, e.g. $L = 6$ has lengths $4 \neq 5$); under $\equiv^{\mathrm{step}}_w$ or $\equiv^{\mathrm{trans}}_w$, $q < p \implies D(q) < D(p)$ holds unconditionally. |
| `rle1-output-certificate-and-product-cocycle.md` — Item 4 & Proof §3 (power-orbit $\le 6$ & product cocycle) | **Valid (preserved)** | No | `rle1_product_cocycle` tracks exact entering states $s \in Q_{\mathrm{RLE1}}$ (finer than every certificate relation), so minimizing over $s \in [s(p)]_\equiv$ works verbatim for `tot`, `step`, `trans`, `step ∩ trans`, and `all_cuts`. |
| `library/derivations/fl-rauzy-first-visit-rle1-cert/prefix-class-copy-obstructions.md` — Witnesses 1–5 | **Valid (preserved)** | No | Primary-seam wrapping, mono-run & left-maximal run-end obstructions, unrefined FL Rauzy false positive, grammar-boundary independence all re-verified via C1–C2. |
| `prefix-class-copy-obstructions.md` — Statement Item 6 & Witness 6 | **Refuted / narrowed** | **Yes** | Corrected false linear chain $\equiv^{\mathrm{trans}}_w \subsetneq \equiv^{\mathrm{step}}_w \subsetneq \equiv^{\mathrm{tot}}_w$ to the verified diamond partial order with canonical witnesses `000001111001`, `00`/`001`, and `01001`; non-convexity (`1112222112`) and overlap (`1111000000`) witnesses preserved. |
| `research/.../fl-rauzy-first-visit-rle1-cert/check.py` — Suites C1, C2, C5 | **Valid** | No | No assertions depended on $\equiv^{\mathrm{trans}}_w \subseteq \equiv^{\mathrm{step}}_w$. |
| `check.py` — Suite C3 | **Incomplete + stale text** | Text only | C3 only checked one `step \ trans` pair (`[0]`) and two `tot \ (step U trans)` pairs (`[0,0]`, `[251,251]`), never testing `trans <= step` exhaustively. Added exhaustive lattice/cut-offset/all-cuts checks and canonical witnesses. |
| `check.py` — Suite C4 | **Stale comment on line 953 (and docstring line 14)** | No | Line 953 claimed `q_star < p and E_total ALWAYS implies D(q_star) < D(p)` in canonical bzip2, contradicting C3's own `raw = 1^4 0^4, L = 5` witness; the assertion only passed in C4 because C4 looped over alphabet `{1, 2}` and `L in {2, 3}`. Clarified comment and added direct `rle1_product_cocycle` regressions on `000001111001` ($L = 3$), `1111000000` ($L = 5$), and `01001` ($L = 2$). |
| Sibling merged record `library/derivations/wheeler-prefix-class-copy-discovery/run-end-obstruction-and-rle1-certificate.md` (#20) | **Clean** | No | Uses the $4\zeta$-defect exclusion (literal-only windows); no claim of $\equiv^{\mathrm{trans}}_w \subseteq \equiv^{\mathrm{step}}_w$. |
| PR #29 (`f5bf424` / head `b6eb7bed1739`, read-only) | **Consistent** | No | PR #29 Theorem 1 already states $E_7 \subsetneq (E_5 \cap E_6) \subsetneq \{E_5, E_6\} \subsetneq E_4$ with $E_5 \parallel E_6$ (13-byte `1111001000001` for $E_6 \setminus E_5$, 4-byte `1112` for $E_5 \setminus E_6$). Our canonical witnesses `000001111001` (12-byte primitive) and `00` (2-byte canonical; 3-byte primitive `001`) are shorter, and `01001` adds the interior-state separation $(E_5 \cap E_6) \setminus \equiv^{\mathrm{all\text{-}cuts}}_w$. |

## Exact Operational Requirements: Whole Copy vs Continuation vs Interior Cut

Given an encoded match $T[q..q+L) = T[p..p+L) = w$ ($0 \le q < p \le n - L$) with entering states $s(q), s(p) \in Q_{\mathrm{RLE1}}$:

1. **Whole copy** (copying $\mathrm{out}(s(p), w)$ from $D(q)$ with length $\ell_{\mathrm{dec}}(s(p), w)$):
   - Needs **$\equiv^{\mathrm{tot}}_w$** ($\mathrm{out}(s(q), w) = \mathrm{out}(s(p), w)$), decoded offset $D(q)$, decoded length $\ell_{\mathrm{dec}}(s(p), w)$, and decoded safety (automatic $D(q) + \ell_{\mathrm{dec}} \le D(p)$ when disjoint $q \le p - L$; explicit $D(q) < D(p)$ when overlap $q < p$, which fails under $\equiv^{\mathrm{tot}}_w$ iff $p = q + 1, q \in Z_{\mathrm{cnt}}, w = 0^L, 5 \mid L$).
2. **Whole copy + streaming continuation past $p + L$**:
   - Computing exit state directly from $(s(p), w)$: needs $\equiv^{\mathrm{tot}}_w$ for the copy plus $\delta(s(p), w)$.
   - Inheriting exit state from $q$ (or composing consecutive certificates without re-running $\mathcal{T}_{\mathrm{RLE1}}$ across $p + L$): needs **$\equiv^{\mathrm{trans}}_w$** ($\mathrm{out}(s(q), w) = \mathrm{out}(s(p), w) \land \delta(s(q), w) = \delta(s(p), w)$), plus $D(q), \ell_{\mathrm{dec}}$ (overlap $q < p \implies D(q) < D(p)$ holds automatically). Does **not** determine interior encoded-cut offsets or interior states (`000001111001`, $w = \texttt{001}$ at $3, 9$).
3. **Interior encoded cut at $1 \le k < L$**:
   - **Interior-cut decoded output & decoded-offset alignment** ($\forall k \in \{1, \dots, L\},\; \mathrm{out}(s(q), w[:k]) = \mathrm{out}(s(p), w[:k])$ and $\Delta D(s(q), w[:k]) = \Delta D(s(p), w[:k])$): needs **precisely $\equiv^{\mathrm{step}}_w$** (per-encoded-step emission equality; overlap $q < p \implies D(q) < D(p)$ holds automatically). Does **not** determine final exit state (`00`, $w = \texttt{0}$ at $0, 1$) or interior states.
   - **Interior-cut offset alignment + whole-span inherited-state continuation**: needs **$\equiv^{\mathrm{step}\cap\mathrm{trans}}_w = \equiv^{\mathrm{step}}_w \cap \equiv^{\mathrm{trans}}_w$**. Still does **not** determine interior states (`01001`, $w = \texttt{01}$ at $0, 3$).
   - **Interior-cut inherited-state continuation at a fixed cut $k$**: needs **$\equiv^{\mathrm{trans}}_{w[:k]}$**; simultaneously for **every** cut $1 \le k \le L$: needs **$\equiv^{\mathrm{all\text{-}cuts}}_w$**, which holds iff $(\delta(s(q), w_0), \mathrm{emit}(s(q), w_0)) = (\delta(s(p), w_0), \mathrm{emit}(s(p), w_0))$ (exact entering state up to clean-literal collapse for $w_0$ and zero-count collapse when $w_0 = 0$).
