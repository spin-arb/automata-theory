# Sparse Writer-Mark Sufficiency Laws, Minimal Obstructions, and RLE1 Output-vs-Exit Separation

- **id:** `wheeler-prefix-acq-and-mark-sync-laws`
- **kind:** `law`
- **notation:** As in `library/constructions/wheeler-prefix-acq-and-mark-sync/README.md`: primitive cyclic word $T \in \Sigma^n$, copy length $L \in \{1, \dots, n\}$, cyclic length-$L$ prefix classes $\Pi_L$ with earliest physical position $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y]$, active classes $\mathcal{A}_L$ and passive classes $\mathcal{P}_L$, sparse writer-mark set $M \subseteq \{0, \dots, n-1\}$, and canonical bzip2 RLE1 entry states $s(i)$, effective entry tags $\tau_w(s(i))$, decoded outputs $\mathrm{dec}(i, L)$, and decoded buffer offsets $\mathrm{out\_pos}(i)$.
- **standing:** Laws 1–2 and Obstructions 1–5 are **proved** below and **checked exhaustively** (including an independent second-reader audit: 123,312 mark-subset IFF checks, 61,324 primitive cyclic $(T, L)$ instances, all state pairs over $Q_{\mathrm{RLE1}}$ for $\sigma = 3, L \le 5$, canonical and arbitrary valid RLE1 streams) in `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/verify_wheeler_prefix_acq.py` (exact output pinned in `report.txt`).
- **statement:** Exact necessary and sufficient coverage criteria for an arbitrary sparse writer-mark set $M \subseteq [0, n)$ to supply an earlier usable encoded source via Wheeler length-$L$ prefix classes (both overlap and ordinary modes); minimal failure witnesses for (1) BWT run-end SA positions (even inside an active class), (2) grammar-boundary marks (contrasted with cross-boundary recovery by $\mu_L$), (3) periodic stride-$B$ writer marks (sharp synchronization threshold $L + B - 1$), and (4) passive copy-landings with strict $\mu$-jumps; and exact RLE1 partial-order separations between whole decoded copy (`dec`), streaming continuation (`dec` + `exit`), per-step / interior encoded cuts (`emit`), effective entry tag (`tau_w`), and overlap progress/period shift.
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$ anchored at primary seam $0$; valid linear destinations $p \in \{0, \dots, n - L\}$; valid RLE1 streams (with all separation witnesses inside canonical bzip2 RLE1 streams) for Law 2 and Obstruction 5.
- **sources:**
  - `appendens/exp` commit `c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md` (`#post-9`).
  - `lmmx/mibz2` commit `3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8`, `docs/journal/2026-12-08-exchange/2225-{chatgpt,claude}.md`.
  - `lmmx/mibz2` commit `e0ceb4319f23228431597297a40980c9823fc508`, `docs/journal/2026-12-08-exchange/0029-{chatgpt,claude}.md`.
  - `mibz2-rle1-pilot` (`a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`).
- **dependencies:** Companion to `library/constructions/wheeler-prefix-acq-and-mark-sync/README.md` and `research/automata-foundations/wheeler-prefix-acq-and-mark-sync/verify_wheeler_prefix_acq.py`.

---

## Law 1: Exact Necessary and Sufficient Condition for Sparse Writer-Mark Sufficiency

Suppose a writer marks a sparse subset of physical coordinates $M \subseteq \{0, \dots, n - 1\}$, and at any valid destination $p \in [0, n - L]$ the copy query may inspect only the Wheeler length-$L$ prefix class $C_L(p)$ and the marked physical coordinates $M \cap C_L(p)$ (equivalently, the single per-class minimum mark $\mu_{L,M}(C) = \min(M \cap C)$).

**Law 1 (Sparse Writer-Mark Sufficiency — Proved).**
For each class $C \in \Pi_L$, list its physical positions in increasing order $q_1 < q_2 < \dots < q_m$ (so $q_1 = \mu_L(C)$).
1. *(Overlap mode.)* The mark set $M$ produces an earlier usable encoded source $q \in M \cap C_L(p)$ with $q < p$ for **every** $p \in [0, n - L]$ having $\mathrm{LPF}^{\mathrm{ov}}(p) \ge L$ **if and only if**
   $$\mu_L(C) \in M \qquad \text{for every class } C \in \Pi_L \text{ with } m \ge 2 \text{ and } q_2 \le n - L.$$
