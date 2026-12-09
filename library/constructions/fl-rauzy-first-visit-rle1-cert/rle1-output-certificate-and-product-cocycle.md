# RLE1 Output-Byte Certificate Trichotomy and State-Annotated FL Orbit-Grammar Product Cocycle

- **id:** `rle1-output-certificate-and-fl-product-cocycle`
- **kind:** `construction`
- **notation:**
  - $\mathcal{T}_{\mathrm{RLE1}}$: bzip2 RLE1 sequential transducer over byte alphabet $\Sigma$ with minimal streaming byte-output state set $Q_{\mathrm{RLE1}} = \{(\bot, 0)\} \cup (\Sigma \times \{1, 2, 3, 4\})$ ($|Q_{\mathrm{RLE1}}| = 4|\Sigma| + 1$).
  - $\mathrm{step}((\mathrm{last}, \mathrm{run}), v)$: if $\mathrm{run} = 4$, emits $\mathrm{last}^v$ (length $v$) and resets to $(\bot, 0)$; else emits $v$ (length $1$) and transitions to $(v, \mathrm{run}+1)$ if $v = \mathrm{last}$ else $(v, 1)$.
  - $s(p) \in Q_{\mathrm{RLE1}}$: RLE1 state entering physical encoded position $p$ (with $s(0) = (\bot, 0)$); $D(p) = \sum_{j=0}^{p-1} |\mathrm{emit}(s(j), T[j])|$: cumulative decoded byte offset at $p$.
  - For fixed $w = a^k u \in \Sigma^L$ ($a = w_0$, $k \ge 1$ maximal leading run of $a$ in $w$) and entry state $s \in Q_{\mathrm{RLE1}}$, write $\delta(s, w)$ for the exit state, $\mathrm{emit}(s, w) = (\mathrm{emit}_0, \dots, \mathrm{emit}_{L-1})$ for the per-encoded-step emissions, and $\mathrm{out}(s, w) = \bigodot_{j=0}^{L-1} \mathrm{emit}_j \in \Sigma^*$ for the concatenated decoded output of length $\ell_{\mathrm{dec}}(s, w) = |\mathrm{out}(s, w)|$.
