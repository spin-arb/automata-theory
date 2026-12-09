# Derivation: Exact Transducer Output-Byte Copy-Certificate Hierarchy and Minimal RLE1 Boundary Information

- **id:** `rle1-output-certificate-hierarchy`
- **kind:** `derivation` (with `law` and `counterexample`)
- **notation:**
  - $\tau = (Q, A, B, \delta, \lambda)$: deterministic total sequential transducer with transition $\delta : Q \times A^* \to Q$ and output $\lambda : Q \times A^* \to B^*$.
  - $\tau_{\mathrm{RLE1}}$: bzip2 RLE1 decoder over $A = \{0, \dots, \sigma-1\}$ ($\sigma \ge 2$; bzip2 uses $\sigma = 256$), minimal entering-state set $Q_{\mathrm{RLE1}} = \{q_\bot\} \cup (A \times \{1, 2, 3, 4\})$ ($|Q_{\mathrm{RLE1}}| = 4\sigma + 1$):
    - from $q_\bot$ on $c$: emit $c$, go to $(c, 1)$;
    - from $(b, m)$ ($m \in \{1, 2, 3\}$) on $c$: emit $c$, go to $(b, m+1)$ if $c = b$ else $(c, 1)$;
    - from $(b, 4)$ on $c$: emit $b^c$ (empty word if $c = 0$), go to $q_\bot$.
  - For a valid (or canonical) RLE1-encoded block $T \in A^n$, $s(p) = \delta(q_\bot, T[0..p))$ is the entering state at cut $p \in [0, n]$, $O[i] = \lambda(s(i), T[i])$ is the per-step output, and $Z_{\mathrm{cnt}} = \{i \in [0, n) : s(i) \in A \times \{4\}\}$ is the set of $\zeta = |Z_{\mathrm{cnt}}|$ count-byte positions.
  - $w = w_0 \dots w_{L-1} \in A^L$: fixed encoded length-$L$ word ($T[q..q+L) = T[p..p+L) = w$); $k_0 = \mathrm{runlen}_0(w) = \max\{j \in \{1,\dots,L\} : w_0 = \dots = w_{j-1}\}$; $m_{\mathrm{eff}}(s, w_0) = m$ if $s = (w_0, m)$ with $m \in \{1, 2, 3\}$, else $0$ (for literal-phase states).
- **standing:** `proved` and `checked` (independently second-read and exhaustively verified across finite domains and 5,004 canonical bzip2 RLE1 blocks in `wheeler_copy_cert_check.py`, Suites S4–S6, 0 mismatches).
- **statement:** Inside a fixed Wheeler length-$L$ prefix class $I_L(w)$, certifying that an earlier encoded occurrence $q < p$ emits identical **decoded output bytes** under $\tau_{\mathrm{RLE1}}$ is governed by three exact laws:
  1. The eight natural certificate predicates form a strict partial order in which per-step output equality ($E_5$) and composable output+exit-state equality ($E_6$) are strictly incomparable, both strictly stronger than exact output-byte equality ($E_4$), while left-context predicates ($E_1$ BWT letter, $E_2$ count-flag + preceding byte) and output-length equality ($E_3$) are strictly too weak; every strict separation and incomparability is realised inside canonical bzip2 RLE1 blocks.
  2. **Exact Mod-5 Literal-Phase Collapse Theorem:** On any word $w = a^{k_0} u \in A^L$ of any length $L \ge 1$ over any alphabet $A$, the four literal entering phases $m_{\mathrm{eff}} \in \{0, 1, 2, 3\}$ collapse into **at most $3$** distinct decoded outputs (never $4$!), with exact sharp upper bounds determined solely by $k_0 \bmod 5$: $\{0: 1,\; 1: 2,\; 2: 3,\; 3: 3,\; 4: 2\}$ for non-unary $w$ and $\{0: 1,\; 1: 1,\; 2: 2,\; 3: 2,\; 4: 2\}$ for unary $w = a^L$ (whereas composable equivalence $\equiv_w^{\mathrm{comp}}$ reaches $4$ literal classes iff $w$ is unary).
  3. **Unbounded-Past Obstruction vs $Z_{\mathrm{cnt}} + 3$-Byte Sufficiency:** No finite left-context depth $d$ (no $d$-step Wheeler LF refinement) certifies RLE1 output-byte equality on canonical bzip2 blocks (witnessed by canonical $\mathtt{255}^{5k}$ blocks for every $d = 5k$). Conversely, once the $\zeta$ count-byte positions $Z_{\mathrm{cnt}}$ are known, at most $3$ preceding bytes reconstruct $s(p)$ exactly (and $2$ preceding bytes do not suffice).
