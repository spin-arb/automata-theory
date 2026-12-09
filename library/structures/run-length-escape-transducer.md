# Run-Length Escape Transducer $T_{q, k, v}$

- **id:** `run-length-escape-transducer`
- **kind:** `structure`
- **notation:** Finite alphabet $A = \{0, 1, \dots, q-1\}$ ($q \ge 2$); escape threshold $k \ge 2$; count-value map $v : A \to \mathbb{Z}_{\ge 0}$; idle state $\bot$; active run states $(c, j)$ for $c \in A$, $1 \le j \le k-1$; pending counting-exit states $P(c) = (c, k)$ (merged to $P$ in the length quotient); valid-exit set $F_{\mathrm{valid}} = \{\bot\} \cup (A \times \{1, \dots, k-1\})$.
- **standing:** `checked` (`independently-proved` general-$(q, k, v)$ minimal state counts, separating words, and block-atomic non-subsequentiality; `computational-evidence` verified by independent partition refinement in `research/composition-and-summaries/unknown-entry-interval-summary/check.py`, Check C1; verified by independent second reader on 2026-12-09 with no discrepancies).
- **statement:** The $(k, v)$-run-length escape transducer $T_{q, k, v}$ models bounded run-length decoding as a deterministic sequential transducer over $A$ without reference to any compression file format. Under Choffrut subsequential minimisation for all $q \ge 2$ and $k \ge 2$:
  1. The **valid-only byte consumer** has minimal state count $kq + 1$ when $|\operatorname{im} v| \ge 2$, and collapses to $(k-1)q + 2$ when $v$ is constant ($|\operatorname{im} v| = 1$).
  2. The **eager streaming-error byte consumer** (delivering eager bytes plus terminal status `OK`/`Unfinished`) has minimal state count $kq + 1$ when $\exists a \in A : v(a) > 0$, and $(k-1)q + 2$ when $v \equiv 0$.
  3. The **output-length consumer** has minimal state count $(k-1)q + 2$ for every $v : A \to \mathbb{Z}_{\ge 0}$ under both valid-only and streaming-error semantics, and also under total semantics (no refusal) whenever $\exists a \in A : v(a) \ne 1$ (collapsing to $1$ state iff total semantics and $v \equiv 1$).
  4. The **block-atomic refusal byte consumer** (outputting decoded bytes on valid inputs and an atomic refusal token on inputs ending in a pending state) has no finite subsequential representation (unbounded Choffrut variation).