2. *(Ordinary / non-overlapping mode.)* For each class $C \in \Pi_L$ admitting at least one ordinary destination $p \in C \cap [0, n - L]$ with $q_1 \le p - L$, let $p^*_{\mathrm{ord}}(C) = \min\{p \in C \cap [0, n - L] : q_1 \le p - L\}$. Then $M$ produces an earlier ordinary source $q \in M \cap C_L(p)$ with $q \le p - L$ for **every** $p \in [0, n - L]$ having $\mathrm{LPF}^{\mathrm{ord}}(p) \ge L$ **if and only if**
   $$M \cap C \cap \bigl[0,\; p^*_{\mathrm{ord}}(C) - L\bigr] \neq \emptyset \qquad \text{for every such class } C.$$

**Proof.**
(1) *Sufficiency:* if $\mu_L(C) \in M$, then for every $p \in C \cap [0, n - L]$ with $\mathrm{LPF}^{\mathrm{ov}}(p) \ge L$ we have $p \ge q_2 > q_1 = \mu_L(C)$, so $q_1 \in M \cap C$ is a valid earlier source (and seam-free by Theorem 2 of the companion construction). *Necessity:* if $m \ge 2$ and $q_2 \le n - L$, then $p = q_2$ satisfies $\mathrm{LPF}^{\mathrm{ov}}(p) \ge L$, and the **unique** strictly earlier member of $C$ is $q_1 = \mu_L(C)$; hence $q_1$ must belong to $M$.
(2) *Sufficiency:* if $q \in M \cap C$ satisfies $q \le p^*_{\mathrm{ord}}(C) - L$, then for every ordinary-eligible $p \in C \cap [0, n - L]$ we have $p \ge p^*_{\mathrm{ord}}(C)$, so $q \le p - L$. *Necessity:* at $p = p^*_{\mathrm{ord}}(C)$ itself, any valid ordinary mark $q \in M \cap C$ must satisfy $q \le p^*_{\mathrm{ord}}(C) - L$. $\blacksquare$

**Operational consequence:** A sparse writer mark set $M$ that is **context-blind** (fixed to BWT run boundaries, grammar rule cuts, or periodic byte strides) cannot satisfy Law 1 in general. The exact minimal sufficient mark set is **prefix-class-triggered**: marking the first written occurrence $\mu_L(C)$ of each repeating class (size $\le K_L \le 1 + (r-1)L$, or $\le r$ for active gap-end classes only).

---

## Minimal Failure Witnesses (Obstructions 1–4)

### Obstruction 1: BWT run-end SA positions fail even inside an active class
Let $M_{\mathrm{run}} = \{\mathrm{SA}[x] : x \text{ is a BWT run head or tail}\} \cup \{0\}$.

- **Minimal active-class witness (both overlap and ordinary modes; smallest $n$ over binary $\Sigma = \{0, 1\}$, $L = 2$):**
  $$T = \mathtt{0101101} \quad (n = 7,\; r = 2,\; L = 2).$$
  Complete cyclic BWT table (verified by `verify_wheeler_prefix_acq.py`):

  | rank $x$ | $\mathrm{SA}[x]$ | rotation $T^{(\mathrm{SA}[x])}$ | $\mathrm{BWT}[x]$ | $h[x]$ | $C_2$ class | run-end / primary mark? |
  |---:|---:|---|---:|---:|---|---|
  | 0 | 5 | `0101011` | `1` | 0 | 0 (`01`, active) | run head (`1`) |
  | 1 | 0 | `0101101` | `1` | 4 | 0 (`01`, active) | primary $r_0$ |
  | 2 | 2 | `0110101` | `1` | 2 | 0 (`01`, active) | interior |
  | **3** | **4** | **`1010101`** | **`1`** | **0** | **1 (`10`, active)** | **run tail (`1`)** |
  | **4** | **6** | **`1010110`** | **`0`** | **5** | **1 (`10`, active)** | **run head (`0`)** |
  | **5** | **1** | **`1011010`** | **`0`** | **3** | **1 (`10`, active)** | **interior (missed!)** |
  | 6 | 3 | `1101010` | `0` | 1 | 2 (`11`) | run tail (`0`) |

  Class 1 (`10`, ranks $[3, 5]$) is **active** (it spans the unique BWT run join $(3, 4)$). At valid target $p = 4 \le 7 - 2$ (rank 3), the run-end SA values inside Class 1 are $\{4, 6\}$—**neither is $< 4$**. The unique earlier (and ordinary!) source $q = 1 \le 4 - 2$ sits strictly inside the `0`-run at rank 5. Moreover, the $k = 1$ run-boundary neighbour sweep at rank 3 inspects only ranks $\{2, 3, 4\}$ (`SA = {2, 4, 6}`) and likewise misses $q = 1$. **Missing aggregate:** the interval minimum $\mu_2(C_2(4)) = 1$.
