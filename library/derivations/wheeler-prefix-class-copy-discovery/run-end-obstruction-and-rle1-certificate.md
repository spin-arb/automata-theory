# Run-End Position Obstructions and the Exact RLE1 Output-Byte Certificate

- **id:** `wheeler-prefix-class:run-end-obstruction-and-rle1-certificate`
- **kind:** `derivation` and `counterexample`
- **standing:** `proved + exhaustively checked`
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a:2026/12/mus-staircase.md` (post-9 / Fig. 8)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8:docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `k_local_emitter_witnesses.py`
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/`)
- **dependencies:** [resetting-tropical-phi-inv.md](../../constructions/wheeler-prefix-class-copy-discovery/resetting-tropical-phi-inv.md), [checker.py](../../constructions/wheeler-prefix-class-copy-discovery/checker.py)

---

## 1. Obstruction: Prefix Classes + Run-End Positions Do Not Suffice

Given the exact length-$L$ prefix classes $\mathcal{C}_L$ and the exact SA values at every BWT run head, run tail, and the primary rank ($S_{\mathrm{run}} = \mathcal{B}_{\mathrm{run}} \cup \{x_0\}$), define the run-end-only candidate
$$q_{\mathrm{run}}(C) := \min\bigl\{\mathrm{SA}[y] : y \in C \cap S_{\mathrm{run}}\bigr\} \quad (+\infty \text{ if } C \cap S_{\mathrm{run}} = \emptyset).$$

### Proposition 1 (Minimal Binary Obstructions for $q_{\mathrm{run}}(C)$)
Even for **ordinary** (non-overlapping, $\delta = L$) encoded-byte copies on binary primitive words, $q_{\mathrm{run}}(C)$ fails in three progressively stronger ways. Each witness below is **proved minimal in length** by exhaustive enumeration over all shorter primitive binary words ([checker.py](../../constructions/wheeler-prefix-class-copy-discovery/checker.py), check 3):

1. **Pure run-interior non-singleton class ($C \cap S_{\mathrm{run}} = \emptyset$):**
   - $L = 2$: **`0001001`** ($n = 7$). Prefix class $C = [3, 4]$ (`01`) contains no run-end or primary rank ($q_{\mathrm{run}}(C) = +\infty$), yet contains the valid ordinary copy $q^* = 2 \to p = 5$ (`T[2:4] = 01 = T[5:7]`).
   - $L = 3$: **`0010010`** ($n = 7$). Prefix class $C = [3, 4]$ (`010`) has $C \cap S_{\mathrm{run}} = \emptyset$ yet contains $q^* = 1 \to p = 4$.

2. **Run-crossing class containing a genuine run-end activation AND simultaneous $k = 1$ sweep failure:**
   - **$L = 2$ and $L = 3$: `0101101`** ($n = 7, r = 2$, cyclic BWT = `1111000`, $x_0 = 1$).
   - Its 7 sorted rotations are:

     | Rank $x$ | $\mathrm{SA}[x]$ | Rotation $R_{\mathrm{SA}[x]}$ | $L_{\mathrm{BWT}}[x]$ | Role in $S_{\mathrm{run}}$ |
     |---:|---:|---|---|---|
     | 0 | 5 | `0101011` | `1` | run head |
     | 1 | 0 | `0101101` | `1` | primary $x_0$ |
     | 2 | 2 | `0110101` | `1` | interior |
     | **3** | **4** | **`1010101`** | **`1`** | **run tail (target $p = 4$)** |
     | **4** | **6** | **`1010110`** | **`0`** | **run head ($\mathrm{SA} = 6 > 4$)** |
     | **5** | **1** | **`1011010`** | **`0`** | **strictly interior ($q^* = 1$)** |
     | 6 | 3 | `1101010` | `0` | run tail |

   - At both $L = 2$ (`10`) and $L = 3$ (`101`), the prefix class is $C = [3, 5]$. Target $p = 4$ (rank 3) is a run tail and a genuine activation ($p - 1 = 3$ has prefix `110`/`11`, with no earlier match). Class $C$ crosses the `1`/`0` BWT run boundary ($C \cap S_{\mathrm{run}} = \{3, 4\}$), yet $q_{\mathrm{run}}(C) = \min(4, 6) = 4 \ge p$, completely missing the valid ordinary length-3 copy $q^* = 1 \le 4 - 3$ sitting at strictly run-interior rank 5! Moreover, the $k = 1$ neighbour sweep at rank 3 inspects only rank 2 (`011`, LCP 0) and rank 4 ($\mathrm{SA} = 6 > 4$), so $k = 1$ fails simultaneously.

