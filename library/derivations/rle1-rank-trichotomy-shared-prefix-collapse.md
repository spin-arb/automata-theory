# Parameterized RLE1 rank trichotomy, shared-prefix payload collapse, and construction-move separation

- **id:** `rle1-rank-trichotomy-shared-prefix-collapse`
- **kind:** `derivation`
- **standing:** `proved` (all theorems proved for arbitrary alphabet size $q \ge 2$; checked exhaustively over all 8,190 non-empty words up to length 12 for $q = 2$ and all 3,279 non-empty words up to length 7 for $q = 3$, plus byte-alphabet $q = 256$ spot checks and raw `LF` first-return induction verification in [`check_shared_prefix_kernels.py`](../../research/monoids-and-congruences/shared-prefix-left-kernel-rank-collapse/check_shared_prefix_kernels.py))
- **notation:**
  - $\Sigma = \{0, 1, \dots, q - 1\}$: finite alphabet of size $q \ge 2$.
  - $T_{\mathrm{RLE1}}^{\mathrm{byte}}(\Sigma)$: the $(4q + 1)$-state four-run-plus-count decoding transducer over $\Sigma$ with output weights in the free monoid $\Sigma^*$, states $Q_{\mathrm{byte}} = \{\mathsf{S}\} \cup \{(c, 1), (c, 2), (c, 3), \mathsf{P}(c) : c \in \Sigma\}$, and transitions:
    - from $\mathsf{P}(c)$ on $v \in \Sigma$: emit $c^v$ (length $v$), move to $\mathsf{S}$;
    - from $\mathsf{S}$ or $(d, j)$ with $d \neq c$ ($j \in \{1, 2, 3\}$) on $c$: emit $c$ (length $1$), move to $(c, 1)$;
    - from $(c, 1) \xrightarrow{c} (c, 2) \xrightarrow{c} (c, 3) \xrightarrow{c} \mathsf{P}(c)$, each emitting $c$ (length $1$).
  - $T_{\mathrm{RLE1}}^{\mathrm{len}}(\Sigma)$: the $(3q + 2)$-state length-output quotient obtained by merging all $\mathsf{P}(c)$ into a single pending-count state $\mathsf{P}$, with output weights in $(\mathbb{N}, +, 0)$ (transition $\mathsf{P} \xrightarrow{v} \mathsf{S}$ emits weight $v$, every other transition emits weight $1$).
  - $U = a_1^{n_1} a_2^{n_2} \cdots a_s^{n_s} \in \Sigma^+$: unique maximal run-length decomposition with $s \ge 1$, $a_i \in \Sigma$, $a_i \neq a_{i+1}$, $n_i \ge 1$.
  - $R_U(Q) = \delta_U(Q)$ and $r(U) = |R_U(Q)|$: reachable exit set and transformation rank of $U$ over full entry set $E = Q$.
  - $N_r(L; q) = |\{U \in \Sigma^L : r(U) = r\}|$: number of length-$L$ words of rank $r$.
- **hypotheses:** $q = |\Sigma| \ge 2$; non-empty prefix $U \in \Sigma^+$; full entry set $E = Q$ (which is $\delta$-invariant).
- **sources:**
  - `sources/registry.tsv` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea` (`mibz2-rle1-pilot` @ `lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
  - `docs/REMIT.md` @ `d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`
  - Contextual motivation (not relied on for proofs): `lmmx/mibz2` @ `e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` and `0212-claude.md`.
- **dependencies:** [`shared-prefix-left-multiplier-kernel`](../laws/shared-prefix-left-multiplier-kernel.md).

---

## Statement

### 1. Exact $\{1, 2, 5\}$ Rank Trichotomy for Parameterized RLE1

For every alphabet size $q \ge 2$ and every non-empty word $U = a_1^{n_1} a_2^{n_2} \cdots a_s^{n_s} \in \Sigma^+$ ($a_i \neq a_{i+1}$, $n_i \ge 1$), the transformation rank $r(U) = |R_U(Q)|$ is identical in $T_{\mathrm{RLE1}}^{\mathrm{byte}}(\Sigma)$ ($|Q| = 4q + 1$) and $T_{\mathrm{RLE1}}^{\mathrm{len}}(\Sigma)$ ($|Q| = 3q + 2$), and takes values **exclusively in $\{1, 2, 5\}$**:

1. **$r(U) = 5$** if and only if $s = 1$ (monochromatic $U = a_1^{n_1}$). Its reachable exit set is the complete 5-cycle of $a_1$:
   $$C(a_1) = \{\mathsf{S},\; (a_1, 1),\; (a_1, 2),\; (a_1, 3),\; \mathsf{P}(a_1)\}$$
   (with $\mathsf{P}(a_1)$ replaced by $\mathsf{P}$ in the $3q+2$ model).