- **Minimal passive-class witness ($n = 7, L = 2$):** $T = \mathtt{0001001}$, Class $[3, 4]$ (`SA = [5, 2]`, `BWT = [0, 0]`) contains **zero** run-end marks ($M_{\mathrm{run}} \cap C = \emptyset$), missing $q = 2$ for target $p = 5$.

### Obstruction 2: Grammar-boundary marks fail while $\mu_L(C)$ succeeds across distinct grammar boundaries
Take primitive $T = \mathtt{1001|1010|0110|0011|0101}$ ($n = 20, L = 4$) parsed into five length-4 rules with grammar-boundary mark set $M_{\mathrm{gram}} = \{0, 4, 8, 12, 16\}$:
- Target $p = 7$ (`0011`) straddles boundary $8$ at internal offset $1$.
- Earliest source $q = 1$ (`0011`) straddles boundary $4$ at internal offset $3$ ($q \notin M_{\mathrm{gram}}$).
- Inside $C_4(\mathtt{0011})$, the only grammar-boundary mark is $12 > 7$, so $M_{\mathrm{gram}}$ finds **no** earlier source for $p = 7$.
- Yet $C_4(\mathtt{0011})$ together with $\mu_4(C_4(\mathtt{0011})) = 1$ immediately returns the ordinary source $q = 1 \le 7 - 4$ despite completely different grammar boundaries (`[3]` vs `[1]`).

### Obstruction 3: Periodic stride-$B$ writer marks and the sharp synchronization gap $B - 1$
Let $M_B = \{i \in [0, n) : i \equiv 0 \pmod B\}$ for any stride $B \ge 2$, at fixed copy length $L \ge 2$.
- **Failure at exact match length $L$:** On $T = 0 \cdot U \cdot 1^B \cdot U \cdot 2$ where $U = 3 \cdot 4 \cdots (L+2)$ ($q = 1, p = 1 + L + B$), $q \notin M_B$, and shifting to any marked offset $q + \delta \in M_B$ ($\delta \in \{1, \dots, B-1\}$) crosses the right end of $U$, so $T[q+\delta..q+\delta+L) \neq T[p+\delta..p+\delta+L)$ (different length-$L$ prefix classes!).
- **Sharp recovery threshold $L + B - 1$:** Whenever $q < p$ share a match of length at least $L + B - 1$, taking $\delta = (-q) \bmod B \in \{0, \dots, B-1\}$ guarantees $q + \delta \in M_B$ and $T[q+\delta..q+\delta+L) = T[p+\delta..p+\delta+L)$ (same length-$L$ prefix class).

### Obstruction 4: Passive copy-landing and non-transportability of $\mu_L$ across passive classes
Although active classes $\mathcal{A}_L$ ($|\mathcal{A}_L| \le r$) capture 100% of global gap-ends (Theorem 3 of companion construction), they do **not** cover copy landings, and $\mu_L(C_L(p))$ cannot in general be recovered as $\mu_L(C_L(p-1)) + 1$:
- **Minimal passive copy-landing witness (overlap and ordinary, $n = 7, L = 2$):** $T = \mathtt{0010001}$. Global greedy copies `[3, 5) = 00` from `[0, 2)` and lands at $p = 5$ (`01`), which lies in a passive class $C_2(5) \in \mathcal{P}_2$ yet admits earlier ordinary source $q = 1$.
- **Minimal passive $\mu$-jump witness ($n = 9, L = 2$):** $T = \mathtt{000100001}$. Global greedy copies `[4, 7) = 000` from `[0, 3)` and lands at $p = 7$ (`01`) in passive class $C_2(7)$ with $\mu_2(C_2(7)) = 2 > \mu_2(C_2(6)) + 1 = 0 + 1 = 1$. Because $\mathrm{LF}(C_L(p)) = I_{L+1}(c w)$ is a strict subinterval of $C_L(p-1) = I_L(c w[:-1])$, its minimum SA can jump arbitrarily above $\mu_L(C_L(p-1)) + 1$.

---

## Law 2 & Obstruction 5: RLE1 Whole-Copy, Continuation, Interior-Cut, and Overlap Separations

