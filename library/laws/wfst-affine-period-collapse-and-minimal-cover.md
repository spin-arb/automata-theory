# Rank-Bounded Affine-Period Collapse, Relative-Increment Moore Quotients, and Optimal Multi-Stretch Coverings for Weighted FSTs

- **id:** `wfst-affine-period-collapse-and-minimal-cover`
- **kind:** `law` (theorems, exact quotient rigidity, greedy/DP covering optimality, space-vs-lookup separations, and worked bzip2 RLE1 instantiation)
- **notation:**
  - $M = (Q, A, \delta, w)$: deterministic additive-weight finite-state transducer with finite state set $Q$, finite alphabet $A$, transition function $\delta : Q \times A \to Q$ (extended to $Q \times A^* \to Q$), and step weight $w : Q \times A \to G$ in an abelian group $(G, +)$ (here $(\mathbb{Z}, +)$), extended additively.
  - $f_u : Q \to Q$, $f_u(s) = \delta(s, u)$ and $w_u(s) = w(s, u)$: one-lap state and weight actions of a period word $u \in A^\ell$ ($\ell \ge 1$).
  - $k_u = |\mathrm{im}(f_u)| \in \{1, \dots, |Q|\}$: one-lap action rank of $u$.
  - $\mu_s, h_s, W_s$: state preperiod, cycle length, and cycle weight of $s$ under $f_u$; for a pair $(s, t) \in Q^2$, $\mu = \max(\mu_s, \mu_t)$, $h = \mathrm{lcm}(h_s, h_t)$, and cycle drift $K = (h/h_t)W_t - (h/h_s)W_s$.
  - $\Delta(j) = D(j + 1) - D(j) = w(\delta(t, W[0..j-1]), W[j]) - w(\delta(s, W[0..j-1]), W[j])$: relative-increment stream along a shared input word $W$.
  - $\mathcal{D}(M) = (Q \times Q, A, \delta_\times, \kappa)$: relative-increment Moore/Mealy machine with $\delta_\times((s, t), a) = (\delta(s, a), \delta(t, a))$ and $\kappa((s, t), a) = w(t, a) - w(s, a)$; $\overline{\mathcal{D}}(M) = (Q \times Q)/\!\approx_\Delta$: its canonical Myhill–Nerode quotient identifying pairs with identical relative-increment streams on all $v \in A^*$.
  - $(\tau_{\min}, p_{\min}, K_{\min})$: exact minimal affine transient, minimal affine period, and minimal per-period drift of $D(j)$ on $u^\infty$.
  - $S^*_{\le P}(\Delta)$ and $\mathrm{OPT}_{\text{words}}(\Delta; P, c_{\text{hdr}})$: exact minimum segment count and minimum word cost $\sum_i (c_{\text{hdr}} + p_i)$ over zero-transient period-$\le P$ affine coverings of an increment chain $\Delta[0 \dots L-1]$.
  - $\mathrm{RLE1}_{\text{len}, q}$ ($|Q_{\text{len}}| = 3q + 2$) and $\mathrm{RLE1}_{\text{byte}, q}$ ($|Q_{\text{byte}}| = 4q + 1$): minimal length-state and eager byte-state bzip2 RLE1 transducers over an alphabet $A \subseteq \{0, \dots, 255\}$ of size $q = |A| \ge 2$.