2. **$r(U) = 2$** if and only if $s \ge 2$ and every internal run length satisfies $n_i \equiv 0 \text{ or } 4 \pmod 5$ for all $i \in \{2, \dots, s - 1\}$. Its reachable exit set is the adjacent 2-element phase pair along $C(a_s)$ determined solely by $n_s \bmod 5$:
   - $n_s \equiv 1 \pmod 5$: $\{\mathsf{S},\, (a_s, 1)\}$;
   - $n_s \equiv 2 \pmod 5$: $\{(a_s, 1),\, (a_s, 2)\}$;
   - $n_s \equiv 3 \pmod 5$: $\{(a_s, 2),\, (a_s, 3)\}$;
   - $n_s \equiv 4 \pmod 5$: $\{(a_s, 3),\, \mathsf{P}(a_s)\}$ (or $\{(a_s, 3),\, \mathsf{P}\}$);
   - $n_s \equiv 0 \pmod 5$: $\{\mathsf{P}(a_s),\, \mathsf{S}\}$ (or $\{\mathsf{P},\, \mathsf{S}\}$).
3. **$r(U) = 1$** (synchronizing / reset word) if and only if $s \ge 3$ and there exists an internal run $i \in \{2, \dots, s - 1\}$ with $n_i \equiv 1, 2, \text{ or } 3 \pmod 5$.
4. **Full Constant-Map Ideal.** Every single state of $Q_{\mathrm{byte}}$ ($4q + 1$ states) and of $Q_{\mathrm{len}}$ ($3q + 2$ states) is achieved as the unique exit of a rank-1 synchronizing word.

No non-empty word ever has rank $3$, $4$, or $\ge 6$, for any $q \ge 2$.

### 2. Exact Rational Generating Function and Exponential Synchronizing Density

For every $q \ge 2$ and $L \ge 1$:
- $N_5(L; q) = q$, with generating function $G_5(x) = \dfrac{q x}{1 - x}$.
- The rank-2 word count $N_2(L; q)$ has the exact rational generating function
  $$G_2(x) = \sum_{L \ge 1} N_2(L; q)\, x^L = \frac{q(q - 1)\, x^2 (1 - x^5)}{(1 - x)^2 \big(1 - (q - 1)x^4 - q x^5\big)}.$$
- $N_1(L; q) = q^L - q - N_2(L; q)$.

Consequently, the number of non-synchronizing (rank-2 or rank-5) words of length $L$ grows as $\Theta(\rho(q)^L)$, where $\rho(q) = 1 / x^*(q)$ and $x^*(q) \in (0, 1)$ is the unique positive root of $q x^5 + (q - 1) x^4 = 1$:
- $q = 2$: $\rho(2) \approx 1.267168$ (non-rank-1 fraction decays as $\sim 0.6336^L$; at $L = 12$, $4{,}024 / 4{,}096 = 98.24\%$ of words are rank-1);
- $q = 3$: $\rho(3) \approx 1.423606$ (at $L = 7$, $2{,}112 / 2{,}187 = 96.57\%$ are rank-1);
- $q = 256$: $\rho(256) \approx 4.215308$ (non-rank-1 fraction decays as $\sim (4.2153/256)^L \approx 0.01647^L$).

### 3. Shared-Prefix Child-Payload Collapse on RLE1

Both $(\mathbb{N}, +, 0)$ and $\Sigma^*$ are left-cancellative, and $E = Q$ is $\delta$-invariant. Applying [`shared-prefix-left-multiplier-kernel`](../laws/shared-prefix-left-multiplier-kernel.md):

1. **Collapse from $\Theta(q)$ to $O(1)$.** In any shared-prefix family $\langle U; V_1, \dots, V_k \rangle$ with non-empty winner $U \in \Sigma^+$, storing $\Phi_U$ once reduces every child's exact minimal payload from $|Q| = 3q + 2$ ($770$ at $q = 256$) or $4q + 1$ ($1{,}025$ at $q = 256$) pairs down to **exact size $r(U) \in \{1, 2, 5\}$** pairs — a factor-$O(q)$ collapse independent of alphabet size!
2. **Prepend Survival.** Because $E = Q$ is $\delta$-invariant, this reduction to $r(U) \in \{1, 2, 5\}$ entries survives arbitrary further prepends $P \cdot (U V_i)$.
3. **Nested Rank-1 Composition.** Whenever both an inner winner $U$ and an outer winner $P$ are synchronizing ($r(U) = r(P) = 1$, which holds for every word containing three consecutive symbols $a, b, c$ with $a \neq b$ and $b \neq c$, and exponentially almost all words), nesting $(U, i)$ as a child of $P$ flattens in **$O(1)$ space (1 pair) and $O(1)$ dispatch** with zero depth blowup:
   $$\delta_{P U V_i}(q) = q_i^*, \qquad \omega_{P U V_i}(q) = \omega_P(q) + \big(\omega_U(q_P^*) + \Delta_i\big),$$
   where $R_P(Q) = \{q_P^*\}$ and $(q_i^*, \Delta_i)$ is child $i$'s scalar payload under $U$. Only a nested chain whose outer winners stay in the exponentially thin rank-2 / rank-5 stratum can incur the rank-$\ge 2$ weight-shift / depth tradeoff of Law 3.