3. **Failure persists under single-interval backward $\mathrm{LF}$-transport to the first left-maximal ancestor:**
   - **$L = 2$ and $L = 3$: `0110111011`** ($n = 10$). Prefix class $C = [3, 5]$ is pure run-interior ($C \cap S_{\mathrm{run}} = \emptyset$); its first left-maximal backward transport $\mathrm{LF}^1(C) = [6, 8]$ intersects $S_{\mathrm{run}}$, yet every run-end inside $\mathrm{LF}(C)$ has $\mathrm{SA} \ge 5 = p - 1$ (for $p = 6$), while the strictly interior minimum is $q^* - 1 = 1 \le (p - 1) - 3$.

4. **Parametric arbitrary-$k$ double obstruction with mismatched grammar boundaries:**
   For any $k \ge 1$ and $L \ge 2$, choose an $L$-byte motif $W$, distinct preceding letters $c_{\mathrm{pre}} \neq c_{\mathrm{tgt}}$, and distinct right contexts $r_0 < r_1 < \dots < r_k < r_{k+1}$ with a shield prefix $W[:-1] \cdot (W[-1] - 1)$ preceded by $c_{\mathrm{pre}}$. Placing $c_{\mathrm{pre}} W r_0$ (occurrence 1, at $p_1 = 1$), then $c_{\mathrm{tgt}} W r_{k+1}$ (target occurrence 2, at $p_2$), followed by the shield and $k$ late occurrences $c_{\mathrm{pre}} W r_1, \dots, c_{\mathrm{pre}} W r_k$ separated by unique delimiters yields a primitive word where:
   - inside $C_L(W)$, the $k$ late occurrences intervene between $\mathrm{ISA}[p_1]$ and $\mathrm{ISA}[p_2]$ (defeating the $k$-local sweep);
   - the shield and late occurrences keep $\mathrm{ISA}[p_1]$ strictly inside the $c_{\mathrm{pre}}$-run while every run-end in $C_L(W)$ has $\mathrm{SA} \ge p_2$ (defeating $q_{\mathrm{run}}(C)$);
   - splitting occurrence 1 as $(c_{\mathrm{pre}} W[:a])(W[a:] r_0)$ and occurrence 2 as $(c_{\mathrm{tgt}} W[:b])(W[b:] r_{k+1})$ with $a \neq b$ gives disjoint grammar boundaries;
   - yet querying ONLY the single writer mark $M = \{p_2\}$ (not even marking $p_1$) via $\mathcal{M}_{\mathrm{reset}}$ on $\Phi^{-1}$ recovers exact $q^*(C_L(W)) = p_1$. (Checked at $k = 4, L = 8$: $n = 76, r = 25$, 31 pieces, 47 Rauzy steps $\to q^* = 1$.)

**Missing aggregate identified:** By Theorem 1 of [resetting-tropical-phi-inv.md](../../constructions/wheeler-prefix-class-copy-discovery/resetting-tropical-phi-inv.md), the exact missing aggregate is the interval range minimum $q^*(C) = \min_{y \in C} \mathrm{SA}[y]$, which is a non-pointwise $(\min, +)$ tropical aggregate over the entire $\Phi^{-1}$ arc of $C$—computed constructively by $\mathcal{M}_{\mathrm{reset}}$.