- **standing:** `independently-proved` (all five theorems and corollaries below), with `computational-evidence` from [`library/realisations/wfst_affine_period_collapse_check.py`](../realisations/wfst_affine_period_collapse_check.py); builds directly on [`library/laws/weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (`3db3af159eba169653ac0c216ec282725454514d`) and the seed records pinned in `sources/registry.tsv`.
- **statement:**
  1. **Rank-Bounded Affine-Period Collapse & Rank-2 Trichotomy (Theorem 1):** On any period word $u \in A^\ell$ with action rank $k_u = |\mathrm{im}(f_u)|$, every entering pair $(s, t) \in Q^2$ satisfies sharp bounds $\mu \le \min(|Q| - 1, k_u)$ and $h \le \max(k_u, \lfloor k_u / 2 \rfloor \lceil k_u / 2 \rceil)$, and any pair whose cycle-entry states $(s^*, t^*)$ lie on the same cycle of $f_u$ has identically zero slope ($K = 0$). In particular, whenever $k_u \le 2$, $\mu \le 2$ and $h \in \{1, 2\}$, and nonzero drift ($K \neq 0$) forces **both $\mu \le 1$ and $h = 1$** (never $2\ell$).
  2. **Exact RLE1 Collapse for All Alphabet Sizes $q \ge 2$ (Corollary 1.1):** Although the general state-count bound of `weighted-transducer-affine-sampling` allows $\mu \le 3q + 1$ ($769$ at $q = 256$) and $h \le \lfloor (3q+2)/2 \rfloor \lceil (3q+2)/2 \rceil$ ($148{,}225$ at $q = 256$), bzip2 RLE1 collapses universally for every $q \ge 2$ to: unary $u = x^\ell \implies k_u = 5, \mu \le 1, h = 5/\gcd(5, \ell) \in \{1, 5\}, K = 0$; non-unary $u \implies k_u \le 2, \mu \le 2$ (sharp at length-$2$ word $u = ab$ from $(a, 3)$), $h \in \{1, 2\}$, and $K \neq 0 \implies (\mu \le 1, h = 1)$.
  3. **Canonical Relative-Increment Quotient & Minimal Affine Parameters (Theorem 2 & Corollary 2.1):** The exact minimal affine representation $(\tau_{\min}, p_{\min}, K_{\min}, T_{\text{pref}}, C_{\text{cyc}})$ of $D(j)$ on $u^\infty$ is determined in $O(h_{\overline{\mathcal{D}}}\ell)$ time from the orbit in $\overline{\mathcal{D}}(M)$ via KMP primitive cyclic period plus backward transient trimming. State-orbit period $h\ell$ can exceed $p_{\min}$ by $\Theta(|Q|^2)$ (coprime-cycle collapse $h\ell = ab \to p_{\min} = 1$), and $p_{\min}$ can strictly divide primitive $\ell$ (sub-lap collapse). While minimal $|Q|$-state weighted FSTs can collapse to $|\overline{\mathcal{D}}(M)| = 2|Q| - 1$, bzip2 RLE1 exhibits **maximal off-diagonal rigidity** for every $q \ge 2$:
     $$|\overline{\mathcal{D}}(\mathrm{RLE1}_{\text{byte}, q})| = |\overline{\mathcal{D}}(\mathrm{RLE1}_{\text{len}, q})| = (3q + 2)^2 - (3q + 2) + 1 = 9q^2 + 9q + 3,$$
     proved by orthogonal length-$\le 4$ indicator probes separating every distinct off-diagonal pair of pairs.
  4. **Optimal Multi-Stretch Affine Coverings & Space-vs-Lookup Separation (Theorem 3):** For zero-transient period-$\le P$ coverings of any increment chain $\Delta[0 \dots L - 1]$, suffix closure implies that greedy maximum-reach partitioning is **provably optimal** for minimum segment count $S^*_{\le P}(\Delta)$ (minimising Model A predecessor-query key count $S$ in $O(L \cdot P)$ time), whereas greedy is **not** optimal for total storage words $\sum_i (c_{\text{hdr}} + p_i)$: on $\Delta = 0^k 1 0^k$ ($P \ge k + 1$), greedy spends $c_{\text{hdr}} + k + 1$ words on $1$ segment against exact DP's $3(c_{\text{hdr}} + 1)$ words on $3$ segments (exact tie at $k = 2 c_{\text{hdr}} + 2$, strict $\Omega(k)$ savings above). On RLE1's drifting family $7^4(2^4 5^4)^k 1 (2^4 5^4)^k\$$, $S^*_{\le P}$ exhibits a sharp phase transition at $P = 8$: linear growth $\Theta(k)$ for $P \le 5$ versus $O(1)$ collapse to $S^*_{\le 8} = r - 1 = 7$ ($49$ words, invariant in $k$, beating $r - 1 + 2H = \Theta(k)$).
  5. **Entry-Phase Multiplicity vs Eventual-Tail Collapse Across Repeated Crossings (Theorem 4):** Across arbitrary repeated crossings of a periodic text stretch $u^e$ at all phases $\phi \in \{0, \dots, \ell - 1\}$ and entering pairs $(s, t) \in Q^2$, the number of distinct phase-$0$-aligned eventual periodic tail profiles is bounded by $|\overline{\mathcal{D}}(\mathrm{im}(f_u^{\mu_*}))| \le k_u^2 - k_u + 1$; for RLE1 on **any** non-unary period word $u$ and **any** alphabet size $q \ge 2$, all crossings collapse after at most $1$ partial lap plus $2$ full laps onto **at most $3$** eventual tail profiles $\{0, +C, -C\}$ (one nonzero profile up to sign), even as first partial-lap transient profiles vary across $\Theta(\ell \cdot |Q|)$ phase-state combinations.
- **hypotheses:** Deterministic finite-state transition function $\delta : Q \times A \to Q$; additive weights $w : Q \times A \to (G, +)$ (with $(\mathbb{Z}, +)$ for RLE1); unique least endmarker $\$$ for BWT/SA chain constructions; $q = |A| \ge 2$ distinct byte values for RLE1 rigidity (so some $x^* \in A \setminus \{1\}$ exists); word-RAM with $\Theta(\log n)$-bit words for lookup accounting.
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/`)
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/`)
  - `mibz2-routing-spelling` (`lmmx/mibz2@a621a00bc5359c3001d306da8e421c226519dc4b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/`)
  - Foundation record: `library/laws/weighted-transducer-affine-sampling.md@3db3af159eba169653ac0c216ec282725454514d`
- **dependencies:**
  - Executable verification suite: [`library/realisations/wfst_affine_period_collapse_check.py`](../realisations/wfst_affine_period_collapse_check.py)
  - Investigation log and findings: [`research/transducers-and-sequential-functions/wfst-affine-period-collapse-and-cover/README.md`](../../research/transducers-and-sequential-functions/wfst-affine-period-collapse-and-cover/README.md), [`findings.tsv`](../../research/transducers-and-sequential-functions/wfst-affine-period-collapse-and-cover/findings.tsv)

---

## 1. Rank-Bounded Affine-Period Collapse and the Rank-2 Trichotomy

In [`weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (Theorem 1), the pair-orbit affine law on a known periodic stretch $u^\infty$ ($\ell = |u|$) is bounded purely in terms of the total state count $|Q|$: $\mu \le |Q| - 1$ and $h = \mathrm{lcm}(h_s, h_t) \le \max(|Q|, \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil)$. For transducers whose typical words compress the state space onto a small image—such as bzip2 RLE1, where $|Q_{\text{len}}| = 3q + 2 = 770$ at $q = 256$ yet every non-unary word has action rank at most $2$—those $|Q|$-only bounds overestimate $\mu$ and $h$ by orders of magnitude. Replacing $|Q|$ by the one-lap action rank $k_u = |\mathrm{im}(f_u)|$ sharpens both bounds and isolates exactly when nonzero drift $K \neq 0$ can occur.

### Theorem 1 (Rank-Bounded Periodic Collapse, Same-Cycle Cancellation, and Rank-2 Trichotomy)
*Standing: `independently-proved`; checked across 85,892 random triples and tightness witnesses in `check_rank_bounded_collapse_and_trichotomy()`.*

Let $M = (Q, A, \delta, w)$ be a deterministic additive-weight FST and $u \in A^\ell$ ($\ell \ge 1$) a period word with one-lap state map $f_u(s) = \delta(s, u)$ and action rank $k_u = |\mathrm{im}(f_u)|$. For every ordered entering pair $(s, t) \in Q^2$:

1. **Rank-bounded transient and cycle length:**
   $$\mu = \max(\mu_s, \mu_t) \le \min(|Q| - 1,\, k_u), \qquad h = \mathrm{lcm}(h_s, h_t) \le \max\!\left(k_u,\; \left\lfloor \frac{k_u}{2} \right\rfloor \left\lceil \frac{k_u}{2} \right\rceil\right).$$
   Both inequalities are tight for every $k_u \ge 2$ inside arbitrarily larger state spaces $|Q| > k_u$ (witnessed for $\mu = k_u$ at $(|Q|, k_u) = (5, 2), (6, 3), (7, 4), (8, 5)$ and for $h = \lfloor k_u / 2 \rfloor \lceil k_u / 2 \rceil$ at $(|Q|, k_u) = (7, 5), (9, 7), (12, 10)$).
2. **Same-cycle zero-slope law:** Let $(s^*, t^*) = (f_u^\mu(s), f_u^\mu(t))$. If $s^*$ and $t^*$ lie on the same periodic cycle of $f_u$, then $h_s = h_t$, $W_s = W_t$, and the affine cycle drift vanishes identically: $K = 0$.
3. **Rank-2 trichotomy:** If $k_u \le 2$, then $\mu \le 2$, $h \in \{1, 2\}$, and the restriction $f_u|_{\mathrm{im}(f_u)}$ falls into exactly one of three regimes:
   - *Synchronising ($|\mathrm{im}(f_u^2)| = 1$):* $\mu \le 2$, $h = 1$, and $K = 0$.
   - *Swapping ($f_u|_{\mathrm{im}(f_u)}$ is a $2$-cycle):* $\mu \le 1$, $h = 2$, and $K = 0$.
   - *Fixed-point / drifting ($f_u|_{\mathrm{im}(f_u)} = \mathrm{id}$ on $\{q_0, q_1\}$):* $\mu \le 1$, $h = 1$, and $K = \pm(w_u(q_1) - w_u(q_0))$.

   In particular, **whenever $k_u \le 2$ and $K \neq 0$, we necessarily have both $\mu \le 1$ and $h = 1$** (the affine period divides $\ell$, never $2\ell$).

*Proof.*
For (1), after a single lap every state $x \in Q$ lands in $I = \mathrm{im}(f_u)$ of cardinality $k_u$. Restricted to the finite set $I$, the orbit of $f_u(x)$ visits at most $k_u$ distinct elements before repeating, with a cycle of length $h_x \ge 1$ and preperiod inside $I$ at most $k_u - h_x \le k_u - 1$. Adding the initial step $x \mapsto f_u(x)$ gives $\mu_x \le 1 + (k_u - 1) = k_u$ (and $\mu_x \le |Q| - 1$ unconditionally). Every cycle of $f_u$ lies inside $I$, so if $s^*$ and $t^*$ lie in the same cycle then $h = h_s \le k_u$; if they lie in disjoint cycles inside $I$ then $h_s + h_t \le k_u$, whence $h = \mathrm{lcm}(h_s, h_t) \le h_s h_t \le \lfloor k_u / 2 \rfloor \lceil k_u / 2 \rceil$. Tightness for $\mu = k_u$ is given on $Q = \{0, \dots, k_u + 2\}$ by $f(i) = \min(i + 1, k_u)$ for $i \le k_u$ and $f(i) = 1$ for $i > k_u$ (so $\mathrm{im}(f) = \{1, \dots, k_u\}$ and $\mu_0 = k_u$); tightness for $h$ places disjoint cycles of coprime lengths $a, b$ ($a + b = k_u$) inside $I$ and maps remaining states into them.
For (2), if $s^*$ and $t^*$ lie on the same cycle $C$ of $f_u$, then $h_s = h_t = |C|$ and $W_s = \sum_{x \in C} w_u(x) = W_t$, so $K = W_t - W_s = 0$.
For (3), let $I = \mathrm{im}(f_u)$ with $|I| \le 2$. If $|I| = 1$, then $f_u$ is constant, so $\mu \le 1$, $h = 1$, and $K = 0$. If $I = \{q_0, q_1\}$, the self-map $f_u|_I$ is either constant (giving $\mu_x \le 1$ on $I$, hence $\mu \le 2$ on $Q$, $h = 1$, and $K = 0$), the $2$-cycle $q_0 \leftrightarrow q_1$ (every $x \in Q$ enters the $2$-cycle in $\le 1$ lap, so $\mu \le 1$, $h = 2$, and $K = 0$ by (2)), or the identity on $I$ (every $x \in Q$ lands on a fixed point in $\le 1$ lap, so $\mu \le 1$, $h = 1$, and $K \in \{0, \pm(w_u(q_1) - w_u(q_0))\}$). $\square$

### Corollary 1.1 (Exact RLE1 Periodic Collapse Across All Alphabet Sizes $q \ge 2$)
*Standing: `independently-proved`; exhaustively checked on all 4,094 binary words ($L \le 11$), all 3,279 ternary words ($L \le 7$), 1,461 random words for $q \in \{4, 8, 16\}$, and 20 run-heavy words at $q = 256$ in `check_rle1_exact_period_collapse()`.*

Let $M = \mathrm{RLE1}_{\text{len}, q}$ ($|Q_{\text{len}}| = 3q + 2$) over any alphabet $A$ of size $q \ge 2$. Then for every nonempty word $u \in A^\ell$:

1. **Unary words ($u = x^\ell$):** $k_u = 5$, $\mu \le 1$, $h = 5 / \gcd(5, \ell) \in \{1, 5\}$, and $K = 0$ for every entering pair.
2. **Non-unary words ($|\mathrm{alph}(u)| \ge 2$):** $k_u \le 2$, $\mu \le 2$, $h \in \{1, 2\}$, and **$K \neq 0 \implies (\mu \le 1 \text{ and } h = 1)$**.
3. **Sharpness (all four regimes witnessed already at $q = 2$, $A = \{2, 5\}$):**
   - *Drifting ($\mu = 1$ sharp, $h = 1$, $K \neq 0$):* $u = 2^4 5^4$ ($\ell = 8$), entering `("IDLE", "PENDING")` has $\mu = 1$ (`IDLE` $\mapsto (5, 3) \mapsto (5, 3)$), $h = 1$, $K = -3$; entering `((5, 3), "PENDING")` has $\mu = 0, h = 1, K = -3$.
   - *Binary swapping ($\mu = 0$, $h = 2$, $K = 0$):* $u = 2^4 5^5$ ($\ell = 9$) swaps `IDLE` $\leftrightarrow$ `PENDING` directly ($h = 2, K = 0$).
   - *Synchronising ($\mu = 2$ sharp, $h = 1$, $K = 0$):* $u = (2, 5)$ ($\ell = 2$) from $(2, 3)$ follows $(2, 3) \xrightarrow{2,5} \mathrm{IDLE} \xrightarrow{2,5} (5, 1) \xrightarrow{2,5} (5, 1)$, attaining $\mu = 2$.
   - *Unary ($h = 5$, $\mu = 1$, $K = 0$):* $u = (5,)$ ($\ell = 1$) from `("IDLE", (2, 1))` attains $\mu = 1, h = 5, K = 0$.