- **hypotheses:** $q = |A| \ge 2$, $k \ge 2$, and $v : A \to \mathbb{Z}_{\ge 0}$. (At $k = 1$, there are no active states $(c, j)$ with $1 \le j \le k-1$, and the formulas degenerate to $q + 1$ byte states and $2$ length states.)
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`, `pilot.py`): founding instance $k = 4$, $v(c) = c$, $q \in \{2, 3\}$ (with bzip2's RLE1 as the specialisation $q = 256, k = 4, v(c) = c$); `3q + 2` for general $q$ was left conjectured there and is proved here for all $q \ge 2, k \ge 2$.
  - Choffrut (2003), *Minimizing subsequential transducers: a survey*, Theoretical Computer Science 292 (background reference for canonical subsequential normalisation and bounded variation, cited via `mibz2-rle1-pilot`).
- **dependencies:** none (founding structure record).

---

## 1. Definition (standalone, format-independent)

Let $A = \{0, \dots, q-1\}$ ($q \ge 2$), $k \ge 2$, and $v : A \to \mathbb{Z}_{\ge 0}$. The **$(k, v)$-run-length escape transducer** $T_{q, k, v} = (Q_{\mathrm{byte}}, A, \delta_{\mathrm{byte}}, \lambda, \bot, F_{\mathrm{valid}})$ has state set
$$Q_{\mathrm{byte}} = \{\bot\} \cup \bigl(A \times \{1, \dots, k\}\bigr), \qquad |Q_{\mathrm{byte}}| = kq + 1,$$
initial state $\bot$, valid-exit set $F_{\mathrm{valid}} = \{\bot\} \cup (A \times \{1, \dots, k-1\})$, and counting-exit (pending) states $P(c) := (c, k)$ ($c \in A$). On reading $a \in A$:

| Current state $s$ | Next state $\delta_{\mathrm{byte}}(s, a)$ | Byte output $\lambda(s, a) \in A^*$ | Length weight $w(s, a) = |\lambda(s, a)|$ |
|---|---|---|---|
| $\bot$ | $(a, 1)$ | $a$ | $1$ |
| $(c, j)$, $1 \le j < k$, $a = c$ | $(c, j+1)$ | $a$ | $1$ |
| $(c, j)$, $1 \le j < k$, $a \ne c$ | $(a, 1)$ | $a$ | $1$ |
| $P(c) = (c, k)$ | $\bot$ | $c^{v(a)}$ | $v(a)$ |

In plain words: reading $k$ consecutive copies of a letter $c$ writes those $k$ copies literally and enters the pending state $P(c)$; the next letter $a$ is interpreted as a repeat count rather than a literal, emitting $v(a)$ extra copies of $c$ and resetting the run counter to $\bot$. An input ending in $P(c)$ lacks its required count letter (`Unfinished`).

The **length quotient** $T^{\mathrm{len}}_{q, k, v} = (Q_{\mathrm{len}}, A, \delta_{\mathrm{len}}, w, \bot, F_{\mathrm{valid}})$ merges all $q$ pending states $P(c)$ into a single counting-exit state $P$:
$$Q_{\mathrm{len}} = \{\bot, P\} \cup \bigl(A \times \{1, \dots, k-1\}\bigr), \qquad |Q_{\mathrm{len}}| = (k - 1)q + 2.$$
Because both $\delta_{\mathrm{byte}}(P(c), a) = \bot$ and $w(P(c), a) = v(a)$ are independent of $c$, the projection $\pi : Q_{\mathrm{byte}} \to Q_{\mathrm{len}}$ sending $P(c) \mapsto P$ and fixing $F_{\mathrm{valid}}$ is a homomorphism of deterministic $\mathbb{Z}$-weighted automata preserving $F_{\mathrm{valid}}$ and all emitted lengths.

---

## 2. Worked small examples

### Binary example: $q = 2$, $A = \{0, 1\}$, $k = 4$, $v(0) = 0$, $v(1) = 1$
- $|Q_{\mathrm{byte}}| = 4(2) + 1 = 9$ states: $\bot$, $(0,1..3)$, $P(0)$, $(1,1..3)$, $P(1)$.
- $|Q_{\mathrm{len}}| = 3(2) + 2 = 8$ states: $\bot$, $(0,1..3)$, $(1,1..3)$, $P$.
- Input `00001`: the four `0`s emit `0000` and reach $P(0)$; the `1` is a count letter with $v(1) = 1$, emitting one extra `0` and returning to $\bot$. Decoded output: `00000` (length $5$).
- Input `00000`: the first four `0`s emit `0000` and reach $P(0)$; the fifth `0` has $v(0) = 0$, emitting $\varepsilon$ and returning to $\bot$. Decoded output: `0000` (length $4$).
- Input `1111`: ends in $P(1) \notin F_{\mathrm{valid}}$ (`Unfinished`).

### Ternary example with expansion $> 1$: $q = 3$, $A = \{0, 1, 2\}$, $k = 4$, $v(c) = c$
- $|Q_{\mathrm{byte}}| = 13$, $|Q_{\mathrm{len}}| = 11$.
- Input `11112`: emits `1111` (reaching $P(1)$), then `2` emits $v(2) = 2$ extra `1`s, returning to $\bot$. Output: `111111` (length $6$).

*(Provenance note: bzip2's RLE1 decoding stage is the specialisation $q = 256$, $k = 4$, $v(c) = c$, with $1025$ byte states and $770$ minimal length states. No property of bzip2 is used below.)*

---

## 3. Proofs of minimal streaming state counts (`independently-proved`)

By Choffrut's minimisation theorem for subsequential transducers, the minimal deterministic subsequential transducer of a partial function $f : A^* \rightharpoonup M$ (into a free monoid $A^*$ for bytes or $(\mathbb{Z}_{\ge 0}, +)$ for lengths) is obtained from any trim deterministic transducer realising $f$ by (i) canonical normalisation, pulling forward onto incoming transitions the longest common prefix $h(s) = \operatorname{lcp}\{f_s(u) : u \in \operatorname{dom}(f_s)\}$ (for bytes) or minimum $h(s) = \min\{f_s(u) : u \in \operatorname{dom}(f_s)\}$ (for lengths), and (ii) Moore quotienting by behavioural equivalence of normalised states.

### Proof of (3): minimal length states $= (k-1)q + 2$ for all $q \ge 2, k \ge 2$
Every state of $Q_{\mathrm{len}}$ is reachable from $\bot$ (via $\varepsilon$, $c^j$ for $1 \le j \le k-1$, and $0^k$ for $P$) and co-reachable to $F_{\mathrm{valid}}$ (via $\varepsilon$ or $0$). Because $T^{\mathrm{len}}_{q, k, v}$ already realises the length consumer with $(k-1)q + 2$ states, it suffices to separate every distinct pair $\{s, t\} \subset Q_{\mathrm{len}}$:

- **Valid-only and streaming-error semantics (any $v : A \to \mathbb{Z}_{\ge 0}$):** Domain/status alone separates all pairs in length $\le k - 1$:
  1. $P$ is the unique state in which $\varepsilon$ is invalid (`Unfinished`), separating $P$ from all of $F_{\mathrm{valid}}$.
  2. For $(c, j)$ ($1 \le j \le k-1$) versus $\bot$: the word $c^{k-j}$ sends $(c, j)$ to $P$ (invalid) and sends $\bot$ to $(c, k-j) \in F_{\mathrm{valid}}$ (valid, since $1 \le k - j \le k - 1$).
  3. For $(c_1, j_1)$ versus $(c_2, j_2)$ with $c_1 \ne c_2$ or $j_1 > j_2$: assuming without loss of generality $j_1 \ge j_2$, the word $c_1^{k - j_1}$ sends $(c_1, j_1)$ to $P$ (invalid). From $(c_2, j_2)$: if $c_2 \ne c_1$, it lands in $(c_1, k - j_1) \in F_{\mathrm{valid}}$; if $c_2 = c_1$ and $j_2 < j_1$, it lands in $(c_1, j_2 + k - j_1) \in F_{\mathrm{valid}}$ since $j_2 + k - j_1 \le k - 1$.
- **Total semantics (every state accepting with final output $0$):**
  - If $v \equiv 1$, every transition emits length $1$, so $L(s, u) = |u|$ for all $s, u$, and all states merge into $1$ state.
  - If $\exists x \in A$ with $v(x) \ne 1$, append $x$ to each separating word $w_{\mathrm{dom}}$ above: on $w_{\mathrm{tot}} = w_{\mathrm{dom}} x$, the state reaching $P$ after $w_{\mathrm{dom}}$ emits $|w_{\mathrm{dom}}| + v(x)$, whereas the other state never enters $P$ during $w_{\mathrm{dom}}$ (staying at phase $\le k - 1$) and therefore emits $|w_{\mathrm{dom}}| + 1 \ne |w_{\mathrm{dom}}| + v(x)$. Since $L(s, \varepsilon) = L(t, \varepsilon) = 0$, the two states have unequal length residuals.

### Proof of (1) and (2): minimal byte states
In $Q_{\mathrm{byte}}$, the states of $F_{\mathrm{valid}}$ are pairwise separated by the same domain witnesses (or on streaming-error by the `OK`/`Unfinished` status). It remains only to check when distinct pending states $P(c_1) \ne P(c_2)$ ($c_1 \ne c_2$) stay separate or merge:

- **Valid-only bytes:** For $s \in F_{\mathrm{valid}}$, $\varepsilon \in \operatorname{dom}(f_s)$ forces $h(s) = \varepsilon$. For $P(c)$, every valid continuation starts with some $a \in A$, emitting $c^{v(a)}$ followed by a valid continuation from $\bot$ (whose LCP over all valid continuations is $\varepsilon$ because $q \ge 2$ gives valid single-letter continuations $0$ and $1$). Thus $h(P(c)) = c^{m_{\min}}$ where $m_{\min} = \min_{a \in A} v(a)$, and the normalised output on $P(c) \xrightarrow{a} \bot$ is $c^{v(a) - m_{\min}}$.
  - If $|\operatorname{im} v| \ge 2$, choose $a^*$ with $v(a^*) > m_{\min}$; then $P(c_1)$ emits $c_1^{v(a^*) - m_{\min}} \ne c_2^{v(a^*) - m_{\min}}$ on $a^*$, keeping all $q$ pending states distinct: total $kq + 1$.
  - If $|\operatorname{im} v| = 1$ ($v \equiv m_0$), then $v(a) - m_{\min} = 0$ for every $a \in A$: every $P(c)$ has normalised transition output $\varepsilon$ to $\bot$ on every $a \in A$, so all $q$ pending states merge into one state $P$ (still separated from $F_{\mathrm{valid}}$ by $\varepsilon$): total $(k-1)q + 2$.
- **Eager streaming-error bytes:** Every state accepts $\varepsilon$ with empty byte output and terminal tag `OK` or `Unfinished`, so $h(s) = \varepsilon$ for all $s \in Q_{\mathrm{byte}}$.
  - If $\exists a^* \in A$ with $v(a^*) > 0$, then $P(c_1)$ emits $c_1^{v(a^*)} \ne c_2^{v(a^*)}$ on $a^*$, yielding $kq + 1$ states.
  - If $v \equiv 0$, every $P(c)$ emits $\varepsilon$ to $\bot$ on every $a \in A$, merging all $P(c)$ into $P$ and yielding $(k-1)q + 2$ states.

### Proof of (4): block-atomic refusal is not subsequential
Consider the partial-or-refusal function $f_{\mathrm{atom}} : A^* \to (A^* \times \{\mathrm{OK}\}) \cup \{\mathrm{Refused}\}$ returning $(\lambda(\bot, w), \mathrm{OK})$ if $\delta_{\mathrm{byte}}(\bot, w) \in F_{\mathrm{valid}}$ and $\mathrm{Refused}$ otherwise. For every $n \ge 1$, let $p_n = (01)^n$. Since $p_n$ contains no run of length $\ge 2$, $\lambda(\bot, p_n) = p_n$ and $\delta_{\mathrm{byte}}(\bot, p_n) = (1, 1) \in F_{\mathrm{valid}}$. Extending $p_n$ by $\varepsilon$ gives $(p_n, \mathrm{OK})$, whereas extending $p_n$ by $0^k$ lands in $P(0)$ and gives $\mathrm{Refused}$. Because $(p_n, \mathrm{OK})$ and $\mathrm{Refused}$ share no common output prefix, no output can be committed after $p_n$; its residual therefore retains the entire string $p_n$. Hence $\{p_n : n \ge 1\}$ has infinitely many distinct residuals (unbounded Choffrut variation), so no finite-state subsequential transducer computes $f_{\mathrm{atom}}$.

---

## 4. Verification summary (`computational-evidence`)

Checked in `research/composition-and-summaries/unknown-entry-interval-summary/check.py` (Check C1, `report.txt`):
- Exact Choffrut normalisation + Moore partition refinement confirms $kq + 1$ and $(k-1)q + 2$ across all 10 parameter pairs $(q, k) \in \{2, 3, 4\} \times \{2, 3, 4\} \cup \{(5, 4)\}$ with $v(c) = c$, and confirms all 9 constant-$v$ boundary cases ($m_0 \in \{0, 1, 2\}$ for $(q, k) \in \{(2, 4), (3, 4), (3, 3)\}$).
- Constructive separating words verified on all $\binom{14}{2} = 91$ state pairs of $Q_{\mathrm{len}}$ for $(q = 4, k = 4)$.
- Block-atomic witness prefixes $(01)^n$ verified for $n = 1, \dots, 8$.
