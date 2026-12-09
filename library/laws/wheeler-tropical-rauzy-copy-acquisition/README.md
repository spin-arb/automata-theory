# Wheeler Prefix-Class Copy Discovery: Seam Invariance, Run-End Obstructions, and the $4\zeta$ RLE1 Certificate Laws

- **id:** `wheeler-tropical-rauzy-copy-laws`
- **kind:** `law` (with proved characterisations, obstructions, and exact minimal witnesses)
- **notation:**
  - $T = T[0..n-1] \in \Sigma^n$: primitive cyclic word ($n \ge 2$) with physical coordinates anchored at the primary seam $0$.
  - $\mathrm{SA}$, $\mathrm{ISA}$, $L_{\mathrm{BWT}}$, $\mathrm{LCP}_{\mathrm{cyc}}$, $\mathrm{PLCP}_{\mathrm{cyc}}$: cyclic rotation structures.
  - $C = I(w) = \{x \in [0, n-1] : T_{\mathrm{cyc}}[\mathrm{SA}[x]..+L] = w\}$: Wheeler length-$L$ prefix class; $m(C) := \min_{x \in C} \mathrm{SA}[x]$.
  - $E_{\mathrm{end}} := \{x \in [0, n-1] : x \in \{0, n-1\} \text{ or } L_{\mathrm{BWT}}[x] \neq L_{\mathrm{BWT}}[x-1] \text{ or } L_{\mathrm{BWT}}[x] \neq L_{\mathrm{BWT}}[x+1] \text{ or } \mathrm{SA}[x] = 0\}$: set of BWT run heads, run tails, and primary row.
  - $\mathcal{T}_{\mathrm{RLE1}}$: bzip2 RLE1 sequential transducer with states $Q_{\mathrm{RLE1}} = \{(\bot, 0)\} \cup (\Sigma \times \{1, 2, 3, 4\})$; entry state $s(p)$ before byte $p$; exit state $\delta_w(s)$ and decoded output $\mathrm{out}_w(s)$ on $w \in \Sigma^L$; count-byte set $Z = \{j : s(j) = (\cdot, 4)\}$ ($\zeta = |Z|$); seam-trigger set $B_{\mathrm{RLE1}} = \bigcup_{j \in Z} \{j-3, j-2, j-1, j\} \cap [0, n-1]$; decoded byte offset $\mathrm{out\_pos}(p) = \sum_{i < p} |\mathrm{out}_{T[i]}(s(i))|$.
