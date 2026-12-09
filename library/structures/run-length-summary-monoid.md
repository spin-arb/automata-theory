# Structure: Threshold-$r$ run-length transducer and its five-monoid summary diamond

- **id:** `run-length-summary-monoid`
- **kind:** `structure`
- **notation:**
  - $A$: finite alphabet of size $q = |A| \ge 2$.
  - $r \ge 2$: run-length escape threshold; $L = r + 1$: cycle length (the founding RLE1 pilot is $r = 4, L = 5$).
  - $w : A \to \mathbb{Z}_{\ge 0}$: count-weight function specifying how many copies are emitted when a symbol is read as an escape count.
  - $\mathcal{A}_{\text{byte}}^{(r)}(A)$: eager state automaton with state set $Q_{\text{byte}} = \{I\} \cup (A \times \{1, \dots, r\})$, $|Q_{\text{byte}}| = rq + 1$.
  - $\mathcal{A}_{\text{len}}^{(r)}(A)$: length-minimal state automaton with state set $Q_{\text{len}} = \{I, P\} \cup (A \times \{1, \dots, r-1\})$, $|Q_{\text{len}}| = (r - 1)q + 2$.
  - $M_r^{\text{tag}}(A)$, $M_r^{\text{wtag}}(A)$, $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$, $M_r^{\text{wtag-len}}(A)$, $T(\mathcal{A}_{\text{len}}^{(r)}(A))$: the five finite summary and transition monoids.
  - $W_r^{\text{byte}}(A, w)$, $W_r^{\text{len}}(A, w)$: the infinite weighted interval-summary monoids carrying $(N, D) \in \mathbb{Z}^2$.
- **standing:** Definitions and finite-monoid constructions `independently-proved`; exact sizes and diamond surjections verified exhaustively (`computational-evidence`, Check 1–2 of `rle-summary-monoid-check`) for $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$; seed normal form at $r = 4$ `source-stated` in `mibz2-cut-cocycle` and `mibz2-rle1-pilot`.
- **statement:** The eager threshold-$r$ run-length transducer $\mathcal{T}_r(A, w)$ induces two minimal deterministic state automata ($\mathcal{A}_{\text{byte}}^{(r)}$ of size $rq + 1$ and $\mathcal{A}_{\text{len}}^{(r)}$ of size $(r-1)q + 2$) and a commutative diamond of five regular finite monoids sitting beneath the literal interval-tag monoid $M_r^{\text{tag}}(A)$:
  $$M_r^{\text{tag}}(A) \;\twoheadrightarrow\; M_r^{\text{wtag}}(A) \;\twoheadrightarrow\; \bigl(T(\mathcal{A}_{\text{byte}}^{(r)}(A)),\; M_r^{\text{wtag-len}}(A)\bigr) \;\twoheadrightarrow\; T(\mathcal{A}_{\text{len}}^{(r)}(A)).$$
  In particular, for $r = 4, L = 5$, the literal tag monoid has cardinality $70q^2 + 10q + 1$, whereas collapsing the unobservable head letter at $m \equiv 0 \pmod 5$ yields a strictly smaller exact weighted-tag monoid $M_4^{\text{wtag}}(A)$ of cardinality $56q^2 + 23q + 2$ ($3{,}675{,}906$ vs $4{,}590{,}081$ at $q = 256$).