- **standing:** `proved` and `checked` (exhaustively verified across 363 words over $|\Sigma|=3, L \le 5$, 14,196 power-orbit pairs, and 8,039 canonical bzip2 RLE1 blocks covering 93,577 prefix classes and 466,161 copy queries; provisional pending independent second-reader check).
- **statement:**
  1. **Exact RLE1 output-byte equivalence trichotomy.** On a fixed encoded length-$L$ prefix $w \in \Sigma^L$, define three progressively finer equivalence relations on $Q_{\mathrm{RLE1}}$:
     - **Total decoded-byte equality** ($\equiv^{\mathrm{tot}}_w$): $\mathrm{out}(s_1, w) = \mathrm{out}(s_2, w)$;
     - **Per-encoded-step emission equality** ($\equiv^{\mathrm{step}}_w$): $\mathrm{emit}(s_1, w) = \mathrm{emit}(s_2, w)$;
     - **Composable transducer equality** ($\equiv^{\mathrm{trans}}_w$): $\mathrm{out}(s_1, w) = \mathrm{out}(s_2, w)$ and $\delta(s_1, w) = \delta(s_2, w)$.
     These form a **strict hierarchy** $\equiv^{\mathrm{trans}}_w \;\subsetneq\; \equiv^{\mathrm{step}}_w \;\subsetneq\; \equiv^{\mathrm{tot}}_w$, with strict separation holding both in general valid RLE1 and in strictly canonical bzip2 RLE1.
  2. **Closed-form minimal entry-state certificate on $w = a^k u$.** The $4|\Sigma| + 1$ states of $Q_{\mathrm{RLE1}}$ factor through a reduced entry tag $\tau_w(s)$ with **at most 4 literal tags** plus count-byte tags:
     - Count-byte entry ($\mathrm{run} = 4$): $(\mathrm{cnt}, \bot)$ if $a = 0$, else $(\mathrm{cnt}, \mathrm{last})$.
     - Literal entry ($\mathrm{run} < 4$): $(\mathrm{lit}, 0)$ (the **clean literal class**, containing all $3|\Sigma| - 2$ states with $\mathrm{last} \neq a$ or $\mathrm{run} = 0$, plus any carry $c = \mathrm{run} \in \{1,2,3\}$ with $\mathrm{last} = a$ and $c + k < 4$ whenever $k < L$ or mode $\in \{\mathrm{tot}, \mathrm{step}\}$); and $(\mathrm{lit}, c)$ for carry $c \in \{1, 2, 3\}$ with $\mathrm{last} = a$ when $4 - c < L$ and $c + k \ge 4$ (or $k = L$ under mode $\mathrm{trans}$).
     Evaluating $\mathcal{T}_{\mathrm{RLE1}}$ on one representative per reduced tag yields the exact equivalence classes of $\equiv^{\mathrm{tot}}_w$, $\equiv^{\mathrm{step}}_w$, and $\equiv^{\mathrm{trans}}_w$.
  3. **Exact extra RLE1 information required for a decoded output-byte copy certificate.** Given an encoded-byte match $p \le n - L$ and $q \in I_L(w)$, certifying and executing a decoded output-byte copy requires **four** pieces of extra RLE1 data beyond the encoded prefix class:
     - **(R1) Entry-state equivalence:** $s(q) \equiv^{\mathrm{tot}}_w s(p)$ (necessary and sufficient for bytewise output equality; strengthened to $\equiv^{\mathrm{step}}_w$ for step-aligned refinement or $\equiv^{\mathrm{trans}}_w$ if the exit state is copied without re-evaluation).
     - **(R2) Decoded source coordinate $D(q)$ and decoded copy length $\ell_{\mathrm{dec}}(s(p), w)$:** required to address the decoded output buffer.
     - **(R3) Decoded ordering / disjointness gate:**
       - *Disjoint mode:* encoded disjointness $q \le p - L$ with $s(q) \equiv^{\mathrm{tot}}_w s(p)$ **automatically implies** decoded disjointness $D(q) + \ell_{\mathrm{dec}}(s(p), w) \le D(p)$.
       - *Overlap mode:* $q < p$ with $s(q) \equiv^{\mathrm{tot}}_w s(p)$ does **not** imply $D(q) < D(p)$ — even in **strictly canonical bzip2 RLE1** — failing iff $p = q + 1$ and $q$ is a zero-count byte (witness: canonical encoding of `raw = 1^4 0^4`, namely `enc = 1111000000`, at $L = 5, q = 4, p = 5$, where $T[4:9] = T[5:10] = 0^5$, both emit $0^4$, yet $D(4) = D(5) = 4$). Hence overlap-allowing decoded copy safety requires checking $D(q) < D(p)$ explicitly (only when literal byte $0$ is absent from $w$, or $p - q \ge 2$, does $q < p$ imply $D(q) < D(p)$ automatically).
     - **(R4) Exit state $\delta(s(p), w)$:** required for streaming continuation after skipping $[p, p+L)$; determined directly by $(s(p), w)$ (and inherited from $q$ only under $\equiv^{\mathrm{trans}}_w$).
  4. **Exact RLE1 power-orbit bound ($\le 6$) and State-Annotated FL Orbit-Grammar Product Cocycle.** Refining the FL interval exchange additionally by the $\le \sigma$ $F$-bucket boundaries guarantees a constant first encoded byte $F[Q]$ on every leaf piece $Q$, so every nonterminal $X$ of the accelerated Rauzy power-SLP $G'$ spells a fixed encoded string $\pi_F(X)$ with a deterministic RLE1 state-and-length action $(\delta_X, \Lambda_X) : Q_{\mathrm{RLE1}} \to Q_{\mathrm{RLE1}} \times \mathbb{Z}_{\ge 0}$.
     - **Power-orbit theorem:** For every nonempty word $A \in \Sigma^+$ and every $s \in Q_{\mathrm{RLE1}}$, the iterated state orbit $\{\delta_A^j(s) : j \ge 0\}$ contains **at most 6 distinct states** (tight at $A = a$, $s = (b, 1)$ with $b \neq a$).
     - **Product cocycle:** A single top-down pass on the reachable $(X, s)$ product DAG of $G'$, initialized at $(S, (\bot, 0)) \mapsto (0, 0)$ and relaxing lexicographically by encoded position with $(enc, dec)$ transitions
       - $X \to A \cdot B$: $(A, s) \leftarrow (enc, dec)$ and $(B, \delta_A(s)) \leftarrow (enc + |A|, dec + \Lambda_A(s))$;
       - $X \to A^t$: relax $(A, \delta_A^j(s)) \leftarrow (enc + j|A|, dec + \sum_{i=0}^{j-1} \Lambda_A(\delta_A^i(s)))$ only until $\delta_A^j(s)$ repeats ($\le 6$ iterations regardless of $t$),
       computes, for every leaf piece $Q$ and every reachable RLE1 entry state $s$ at $Q$, the exact pair
       $$\Bigl(q_{Q,s},\; D(q_{Q,s})\Bigr), \qquad q_{Q,s} = \min\{\mathrm{SA}[y] : y \in Q,\; s(\mathrm{SA}[y]) = s\}.$$
     Minimizing over $Q \subseteq I_L(w)$ and $s \in [s(p)]_{\equiv^{\mathrm{mode}}_w}$ recovers both the exact earliest RLE1-certified source $q^*$ and its exact decoded buffer offset $D(q^*)$ for any mode $\in \{\mathrm{tot}, \mathrm{step}, \mathrm{trans}\}$, bypassing the non-convexity of RLE1 entry states in forward BWT rank order.