*Proof.*
If $u = x^\ell$ is unary, after the first byte $x$ every state in $Q_{\text{len}}$ enters the $5$-cycle $C_5(x) = \{\mathrm{IDLE}, (x, 1), (x, 2), (x, 3), \mathrm{PENDING}\}$ (specifically, $\mathrm{PENDING} \mapsto \mathrm{IDLE}$, $(x, k) \mapsto (x, k+1)$ or $\mathrm{PENDING}$, and every other state maps to $(x, 1)$). Because $f_x$ permutes $C_5(x)$ as a single $5$-cycle, $f_{x^\ell}$ acts on $C_5(x)$ as a permutation whose cycles all have length $5 / \gcd(5, \ell) \in \{1, 5\}$ and equal total weight $\ell \cdot (4 + x) / \gcd(5, \ell)$, giving $k_u = 5$, $\mu \le 1$, and $K = 0$.
If $u$ is non-unary, let $a \neq b$ be the last letter transition in $u$, so $u = v a b^r$ with $r \ge 1$. Immediately before reading $b^r$, every state after reading $va$ is either $\mathrm{PENDING}$ or non-$\mathrm{PENDING}$ with previous letter $\neq b$ (namely $\mathrm{IDLE}$ or $(a, j)$ for $1 \le j \le 3$). On the first $b$, $\mathrm{PENDING}$ transitions to $\mathrm{IDLE}$, while **every** non-$\mathrm{PENDING}$ state transitions to $(b, 1)$. Thus $|\mathrm{im}(f_{vab})| \le 2$, and applying the deterministic suffix $b^{r-1}$ cannot increase cardinality, so $k_u = |\mathrm{im}(f_u)| \le 2$. Applying Theorem 1(3) yields $\mu \le 2$, $h \in \{1, 2\}$, and $K \neq 0 \implies (\mu \le 1, h = 1)$. $\square$

---

## 2. Canonical Relative-Increment Moore Quotient and Exact Minimal Affine Parameters

Theorem 1 bounds the period of the **state-pair orbit** $(f_u^r(s), f_u^r(t))$, giving period $h\ell$ and transient $\mu\ell$. However, the reader at a cut only observes the **relative offset** $D(j) = D(0) + \sum_{i=0}^{j-1} \Delta(i)$, so the true minimal affine period $p_{\min}$ and transient $\tau_{\min}$ depend solely on the relative-increment stream $\Delta(j)$, not on unobservable state distinctions.

### Theorem 2 (Exact Minimal Affine Parameters via $\overline{\mathcal{D}}(M)$ and State-vs-Increment Separation)
*Standing: `independently-proved`; checked across 3,750 random triples and explicit separation families in `check_moore_quotient_and_minimal_period()`.*

Let $\mathcal{D}(M) = (Q \times Q, A, \delta_\times, \kappa)$ be the relative-increment machine of $M$ and $\overline{\mathcal{D}}(M) = (Q \times Q) / \!\approx_\Delta$ its canonical Myhill–Nerode quotient, where $(s, t) \approx_\Delta (s', t')$ iff $\kappa(\delta_\times((s, t), v), a) = \kappa(\delta_\times((s', t'), v), a)$ for all $v \in A^*, a \in A$. For any period word $u \in A^\ell$ and entering pair $(s, t)$:

1. **Characterization:** $D(j)$ satisfies an exact affine law $D(j) = D(\tau) + \lfloor (j - \tau)/p \rfloor K + C[(j - \tau) \bmod p]$ for all $j \ge \tau$ if and only if $\Delta(j + p) = \Delta(j)$ for all $j \ge \tau$ (in which case $K = \sum_{v=0}^{p-1} \Delta(\tau + v)$ and $C[v] = \sum_{i=0}^{v-1} \Delta(\tau + i)$ are uniquely forced).
2. **Exact linear-time extraction from $\overline{\mathcal{D}}(M)$:** Let $\mu_{\overline{\mathcal{D}}} \le \mu$ and $h_{\overline{\mathcal{D}}} \mid h$ be the preperiod and cycle length of the class $[(s, t)]_{\approx_\Delta}$ under the $u$-action on $\overline{\mathcal{D}}(M)$, and let $B = \Delta[\mu_{\overline{\mathcal{D}}}\ell \dots (\mu_{\overline{\mathcal{D}}} + h_{\overline{\mathcal{D}}})\ell - 1]$ be the resulting cyclic increment block of length $m = h_{\overline{\mathcal{D}}}\ell$. Then:
   - The **exact minimal affine period** $p_{\min}$ is the primitive cyclic period of $B$ (computable in $O(m)$ time via the KMP border length $b = \pi[m - 1]$: $p_{\min} = m - b$ if $(m - b) \mid m$, else $m$), satisfying $p_{\min} \mid h_{\overline{\mathcal{D}}}\ell \mid h\ell$.
   - The **exact minimal transient** $\tau_{\min} \le \mu_{\overline{\mathcal{D}}}\ell$ is the smallest $\tau \ge 0$ such that $\Delta[j] = \Delta[j + p_{\min}]$ for all $\tau \le j < \mu_{\overline{\mathcal{D}}}\ell$, computed in $O(\mu_{\overline{\mathcal{D}}}\ell)$ time by scanning backwards from $\mu_{\overline{\mathcal{D}}}\ell$.