- **hypotheses:** $r \ge 2$ integer; $A$ finite with $q = |A| \ge 2$; $w : A \to \mathbb{Z}_{\ge 0}$ arbitrary.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`: $4q+1$ byte states and $3q+2$ length states at $r = 4$)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`, Sections 1–2: normal form $(b, m \bmod 5, A, B; N, D)$)
  - Reconciled with newer journal note: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md` (14:01Z: literal tag count $70q^2 + 10q + 1$)
- **dependencies:**
  - `library/constructions/rle-summary-monoid-check/` (reference checker and report)

---

## 1. Standalone definition of the threshold-$r$ run-length transducer

Let $A$ be a finite alphabet of size $q \ge 2$, $r \ge 2$ an integer threshold, $L = r + 1$, and $w : A \to \mathbb{Z}_{\ge 0}$ a symbol weight function. No knowledge of bzip2 is required: bzip2's RLE1 stage is simply the specialisation $A = \{0, \dots, 255\}$, $r = 4$, $L = 5$, and $w(x) = x$.

### Byte-output sequential transducer $\mathcal{T}_r^{\text{byte}}(A, w)$

State set $Q_{\text{byte}} = \{I\} \cup (A \times \{1, \dots, r\})$ of size $rq + 1$ (initial state $I$). On reading $x \in A$:

| Current state $s$ | Next state $\delta_{\text{byte}}(s, x)$ | Emitted word | Emitted length |
|---|---|---|---|
| $I$ | $(x, 1)$ | $x$ | $1$ |
| $(c, k)$ with $1 \le k < r$, $x = c$ | $(c, k + 1)$ | $x$ | $1$ |
| $(c, k)$ with $1 \le k < r$, $x \neq c$ | $(x, 1)$ | $x$ | $1$ |
| $(c, r)$ (pending count) | $I$ | $c^{w(x)}$ | $w(x)$ |

Thus every run of $r$ consecutive identical symbols $c^r$ enters the pending-count state $(c, r)$; the immediately following symbol $x$ is consumed as a repeat count emitting $w(x)$ copies of $c$ and resetting the state to $I$. The $L = r + 1$ states $\{I, (c, 1), \dots, (c, r)\}$ form an $L$-cycle under repeated input $c$, and the $q$ cycles share the single idle vertex $I$, forming a bouquet of $q$ $L$-cycles $G_r(A)$.

### Length-only sequential transducer $\mathcal{T}_r^{\text{len}}(A, w)$

When only the emitted **length** (not the emitted symbol identities) is observed, all $q$ pending-count states $(c, r)$ have identical transitions and length outputs ($(c, r) \xrightarrow{x / w(x)} I$) and merge into a single pending state $P$. This yields the state set
$$Q_{\text{len}} = \{I, P\} \cup (A \times \{1, \dots, r-1\}), \qquad |Q_{\text{len}}| = (r - 1)q + 2,$$
with canonical state quotient $\pi_Q : Q_{\text{byte}} \twoheadrightarrow Q_{\text{len}}$ sending $I \mapsto I$, $(c, k) \mapsto (c, k)$ for $k < r$, and $(c, r) \mapsto P$. At $r = 4$, $|Q_{\text{byte}}| = 4q + 1$ and $|Q_{\text{len}}| = 3q + 2$ (`mibz2-rle1-pilot`).

---

## 2. Five-case reduction and interval normal form (`independently-proved`)

Fix a nonempty word $u \in A^+$, and write either $u = b^m$ (homogeneous, $m \ge 1$) or $u = b^m d v$ with $d \neq b$ (broken, $m \ge 1$). Relative to the leading symbol $b$, every entering state $s \in Q_{\text{byte}}$ falls into one of $L = r + 1$ phases $\mathrm{ph}_b(s) \in \{0, 1, \dots, r\}$:
$$\mathrm{ph}_b(s) = \begin{cases} k & \text{if } s = (b, k) \text{ with } 1 \le k \le r, \\ r & \text{if } s = (c, r) \text{ with } c \neq b, \\ 0 & \text{otherwise } (s = I \text{ or } s = (c, k) \text{ with } c \neq b,\, k < r). \end{cases}$$

1. **Homogeneous word $u = b^m$:** From phase $p = \mathrm{ph}_b(s)$, reading $b^m$ advances around $b$'s $L$-cycle to phase $(p + m) \bmod L$, emitting length
   $$L_s(b^m) = m + (w(b) - 1)\left\lfloor \frac{m + p}{L} \right\rfloor.$$
   All $L$ phases remain distinct exits for every $m \ge 1$.
2. **Broken word $u = b^m d v$ ($d \neq b$):** Immediately before reading the break letter $d$, exactly one entering phase reaches $(b, r)$, namely the unique **exceptional phase**
   $$i^* = (r - m) \bmod L.$$
   - Entering states with $\mathrm{ph}_b(s) \neq i^*$ (ordinary track $A$) reach $(d, 1)$ after $b^m d$ and follow $v$ to exit $A_u = \delta_{\text{byte}}((d, 1), v)$ with tail length $L_A(v)$.
   - Entering states with $\mathrm{ph}_b(s) = i^*$ (exceptional track $B$) consume $d$ as a count, reach $I$, and follow $v$ to exit $B_u = \delta_{\text{byte}}(I, v)$ with tail length $L_B(v)$.
   - By induction on $|v|$, the ordered pair $(A_u, B_u) \in Q_{\text{byte}}^2$ is always either **equal** ($A_u = B_u$, synchronised, $rq + 1$ possibilities) or an **oriented edge** of one symbol's $L$-cycle in $G_r(A)$ ($2Lq$ possibilities: $L$ undirected edges per symbol $\times 2$ orientations $\times q$ symbols).
   - Setting $N_u = m + (w(b) - 1)\lfloor m / L \rfloor + 1 + L_A(v)$ and $D_u = (w(d) - 1) + L_B(v) - L_A(v)$, the complete state-and-length action on every $s \in Q_{\text{byte}}$ is
     $$\delta_{\text{byte}}(s, u) = \begin{cases} B_u & \text{if } \mathrm{ph}_b(s) = i^*, \\ A_u & \text{otherwise}, \end{cases} \qquad L_s(u) = N_u + (w(b) - 1)\mathbf{1}\bigl[(m \bmod L) + \mathrm{ph}_b(s) \ge L\bigr] + D_u\mathbf{1}\bigl[\mathrm{ph}_b(s) = i^*\bigr].$$

---

## 3. The five canonical finite monoids and their diamond (`independently-proved`)

Ignoring the integer counters $(N_u, D_u)$ gives the finite tag algebra; quotienting by unobservable coordinates yields five canonical finite regular monoids generated by $A$:

1. **Literal normal-form tag monoid $M_r^{\text{tag}}(A)$:** Elements are $\varepsilon$, homogeneous tags $(\text{run}, b, m \bmod L)$ ($Lq$ elements), and broken tags $(\text{brk}, b, m \bmod L, A_u, B_u)$ ($Lq(2Lq + rq + 1)$ elements). Associative multiplication is defined by evaluating the right factor on the exits of the left factor (`cut-cocycle-decoder`, Section 2; exact closure in Check 1).
   $$|M_r^{\text{tag}}(A)| = L(2L + r)q^2 + 2Lq + 1 \qquad (r = 4:\; 70q^2 + 10q + 1).$$
2. **Minimal byte-state weighted-tag monoid $M_r^{\text{wtag}}(A)$:** When $m \equiv 0 \pmod L$ on a broken word, $(m \bmod L) + \mathrm{ph}_b(s) = \mathrm{ph}_b(s) \le r < L$ for every $s \in Q_{\text{byte}}$, so the head-carry term vanishes identically and $i^* = r$ has exceptional preimage $P_r = \{(c, r) : c \in A\}$, independent of $b$. Identifying $(\text{brk}, b, 0, A_u, B_u) \sim (\text{brk}, *, 0, A_u, B_u)$ across all $b \in A$ is an exact two-sided congruence of $M_r^{\text{tag}}(A)$ (and of the full weighted summary monoid $W_r^{\text{byte}}(A, w)$; proved in `rle-syntactic-transition-transducer-comparison.md`).
   $$|M_r^{\text{wtag}}(A)| = (2rL + r^2)q^2 + (3L + 2r)q + 2 \qquad (r = 4:\; 56q^2 + 23q + 2).$$
3. **Byte-state transition monoid $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$:** The transformation monoid of $\mathcal{A}_{\text{byte}}^{(r)}(A)$ acting on $Q_{\text{byte}}$. Obtained from $M_r^{\text{wtag}}(A)$ by forgetting the head index on synchronised ($A_u = B_u$) words, collapsing the minimal ideal to the $rq + 1$ constant maps $\kappa_s$.
   $$|T(\mathcal{A}_{\text{byte}}^{(r)}(A))| = 2rLq^2 + (3L + r)q + 2 \qquad (r = 4:\; 40q^2 + 19q + 2).$$
4. **Minimal length-state weighted-tag monoid $M_r^{\text{wtag-len}}(A)$:** Obtained from $M_r^{\text{wtag}}(A)$ by projecting exits through $\pi_Q : Q_{\text{byte}} \twoheadrightarrow Q_{\text{len}}$; the $q$ wrap-around edges $\{(e, r), I\}$ merge into the single shared edge $\{P, I\}$, leaving $rq + 1$ undirected edges and $(r-1)q + 2$ synchronised exits.
   $$|M_r^{\text{wtag-len}}(A)| = (3r^2 - r)q^2 + 8rq + 5 \qquad (r = 4:\; 44q^2 + 32q + 5).$$
5. **Length-state transition monoid $T(\mathcal{A}_{\text{len}}^{(r)}(A))$:** The transformation monoid of $\mathcal{A}_{\text{len}}^{(r)}(A)$ acting on $Q_{\text{len}}$. Obtained both by forgetting the minimal-ideal head in $M_r^{\text{wtag-len}}(A)$ and by projecting $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$ via $\pi_Q$.
   $$|T(\mathcal{A}_{\text{len}}^{(r)}(A))| = 2r^2q^2 + 6rq + 5 \qquad (r = 4:\; 32q^2 + 24q + 5).$$

### Commutative surjection diamond

```
                     M_r^tag(A)                [L(2L+r)q^2 + 2Lq + 1]
                         |
                         |  collapse unobservable b when m ≡ 0 (mod L)
                         v
                     M_r^wtag(A)               [(2rL+r^2)q^2 + (3L+2r)q + 2]
                     /          \
     forget head in /            \ project exits via Q_byte -> Q_len
     minimal ideal K              \ (merge all (e, r) -> P)
                   v              v
       T(A_byte^(r)(A))       M_r^wtag-len(A)  [(3r^2-r)q^2 + 8rq + 5]
      [2rLq^2+(3L+r)q+2]          /
                   \             / forget head in minimal ideal K
                    v           v
                    T(A_len^(r)(A))            [2r^2q^2 + 6rq + 5]