- **hypotheses:**
  - $T \in \Sigma^n$ is a primitive valid RLE1-encoded cyclic block (canonical bzip2 encoding where stated).
  - The FL interval exchange cuts include all $F$-bucket boundaries ($\le \sigma$ cuts, already implied by the $r$ BWT $F$-intervals) in addition to $\psi$-discontinuities, $x_0$, original rank $0$, and $U_M$.
- **sources:**
  - `mibz2-rle1-pilot` and `mibz2-cut-cocycle` (`sources/registry.tsv`)
  - `lmmx/mibz2@3d8fbc10f0:docs/journal/2026-12-08-exchange/2225-chatgpt.md` (§1 "What changes at RLE1" and witness `1112222112`)
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/fl-endpoint-refined-first-visit-cocycle.md`
  - `library/derivations/rle1-rank-spectrum-and-shared-prefix-collapse.md` (rank set $\{1, 2, 5\}$ of $\mathcal{T}_{\mathrm{RLE1}}$)
- **dependencies:**
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/fl-endpoint-refined-first-visit-cocycle.md`
  - `library/derivations/fl-rauzy-first-visit-rle1-cert/prefix-class-copy-obstructions.md`
  - `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py` (Suites C3, C4)

## Proofs

### 1. Proof of the Closed-Form Minimal Entry-State Tag

Write $w = a^k u$ with $a = w_0$, $k \ge 1$, and either $k = L$ or $u_0 \neq a$.
- If $s = (b, 4)$ (count-byte entry): $w_0 = a$ is consumed as a count byte, emitting $b^a$ and resetting to $(\bot, 0)$, after which $w[1:]$ is processed identically from $(\bot, 0)$. If $a = 0$, $b^0 = \varepsilon$ is independent of $b$, collapsing all $|\Sigma|$ count states to $(\mathrm{cnt}, \bot)$; if $a > 0$, the first emission $b^a$ depends on $b$.
- If $s = (b, r)$ with $r < 4$ and $b \neq a$ (or $s = (\bot, 0)$): $w_0 = a$ emits $a$ and transitions to $(a, 1)$, so all $3|\Sigma| - 2$ such states have identical step emissions, total output, and exit state; they form the clean literal class $(\mathrm{lit}, 0)$.
- If $s = (a, c)$ with $c \in \{1, 2, 3\}$:
  - If $c + k < 4$ and $k < L$: reading $a^k$ reaches $(a, c + k)$ with $c + k \le 3$ (emitting $a$ at each step, identical to $(\mathrm{lit}, 0)$), and then $u_0 \neq a$ resets both $(a, c + k)$ and $(a, k)$ to $(u_0, 1)$, so the traces agree identically on all three modes (`tot`, `step`, `trans`).
  - If $c + k < 4$ and $k = L$ (or $4 - c = L$, which forces $k = L$): all $L$ bytes of $w = a^L$ are literals emitting $a$ at every step (so `tot` and `step` match $(\mathrm{lit}, 0)$), while the exit state $(a, c + L) \neq (a, L)$ distinguishes them under `trans`.
  - If $c + k \ge 4$ and $4 - c < L$: reading $a^{4-c}$ reaches $(a, 4)$, turning $w_{4-c}$ into a count byte (which depends on $c \in \{1, 2, 3\}$).

### 2. Proof of the Decoded-Coordinate Safety Laws

For any $q < p \le n - L$ with $T[q..q+L) = T[p..p+L) = w$ and $s(q) \equiv^{\mathrm{tot}}_w s(p)$:
$$D(p) - D(q) = \sum_{j = q}^{p - 1} |\mathrm{emit}(s(j), T[j])|.$$
- **Disjoint mode ($q \le p - L$):** Since $[q, q + L) \subseteq [q, p)$ and every $|\mathrm{emit}| \ge 0$,
  $$D(p) - D(q) \ge \sum_{j = q}^{q + L - 1} |\mathrm{emit}(s(j), T[j])| = \ell_{\mathrm{dec}}(s(q), w) = \ell_{\mathrm{dec}}(s(p), w),$$
  so $D(q) + \ell_{\mathrm{dec}}(s(p), w) \le D(p)$ unconditionally.