### 4. Four-Tier Separation Between Decoder Actions and Construction Moves

Over a finite alphabet with right-end induction on the circular BWT `LF` permutation and RLE1 evaluation, the following five equivalences are strictly ordered (with verified witnesses for every separation):
$$\text{formal run-itinerary} \;\subsetneq\; \text{next-parent move} \;\subsetneq\; \text{byte-word equality} \;\subsetneq\; \ker(\Phi_{\mathrm{RLE1}}^{\mathrm{len}}) \;\subsetneq\; \ker(L_{U, Q}).$$

---

## Proofs

### Proof of 1 (Rank Trichotomy and Full Constant-Map Ideal)

Write $C(a) = (\mathsf{S}, (a,1), (a,2), (a,3), \mathsf{P}(a))$ in $Q_{\mathrm{byte}}$ (or with $\mathsf{P}$ in $Q_{\mathrm{len}}$) as an ordered 5-cycle. The state transition $\delta(\cdot, a)$ satisfies:
- On $C(a)$, $\delta(\cdot, a)$ acts as the 5-cycle shift $\mathsf{S} \to (a,1) \to (a,2) \to (a,3) \to \mathsf{P}(a) \to \mathsf{S}$.
- On every pending state $\mathsf{P}(d)$ with $d \neq a$, $\delta(\mathsf{P}(d), a) = \mathsf{S} \in C(a)$.
- On every non-pending state $(d, j)$ with $d \neq a$ and $j \in \{1, 2, 3\}$, $\delta((d, j), a) = (a, 1) \in C(a)$.

Hence after the very first letter $a_1$, $\delta(Q, a_1) = C(a_1)$ has size **exactly $5$** in both models. Since $a_1$ permutes $C(a_1)$ cyclically, $\delta(Q, a_1^{n_1}) = C(a_1)$ for every $n_1 \ge 1$. This proves the $s = 1$ case ($r(a_1^{n_1}) = 5$).

Now proceed by induction on the number of runs $s \ge 2$, proving that after reading $U_k = a_1^{n_1} \cdots a_k^{n_k}$ ($k \ge 2$):
- If every internal run $n_2, \dots, n_{k-1}$ lies in $\{0, 4\} \pmod 5$, then $\delta(Q, U_k)$ is the exact adjacent 2-element pair $\{c_{(n_k - 1) \bmod 5}, c_{n_k \bmod 5}\}$ of $C(a_k)$ (indexing $C(a_k)$ from $0 = \mathsf{S}$ to $4 = \mathsf{P}(a_k)$), of size $2$.
- Otherwise, $|\delta(Q, U_k)| = 1$.

*Base case $k = 2$ ($U_2 = a_1^{n_1} a_2^{n_2}$, $a_2 \neq a_1$):* Right before $a_2$, the reachable set is $C(a_1)$. Reading the first $a_2 \neq a_1$ maps $\mathsf{P}(a_1) \mapsto \mathsf{S}$ and maps the remaining four states $\{\mathsf{S}, (a_1, 1), (a_1, 2), (a_1, 3)\} \mapsto (a_2, 1)$. Thus $\delta(Q, a_1^{n_1} a_2) = \{\mathsf{S}, (a_2, 1)\} = \{c_0, c_1\}$ in $C(a_2)$, size $2$. Applying the remaining $n_2 - 1$ copies of $a_2$ shifts this adjacent pair by $n_2 - 1 \pmod 5$ around the 5-cycle $C(a_2)$, yielding $\{c_{(n_2 - 1) \bmod 5}, c_{n_2 \bmod 5}\}$, which has size $2$ for all $n_2 \ge 1$.