---

## 2. Exact Extra RLE1 Information for an Output-Byte Certificate

Model bzip2's RLE1 decoder (`mibz2-rle1-pilot`) as the $(4|\Sigma| + 1)$-state sequential transducer $\mathcal{T}_{\mathrm{RLE1}}$ with state set $Q_{\mathrm{RLE1}} = \{\bot\} \cup (\Sigma \times \{1, 2, 3, 4\})$: from $\bot$ or $(a, k)$ ($k \le 3$), reading $b$ emits literal $b$ and moves to $(a, k+1)$ if $b = a$ else $(b, 1)$; from pending-count state $P(a) = (a, 4)$, reading count byte $c \in \{0, \dots, |\Sigma|-1\}$ emits $a^c$ ($\varepsilon$ if $c = 0$) and resets to $\bot$. A block $T \in \Sigma^n$ is **valid** if its final state is not $P(a)$.

Let $s(i) \in Q_{\mathrm{RLE1}}$ be the state immediately before reading $T[i]$ ($s(0) = \bot$), let $\mathcal{K} = \{c \in [0, n-1] : s(c) = P(a)\text{ for some }a\}$ be the set of **count-byte positions** ($\zeta = |\mathcal{K}|$; note every $c \in \mathcal{K}$ satisfies $c \ge 4$), and let $\mathrm{out\_pos}(x) = |\mathrm{out}(\bot, T[0..x))|$ for $0 \le x \le n$.

### Theorem 5 (The $4\zeta$-Sparse RLE1-Defect Theorem)
For any valid RLE1 block $T \in \Sigma^n$ and copy length $L \in \{1, \dots, n - 1\}$, define the **RLE1 defect set**
$$D_{\mathrm{RLE1}}(L) := \bigcup_{c \in \mathcal{K}} \bigl\{c - t : 0 \le t < \min(4, L)\bigr\}, \qquad |D_{\mathrm{RLE1}}(L)| \le \min(4, L)\,\zeta.$$
1. **Exact parse-equivalence characterization (all $L \ge 1$):** For every $p \in [0, n - L]$, the sequence of literal/count decisions made by $\mathcal{T}_{\mathrm{RLE1}}$ on $T[p..p+L)$ starting from actual state $s(p)$ equals the sequence starting from reset state $\bot$ **if and only if** $p \notin D_{\mathrm{RLE1}}(L)$.
2. **Output and exit-state alignment:** Whenever $p \notin D_{\mathrm{RLE1}}(L)$:
   - $\mathrm{out}(s(p), T[p..p+L)) = \mathrm{out}(\bot, T[p..p+L))$ step-by-step (same emitted byte string at every encoded offset $j \in [0, L)$);
   - for all **$L \ge 4$**, the exit state also aligns: $s(p + L) = \delta(\bot, T[p..p+L))$. (For $L \le 3$, exit states can still differ off $D_{\mathrm{RLE1}}(L)$; e.g., on `0001` at $p = 1, L = 2$, $\mathcal{K} = \emptyset$ and both emit `00`, yet $s(3) = (0, 3) \neq (0, 2) = \delta(\bot, 00)$.)