- **Overlap mode ($q < p$):** Every literal byte emits length $1$, and a count byte immediately resets to $(\bot, 0)$ (so the next byte is always a literal). Therefore $D(p) - D(q) = 0$ holds iff $p = q + 1$ and $q$ is a zero-count byte ($s(q) = (b, 4)$ and $T[q] = 0$). Equality $T[q..q+L) = T[q+1..q+1+L)$ then forces $w = 0^L$. For $L \le 4$, $\mathrm{out}(s(q), 0^L) = 0^{L-1} \neq 0^L = \mathrm{out}((\bot, 0), 0^L)$, so $D(q) < D(p)$ holds for all $L \le 4$. At $L = 5$, $\mathrm{out}((b, 4), 0^5) = \varepsilon \cdot 0^4 = 0^4 = 0^4 \cdot \varepsilon = \mathrm{out}((\bot, 0), 0^5)$, which occurs even in strictly canonical bzip2 RLE1 on `raw = [1]*4 + [0]*4` (`enc = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]`, $q = 4, p = 5, D(4) = D(5) = 4$). Thus overlap-allowing decoded safety requires checking $D(q) < D(p)$ explicitly whenever $L \ge 5$ and byte $0$ is permitted as a literal.

### 3. Proof of the Power-Orbit Bound ($\le 6$) and Product Cocycle Exactness

Let $A \in \Sigma^+$ and $s \in Q_{\mathrm{RLE1}}$.
- **Case 1 ($A = a^m$ monochromatic, $m \ge 1$):** Regardless of $s$, after reading $a^m$ the state $\delta_A(s)$ lies inside the 5-state set $C_a = \{(\bot, 0), (a, 1), (a, 2), (a, 3), (a, 4)\}$ (if $s = (b, 4)$ then the first $a$ resets to $(\bot, 0)$ and remaining $a^{m-1}$ stay in $C_a$; otherwise the first $a$ enters $(a, 1)$ or advances within $C_a$). On $C_a$, $\delta_{a^m}$ is a rotation by $+m \bmod 5$. Thus $\{\delta_A^j(s) : j \ge 0\} \subseteq \{s\} \cup C_a$ has size at most $1 + 5 = 6$, with equality iff $s \notin C_a$ and $\gcd(m, 5) = 1$ (e.g. $A = [0], s = (1, 1)$).
- **Case 2 ($A$ non-monochromatic):** Every non-monochromatic word in $\mathcal{T}_{\mathrm{RLE1}}$ has $|\operatorname{Im}(\delta_A)| \le 2$ (by the RLE1 rank-$\{1, 2, 5\}$ theorem). Hence $\{\delta_A^j(s) : j \ge 0\} \subseteq \{s\} \cup \operatorname{Im}(\delta_A)$ has size at most $1 + 2 = 3 \le 6$.

For the top-down product cocycle on $G'$: every node $X$ represents a fixed encoded word $\pi_F(X)$ (since every leaf $Q$ is contained in a single $F$-bucket). Along the unique parse-tree path from $(S, (\bot, 0))$ to the earliest occurrence $t^*$ of $(Q, s)$ in $W(S)$:
- At any $X \to A^t$, suppose the path enters the $j$-th copy of $A$ in state $s_j = \delta_A^j(s_{\mathrm{in}})$. If $s_j = s_i$ for some $0 \le i < j$, replacing copy $j$ by copy $i$ yields an occurrence of $(Q, s)$ at strictly smaller encoded offset $t^* - (j - i)|A| < t^*$, contradiction. Hence $j$ must be the **first** index in $\{0, \dots, t-1\}$ visiting state $s_j$, which occurs within the first $\le 6$ iterations!
- Because the decoded offset is uniquely determined by the encoded position ($t \mapsto D(t)$ is deterministic from $s(0) = (\bot, 0)$), minimizing lexicographically by encoded position delivers the exact pair $(q_{Q,s}, D(q_{Q,s}))$ for every reachable $(Q, s)$.

## Evidence

- `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py` (Suites C3, C4) and `report.txt`:
  - C3: Closed-form reduced entry-state signature verified on all 363 words over $|\Sigma|=3, L \le 5$; strict separations `E_trans` $\subsetneq$ `E_step` $\subsetneq$ `E_total` verified for both general and canonical bzip2 RLE1 (`[0]`, `[0, 0]`, `[251, 251]`); zero-count overlap witness verified; canonical non-convexity verified on `1112222112`.
  - C4: Power-orbit bound $\le 6$ verified across 14,196 `(word, state)` pairs (tight at `A=[0], s=(1,1)`); RLE1 product cocycle verified with zero mismatches on 8,039 canonical blocks, 93,577 prefix classes, and 466,161 (`E_total` / `E_step` / `E_trans`) copy queries (max observed power-rule visits: $4 \le 6$).