*Inductive step $k \to k + 1$ ($a_{k+1} \neq a_k$):*
- If $|\delta(Q, U_k)| = 1$, then $|\delta(Q, U_k a_{k+1}^{n_{k+1}})| = 1$ since maps cannot increase cardinality.
- If $|\delta(Q, U_k)| = 2$, by the induction hypothesis $\delta(Q, U_k) = \{c_{(n_k - 1) \bmod 5}, c_{n_k \bmod 5}\} \subseteq C(a_k)$. Notice that $c_4 = \mathsf{P}(a_k)$ belongs to this pair **if and only if** $n_k \equiv 4$ or $0 \pmod 5$.
  - **Case A ($n_k \equiv 1, 2, \text{ or } 3 \pmod 5$):** Neither state in the pair is $\mathsf{P}(a_k)$, so both states lie in $\{\mathsf{S}, (a_k, 1), (a_k, 2), (a_k, 3)\}$ and both transition on $a_{k+1} \neq a_k$ to the single state $(a_{k+1}, 1)$. Thus $|\delta(Q, U_k a_{k+1})| = 1$, and rank remains $1$ through $a_{k+1}^{n_{k+1}}$.
  - **Case B ($n_k \equiv 4 \text{ or } 0 \pmod 5$):** Exactly one state in the pair is $\mathsf{P}(a_k)$ (which maps on $a_{k+1}$ to $\mathsf{S}$), while the other is $(a_k, 3)$ or $\mathsf{S}$ (which maps on $a_{k+1}$ to $(a_{k+1}, 1)$). Hence $\delta(Q, U_k a_{k+1}) = \{\mathsf{S}, (a_{k+1}, 1)\} \subseteq C(a_{k+1})$, and the remaining $n_{k+1} - 1$ copies of $a_{k+1}$ shift it to $\{c_{(n_{k+1}-1) \bmod 5}, c_{n_{k+1} \bmod 5}\}$ of size $2$.

This completes the induction and proves parts 1–3.

For part 4 (full constant-map ideal): pick any letter $c \in \Sigma$ and any distinct letter $d \in \Sigma \setminus \{c\}$ (which exists since $q \ge 2$). The word $c d c$ has $s = 3$ and $n_2 = 1$, so by part 3 it has rank 1, and its unique exit is $(c, 1)$ (since after $c d$ the image is $\{\mathsf{S}, (d, 1)\}$ and both map to $(c, 1)$ on $c$). Appending $0, 1, 2, 3, 4$ further copies of $c$ cycles this unique exit through $(c, 1), (c, 2), (c, 3), \mathsf{P}(c), \mathsf{S}$ in $Q_{\mathrm{byte}}$ (and $(c, 1), (c, 2), (c, 3), \mathsf{P}, \mathsf{S}$ in $Q_{\mathrm{len}}$). Varying $c \in \Sigma$ hits every state in $Q$. $\square$

### Proof of 2 (Exact Rational Generating Function)

By Theorem 1, a word $U = a_1^{n_1} \cdots a_s^{n_s}$ of length $L$ has rank 2 iff $s \ge 2$ and each of the $s - 2 \ge 0$ internal runs has length in $\{4, 5, 9, 10, \dots\} = \{5k + 4, 5k + 5 : k \ge 0\}$. Counting by ordinary generating function in $x$ (tracking total word length $L = \sum n_i$):
- First run $a_1^{n_1}$ ($q$ choices of $a_1$, $n_1 \ge 1$): $\dfrac{q x}{1 - x}$.
- Each internal run $a_i^{n_i}$ ($q - 1$ choices of $a_i \neq a_{i-1}$, $n_i \equiv 0, 4 \pmod 5$): $(q - 1)\dfrac{x^4 + x^5}{1 - x^5}$. Summing over $s - 2 \ge 0$ internal runs gives
  $$\frac{1}{1 - (q - 1)\frac{x^4 + x^5}{1 - x^5}} = \frac{1 - x^5}{1 - (q - 1)x^4 - q x^5}.$$
- Final run $a_s^{n_s}$ ($q - 1$ choices of $a_s \neq a_{s-1}$, $n_s \ge 1$): $\dfrac{(q - 1)x}{1 - x}$.

Multiplying the three independent factors gives $G_2(x)$. Since $p_q(x) = q x^5 + (q - 1) x^4$ is strictly increasing on $[0, \infty)$ with $p_q(0) = 0$ and $p_q(1) = 2q - 1 \ge 3 > 1$, it has a unique positive root $x^*(q) \in (0, 1)$, which is the dominant simple pole of $G_2(x)$ (as $x^*(q) < 1$ strictly precedes the pole at $x = 1$). Hence $N_2(L; q) = \Theta((1/x^*(q))^L)$. $\square$