- **standing:** `independently-proved` (Laws 1–3 and Obstructions 2A–2C, 3A–3D proved below) with `computational-evidence` (`research/composition-and-summaries/wheeler-tropical-rauzy-copy-acquisition/verify_wheeler_tropical.py`, `report.txt`, Checks 2, 5, 6).
- **statement:**
  1. **Primary-seam invariance & exact encoded aggregate (Law 1):** For every legal non-wrapping target $p \in [0, n-L]$ in cyclic prefix class $C = I(w)$, the single scalar $m(C) = \min_{x \in C} \mathrm{SA}[x]$ is exact and minimal for both overlap-allowing ($m(C) < p$) and ordinary ($m(C) \le p - L$) encoded-byte queries, with zero wrapping corruption and complete invariance to grammar boundaries.
  2. **Run-end & finite-$k$ obstructions (Obstructions 2A–2C):** Knowing $C = I(w)$ together with all run-end and primary-seam positions $\{\mathrm{SA}[x] : x \in C \cap E_{\mathrm{end}}\}$ is **insufficient** to find an earlier usable source in two distinct structural modes, both minimal over binary alphabets at length $n = 7$: Mode A (`aaabaab`, $L=2$: $C$ contains zero run ends) and Mode B (`ababbab`, $L=2$: $C$ straddles an internal BWT run boundary yet every run end in $C$ has $\mathrm{SA} \ge p$). Moreover, for every $k \ge 1$ and $L \ge 2$, the parametric family $T_{k,L}$ places $m(C) = 0$ at rank distance $> k$ from target $p$ while all $2k$ rank neighbours within radius $k$ have $\mathrm{SA} > p$ (Mode C).
  3. **RLE1 $4\zeta$ seam-trigger law, sharp $L \ge 3$ exit-state threshold, and obstructions (Law 3 & Obstructions 3A–3D):** On every valid RLE1 stream, $|B_{\mathrm{RLE1}}| \le 4\zeta$ (at most $\zeta$ contiguous intervals). For every non-wrapping $p \notin B_{\mathrm{RLE1}}$, $\mathrm{out}_w(s(p)) = \mathrm{out}_w(\bot, 0)$ for all $L \ge 1$ and $\delta_w(s(p)) = \delta_w(\bot, 0)$ for all $L \ge 3$ (sharp at $L = 2$); for clean pairs $q, p \notin B_{\mathrm{RLE1}}$ in $C$, decoded non-overlap $\mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) \le \mathrm{out\_pos}(p)$ holds iff $q + L \le p$. Conversely: (3A) $m(C)$ alone can be poisoned by a trigger occurrence in $B_{\mathrm{RLE1}}$ even when a clean earlier source exists (witness $n=10, L=2$ and $L=4$); (3B) exit-state synchronization outside $B_{\mathrm{RLE1}}$ fails at $L = 2$ (witness $n = 8$); (3C) bounded backward Wheeler context of any depth $d$ cannot determine $s(p)$ (period-5 stream $1^{5k}$); and (3D) $p \notin B_{\mathrm{RLE1}}$ is sufficient but not necessary for $\mathrm{out}_w(s(p)) = \mathrm{out}_w(\bot, 0)$ (witness $n = 8$).
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$ ($n \ge 2$); for Law 3 and Obstructions 3A–3D, $T$ is a valid bzip2 RLE1 stream starting at $(\bot, 0)$ and never terminating in state $(\cdot, 4)$.
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a`, `2026/12/mus-staircase.md` (post 9 / Fig. 8)
  - `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `0029-chatgpt.md`, `docs/journal/2026-12-08-routing-and-spelling/k_local_emitter_witnesses.py`
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`), `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`)
- **dependencies:** `docs/REMIT.md`, `sources/registry.tsv`, `library/constructions/wheeler-tropical-rauzy-copy-acquisition/README.md`

---

## 1. Primary-Seam Exactness and the Minimal Encoded Aggregate $m(C)$

### Law 1 (Encoded-byte fixed-$L$ sufficiency & grammar-boundary invariance — `independently-proved`; Checks 2, 5)

Let $T \in \Sigma^n$ be primitive cyclic with primary seam at $0$, fix $L \in \{1, \dots, n-1\}$, and let $C = I(w)$ be a cyclic length-$L$ Wheeler prefix class with $m(C) := \min_{x \in C} \mathrm{SA}[x]$. For every non-wrapping target $p \in \mathrm{SA}(C)$ with $p + L \le n$:

1. **No wrapping contamination:** Any cyclic wrapping rotation $q \in \mathrm{SA}(C)$ has $q > n - L \ge p$, so no wrapping rotation can ever satisfy $q < p$. Conversely, any $q \in \mathrm{SA}(C)$ with $q < p$ satisfies $q + L < p + L \le n$, so both $[q, q+L)$ and $[p, p+L)$ lie strictly inside $[0, n)$ and $T[q..q+L-1] = T[p..p+L-1] = w$.
2. **Exactness & minimality of $m(C)$:**
   - An earlier overlap-allowing encoded source exists $\iff m(C) < p$, attained by $q = m(C)$.
   - An earlier ordinary (non-overlapping) encoded source exists $\iff m(C) \le p - L$, attained by $q = m(C)$.
   - No proper quotient of $m(C)$ suffices: if $m(C_1) \neq m(C_2)$ (say $m(C_1) < m(C_2)$), choosing target $p = m(C_2)$ (or $m(C_2) + L - 1$ for ordinary) separates their usability.
3. **Grammar-boundary invariance:** $C = I(w)$ and $m(C)$ depend solely on $T$ and physical coordinates, not on any SLP/orbit-grammar parse. In `Check 5`, RePair parsing of `xaxaxaxabcdydydydy_ababab_cdcdcd_abcd!` ($n = 38, L = 4$) assigns distinct parse-tree boundary-depth signatures to $(q = 0, p = 4)$ (`w = 'xaxa'`, signatures `(0,2,1,2,0)` vs `(0,1,0,0,2)`), and in `Check 7`, **33.3%–92.6%** of all ordinary copies certified by $m(C)$ on stride-8 sparse marks cross distinct RePair parse-tree boundary signatures.

**Proof.**
Direct from the inequality $q < p \le n - L \implies q + L < n$: neither interval wraps past $n \equiv 0$, so cyclic prefix agreement $T_{\mathrm{cyc}}[q..+L] = T_{\mathrm{cyc}}[p..+L]$ is equivalent to linear physical agreement $T[q..+L] = T[p..+L]$. Since $q' \in \mathrm{SA}(C)$ with $q' < p$ (resp. $q' \le p - L$) implies $m(C) \le q' < p$ (resp. $m(C) \le q' \le p - L$), the single minimum $m(C)$ is simultaneously necessary and sufficient. $\square$

---

## 2. Run-End Insufficiency Obstructions and Finite-$k$ Separation

### Obstruction 2A & 2B (Minimal binary run-end insufficiency witnesses — `independently-proved` + `exhaustively-checked`; Check 2)

Knowing the exact prefix interval $C = I(w)$ together with all run-end and primary-seam physical positions $\{\mathrm{SA}[x] : x \in C \cap E_{\mathrm{end}}\}$ does **not** suffice to find an earlier usable source (overlap or ordinary). Exhaustive enumeration over all primitive binary words of lengths $n = 2..6$ proves that **$n = 7$ is the exact minimum binary length** for both structural failure modes:

- **Mode A (Empty-sample interior-of-run prefix class):**
  $T = \texttt{aaabaab}$ ($n = 7$, $L = 2$, $w = \texttt{ab}$).
  - Exact cyclic tables (`Check 2`): $\mathrm{SA} = [0, 4, 1, 5, 2, 6, 3]$, $L_{\mathrm{BWT}} = \texttt{bbaaaaa}$, $\mathrm{LCP}_{\mathrm{cyc}} = [0, 2, 5, 1, 4, 0, 3]$, and $E_{\mathrm{end}} = \{0, 1, 2, 6\}$ (run heads $\{0, 2\}$, run tails $\{1, 6\}$, primary row $x = 0$).
  - Prefix class $I(\texttt{ab}) = [3, 4]$ ($\mathrm{SA}[3] = 5$, $\mathrm{SA}[4] = 2$) sits strictly inside the BWT run `aaaaa` (ranks $2..6$), so $I(\texttt{ab}) \cap E_{\mathrm{end}} = \emptyset$—zero run-end or primary-seam samples inside $I(\texttt{ab})$. Yet target $p = 5$ has certified ordinary source $q = m(I(\texttt{ab})) = 2 \le 5 - 2$ (`T[2:4] == T[5:7] == "ab"`).
- **Mode B (Run-boundary-straddling class with interior minimum):**
  $T = \texttt{ababbab}$ ($n = 7$, $L = 2$, $w = \texttt{ba}$).
  - Exact cyclic tables (`Check 2`): $\mathrm{SA} = [5, 0, 2, 4, 6, 1, 3]$, $L_{\mathrm{BWT}} = \texttt{bbbbaaa}$, $\mathrm{LCP}_{\mathrm{cyc}} = [0, 4, 2, 0, 5, 3, 1]$, and $E_{\mathrm{end}} = \{0, 1, 3, 4, 6\}$ (run heads $\{0, 4\}$, run tails $\{3, 6\}$, primary row $x = 1$).
  - Prefix class $I(\texttt{ba}) = [3, 4, 5]$ straddles the internal BWT run boundary between rank $3$ ($L_{\mathrm{BWT}}[3] = \texttt{b}$) and rank $4$ ($L_{\mathrm{BWT}}[4] = \texttt{a}$). Its run-end samples are $I(\texttt{ba}) \cap E_{\mathrm{end}} = \{3, 4\}$, with physical positions $\{\mathrm{SA}[3], \mathrm{SA}[4]\} = \{4, 6\}$ (minimum $4$). Yet target $p = 4$ has certified ordinary source at the **unsampled interior rank $5 \notin E_{\mathrm{end}}$**, with $\mathrm{SA}[5] = 1 \le 4 - 2$ (`T[1:3] == T[4:6] == "ba"`).
- **Missing aggregate:** In both Mode A and Mode B, the exact missing aggregate on $C$ is $m(C) = \min_{x \in C} \mathrm{SA}[x]$ (rather than $\min_{x \in C \cap E_{\mathrm{end}}} \mathrm{SA}[x]$), which our resettable-tropical $\Phi^{-1}$-Rauzy construction acquires directly without full SA.

### Obstruction 2C (Parametric Mode C: unbounded rank-separation family $T_{k,L}$ — `independently-proved`; Check 2)

For every $k \ge 1$ and $L \ge 2$, fix $U \in \{100, \dots, 255\}^L$ of distinct bytes and distinct separators $1 < 2 < \dots < 2k+2 < 100$. Define the primitive word
$$T_{k,L} := (U \cdot 1)\;(U \cdot (k+2))\;\prod_{j=2}^{k+1} (U \cdot j)\;\prod_{j=k+3}^{2k+2} (U \cdot j).$$
Then inside $I(U)$ (size $2k + 2$):
- The target $p = L + 1$ (prefix $U \cdot (k+2)$) sits at internal offset $k + 1$ of $I(U)$, flanked on the left by the $k$ later suffixes $U \cdot 2, \dots, U \cdot (k+1)$ and on the right by the $k$ later suffixes $U \cdot (k+3), \dots, U \cdot (2k+2)$, **all** having $\mathrm{SA} > p$.
- Thus every radius-$k$ neighbour sweep finds **zero** earlier sources for $p$, whereas $m(I(U)) = 0 \le p - L$ is an exact ordinary source (verified across all 32 cases $k \in \{1..8\}, L \in \{2, 4, 8, 16\}$ in `Check 2`).

---

## 3. The $4\zeta$ RLE1 Seam-Trigger Theorem, Sharp $L \ge 3$ Threshold, and Obstructions

### Law 3 ($4\zeta$ RLE1 Seam-Trigger & Exit-State Synchronization Theorem — `independently-proved`; Check 6)

Let $T \in \Sigma^n$ be a valid bzip2 RLE1 stream with count-byte positions $Z$ ($\zeta = |Z|$), seam-trigger set $B_{\mathrm{RLE1}} := \bigcup_{j \in Z} \{j-3, j-2, j-1, j\} \cap [0, n-1]$ ($|B_{\mathrm{RLE1}}| \le 4\zeta$, a union of at most $\zeta$ contiguous intervals), and fix $L \in \{1, \dots, n-1\}$.

1. **Per-step & output-byte universality (all $L \ge 1$):** Every non-wrapping position $p \in [0, n-L] \setminus B_{\mathrm{RLE1}}$ with $w = T[p..p+L-1]$ satisfies not only $\mathrm{out}_w(s(p)) = \mathrm{out}_w(\bot, 0)$ but **per-encoded-step emission equality** $\mathrm{emit}_w(s(p)) = \mathrm{emit}_w(\bot, 0)$ (where $\mathrm{emit}_w(s) = (\mathrm{emit}_0, \dots, \mathrm{emit}_{L-1})$ is the length-$L$ tuple of step emissions). Consequently, any two clean occurrences $q, p \in \mathrm{SA}(C) \setminus B_{\mathrm{RLE1}}$ ($q < p \le n-L$) emit **byte-for-byte identical decoded outputs** of identical decoded length $|\mathrm{out}_w(\bot, 0)|$ **and** have identical relative decoded offsets $\mathrm{out\_pos}(q+i) - \mathrm{out\_pos}(q) = \mathrm{out\_pos}(p+i) - \mathrm{out\_pos}(p)$ at every interior encoded cut $0 \le i \le L$.
2. **Exact exit-state synchronization threshold (all $L \ge 3$):** For every $L \ge 3$ and every $p \in [0, n-L] \setminus B_{\mathrm{RLE1}}$,
   $$\delta_w(s(p)) = \delta_w(\bot, 0).$$
   Hence for all $L \ge 3$, copying $[q, q+L) \to [p, p+L)$ between clean occurrences is **100% composable**: it preserves decoded output bytes, interior encoded-cut offsets, and the downstream RLE1 continuation state.
3. **Exact decoded-buffer non-overlap equivalence & address map:** For every $p \in [0, n]$,
   $$\mathrm{out\_pos}(p) = p + \sum_{j \in Z,\; j < p} (\mathrm{val}(T[j]) - 1)$$
   (computable in $O(\log \zeta)$ from a $\zeta$-entry prefix-sum table). For any clean pair $q, p \in \mathrm{SA}(C) \setminus B_{\mathrm{RLE1}}$ with $q < p \le n-L$:
   - $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ strictly (even across zero-count bytes), and
   - $\mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) \le \mathrm{out\_pos}(p) \iff q + L \le p$ (encoded non-overlap and decoded-buffer non-overlap are **equivalent**).

**Proof.**
(1) Let $p \notin B_{\mathrm{RLE1}}$ and $w = a^h u$ with $a = w[0]$ and maximal leading $a$-run length $h \in [1, L]$. Because $p \notin Z$, $s(p) \neq (\cdot, 4)$. Suppose for contradiction that $s(p) = (a, c)$ with $c \in \{1, 2, 3\}$ and $c + h \ge 4$. Then $T[p - c .. p + h - 1]$ contains $c + h \ge 4$ consecutive literal $a$'s starting at $p - c$, so in any valid bzip2 RLE1 stream (which never ends at run $4$) the byte at index $j = (p - c) + 4 = p + (4 - c) < n$ **must be a count byte** ($j \in Z$). Since $4 - c \in \{1, 2, 3\}$, this forces $p = j - (4 - c) \in \{j-3, j-2, j-1\} \subseteq B_{\mathrm{RLE1}}$, contradiction. Therefore either $s(p) = (\bot, 0)$, or $s(p) = (b, c)$ with $b \neq a, c \le 3$ (which transitions on $w[0] = a$ to $(a, 1)$ identically to $(\bot, 0)$), or $s(p) = (a, c)$ with $c + h \le 3$ (which emits literal $a$ at every step $0 \le i < h$ without hitting run $4$, identically to $(\bot, 0)$, and if $h < L$ transitions on $w[h] \neq a$ to $(w[h], 1)$ identically to $(\bot, 0)$). In all three cases, every per-encoded-step emission $\mathrm{emit}_i$ agrees with $(\bot, 0)$ ($\mathrm{emit}_w(s(p)) = \mathrm{emit}_w(\bot, 0)$), so both $\mathrm{out}_w(s(p)) = \mathrm{out}_w(\bot, 0)$ and all interior encoded-cut offsets agree.

(2) Assume $L \ge 3$ and $p \notin B_{\mathrm{RLE1}}$. If $w$ is not monochromatic ($h < L$), then byte $w[h] \neq a$ resets the run counter to $(w[h], 1)$ (or a count byte inside $a^h$ resets to $(\bot, 0)$ if $h \ge 4$), making $\delta_w(s(p)) = \delta_w(\bot, 0)$. If $w = a^L$ with $L \ge 3$, then $c + L \ge 4$ for every $c \in \{1, 2, 3\}$, so by the proof of (1) we cannot have $s(p) = (a, c)$ with $c \ge 1$; hence $s(p)$ enters $w$ at run count $0$ on $a$ and satisfies $\delta_w(s(p)) = \delta_w(\bot, 0)$.

(3) Every non-count byte emits 1 byte and every count byte $j \in Z$ emits $\mathrm{val}(T[j])$ bytes (net delta $\mathrm{val}(T[j]) - 1$), giving the prefix-sum formula. Because $q \notin B_{\mathrm{RLE1}}$ and $p \notin B_{\mathrm{RLE1}}$ are both literal bytes emitting 1 byte each: $q < p \implies \mathrm{out\_pos}(p) - \mathrm{out\_pos}(q) \ge 1 > 0$; $q + L \le p \implies \mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) = \mathrm{out\_pos}(q+L) \le \mathrm{out\_pos}(p)$; and conversely if $q < p < q + L$, then $\mathrm{out\_pos}(q + L) - \mathrm{out\_pos}(p) \ge |\mathrm{out}_{T[p]}(s(p))| = 1 > 0$, so $\mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) > \mathrm{out\_pos}(p)$. $\square$

### Obstructions 3A–3D (Exact RLE1 witnesses — `independently-proved` + `checked`; Check 6)

- **Obstruction 3A (Minimum-position poisoning — why $m(C)$ alone fails for RLE1):**
  On valid RLE1 stream $T = [2, 2, 2, 2, 1, 2, 1, 2, 1, 1]$ ($n = 10$, $Z = \{4\}$, $B_{\mathrm{RLE1}} = \{1, 2, 3, 4\}$) at $L = 2$, $w = [2, 1]$ occurs at $q_1 = 3$ (poisoned: $s(3) = (2, 3) \implies$ output $[2, 2]$), $q_2 = 5$ (clean: output $[2, 1]$), and $p = 7$ (clean: output $[2, 1]$). Encoded minimum $m(C) = 3$ is invalid for target $p = 7$, while clean minimum $m_{\mathrm{clean}}(C) = 5 \le 7 - 2$ is a valid ordinary RLE1 source. (At $L = 4$, valid stream `T = [2,2,2,2,1,2,1,3, 2,1,2,1,3, 2,1,2,1,3]` gives the same poisoning with $q_1 = 3$, $q_2 = 8$, $p = 13$. The same poisoning occurs in **strictly canonical** bzip2 RLE1 at the same length $n = 10, L = 2$ on `T_canon = [2,2,2,2,1,3,2,1,2,1]`, raw `2^5 3 2 1 2 1`, where $m(C) = 3 \in B_{\mathrm{RLE1}}$ emits `[2,2]` while clean $m_{\mathrm{clean}}(C) = 6 \le 8 - 2$ matches target $p = 8$.)
- **Obstruction 3B (Sharpness of $L \ge 3$ exit-state threshold — canonical bzip2 RLE1):**
  On canonical $T = [2, 1, 1, 2, 1, 1, 1, 2]$ ($n = 8$, $Z = \emptyset$, so $B_{\mathrm{RLE1}} = \emptyset$) at $L = 2$, $w = [1, 1]$ at $q = 1$ and $p = 5$ both emit per-step `([1], [1])` (total `[1, 1]`), yet exit states differ: $\delta_{[1,1]}(s(1)) = (1, 2) \neq (1, 3) = \delta_{[1,1]}(s(5))$. (Even on canonical `T = [0, 0]`, $w = [0]$ at $q = 0, p = 1$ shares per-step emission `([0],)` with distinct exits `(0, 1) != (0, 2)`.)
- **Obstruction 3C (Unbounded left-context obstruction against pure backward Wheeler state certification):**
  For any backward depth $d \ge 1$, the valid RLE1 stream $T = 1^{5k} 2$ ($5k > d + 10$; or strictly canonical bzip2 stream $\mathtt{255}^{5k} \cdot 2$ encoding $\mathtt{255}^{259k} \cdot 2$) has positions $p_1 = 5m + 4$ (count byte, state $(a, 4)$) and $p_2 = 5m + 3$ (4th literal, state $(a, 3)$) sharing identical $d$-byte left context $a^d$. Thus no fixed-depth backward LF search can certify RLE1 entry state without forward state / count-byte positions $Z$.
- **Obstruction 3D (Accidental trigger-equals-clean and trigger-regime interior-cut split — canonical bzip2 RLE1):**
  On canonical $T = [1, 1, 1, 1, 1, 2, 1, 2]$ ($n = 8$, $Z = \{4\}$, so $q = 4 \in B_{\mathrm{RLE1}}$ is a count byte with value $1$ for byte $1$) at $L = 2$, $w = [1, 2]$ at $q = 4 \in B_{\mathrm{RLE1}}$ emits per-step `([1], [2])` with exit state $(2, 1)$—identical to clean $p = 6 \notin B_{\mathrm{RLE1}}$. Thus $m_{\mathrm{clean}}(C)$ is a sound, high-coverage ($1 - 4\zeta/n$) certificate that preserves whole-copy output, per-step interior encoded-cut offsets (all $L \ge 1$), and continuation exit state (all $L \ge 3$). Conversely, **inside** $B_{\mathrm{RLE1}}$, equal total output plus equal exit state does **not** determine per-step emissions or interior encoded-cut offsets: on canonical $T = [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1]$ (raw `0^4 1^4 0 1`, $Z = \{4, 9\}$, $B_{\mathrm{RLE1}} = \{1, 2, 3, 4, 6, 7, 8, 9\}$), $w = [0, 0, 1]$ occurs at $q = 3 \in B_{\mathrm{RLE1}}$ ($s(3) = (0, 3)$) and $p = 9 \in B_{\mathrm{RLE1}}$ ($s(9) = (1, 4)$) with identical total output `[0, 1]` and identical exit state `(1, 1)`, yet distinct per-step emissions `([0], [], [1])` vs `([], [0], [1])` (relative decoded offset after 1 encoded byte is `+1` vs `+0`). Capturing residual trigger-regime pairs beyond $m_{\mathrm{clean}}(C)$ therefore requires tagging the $\le 4\zeta$ positions of $B_{\mathrm{RLE1}}$ by the specific certificate required (whole-copy output, composable output+exit, or per-step emission).