```

---

## 4. Small worked examples (`computational-evidence` & `independently-proved`)

| Monoid | $r = 2, q = 2$ | $r = 2, q = 3$ | $r = 4, q = 2$ | $r = 4, q = 3$ | $r = 4, q = 256$ (bytes) |
|---|---:|---:|---:|---:|---:|
| $M_r^{\text{tag}}(A)$ | $109$ | $235$ | $301$ | $661$ | $4{,}590{,}081$ |
| $M_r^{\text{wtag}}(A)$ | $92$ | $185$ | $272$ | $575$ | $3{,}675{,}906$ |
| $T(\mathcal{A}_{\text{byte}}^{(r)}(A))$ | $72$ | $143$ | $200$ | $419$ | $2{,}626{,}306$ |
| $M_r^{\text{wtag-len}}(A)$ | $77$ | $143$ | $245$ | $497$ | $2{,}891{,}781$ |
| $T(\mathcal{A}_{\text{len}}^{(r)}(A))$ | $61$ | $113$ | $181$ | $365$ | $2{,}103{,}301$ |

For the smallest instance $r = 2, L = 3, A = \{0, 1\}$ ($q = 2$): $Q_{\text{byte}}$ has $5$ states $\{I, (0,1), (0,2), (1,1), (1,2)\}$; $Q_{\text{len}}$ has $4$ states $\{I, P, (0,1), (1,1)\}$; the literal tag monoid has $109$ elements, collapsing $17$ redundant $m \equiv 0 \pmod 3$ tags to give $92$ elements in $M_2^{\text{wtag}}$, then $20$ minimal-ideal head tags to give $72$ elements in $T_{\text{byte}}$, and finally merging $(0,2), (1,2) \to P$ to give $61$ elements in $T_{\text{len}}$. Every entry in the first four columns is confirmed by full generator closure in `rle-summary-monoid-check/report.txt` (Check 1).