---

## Checked Tables and Separation Witnesses

All numbers and witnesses below are reproduced by [`check_shared_prefix_kernels.py`](../../research/monoids-and-congruences/shared-prefix-left-kernel-rank-collapse/check_shared_prefix_kernels.py):

### Exhaustive RLE1 Rank Verification

| Alphabet $q$ | $|Q_{\mathrm{len}}|$ | $|Q_{\mathrm{byte}}|$ | Exhaustive range | Words checked | Counts at max $L$ ($r=1 / 2 / 5$) | $\rho(q) = 1/x^*(q)$ |
|---:|---:|---:|---|---:|---|---:|
| $2$ | $8$ | $9$ | $1 \le L \le 12$ | $8{,}190$ | $4{,}024 / 70 / 2$ ($98.24\%$ rank 1) | $1.267168$ |
| $3$ | $11$ | $13$ | $1 \le L \le 7$ | $3{,}279$ | $2{,}112 / 72 / 3$ ($96.57\%$ rank 1) | $1.423606$ |
| $256$ | $770$ | $1{,}025$ | spot check (8 words) + exact GF | $8$ | ranks $[5,2,2,2,1,1,1,1]$ matched | $4.215308$ |

### Explicit Four-Tier Separation Witnesses

1. **Equal byte-word & equal width $\not\Rightarrow$ equal next construction move (right-end induction):**
   - *Minimal witness ($|T| = 8$, $|W| = 3$):* In $T_1 = \texttt{aabcabca} = \texttt{a} W_1 W_1 \texttt{a}$ with $W_1 = \texttt{abc}$, step 4 of unmarked right-end induction (verified against raw `LF` first-return excursions at every step) holds two simultaneous width-1 bands spelling `abc` whose next parents are `aabc` and `aabcabc`.
   - *Long-rule witness ($|T| = 36$, $|W| = 17$, matching the $k = 8$ family from `0212-chatgpt.md`):* In $T_8 = \texttt{a} W_8 W_8 \texttt{a}$ with $W_8 = \texttt{a}(\texttt{bc})^8$, step 12 holds two simultaneous width-1 bands spelling $W_8$ whose next parents are $\texttt{a}W_8$ and $\texttt{a}W_8 W_8$.
   - In both traces, every formal initial-run word born during right-end induction is distinct.
2. **Distinct same-length byte words $\implies$ identical unconditional action in $\ker(\Phi_{\mathrm{RLE1}}^{\mathrm{len}})$:**
   - For $q = 2$, $V_1 = \texttt{01001}$ and $V_2 = \texttt{01101}$ (length 5, distinct byte strings) induce the **exact same** `(exit_state, output_length)` map on all 8 states of $T_{\mathrm{RLE1}}^{\mathrm{len}}(2)$: exit state $(1, 1)$ everywhere, output length $4$ from $\mathsf{P}$ and $5$ from all other 7 states.
3. **Distinct unconditional actions $\implies$ identical prefix-conditioned child payload in $\ker(L_{U, Q}) \setminus \ker(\Phi)$:**
   - For $q = 2$ and rank-1 winner $U = \texttt{010}$ (unique exit $R_U(Q) = \{(0, 1)\}$), suffixes $V_1 = \texttt{001}$ and $V_2 = \texttt{101}$ satisfy $\Phi_{V_1} \neq \Phi_{V_2}$ on $Q$ (from $(0, 2)$, `001` exits at $\mathsf{S}$ while `101` exits at $(1, 1)$), yet $\pi_{U, Q}(V_1) = \pi_{U, Q}(V_2) = ((1, 1), 3)$ and $\Phi_{010\cdot 001} = \Phi_{010\cdot 101}$ on all 8 entering states.

---

## Consequences

- For RLE1 decoding over real bytes ($q = 256$), a shared-prefix rule $\langle U; V_1, \dots, V_k \rangle$ collapses exact per-child action storage from $770$ (length) or $1{,}025$ (bytes) down to $1$ entry for exponentially almost all winners $U$ (and at most $2$ or $5$ in the remaining degenerate strata), while surviving all further prepends.
- The $\{1, 2, 5\}$ rank trichotomy gives the exact rank stratification of the RLE1 transition monoid ($I_1 \subsetneq I_2 \subsetneq I_5 \subsetneq M$) with $|Q|$ constant maps in the minimal ideal $I_1$.
- Decoder-action equivalence (for reusing or compressing child payloads $\pi_{U,Q}(V_i)$) must be kept strictly separate from right-end induction band identity: two simultaneous bands with identical word, width, and transducer action can still diverge on their very next induction cut.