- **hypotheses:** Canonical bzip2 RLE1 encoding uses 8-bit counts $0..255$ (max chunk $4 + 255 = 259$ identical raw bytes); general transducer statements hold for arbitrary deterministic total sequential transducers.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md` §1 "What changes at RLE1", `k_local_emitter_witnesses.py`)
- **dependencies:**
  - Encoded-byte construction and acquisition: [`library/constructions/wheeler-copy-certificate-transducer.md`](../constructions/wheeler-copy-certificate-transducer.md)
  - Executable checker: [`library/realisations/wheeler_copy_cert_check.py`](../realisations/wheeler_copy_cert_check.py)

---

## 1. The 8-Level Transducer Copy-Certificate Lattice on $I_L(w)$

For two linear occurrences $0 \le q < p \le n - L$ in the same Wheeler length-$L$ prefix class $I_L(w)$ ($T[q..q+L) = T[p..p+L) = w$), define eight natural certificate relations:

| Predicate | Definition on $(q, p)$ inside $I_L(w)$ | Operational meaning |
|---|---|---|
| $E_0$ | $T[q..q+L) = T[p..p+L) = w$ | Encoded-byte prefix class only |
| $E_1$ | $E_0 \land T[(q-1)\bmod n] = T[(p-1)\bmod n]$ | Same BWT letter (1-byte left context) |
| $E_2$ | $E_1 \land (\mathbf{1}[q \in Z_{\mathrm{cnt}}] = \mathbf{1}[p \in Z_{\mathrm{cnt}}])$ | Same BWT letter and same count-byte flag |
| $E_3$ | $E_0 \land |\lambda(s(q), w)| = |\lambda(s(p), w)|$ | Equal decoded output length |
| $E_4$ | $E_0 \land \lambda(s(q), w) = \lambda(s(p), w)$ | **Exact output-byte copy certificate** |
| $E_5$ | $E_0 \land \forall j < L,\; O[q+j] = O[p+j]$ | Per-step output equality (`mibz2@3d8fbc10f0` refined BWT label) |
| $E_6$ | $E_4 \land \delta(s(q), w) = \delta(s(p), w)$ | **Composable certificate** (output bytes + exit state) |
| $E_7$ | $E_0 \land s(q) = s(p)$ | Equal entering RLE1 state ($4\sigma+1$ states) |

### Theorem 1 (Exact Containment Lattice and Canonical RLE1 Strictness)
For every deterministic sequential transducer $\tau$, the universal inclusions are:
$$E_7 \subseteq (E_5 \cap E_6) \subseteq \{E_5,\; E_6\} \subseteq E_4 \subseteq E_3 \subseteq E_0, \qquad E_2 \subseteq E_1 \subseteq E_0.$$
For bzip2 RLE1, **every inclusion above is strict**, **$E_5$ and $E_6$ are strictly incomparable**, and the left-context chain $E_2 \subsetneq E_1$ is strictly incomparable with $E_3, E_4, E_5, E_6, E_7$ (in particular $E_2 \not\subseteq E_3$ and $(E_2 \cap E_3) \not\subseteq E_4$). Every separation is witnessed inside a **canonical bzip2 RLE1 block**:

| Separation | Canonical encoded block `enc` | $(q, p, L)$, $w$ | Entering states $(s(q), s(p))$ | Why it separates |
|---|---|---|---|---|
| $E_7 \subsetneq E_5 \cap E_6$ | `[1,1,2,1,1]` | $(0, 3, 2)$, `[1,1]` | $(q_\bot, (2,1))$ | Both emit `([1],[1])`, exit `(1,2)` |
| $E_7 \subsetneq E_5 \cap E_6$ (cross-phase!) | `[1,1,1,1,1,2,1,2]` | $(4, 6, 2)$, `[1,2]` | $((1,4), (2,1))$ | Count `1` of `1` equals literal `1`; exit `(2,1)` |
| $E_5 \not\subseteq E_6$ | `[1,1,1,2]` | $(0, 1, 2)$, `[1,1]` | $(q_\bot, (1,1))$ | Per-step `([1],[1])` equal; exits `(1,2) != (1,3)` |
| $E_6 \not\subseteq E_5$ | `[1,1,1,1,0,0,1,0,0,0,0,0,1]` | $(4, 10, 3)$, `[0,0,1]` | $((1,4), (0,3))$ | Per-step `("",[0],[1]) != ([0],"",[1])`; total `[0,1]`, exit `(1,1)` |
| $E_4 \setminus (E_5 \cup E_6)$ | `[1,1,1,1,0,0,1,0,0,0,0,0,1]` | $(4, 10, 2)$, `[0,0]` | $((1,4), (0,3))$ | Total `[0]` equal; per-step & exits `(0,1) != q_bot` differ |
| $E_4 \setminus (E_5 \cup E_6)$ (nonzero count) | `[255,255,255,255,255,255]` | $(3, 4, 2)$, `[255,255]` | $((255,3), (255,4))$ | Total `255^256` equal; per-step `(1,255) != (255,1)` & exits differ |
| $E_3 \setminus E_4$ | `[1,1,1,2,2,2,2,1,1,2]` | $(1, 7, 3)$, `[1,1,2]` | $((1,1), (2,4))$ | Both length 3; bytes `[1,1,2] != [2,1,2]` (`mibz2@3d8fbc10f0`) |
| $(E_2 \cap E_3) \setminus E_4$ | `[2,2,2,2,1,1,1,2,2,2,1,1]` | $(3, 9, 2)$, `[2,1]` | $((2,3), (2,2))$ | Same prev `2`, both non-count, both len 2; `[2,2] != [2,1]` |
| $E_2 \setminus E_3$ | `[2,2,2,2,2,3,2,2,2]` | $(0, 3, 2)$, `[2,2]` | $(q_\bot, (2,3))$ | Same cyclic prev `2`, both non-count; len `2 != 3` |
| $E_1 \setminus E_2$ | `[1,1,1,2,2,2,2,1,1,2]` | $(0, 7, 2)$, `[1,1]` | $(q_\bot, (2,4))$ | Same cyclic prev `2`; non-count vs count |
| $E_4 \setminus E_1$ | `[1,1,2,1,1]` | $(0, 3, 2)$, `[1,1]` | $(q_\bot, (2,1))$ | Different cyclic prev `1 != 2`; identical output `[1,1]` |

*Proof.* Universal inclusions follow directly from the definitions (and are verified across all 98,260 state-word pairs for $\sigma = 4, L \le 4$ in Suite S4). The binary 13-byte block `[1,1,1,1,0,0,1,0,0,0,0,0,1]` is the canonical encoding of raw `1^4 0 1 0^4 1`: its count-`0` transitions act as $\varepsilon$-emissions, allowing `"" · 0 = 0 · ""` to equalize total output while shifting per-step boundaries. Every witness in the table is verified canonical and checked in Suite S4. $\square$

**Consequence for `mibz2`:** Requiring per-step output equality ($E_5$, as in the 22:25 refined-BWT-label theorem) is sufficient for an output-byte copy ($E_5 \subsetneq E_4$), but is **strictly stronger than necessary** (rejects valid composable copies like `E6 \ E5`) and **does not guarantee exit-state equality** ($E_5 \not\subseteq E_6$). Conversely, knowing only `is_count` and the BWT letter ($E_2$)—even combined with exact output length ($E_3$)—is **insufficient** to certify an output-byte copy.

---

## 2. Exact Mod-5 Literal-Phase Collapse Theorem

For a fixed Wheeler prefix class $I_L(w)$ with $w = a^{k_0} u \in A^L$ ($k_0 = \mathrm{runlen}_0(w) \ge 1$), how many distinct entering-state equivalence classes actually exist? Split $Q_{\mathrm{RLE1}}$ into:
- the $3\sigma + 1$ **literal-phase** entering states $Q_{\mathrm{lit}} = \{q_\bot\} \cup (A \times \{1, 2, 3\})$, and
- the $\sigma$ **count-byte** entering states $Q_{\mathrm{cnt}} = A \times \{4\}$.

On $Q_{\mathrm{lit}}$, every state $(b, m)$ with $b \ne a$ behaves identically to $q_\bot$ on $w$ (both emit $a$ and transition to $(a, 1)$). Thus $\lambda(s, w)$ and $\delta(s, w)$ on $Q_{\mathrm{lit}}$ depend only on the 4-value relative literal phase $m_{\mathrm{eff}}(s, a) \in \{0, 1, 2, 3\}$. Surprisingly, the decoded output NEVER distinguishes all 4 values of $m_{\mathrm{eff}}$:

### Theorem 2 (Exact Mod-5 Literal-Phase Collapse — Universal Ceiling 3)
Let $w = a^{k_0} u \in A^L$ ($L \ge 1$, $k_0 = \mathrm{runlen}_0(w)$, $k_0 = 5q + r$ with $r \in \{0, 1, 2, 3, 4\}$).

1. **Unary case ($k_0 = L$, $w = a^L$).** For $m \in \{0, 1, 2, 3\}$,
   $$\lambda((a, m), a^L) = a^{\,L + \lfloor (m + L)/5 \rfloor (a - 1)}, \qquad \delta((a, m), a^L) = \text{phase }(m + L) \bmod 5.$$
   Since $\lfloor (m + L) / 5 \rfloor \in \{q, q + 1\}$, the decoded output takes **at most $2$** distinct values on $Q_{\mathrm{lit}}$ (and exactly $1$ when $r \in \{0, 1\}$ or $a = 1$). By contrast, the exit states $(m + L) \bmod 5$ are all distinct, so composable equivalence $\equiv_{a^L}^{\mathrm{comp}}$ has **exact literal class count $4$**.
2. **Non-unary case ($k_0 < L$, $w = a^{k_0} c v$ with $c \ne a$).** Both exact output-byte equivalence $\equiv_w^{\mathrm{out}}$ AND composable equivalence $\equiv_w^{\mathrm{comp}}$ on $Q_{\mathrm{lit}}$ are coarsenings of the exact mod-5 partition of $\{0, 1, 2, 3\}$:

   | $k_0 \bmod 5$ | Exact coarsest universal partition of $m_{\mathrm{eff}} \in \{0, 1, 2, 3\}$ | Sharp max classes ($\equiv_w^{\mathrm{out}}$ and $\equiv_w^{\mathrm{comp}}$) |
   |---|---|---|
   | $0$ | $\{\{0, 1, 2, 3\}\}$ | **$1$** (all literal phases always agree!) |
   | $1$ | $\{\{0, 1, 2\},\; \{3\}\}$ | **$2$** |
   | $2$ | $\{\{0, 1\},\; \{2\},\; \{3\}\}$ | **$3$** |
   | $3$ | $\{\{0\},\; \{1\},\; \{2, 3\}\}$ | **$3$** |
   | $4$ | $\{\{0\},\; \{1, 2, 3\}\}$ | **$2$** |

   In particular, **no word $w \in A^*$ of any length over any alphabet ever has $4$ distinct literal-phase decoded outputs** (universal ceiling $3$, independent of $|A|$), and composable equivalence $\equiv_w^{\mathrm{comp}}$ has $4$ literal classes **if and only if** $w$ is unary.

*Proof.* Along $a^{k_0}$, the unary action advances along the 5-cycle $0 \to 1 \to 2 \to 3 \to 4 \to 0$ (identifying $0 \equiv q_\bot$ and $j \equiv (a, j)$), firing the count transition $4 \xrightarrow{a} 0$ (which replaces output $a$ by $a^a$) exactly $C(m, k_0) = \lfloor (m + k_0) / 5 \rfloor$ times, and exiting at phase $(m + k_0) \bmod 5$. This proves (1). For (2), upon reading the first differing letter $c \ne a$, **every** non-count phase in $\{0, 1, 2, 3\}$ emits literal $c$ and transitions to the **same** state $(c, 1)$. Consequently, any two phases $m_1, m_2 \in \{0, 1, 2, 3\}$ with $(m_i + k_0) \bmod 5 \ne 4$ and $C(m_1, k_0) = C(m_2, k_0)$ emit identical prefixes through $a^{k_0} c$ and land in the identical state $(c, 1)$, hence agree in both output and exit state for every suffix $v \in A^*$. Evaluating $\bigl(C(m, 5q + r),\, \mathbf{1}[(m + r) \bmod 5 = 4]\bigr)$ across $m \in \{0, 1, 2, 3\}$ for each $r \in \{0, 1, 2, 3, 4\}$ yields the five partitions in the table. Sharpness of every entry is verified in Suite S5 across 829 exhaustive and 720 longer words ($k_0 \le 15$). $\square$

*Remark (count-byte phase).* For $s = (b, 4) \in Q_{\mathrm{cnt}}$, reading $w_0$ emits $b^{w_0}$ and resets to $q_\bot$, so the output depends on $b \in A$ (up to $\sigma$ distinct count classes when $w_0 \ne 0$, collapsing to $1$ class when $w_0 = 0$ because $b^0 = \varepsilon$!). Globally, count-byte entries occur only at the $\zeta$ positions of $Z_{\mathrm{cnt}}$ (median $0.003\%$ of $n$ on Wikidata blocks per `mibz2@3d8fbc10f0`).

---

## 3. Unbounded-Past Obstruction and Exact Extra RLE1 Information

Can Wheeler path coherence alone—stepping backwards $d$ times via $\mathrm{LF}$ to match a length-$d$ left context $T[q-d..q) = T[p-d..p)$—supply the missing RLE1 entering state? **No, for any finite $d$.**

### Theorem 3 (Canonical Unbounded-Past Wheeler-Coherence Obstruction)
For every integer $k \ge 1$ and left-context depth $d = 5k$, there exists a **canonical bzip2 RLE1 block** $T_k$ containing two linear occurrences $q < p$ of $w = [\mathtt{255}, \mathtt{1}, \mathtt{2}]$ ($L = 3$, easily padded to any $L \ge 3$) such that:
1. $T_k[q - d .. q) = T_k[p - d .. p) = \mathtt{255}^{5k}$ (identical left context of depth $d$, so $d$ backward Wheeler $\mathrm{LF}$ steps never separate $q$ and $p$);
2. yet $s(q) = q_\bot$ (literal phase, emitting $[\mathtt{255}, \mathtt{1}, \mathtt{2}]$, length $3$) while $s(p) = (\mathtt{255}, 4)$ (count-byte phase, emitting $\mathtt{255}^{255} \cdot [\mathtt{1}, \mathtt{2}]$, length $257$).

*Construction.* Encode the raw stream $\mathtt{0} \cdot \mathtt{255}^{259k + 1} \cdot \mathtt{1}\,\mathtt{2}\,\mathtt{0} \cdot \mathtt{255}^{259(k+1)} \cdot \mathtt{1}\,\mathtt{2}$. Because bzip2's maximum 8-bit count is $255$, each chunk of $259 = 4 + 255$ copies of byte $\mathtt{255}$ encodes canonically as $\mathtt{255}^5$. Thus the two runs encode as $\mathtt{255}^{5k+1}$ and $\mathtt{255}^{5k+5}$ (total encoded length $10k + 12$), giving $s(1 + 5k) = q_\bot$ and $s(1 + (5k + 1) + 3 + (5k + 4)) = s(10k + 9) = (\mathtt{255}, 4)$ after identical $\mathtt{255}^{5k}$ left contexts (corrected from a typographical extra `+ 4` in the initial PR #29 prose; `wheeler_copy_cert_check.py` Suite S6 always used `10k + 9`). (Verified canonical for $d \in \{5, 10, 25, 50, 100\}$ in Suite S6.) $\square$

### Theorem 4 (Exact Extra RLE1 Information: $Z_{\mathrm{cnt}} + 3$ Preceding Bytes)
Once the set $Z_{\mathrm{cnt}}$ of $\zeta$ count-byte positions is marked, the exact entering RLE1 state $s(p)$ at every position $p \in [0, n)$ is determined locally from $Z_{\mathrm{cnt}}$ and at most **$3$ preceding bytes** $T[\max(0, p-3)..p)$:
- If $p \in Z_{\mathrm{cnt}}$: $s(p) = (T[p - 1], 4)$ ($1$ preceding byte).
- If $p \notin Z_{\mathrm{cnt}}$: let $z^- = \max(\{z \in Z_{\mathrm{cnt}} : z < p\} \cup \{-1\})$. If $p = 0$ or $p - 1 = z^-$, then $s(p) = q_\bot$; otherwise $s(p) = (b, m)$ where $b = T[p - 1]$ and $m = \min\bigl(3,\, \mathrm{runlen\_back}(p, b),\, (p - 1) - z^-\bigr) \in \{1, 2, 3\}$.

Furthermore, **$3$ preceding bytes are sharp**: even with $Z_{\mathrm{cnt}}$ completely known and disjoint from the local window, $2$ preceding bytes fail on the 11-byte canonical block `enc = [0, 1, 1, 1, 2, 0, 1, 1, 1, 1, 2]` (raw `0 1^3 2 0 1^6`), where $q = 3$ ($s(q) = (1, 2)$) and $p = 9$ ($s(p) = (1, 3)$) share $w = [1, 2]$ and identical 2-byte left context `[1, 1]`, yet emit `[1, 2]` versus `[1, 1, 1]`.

*Proof.* Every transition from a count byte $z \in Z_{\mathrm{cnt}}$ resets the state to $q_\bot$, so no run state can cross $z^-$. Between $z^- + 1$ and $p - 1$ there are no count bytes, so every byte is consumed as a literal; the current run length of $b = T[p - 1]$ cannot exceed $3$ (if it reached $4$, position $p$ would lie in $Z_{\mathrm{cnt}}$). Hence scanning at most $3$ bytes backwards up to $z^-$ recovers $s(p)$ identically. (Verified on 149,024 positions across 5,004 canonical RLE1 blocks plus the 3-byte sharpness witness in Suite S6.) $\square$

### Operational Summary for an Output-Byte Copy Certificate on $I_L(w)$
To upgrade an encoded-byte Wheeler copy query on $I_L(w)$ to a **100% exact decoded output-byte copy certificate** at sparse writer marks $M$:
1. **Do not** rely on finite-depth BWT/LF left context alone (refuted by Theorem 3) or on `is_count` + BWT letter + output length (refuted by Theorem 1, witness $(E_2 \cap E_3) \setminus E_4$).
2. **Exact requirement by consumer operation:**
   - **Whole decoded copy ($E_4$):** requires exact output-byte equality $\lambda(s(q), w) = \lambda(s(p), w)$ (plus explicit decoded-offset ordering $D(q) < D(p)$ in overlap mode; disjoint encoded $q \le p - L$ implies $D(q) + |\lambda| \le D(p)$ automatically).
   - **Streaming continuation after skipping $[p, p+L)$ ($E_6$):** requires $E_4$ plus equal exit state $\delta(s(q), w) = \delta(s(p), w)$. On non-unary $w$, Theorem 2's mod-5 literal partition certifies $E_6$ as well as $E_4$; on unary $w = a^L$, all 4 literal phases are distinct under $E_6$.
   - **Interior encoded cut offsets ($E_5$):** requires per-step output equality $\forall j < L,\; O[q+j] = O[p+j]$ (determining cumulative decoded offsets at every interior encoded cut $j \in \{1, \dots, L-1\}$). Because $E_5$ and $E_6$ are strictly incomparable, equal output plus equal exit ($E_6$) does **not** determine interior cut offsets (also witnessed on the 12-byte canonical block `000001111001` at positions `3` and `9` on `w = 001`: emissions `[0, "", 1]` vs `["", 0, 1]`, both exiting at `(1, 1)`, interior offset delta `1` vs `0` after step 0; converse $E_5 \setminus E_6$ witnessed on canonical `00`), and $E_5$ does not obey Theorem 2's ceiling-3 collapse (reaching 4 literal classes at $k_0 \equiv 0 \pmod 5$, e.g. `w = 000001`).
3. **Exact minimal extra RLE1 tag per mark $p \in M$:** Attach the collapsed relative tag $\theta_w(p)$:
   - on literal-phase positions ($p \notin Z_{\mathrm{cnt}}$): the mod-5 equivalence block of $m_{\mathrm{eff}}(p, w_0) \in \{0, 1, 2, 3\}$ from Theorem 2 (**at most $3$ buckets** per prefix class, independent of $\sigma$, and at most **$2$ buckets** whenever $k_0 = 1$!);
   - on count-byte positions ($p \in Z_{\mathrm{cnt}}$, only $\zeta$ positions block-wide): the preceding letter $b = T[p - 1]$ (or simply exclude $Z_{\mathrm{cnt}}$ from literal buckets and treat the $\zeta$ count positions separately).
   Maintaining $q_{\min}$ per $(C_L(p), \theta_w(p))$ bucket certifies exact output-byte copies ($E_4$, and $E_6$ on non-unary $w$; using the 4-value $m_{\mathrm{eff}}$ on unary classes certifies composable copies $E_6$ everywhere).