**Proof.**
($\Rightarrow$) Suppose $p \in D_{\mathrm{RLE1}}(L)$. If $p \in \mathcal{K}$, offset $0$ is parsed as a count from $s(p)$ and as a literal from $\bot$. Otherwise let $t \in \{1, \dots, \min(3, L-1)\}$ be least with $c = p + t \in \mathcal{K}$. Since $c$ is preceded by four equal literals $a^4$, $s(p) = (a, 4 - t)$ and offset $t < L$ is parsed as a count from $s(p)$, whereas starting from $\bot$ only $t \le 3$ literals $a$ precede $c$, so offset $t$ is parsed as a literal.
($\Leftarrow$) Suppose $p \notin D_{\mathrm{RLE1}}(L)$. Then $p \notin \mathcal{K}$, so $s(p)$ is non-pending; let $a = T[p]$, let $r_a \in \{0, 1, 2, 3\}$ be the incoming run length of $a$ in $s(p)$, and let $m \ge 1$ be the leading run length of $a$ in $T[p..p+L)$. If $r_a = 0$, after reading $T[p] = a$ both traces are in $(a, 1)$ and coincide thereafter. If $r_a \in \{1, 2, 3\}$, then $r_a + m \ge 4$ with $t = 4 - r_a < L$ would make $p + t \in \mathcal{K}$ and hence $p \in D_{\mathrm{RLE1}}(L)$, impossible. Thus either $4 - r_a \ge L$ (so $m = L \le 3$ and both traces emit $a^L$ as literals, differing only in exit state $(a, r_a + L)$ vs $(a, L)$) or $r_a + m \le 3$, in which case $m \le 2$ and $T[p + m] = b \neq a$ is read within $[p, p + L)$ (mandatory whenever $L \ge 4$), moving both traces to $(b, 1)$ with identical outputs and identical exit states thereafter. $\blacksquare$

### Theorem 6 (Complete Output-Byte Copy Certificate via Defect-Excluding $\mathcal{M}_{\mathrm{reset}}$)
Upgrading an encoded-byte length-$L$ certificate ($L \ge 4$) at target $p \le n - L$ to a **streaming-safe output-byte copy certificate** requires exactly **two** $O(\zeta)$-sized RLE1 additions beyond the encoded-byte inputs:
1. **Defect exclusion in $\mathcal{M}_{\mathrm{reset}}$ ($\le \zeta$ intervals $[c-3, c+1)$):** Split the initial $\Phi^{-1}$ pieces by the $\le \zeta$ length-4 defect intervals $D_{\mathrm{RLE1}}(4)$ (adding at most $2\zeta$ pieces, total $\le 2r + 4 + 2\zeta$) and set initial relative-min weight $v = +\infty$ on excluded pieces. The exact same single $\Phi^{-1}$ Rauzy pass then returns the **defect-free RLE1-safe class minimum**
   $$q^*_{\mathrm{RLE1}}(C) := \min\bigl\{\mathrm{SA}[y] : y \in C,\; \mathrm{SA}[y] \notin D_{\mathrm{RLE1}}(4)\bigr\}.$$
   For every $p \in [0, n - L] \setminus D_{\mathrm{RLE1}}(4)$ with $q = q^*_{\mathrm{RLE1}}(C_L(\mathrm{ISA}[p])) \le p - \delta$, Theorem 5 guarantees:
   - exact step-by-step and total decoded output-byte equality $\mathrm{out}(s(q), T[q..q+L)) = \mathrm{out}(s(p), T[p..p+L))$;
   - exact RLE1 exit-state preservation $s(q + L) = s(p + L)$ (safe to resume RLE1 decoding immediately after the copy);
   - **strictly positive output lag** $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ even in overlap mode ($\delta = 1$), because $q \notin \mathcal{K}$ cannot be a 0-count byte (and any non-count byte emits 1 output byte);
   - **automatic output non-overlap** $\mathrm{out\_pos}(q) + \mathrm{out\_len}(q, L) = \mathrm{out\_pos}(q + L) \le \mathrm{out\_pos}(p)$ in ordinary mode ($\delta = L$), by monotonicity of $\mathrm{out\_pos}$.
   *(The remaining $\le 4\zeta$ defect targets $p \in D_{\mathrm{RLE1}}(4)$—median $0.012\%$ of $n$ on Wikidata blocks—can either be spelled directly or matched among themselves by prefix-class ID $\kappa_L(p)$ plus entry-compatibility tag $\tau(p) \in \{(\text{COUNT}, b), (\text{LIT}, 1..3)\}$.)*