On valid (and in particular canonical bzip2) RLE1 streams, **equal output plus equal exit state does not imply per-step emission equality** (hence does not determine decoded offsets at interior encoded cuts), and **per-step emission equality does not imply equal exit state**. The exact strict implication partial order on pairs $(q, p)$ sharing $T[q..q+L) = T[p..p+L) = w$ is:

- $\text{same } (w, \tau_w(s)) \;\Longrightarrow\; \text{same } (w, \mathrm{emit})$ unconditionally for all $L \ge 1$ (per-step emission equality $\mathrm{emit}(q+j) = \mathrm{emit}(p+j)$ for every $0 \le j < L$).
- $\text{same } (w, \tau_w(s)) \;\Longrightarrow\; \text{same } (w, \mathrm{emit}) \land \text{same } (w, \mathrm{dec}, s_{\mathrm{exit}})$ whenever $L \ge 4$ or $w$ is non-monochromatic (Theorem 4.2–4.3 of the companion construction). The converse is **strictly false** even for $L \ge 4$ and non-monochromatic $w$.
- $\text{same } (w, \mathrm{emit})$ and $\text{same } (w, \mathrm{dec}, s_{\mathrm{exit}})$ are **strictly incomparable**, with both strictly finer than $\text{same } (w, \mathrm{dec})$, which is strictly finer than $\text{same } w$:
  $$\text{same } (w, \mathrm{emit}) \land \text{same } (w, \mathrm{dec}, s_{\mathrm{exit}}) \;\subsetneq\; \bigl\{\text{same } (w, \mathrm{emit}),\; \text{same } (w, \mathrm{dec}, s_{\mathrm{exit}})\bigr\} \;\subsetneq\; \text{same } (w, \mathrm{dec}) \;\subsetneq\; \text{same } w.$$

**Exact requirements by operation:**
- **Whole decoded copy:** requires $\mathrm{dec}(q, L) = \mathrm{dec}(p, L)$ plus decoded source address $\mathrm{out\_pos}(q)$, decoded length $|\mathrm{dec}(p, L)|$, and (in overlap mode) strict progress $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$.
- **Streaming continuation after skipping $[p, p+L)$:** requires $\mathrm{dec}(q, L) = \mathrm{dec}(p, L)$ **and** equal exit state $s(q + L) = s(p + L)$ (or direct re-evaluation of $s(p + L)$).
- **Interior encoded cut / prefix-truncatable copy:** requires per-step emission equality $\mathrm{emit}(q+j) = \mathrm{emit}(p+j)$ for all $0 \le j < L$ (equivalently identical bytewise prefixes and identical relative decoded offsets $\mathrm{out\_pos}(q+j) - \mathrm{out\_pos}(q) = \mathrm{out\_pos}(p+j) - \mathrm{out\_pos}(p)$ at every interior cut $0 \le j \le L$). Matching $(w, \tau_w(s))$ is sufficient for all three simultaneously whenever $L \ge 4$ or $w$ is non-monochromatic, and unconditionally implies per-step equality and strict overlap progress $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$.