3. **Strict separations between state-orbit and minimal affine parameters:**
   - *Coprime-cycle collapse ($\Theta(|Q|^2) \to 1$):* For coprime $a, b \ge 2$, the $|Q| = a + b + 2$ single-letter transducer with disjoint cycles of lengths $a$ (weight $1$) and $b$ (weight $3$) plus entry tails has $\mu = 1$ and $h\ell = ab$ (checked for $(a, b) = (2, 3), (3, 4), (3, 7), (4, 9)$ giving $h\ell = 6, 12, 21, 36$), yet $|\overline{\mathcal{D}}(M)| = 3$, $\tau_{\min} = 0$, and $p_{\min} = 1$.
   - *Sub-lap collapse on primitive period words:* For a primitive word $u = 0102$ ($\ell = 4$) on the $2$-state FST with relative weights $(1, 3, 3)$, $p_{\min} = 2 < \ell$ strictly divides $\ell$.
   - *RLE1 strict transient collapse:* On $u = 2^4 5^4$ ($\ell = 8$) from `("IDLE", "PENDING")`, the state-pair and quotient preperiods are both $\mu = \mu_{\overline{\mathcal{D}}} = 1$ ($\mu\ell = 8$), yet $\tau_{\min} = 0$ because `IDLE` and $(5, 3)$ emit identical relative increments on $2^4 5^4$.
   - *Quotient-size lower extreme:* For any $n \ge 2$, the minimal $n$-state FST on $Q = \{0, \dots, n - 1\}$ with $\delta(i, 0) = i$ and $w(i, 0) = i$ collapses linearly to $|\overline{\mathcal{D}}(M)| = 2n - 1$ (since $(i, j) \approx_\Delta (i', j') \iff j - i = j' - i'$).

*Proof.*
For (1), telescoping $D(j + p) - D(j) = \sum_{i=0}^{p-1} \Delta(j + i)$ shows that $D(j + p) - D(j) = K$ for all $j \ge \tau$ iff $(D(j + 1 + p) - D(j + 1)) - (D(j + p) - D(j)) = \Delta(j + p) - \Delta(j) = 0$ for all $j \ge \tau$.
For (2), after $\mu_{\overline{\mathcal{D}}}$ laps the quotient state enters a cycle of length $h_{\overline{\mathcal{D}}}$, so $\Delta$ is periodic with period $m = h_{\overline{\mathcal{D}}}\ell$ from index $\mu_{\overline{\mathcal{D}}}\ell$ onward. Since every eventual period $p$ of an eventually $m$-periodic sequence has $\gcd(p, m)$ also an eventual period, the least eventual period $p_{\min}$ divides $m$ and equals the smallest divisor $p \mid m$ such that $B$ is a $(m/p)$-fold repetition of $B[0..p-1]$—which is precisely the KMP primitive period formula. Given $p_{\min}$, the set of indices $j \ge 0$ where $\Delta[j] = \Delta[j + p_{\min}]$ holds for all $j \ge \tau$ is an upward-closed suffix, so scanning backwards from $\mu_{\overline{\mathcal{D}}}\ell$ stops at the exact minimum $\tau_{\min}$.
For (3), the witnesses are verified directly by evaluation. $\square$

### Corollary 2.1 (Maximal Off-Diagonal Quotient Rigidity of bzip2 RLE1)
*Standing: `independently-proved`; exact partition refinement verified for $q = 2, 3, 4, 5, 6$ and constructive length-$\le 4$ probes verified across all 31,541 off-diagonal pair-pairs for $q = 2, 3, 4$ in `check_moore_quotient_and_minimal_period()`.*

For **every** byte alphabet $A \subseteq \{0, \dots, 255\}$ of cardinality $q = |A| \ge 2$ (including zero-containing and unit-containing alphabets such as $\{0, 1\}$ and $\{1, 2\}$), both the minimal length-state ($3q + 2$ states) and eager byte-state ($4q + 1$ states) RLE1 transducers have the exact same canonical relative-increment Moore quotient of cardinality
$$|\overline{\mathcal{D}}(\mathrm{RLE1}_{\text{byte}, q})| = |\overline{\mathcal{D}}(\mathrm{RLE1}_{\text{len}, q})| = (3q + 2)^2 - (3q + 2) + 1 = 9q^2 + 9q + 3.$$
Specifically:
1. All diagonal pairs $(s, s)$ collapse to a single zero sink class $\mathbf{0}$ (and in $\mathrm{RLE1}_{\text{byte}, q}$, all $q$ states $(c, 4)$ first identify into `PENDING`).
2. **No two distinct off-diagonal pairs** $(s, t) \neq (s', t')$ in $Q_{\text{len}}^2 \setminus \mathrm{diag}$ are equivalent under $\approx_\Delta$; every pair of distinct off-diagonal pairs is separated by a word of length **at most $4$**.

*Proof (Orthogonal Indicator Probes).*
First, in $\mathrm{RLE1}_{\text{byte}, q}$, every state $(c, 4)$ ($c \in A$) emits weight $a$ and transitions to `IDLE` on every input byte $a \in A$, so all $q$ states $(c, 4)$ are weight-equivalent and merge into `PENDING` in $\overline{\mathcal{D}}$, yielding the identical quotient to $\mathrm{RLE1}_{\text{len}, q}$.
In $Q_{\text{len}} = \{\mathrm{IDLE}, \mathrm{PENDING}\} \cup \{(c, k) : c \in A,\, k \in \{1, 2, 3\}\}$, since $|A| = q \ge 2$, fix any byte $x^* \in A \setminus \{1\}$ (so $x^* - 1 \neq 0$). For every non-`IDLE` state $y \in Q_{\text{len}} \setminus \{\mathrm{IDLE}\}$, define the probe word $\pi(y)$ of length at most $4$:
$$\pi(\mathrm{PENDING}) = x^*, \qquad \pi((c, k)) = c^{4 - k} x^* \quad (c \in A,\; k \in \{1, 2, 3\}).$$
Evaluate the final step weight $w(\delta(s, \text{prefix}), x^*)$ on the last symbol $x^*$ of $\pi(y)$:
- For $\pi(\mathrm{PENDING}) = x^*$: state $s$ emits $x^*$ iff $s = \mathrm{PENDING}$, and emits $1$ for every other $s \in Q_{\text{len}}$.
- For $\pi((c, k)) = c^{4-k} x^*$ ($1 \le 4 - k \le 3$): after reading $c^{4-k}$, state $s$ reaches `PENDING` **if and only if** $s = (c, k)$ (since `IDLE` and $(d, j)$ with $d \neq c$ reach $(c, 4-k)$ with $4 - k \le 3$; `PENDING` goes to `IDLE` on the first $c$ and reaches $(c, 3-k)$ or `IDLE`; and $(c, j)$ with $j > k$ hits `PENDING` strictly before the $(4-k)$-th $c$ and resets to `IDLE`, so at step $4 - k$ its streak is at most $j - k - 1 < 4$!). Hence the final symbol $x^*$ of $\pi((c, k))$ emits $x^*$ iff $s = (c, k)$, and emits $1$ for every other $s \in Q_{\text{len}}$.

