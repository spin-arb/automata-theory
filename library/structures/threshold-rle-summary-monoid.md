# Threshold run-length escape transducer and its summary monoids

- **id:** `threshold-rle-summary-monoid`
- **kind:** `structure`
- **notation:**
  - $A = \{0, 1, \dots, q-1\}$: finite ordered alphabet of size $q \ge 2$, whose letters also carry their integer value $x \in \{0, \dots, q-1\}$ when read as a repeat count.
  - $L \ge 2$: run threshold (specialising to $L = 4$ for bzip2's RLE1 rule, and $q = 2, L = 2$ for the smallest non-trivial instance).
  - $Q^{\mathrm{word}}_{q,L} = \{I\} \cup \{(c, k) : c \in A,\; 1 \le k \le L\}$ (size $Lq + 1$), with $P(c) := (c, L)$ the pending-count state for letter $c$.
  - $Q^{\mathrm{len}}_{q,L} = \{I\} \cup \{(c, k) : c \in A,\; 1 \le k \le L-1\} \cup \{P\}$ (size $(L-1)q + 2$), obtained by merging all $P(c)$ into a single pending state $P$.
  - $f^{\mathrm{word}}_{q,L} : A^* \to A^* \cup \{\bot\}$, $f^{\mathrm{len}}_{q,L} : A^* \to \mathbb{N} \cup \{\bot\}$, $V_{q,L} \subseteq A^*$: word-output, length-output, and validity evaluations.
  - $\widehat{M}_{q,L}$: two-counter cut-cocycle normal-form monoid; $T_{q,L}$: literal finite tag monoid; $M^{\mathrm{state}}_{q,L}$: transition monoid on $Q^{\mathrm{word}}_{q,L}$; $M^{\mathrm{len}}_{q,L}$: transition monoid on $Q^{\mathrm{len}}_{q,L}$.
- **standing:** `independently-proved` (definitions, well-definedness, associativity, and homomorphism properties proved for all $q \ge 2, L \ge 2$); `computational-evidence` (checked against direct state evaluation by `check_rle1_monoid.py`).
- **statement:** The threshold-$L$ run-length escape transducer $R_{q,L}$ defines a canonical family of sequential transducers over $A = \{0, \dots, q-1\}$ whose interval summaries factor through a finite-tag plus $\mathbb{Z}^2$-counter monoid $\widehat{M}_{q,L}$ and three finite quotient monoids $T_{q,L} \twoheadrightarrow M^{\mathrm{state}}_{q,L} \twoheadrightarrow M^{\mathrm{len}}_{q,L}$, usable directly in automata and semigroup theory without any bzip2 context.
- **hypotheses:** $q \ge 2$, $L \ge 2$, and letters $x \in A = \{0, \dots, q-1\}$ serve both as symbols and as non-negative integer repeat counts when read from a pending state.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`, $L = 4$ pilot).
  - `mibz2-cut-cocycle` (`lmmx/mibz2` commit `0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md` §1–§2 and `cutglue.py`, $L = 4$ two-track normal form).
  - `lmmx/mibz2` commit `359249af85b8947b2a70a04a8d3347087455234a` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z, literal tag monoid layer description for $L = 4$).
- **dependencies:** None (standalone entry structure).

---

## 1. The sequential transducer $R_{q,L}$

Fix $q \ge 2$ and $L \ge 2$, and let $A = \{0, 1, \dots, q-1\}$. The **threshold-$L$ run-length escape transducer** $R_{q,L}$ is the deterministic sequential transducer with state set $Q^{\mathrm{word}}_{q,L}$ of size $Lq + 1$, initial state $I$, and transition/emission rules on reading $x \in A$:

| Current state $s$ | Condition | Next state $\delta(s, x)$ | Emitted word $\lambda(s, x)$ | Emitted length $\ell(s, x)$ |
|---|---|---|---|---|
| $I$ | any $x \in A$ | $(x, 1)$ | $x$ | $1$ |
| $(c, k)$, $1 \le k \le L-1$ | $x = c$ | $(c, k+1)$ | $c$ | $1$ |
| $(c, k)$, $1 \le k \le L-1$ | $x \ne c$ | $(x, 1)$ | $x$ | $1$ |
| $P(c) = (c, L)$ | any $x \in A$ | $I$ | $c^x$ ($x$ copies of $c$) | $x$ |

Extend $\delta$, $\lambda$, and $\ell$ to $A^*$ by concatenation and addition: $\delta(s, uv) = \delta(\delta(s, u), v)$, $\lambda(s, uv) = \lambda(s, u)\lambda(\delta(s, u), v)$, and $\ell(s, uv) = \ell(s, u) + \ell(\delta(s, u), v)$.

A word $w \in A^*$ is **valid** ($w \in V_{q,L}$) if $\delta(I, w) \notin \{P(c) : c \in A\}$ (no unfinished run awaiting a count letter). The three whole-word evaluations are:
- **Validity language:** $V_{q,L} = \{w \in A^* : \delta(I, w) \notin \{P(c) : c \in A\}\}$.
- **Word evaluation:** $f^{\mathrm{word}}_{q,L}(w) = \lambda(I, w)$ if $w \in V_{q,L}$, and $\bot$ otherwise.
- **Length evaluation:** $f^{\mathrm{len}}_{q,L}(w) = \ell(I, w)$ if $w \in V_{q,L}$, and $\bot$ otherwise.

Because the transition out of $P(c)$ goes to $I$ with emitted length $x$ independent of $c$, merging all $P(c)$ into one state $P$ yields a well-defined deterministic weighted automaton on $Q^{\mathrm{len}}_{q,L}$ of size $(L-1)q + 2$ computing both $V_{q,L}$ and $f^{\mathrm{len}}_{q,L}$.

**Cycle geometry of the state space.** For each $c \in A$, write $(c, 0) := I$. Reading $c$ acts on $\{I, (c, 1), \dots, (c, L)\}$ as the $(L+1)$-cycle
$$I \xrightarrow{c} (c, 1) \xrightarrow{c} (c, 2) \xrightarrow{c} \dots \xrightarrow{c} (c, L) \xrightarrow{c} I,$$
and sends every other non-pending state $(d, k)$ ($d \ne c, k < L$) to $(c, 1)$ and every pending state $P(d)$ to $I$. Thus $Q^{\mathrm{word}}_{q,L}$ is a bouquet of $q$ directed $(L+1)$-cycles glued at the common vertex $I$.

---

## 2. Entering-case classification and the two-track normal form $\widehat{M}_{q,L}$

For a fixed letter $b \in A$, partition $Q^{\mathrm{word}}_{q,L}$ into $L + 1$ **entering cases** $\kappa_b(s) \in \{0, 1, \dots, L\}$:
$$\kappa_b(s) = \begin{cases} k & \text{if } s = (b, k) \text{ with } 1 \le k \le L - 1, \\ L & \text{if } s = P(c) \text{ for any } c \in A, \\ 0 & \text{if } s = I \text{ or } s = (c, k) \text{ with } c \ne b,\; 1 \le k \le L - 1. \end{cases}$$

Every nonempty word $w \in A^+$ has a unique decomposition either as a **single run** $w = b^m$ ($m \ge 1$) or as a **broken word** $w = b^m d v$ with $m \ge 1$, $d \ne b$, and $v \in A^*$.

1. **Single run ($w = b^m$).** From any state $s$ in case $i = \kappa_b(s)$, $w$ traverses $m$ steps around $b$'s $(L+1)$-cycle, leaving in phase $(i + m) \bmod (L+1)$ of $b$'s cycle after emitting
   $$\ell(s, b^m) = m + (b - 1)\left\lfloor \frac{m + i}{L + 1} \right\rfloor.$$
2. **Broken word ($w = b^m d v$, $d \ne b$).** After $b^m$, the unique entering case at phase $L$ (pending) is
   $$i^* = (L - m) \bmod (L + 1).$$
   Reading $d \ne b$ sends case $i^*$ from $P(b)$ to $I$ (emitting length $d$), and sends all $L$ other cases $i \ne i^*$ to $(d, 1)$ (emitting length $1$). Thereafter all $L + 1$ cases follow at most **two** deterministic trajectories on $v$:
   - **Track $A$:** $(A, L_A) = (\delta((d, 1), v),\, \ell((d, 1), v))$.
   - **Track $B$:** $(B, L_B) = (\delta(I, v),\, \ell(I, v))$.

   Because $(d, 1)$ and $I$ are adjacent on $d$'s $(L+1)$-cycle, and reading any letter preserves adjacency or merges the two tracks (on the same letter both advance by 1; on a new letter $e$, a pending state moves to $I$ and every non-pending state moves to $(e, 1)$, yielding either equality or $\{I, (e, 1)\}$), the exit pair $(A, B)$ is **always either equal ($A = B$) or adjacent on some letter's $(L+1)$-cycle**.

   Setting $N = m + (b-1)\lfloor m/(L+1)\rfloor + 1 + L_A$ and $D = (d - 1) + L_B - L_A$, every entering state $s$ with $i = \kappa_b(s)$ has
   $$\delta(s, w) = \begin{cases} B & \text{if } i = i^*, \\ A & \text{if } i \ne i^*, \end{cases} \qquad \ell(s, w) = N + (b - 1)\mathbf{1}\bigl[(m \bmod (L+1)) + i \ge L + 1\bigr] + D\mathbf{1}[i = i^*].$$

Define the **cut-cocycle normal form** $\mathrm{nf}(w)$:
- $\mathrm{nf}(\varepsilon) = \mathrm{id}$;
- $\mathrm{nf}(b^m) = (\mathrm{run},\, b,\, m)$ for $m \ge 1$;
- $\mathrm{nf}(b^m d v) = (\mathrm{brk},\, b,\, m \bmod (L+1),\, A,\, B,\, N,\, D)$.

**Composition law.** Evaluating any normal form $y$ at a state $s$ returns $(\delta_y(s), \ell_y(s))$ in $O(1)$ operations. Multiplication on $\widehat{M}_{q,L} := \mathrm{nf}(A^*)$ is associative and closed:
- $\mathrm{id}$ is the two-sided identity;
- $(\mathrm{run}, b, m_1) \cdot (\mathrm{run}, b, m_2) = (\mathrm{run}, b, m_1 + m_2)$;
- $(\mathrm{run}, b, m_1) \cdot (\mathrm{brk}, b, r_2, A, B, N, D) = (\mathrm{brk}, b, (m_1 + r_2) \bmod (L+1), A, B, N', D)$ where $N' = N + m_1 + (b-1)\bigl(\lfloor m_1/(L+1)\rfloor + \mathbf{1}[(m_1 \bmod (L+1)) + r_2 \ge L+1]\bigr)$;
- $(\mathrm{run}, b, m) \cdot y$ (when $y$ starts with $d \ne b$) $= (\mathrm{brk}, b, m \bmod (L+1), t_0, t_L, m + (b-1)\lfloor m/(L+1)\rfloor + \ell_0, \ell_L - \ell_0)$, where $(t_0, \ell_0) = y(I)$ and $(t_L, \ell_L) = y(P(b))$;
- $(\mathrm{brk}, b, r, A, B, N, D) \cdot y = (\mathrm{brk}, b, r, t_A, t_B, N + \ell_A, D + \ell_B - \ell_A)$, where $(t_A, \ell_A) = y(A)$ and $(t_B, \ell_B) = y(B)$.

---

## 3. The three finite summary monoids

Forgetting the integer counters $(N, D)$ (and reducing single-run lengths $m$ modulo $L+1$) defines a chain of surjective monoid homomorphisms:
$$\widehat{M}_{q,L} \;\twoheadrightarrow\; T_{q,L} \;\twoheadrightarrow\; M^{\mathrm{state}}_{q,L} \;\twoheadrightarrow\; M^{\mathrm{len}}_{q,L}.$$

1. **Literal finite tag monoid $T_{q,L}$:** elements are $\mathrm{id}$, single-run tags $(\mathrm{run}, b, r)$ ($b \in A, r \in \mathbb{Z}_{L+1}$), and break tags $(\mathrm{brk}, b, r, A, B)$ ($b \in A, r \in \mathbb{Z}_{L+1}$, $A = B$ or $\{A, B\}$ adjacent on some letter's $(L+1)$-cycle). Multiplication is the counter-free projection of $\widehat{M}_{q,L}$'s product.
2. **State-transition monoid $M^{\mathrm{state}}_{q,L}$:** the transformation monoid on $Q^{\mathrm{word}}_{q,L}$ generated by $\{\delta(\cdot, a) : a \in A\}$. The surjection $T_{q,L} \twoheadrightarrow M^{\mathrm{state}}_{q,L}$ sends a tag $t$ to its induced map $s \mapsto \delta_t(s)$, collapsing (i) all $q(L+1)$ heads $(b, r)$ of synchronised tags ($A = B$) into a single constant map $s \mapsto A$, and (ii) for each ordered adjacent pair $(A, B)$, the $q$ tags $(\mathrm{brk}, b, 0, A, B)$ ($b \in A$, where $i^* = L$ depends only on whether $s$ is pending) into a single map.
3. **Length/validity transition monoid $M^{\mathrm{len}}_{q,L}$:** the transformation monoid on $Q^{\mathrm{len}}_{q,L}$ generated by $\{\delta^{\mathrm{len}}(\cdot, a) : a \in A\}$. The surjection $M^{\mathrm{state}}_{q,L} \twoheadrightarrow M^{\mathrm{len}}_{q,L}$ merges the $q$ pending states $P(c)$ into $P$ (collapsing the $q$ constant maps to $P(c)$ into one constant map to $P$, and the $q$ undirected edges $\{P(c), I\}$ into the single edge $\{P, I\}$).

---

## 4. Small worked example: $(q, L) = (2, 2)$

Take $A = \{0, 1\}$ and threshold $L = 2$ (two equal letters trigger a count letter; cycle length $L + 1 = 3$).

- **$Q^{\mathrm{word}}_{2,2}$ has $2 \cdot 2 + 1 = 5$ states:** $I$, $(0, 1)$, $(0, 2) = P(0)$, $(1, 1)$, $(1, 2) = P(1)$.
- **$Q^{\mathrm{len}}_{2,2}$ has $(2-1)\cdot 2 + 2 = 4$ states:** $I$, $(0, 1)$, $(1, 1)$, $P$.
- **Sample word evaluation ($w = 0010$):**
  - From $I$: $0 \to (0,1)$ [out `0`], $0 \to P(0)$ [out `0`], $1 \to I$ [out `0`, count $1$], $0 \to (0,1)$ [out `0`]. Valid; $f^{\mathrm{word}}_{2,2}(0010) = 0000$, $f^{\mathrm{len}}_{2,2}(0010) = 4$.
  - Normal form of $w = 0^2 \cdot 1 \cdot 0$: $b = 0$, $m = 2 \equiv 2 \pmod 3$, $d = 1$, $v = 0$. Track $A$: $(1, 1) \xrightarrow{0} (0, 1)$, $L_A = 1$; track $B$: $I \xrightarrow{0} (0, 1)$, $L_B = 1$. Thus $N = 2 + (-1)\cdot 0 + 1 + 1 = 4$, $D = 0 + 1 - 1 = 0$, giving $\mathrm{nf}(0010) = (\mathrm{brk}, 0, 2, (0,1), (0,1), 4, 0)$.
  - Check all 5 entering states via the formula ($i^* = (2 - 2)\bmod 3 = 0$):
    - $s \in \{I, (1,1)\}$ ($i = 0$): exit $(0,1)$, length $4 + 0 + 0 = 4$.
    - $s = (0,1)$ ($i = 1$, $2 + 1 \ge 3$): exit $(0,1)$, length $4 + (0-1) = 3$ (reads second `0` as count `0`, emitting `0`, then `1` as `1`, then `0` as `0`, total `010`, length 3).
    - $s \in \{P(0), P(1)\}$ ($i = 2$, $2 + 2 \ge 3$): exit $(0,1)$, length $4 + (0-1) = 3$ (reads first `0` as count `0`, then `010`, length 3).
- **Finite monoid sizes at $(2, 2)$:** $|T_{2,2}| = 109$, $|M^{\mathrm{state}}_{2,2}| = 72$, $|M^{\mathrm{len}}_{2,2}| = 61$.
- **Specialisation to RLE1 ($L = 4$):** $Q^{\mathrm{word}}_{q,4}$ has $4q+1$ states ($9$ at $q=2$, $1{,}025$ at $q=256$); $Q^{\mathrm{len}}_{q,4}$ has $3q+2$ states ($8$ at $q=2$, $770$ at $q=256$); $|T_{2,4}| = 301$, $|M^{\mathrm{state}}_{2,4}| = 200$, $|M^{\mathrm{len}}_{2,4}| = 181$.