### Minimal canonical RLE1 separation witnesses (checked against `rle1_encode_canonical`)
1. **Encoded equal, decoded unequal ($n = 5, L = 1$):** $T = \mathtt{00000}$ (canonical encoding of `0000`, count byte `0` at position 4). At $q = 0$ (`entry = \bot`, `FRESH`) and $p = 4$ (`entry = (0, 4)`, `COUNT(0)`), both have $w = \mathtt{0}$, yet $\mathrm{dec}(0, 1) = \mathtt{0}$ vs $\mathrm{dec}(4, 1) = \varepsilon$. (At $L = 3$, the `22:25` witness `1112222112` has $Z = \{7\}$, $\tau(1) = \mathrm{FRESH}$ emitting `112`, $\tau(7) = \mathrm{COUNT}(2)$ emitting `212`, while position $8 \notin S_Z^{(2)} = \{6, 7\}$ is `FRESH` and safely matches position $2$ on `12`.)
2. **Per-step equal (and same $\tau_w = \mathrm{FRESH}$), exit state unequal — converse separation (`emit` $\not\implies$ `exit`, minimal $n = 2, L = 1$):** $T = \mathtt{00}$ (canonical encoding of `00`), $q = 0, p = 1$, $w = \mathtt{0}$ (monochromatic, $L < 4$): both have tag `FRESH` and identical per-step emissions `([0],)`, yet exit states differ: $(0, 1)$ vs $(0, 2)$. (At $L = 2$, canonical `000` has $q = 0, p = 1$ with identical per-step `([0], [0])` and distinct exits `(0, 2) != (0, 3)`.)
3. **Output + exit equal, per-step / interior cuts unequal (`(dec, exit)` $\not\implies$ `emit`, hence $\not\implies$ `tau_w`):**
   - **$L = 3$ (canonical `000001111001`, encoding `0^4 1^4 0 1`):** $w = \mathtt{001}$ occurs at $q = 3$ ($s(3) = (0, 3)$, $\tau_w = \mathrm{RUN}(3)$, per-step emissions `([0], [], [1])`) and $p = 9$ ($s(9) = (1, 4)$, $\tau_w = \mathrm{COUNT}(1)$, per-step emissions `([], [0], [1])`). Both have total output `[0, 1]` and exit state `(1, 1)`, yet their interior decoded offsets diverge at cut $j = 1$ (`+1` vs `+0`).
   - **$L = 4$ (canonical `000001211110012`, encoding `0^4 1 2 1^4 0 1 2`):** $w = \mathtt{0012}$ occurs at $q = 3$ ($\mathrm{RUN}(3)$, emissions `([0], [], [1], [2])`) and $p = 11$ ($\mathrm{COUNT}(1)$, emissions `([], [0], [1], [2])`): identical total output `[0, 1, 2]` and exit `(2, 1)`, yet interior cut offset at $j = 1$ differs (`+1` vs `+0`) and $\tau_w$ differs.
   - **Strictness of $\tau_w$ even inside `emit` $\land$ `exit` at $L \ge 4$:** canonical `111112341234` (encoding `1^5 2 3 4 1 2 3 4`), $w = \mathtt{1234}$ at $q = 4$ (`COUNT(1)`) vs $p = 8$ (`FRESH`): identical per-step emissions `([1], [2], [3], [4])` and identical exit `(4, 1)`, yet distinct $\tau_w$.
4. **Output-byte equal, exit state unequal at $L \ge 4$ without tag matching ($n = 5, L = 4$):** $T = \mathtt{11111}$ (canonical encoding of five `1`s: four literal `1`s + count byte `1` at position 4).
   - $q = 0$: `entry = \bot` (`FRESH`), decodes `1111` $\to$ **`1111`**, **exit `(1, 4)`** (next byte is a count byte!).
   - $p = 1$: `entry = (1, 1)` (`RUN(1)`), decodes `111` + count `1` $\to$ **`1111`** (identical 4 output bytes!), **exit `\bot`** (next byte is a literal!).
   Thus at $L \ge 4$, matching decoded output bytes without matching $\tau_w$ (or exit state) corrupts streaming continuation immediately after the copy; matching $\tau_w$ prevents this completely.
5. **Encoded-overlapping copy with zero-lag collapse or shifted decoded overlap period:**
   - **Zero-lag collapse under `dec` alone ($n = 10, L = 5$):** On canonical $T = \mathtt{1111000000}$ (encoding `1^4 0^4`), $q = 4$ (`COUNT(1)`) and $p = 5$ (`FRESH`) share $w = \mathtt{00000}$ and identical decoded output `0000`, yet $\mathrm{out\_pos}(4) = \mathrm{out\_pos}(5) = 4$ (decoded shift $0$, invalid self-copy). Matching $\tau_w$ rejects this pair and unconditionally enforces $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ for all $q < p$ (Theorem 4.2).
   - **Nonzero period shift ($n = 10, L = 4$ and same-$\tau_w$ witness):** On the same `1111000000` at $L = 4, q = 4, p = 6$ ($w = \mathtt{0000}$), both decode to `000`, with encoded shift $p - q = 2$ vs decoded shift $\mathrm{out\_pos}(6) - \mathrm{out\_pos}(4) = 1$. Even when $\tau_w$ matches, a count byte inside $[q, p)$ can shift the overlap period (e.g., canonical `0000011000001100000`, encoding `0^4 1^2 0^4 1^2 0^4`, $L = 10, q = 1, p = 8$: both have $\tau_w = \mathrm{RUN}(1)$, encoded shift $7$ vs decoded shift $6$). Thus ordinary copies ($q + L \le p$) preserve non-overlap in output space unconditionally, whereas encoded-overlapping copies always require computing $\mathrm{out\_pos}(p) - \mathrm{out\_pos}(q)$ explicitly from the $\zeta$-jump table $\Delta$.