Thus the $3q + 1$ probes $\{\pi(y) : y \in Q_{\text{len}} \setminus \{\mathrm{IDLE}\}\}$ are **exact orthogonal indicator probes** for $Q_{\text{len}} \setminus \{\mathrm{IDLE}\}$. For any off-diagonal pair $(s, t)$ ($s \neq t$), the final relative increment on $\pi(y)$ is:
$$\Delta_{\text{final}}((s, t), \pi(y)) = \begin{cases} +(x^* - 1), & \text{if } t = y, \\ -(x^* - 1), & \text{if } s = y, \\ 0, & \text{if } y \notin \{s, t\}, \end{cases}$$
because $s \neq t$ prevents cancellation! Hence the map sending $(s, t)$ to its responses on $\{\pi(y)\}$ uniquely recovers both $s$ and $t$ (with $s = \mathrm{IDLE}$ iff no probe outputs $-(x^* - 1)$, and $t = \mathrm{IDLE}$ iff no probe outputs $+(x^* - 1)$). Therefore all $(3q + 2)(3q + 1)$ off-diagonal pairs lie in pairwise distinct classes of $\overline{\mathcal{D}}(\mathrm{RLE1}_q)$, and every off-diagonal pair has at least one nonzero probe response, separating it from the single diagonal zero class $\mathbf{0}$. Total classes: $(3q + 2)(3q + 1) + 1 = 9q^2 + 9q + 3$. $\square$

*(Remark: Under sign symmetry $(s, t) \leftrightarrow (t, s)$, the unordered quotient has $\binom{3q+2}{2} + 1 = \frac{1}{2}(9q^2 + 9q + 4)$ classes. Notice also why $q \ge 2$ is sharp: over the $1$-letter alphabet $A = \{1\}$, every transition emits weight $1$ and the entire quotient collapses to $1$ class.)*

---

## 3. Optimal Bounded-Period Multi-Stretch Coverings and the Space-vs-Lookup Tradeoff