2. **Output-buffer coordinate translation ($\zeta$-entry count prefix-sum table):** Knowing the sorted count-byte pairs $\{(c, T[c]) : c \in \mathcal{K}\}$ gives exact output offsets and copy lengths via
   $$\mathrm{out\_pos}(x) = x + \sum_{\substack{c \in \mathcal{K} \\ c < x}} (T[c] - 1), \qquad \mathrm{out\_len}(q, L) = \mathrm{out\_pos}(q + L) - \mathrm{out\_pos}(q)$$
   in $O(\log(\zeta + 1))$ per query (or $O(1)$ during a left-to-right sweep / by caching $\mathrm{out\_pos}(q)$ when $q$ is written).

### Proposition 2 (Why Raw Output-Byte Equality Is Insufficient: Explicit RLE1 Witnesses)
Four small valid canonical RLE1 blocks separate encoded equality, raw output-byte equality, exit-state preservation, and output-lag positivity (all verified by [checker.py](../../constructions/wheeler-prefix-class-copy-discovery/checker.py), check 5):

| # | Valid RLE1 block $T$ | $(q, p, L)$ | Encoded match? | Output bytes equal? | Exit states equal? | Output lag $\mathrm{out\_pos}(p) - \mathrm{out\_pos}(q)$ | Mechanism exposed |
|---:|---|---|---|---|---|---:|---|
| 1 | `1112222112` (`22:25` witness) | $(1, 7, 3)$ | Yes (`112`) | **No** (`112` vs `212`) | Yes | $6$ | $p = 7 \in \mathcal{K} \subseteq D_{\mathrm{RLE1}}$: count byte vs literal |
| 2 | `112111112` | $(0, 6, 2)$ | Yes (`11`) | **Yes** (`11` = `11`) | **No** (`(1,2)` vs `⊥`) | $6$ | $p = 6 = 7 - 1 \in D_{\mathrm{RLE1}}$: accidental count `1` matches literal `1`, breaks streaming continuation |
| 3 | `1111000000` | $(4, 5, 5)$ | Yes (`00000`) | **Yes** (`0000` = `0000`) | **No** (`(0,4)` vs `⊥`) | **$0$ (ZERO!)** | $q = 4 \in \mathcal{K}$ is a 0-count byte emitting $\varepsilon$: $q < p$ in encoded coordinates collapses to $\mathrm{out\_pos}(q) = \mathrm{out\_pos}(p) = 4$, making an overlap copy unexecutable |
| 4 | `0001` | $(0, 1, 2)$ | Yes (`00`) | Yes (`00`) | **No** (`(0,2)` vs `(0,3)`) | $1$ | Tightness of $L \ge 4$ threshold for exit-state alignment off $D_{\mathrm{RLE1}}(L)$ |

---

## 3. Verification Summary

Verified with zero failures by [checker.py](../../constructions/wheeler-prefix-class-copy-discovery/checker.py):
- **Minimal binary run-end obstructions:** exhaustively verified minimality of `0001001` ($n=7, L=2$), `0010010` ($n=7, L=3$), `0101101` ($n=7, L=2,3$, $r=2$, simultaneous $k=1$ failure), and `0110111011` ($n=10, L=2,3, t=1$); verified parametric double-obstruction + grammar-mismatch witness ($n=76, r=25, k=4, L=8$).
- **RLE1 $4\zeta$-defect theorem & certificates:** 17,092 valid primitive RLE1 blocks (all valid binary $2 \le n \le 12$, all valid ternary $2 \le n \le 8$, plus 100 randomized canonical byte-alphabet blocks with 0-counts and 255-counts), 585,760 exact parse-IFF checks, 1,394 full output-byte certificates from defect-excluding sparse $\mathcal{M}_{\mathrm{reset}}$ Rauzy induction (checking output equality, exit-state equality, output offset/length, strict positive output lag, and non-overlap preservation), and all 4 explicit RLE1 witnesses.