Along a forward LF-adjacency chain crossing multiple stretches, [`weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (Theorem 2, Corollary 2.1) constructs segments by cutting at **text-order interval boundaries** (giving $S \le r + M - 2$, and $r - 1 + 2H$ for RLE1), and charges Model A lookup cost $T_{\text{pred}}(S, n) + O(1)$ over the $S$ segment starts. We now determine the **exact minimum** number of affine records $S^*_{\le P}$ and **exact minimum word storage** $\mathrm{OPT}_{\text{words}}$ achievable directly on the chain's increment sequence $\Delta[0 \dots L - 1]$ for a period ceiling $P$, and separate the two objectives.

### Theorem 3 (Greedy Optimality for Minimum Segment Count vs Exact DP for Minimum Word Storage)
*Standing: `independently-proved`; checked across 1,500 random/periodic sequences, exact DP separation witnesses, and RLE1 BWT chains in `check_optimal_affine_cover_and_tradeoffs()`.*

Fix a period ceiling $P \ge 1$ and let $\Delta[0 \dots L - 1] \in G^L$ be the relative-increment sequence along a forward chain. Call an interval $[a, b)$ ($0 \le a < b \le L$) **valid of period $p \le P$** if $\Delta[t + p] = \Delta[t]$ for all $a \le t < b - p$ (zero-transient affine segment with table size $p_{\text{eff}} = \min(p, b - a)$).

1. **Exact greedy optimality for minimum segment count $S^*_{\le P}(\Delta)$:** The greedy algorithm that from current position $a$ picks the maximum reachable endpoint
   $$e^*(a) = \max_{1 \le p \le \min(P, L - a)} \max\big\{b \le L : \Delta[t + p] = \Delta[t]\;\forall\, a \le t < b - p\big\}$$
   produces a valid covering of **exact minimum segment count** $S^*_{\le P}(\Delta)$ in $O(L \cdot P)$ time (minimising the Model A predecessor key count $S$ over all zero-transient period-$\le P$ covers).
2. **Non-optimality of greedy for total word storage (space-vs-lookup separation):** Charging $c_{\text{hdr}} + p_i$ words per segment of period $p_i$ (header + within-period correction table $C[0..p_i - 1]$), greedy is **not** optimal for $\mathrm{OPT}_{\text{words}}(\Delta; P, c_{\text{hdr}})$:
   - On $\Delta_k = 0^k 1 0^k$ with $P \ge k + 1$: greedy uses $1$ segment of period $p = k + 1$ costing $c_{\text{hdr}} + k + 1$ words, whereas splitting into $3$ period-$1$ segments ($0^k$, $1$, $0^k$) costs $3(c_{\text{hdr}} + 1)$ words. They tie at the exact threshold $k = 2 c_{\text{hdr}} + 2$, and for all $k > 2 c_{\text{hdr}} + 2$, exact DAG shortest-path DP saves $k - 2 c_{\text{hdr}} - 2 = \Omega(k)$ words (verified for $c_{\text{hdr}} = 4$: tie $15 = 15$ at $k = 10$; DP $15$ vs greedy $17, 25, 45$ at $k = 12, 20, 40$), trading $+2$ predecessor keys for arbitrarily smaller table space.
3. **Worked RLE1 phase transition and multi-bridge comparison (exact Model A reconstruction verified on every SA pair):**
   - *Drifting family* $T_k = 7^4 (2^4 5^4)^k \, 1 \, (2^4 5^4)^k \$$ (with $\$ < 1 < 2 < 5 < 7$, so the two copies of $(2^4 5^4)^k$ form one unbroken $8k$-byte drifting chain):

     | $k$ | $r$ | $H$ | One-sided $r - 1 + 2H$ | $S^*_{\le 1}$ | $S^*_{\le 5}$ | $S^*_{\le 8}$ | Words at $P = 8$ |
     |---:|---:|---:|---:|---:|---:|---:|---:|
     | $4$ | $8$ | $17$ | $41$ | $35$ | $15$ | $7$ ($= r - 1$) | $49$ |
     | $8$ | $8$ | $33$ | $73$ | $67$ | $26$ | $7$ ($= r - 1$) | $49$ |
     | $16$ | $8$ | $65$ | $137$ | $131$ | $47$ | $7$ ($= r - 1$) | $49$ |

     For $P \le 5$ (even covering every unary block of RLE1), $S^*_{\le P}$ grows linearly as $\Theta(k)$; at $P = 8 = |2^4 5^4|$, $S^*_{\le 8}$ undergoes a sharp phase transition, collapsing to the bare chain count $r - 1 = 7$ ($49$ words, invariant in $k$) and beating $r - 1 + 2H$ by an unbounded factor $\Theta(k)$.
   - *Multi-bridge keep/swap/merge chain* ($7^4 u^6 6^5 u^6 6^4 u^6 6 u^6 \, 1 \, u^6 6^5 u^6 6^4 u^6 6 u^6 \$$, $u = 2^4 5^4$): $r = 15$, $H = 101$, $\rho = 113$, $r - 1 + 2H = 216$, $r + \rho = 128$; at $P = 8$, greedy uses **$21$ segments** ($166$ words) while minimum-word DP uses **$21$ segments and $145$ words** (strict $21$-word saving even at equal segment count), with every adjacent SA pair recovered exactly via Model A predecessor search + divmod.

*Proof.*
For (1), observe that validity is **suffix-closed**: if $[a, b)$ is valid of period $p \le P$ and $a \le a' < b$, then for every $t$ with $a' \le t < b - p$ we have $a \le t < b - p$ and hence $\Delta[t + p] = \Delta[t]$, so $[a', b)$ is still valid of period $p \le P$. Now proceed by induction on $S^*_{\le P}(\Delta)$. Let $[0, e_1), [e_1, e_2), \dots, [e_{m-1}, L)$ be any optimal cover of $\Delta$, and let $e_1^* = e^*(0)$ be the greedy choice. By maximality, $e_1 \le e_1^*$. If $e_1^* = L$, then $m \ge 1$ and greedy uses $1$ segment. Otherwise, let $j \ge 1$ be the largest index with $e_j \le e_1^*$ (so $e_{j+1} > e_1^*$). Replacing the first $j$ segments by $[0, e_1^*)$ and shrinking $[e_j, e_{j+1})$ to $[e_1^*, e_{j+1})$ yields a valid cover by suffix closure with $m - j + 1 \le m$ segments whose first segment is $[0, e_1^*)$. Applying the induction hypothesis to $\Delta[e_1^* \dots L - 1]$ shows greedy achieves $m = S^*_{\le P}(\Delta)$.
For (2), on $\Delta_k = 0^k 1 0^k$, period $p = k + 1$ satisfies $\Delta_k[t + k + 1] = 0 = \Delta_k[t]$ for all $0 \le t < k$, so $e^*(0) = 2k + 1$ with smallest attaining period $k + 1$, giving greedy cost $c_{\text{hdr}} + k + 1$. The $3$-segment cover $[0, k), [k, k+1), [k+1, 2k+1)$ uses $p = 1$ on each segment for total cost $3(c_{\text{hdr}} + 1)$. Comparing $c_{\text{hdr}} + k + 1$ against $3c_{\text{hdr}} + 3$ gives exact equality at $k = 2c_{\text{hdr}} + 2$ and strict advantage for all $k > 2c_{\text{hdr}} + 2$. $\square$

---

## 4. Entry-Phase Multiplicity vs Eventual-Tail Collapse Across Repeated Crossings

When the same periodic text stretch $I$ with period word $u \in A^\ell$ is crossed repeatedly by $c$ forward-chain segments (at potentially distinct entry phases $\phi_i \in \{0, \dots, \ell - 1\}$ and entering state pairs $(s_i, t_i) \in Q^2$), [`weighted-transducer-affine-sampling.md`](weighted-transducer-affine-sampling.md) (Obstruction 3) showed that Garden-of-Eden entry phases can prevent sharing a single phase-$0$ table inside the **first partial lap** $u[\phi_i \dots \ell - 1]$. Theorem 4 separates that first-lap multiplicity sharply from the **eventual periodic tail** after lap alignment.

### Theorem 4 (Eventual-Tail Profile Collapse Across Arbitrary Entry Phases and Crossings)
*Standing: `independently-proved`; checked across all entry phases and entering pairs on five RLE1 period classes plus a multi-crossing RLE1 text in `check_entry_phase_multiplicity_and_tail_collapse()`.*

Let $M = (Q, A, \delta, w)$ be a deterministic additive-weight FST and $u \in A^\ell$ a period word with action rank $k_u = |\mathrm{im}(f_u)|$ and maximal preperiod $\mu_* = \max_{x \in Q} \mu_x \le \min(|Q| - 1, k_u)$. Suppose a periodic stretch $u^e$ is crossed by arbitrary chain segments entering at arbitrary phases $\phi \in \{0, \dots, \ell - 1\}$ and arbitrary entering state pairs $(s, t) \in Q^2$.

1. **General eventual-tail bound:** Once a crossing passes its initial partial lap $u[\phi \dots \ell - 1]$ (aligning to phase $0$ of $u$) and at most $\mu_*$ full laps of $u$, its phase-$0$-aligned periodic increment tail belongs to a set of at most
   $$|\overline{\mathcal{D}}(M)|_{\mathrm{im}(f_u^{\mu_*})} \le k_u^2 - k_u + 1$$
   distinct eventual tail profiles—**independent of $\ell$, independent of the number of crossings $c$, and independent of how many distinct Garden-of-Eden entry phases occur**.
2. **RLE1 3-profile collapse (all $q \ge 2$):** For bzip2 RLE1 on **any** non-unary period word $u \in A^\ell$ and **any** alphabet size $q \ge 2$, $|\mathrm{im}(f_u)| \le 2$, so across ALL $(3q + 2)^2$ entering pairs and ALL $\ell$ entry phases $\phi$, the phase-$0$-aligned eventual periodic tail profiles collapse to **at most $3$** profiles:
   $$\{0,\; +C_u,\; -C_u\}$$
   (and at most $1$ profile $\{0\}$ when $u$ is synchronising). For swapping words ($h = 2$), $+C_u$ and $-C_u$ are $1$-lap phase shifts of a single $2\ell$-byte table.
3. **Sharp partial-lap contrast:** On $q = 2$ ($A = \{2, 5\}$) and $q = 3$ ($A = \{2, 5, 9\}$), the same non-unary words generate $106$ to $189$ distinct `(phi, first_partial_lap_increments)` pairs while their eventual periodic tails collapse to exactly $3$ (or $1$ for synchronising $u = 2, 5, 2, 2, 5$). Hence entry-phase multiplicity is strictly a **first-lap / transient** phenomenon; sharing eventual periodic tail tables across repeated crossings of a non-unary RLE1 stretch requires at most **one** nonzero tail table per stretch (with a sign bit $\pm 1$ and $O(1)$ per-crossing anchor/transient metadata).

*Proof.*
For (1), after reading $u[\phi \dots \ell - 1]$ (reaching phase $0$ of $u$) followed by $u^{\mu_*}$, both coordinates of the pair $(s, t)$ land in $R = \mathrm{im}(f_u^{\mu_*}) \subseteq \mathrm{im}(f_u)$, which has cardinality $|R| \le k_u$. All diagonal pairs $(x, x) \in R^2$ emit the identically zero increment stream, and there are at most $|R|(|R| - 1)$ ordered off-diagonal pairs in $R^2$, giving at most $|R|(|R| - 1) + 1 \le k_u^2 - k_u + 1$ distinct phase-$0$-aligned eventual tail profiles.
For (2), by Corollary 1.1 every non-unary word $u$ in RLE1 has $k_u \le 2$, so $|R| \le 2$. Writing $R \subseteq \{q_0, q_1\}$, the only ordered pairs in $R^2$ are the diagonal pairs (yielding $0$), $(q_0, q_1)$ (yielding $+C_u$), and $(q_1, q_0)$ (yielding $-C_u$ by antisymmetry $\kappa((t, s), a) = -\kappa((s, t), a)$), giving at most $3$ eventual profiles $\{0, +C_u, -C_u\}$ regardless of $q$, $\ell$, or crossing count. $\square$

---

## 5. Integrated Lookup-Cost and Parameter Summary (Extending `weighted-transducer-affine-sampling`)

| Parameter / Cost Component | General $|Q|$-Bound (`weighted-transducer-affine-sampling`) | Sharpened Rank / Quotient Law (This Record) | Worked bzip2 RLE1 ($q \ge 2$, e.g. $q = 256$) |
|---|---|---|---|
| Transient laps $\mu$ on $u^\infty$ | $\le |Q| - 1$ ($769$ at $q = 256$) | $\le \min(|Q| - 1, k_u)$; $K \neq 0 \land k_u \le 2 \implies \mu \le 1$ (Thm 1) | $\le 2$ (sharp at $u = ab$); $\le 1$ whenever $K \neq 0$ or unary (Cor 1.1) |
| Pair cycle laps $h$ on $u^\infty$ | $\le \max(|Q|, \lfloor |Q|/2 \rfloor \lceil |Q|/2 \rceil)$ ($148{,}225$) | $\le \max(k_u, \lfloor k_u/2 \rfloor \lceil k_u/2 \rceil)$; same-cycle $\implies K = 0$ (Thm 1) | $h \in \{1, 2, 5\}$; $K \neq 0 \implies h = 1$ strictly (Cor 1.1) |
| Minimal affine period $p_{\min}$ & transient $\tau_{\min}$ | State-orbit $h\ell, \mu\ell$ | Extracted in $O(h_{\overline{\mathcal{D}}}\ell)$ via $\overline{\mathcal{D}}(M)$ + KMP + backward trim; can drop $\Theta(|Q|^2) \to 1$ or $p_{\min} < \ell$ (Thm 2) | $u = 2^4 5^4$ from `("IDLE", "PENDING")`: $\mu\ell = 8 \to \tau_{\min} = 0$, $p_{\min} = 8$ |
| Canonical pair quotient $|\overline{\mathcal{D}}(M)|$ | Up to $|Q|^2$ | Ranges from $2|Q| - 1$ (linear collapse) to $|Q|^2 - |Q| + 1$ (off-diagonal rigid) (Thm 2) | Exact $9q^2 + 9q + 3$ (length-$\le 4$ orthogonal probes; Cor 2.1) |
| Multi-stretch covering $S^*_{\le P}$ vs words | Text-partition $S \le r + M - 2$ (RLE1: $r - 1 + 2H$) | Greedy exact for $S^*_{\le P}$ (minimising Model A predecessor keys); DP strictly beats greedy on words for $k > 2 c_{\text{hdr}} + 2$ (Thm 3) | $7^4(2^4 5^4)^k 1 (2^4 5^4)^k$: $S^*_{\le 5} = \Theta(k)$ vs $S^*_{\le 8} = r - 1 = 7$ ($49$ words, invariant in $k$) |
| Repeated-crossing tail profiles on $u^e$ | Count distinct Garden-of-Eden phases in first lap | Eventual phase-$0$ tails $\le k_u^2 - k_u + 1$ independent of crossings/phases (Thm 4) | At most $3$ eventual profiles $\{0, +C_u, -C_u\}$ on any non-unary $u$ (1 nonzero up to sign) |
