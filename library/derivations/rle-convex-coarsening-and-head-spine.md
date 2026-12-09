# Finest Convex Coarsening Collapse and Linear Palindromic Head Spine of the 4-Run Escape Transducer

- **id:** `rle-convex-coarsening-and-head-spine`
- **kind:** `derivation`
- **notation:**
  - $A = \{0, 1, \dots, q - 1\}$ ($q \ge 2$): finite totally ordered integer alphabet with $0 < 1 < \dots < q - 1$.
  - $\mathrm{RLE}_4$: the standalone 4-run escape sequential transducer on $A$ with $4q + 1$ entering states $\Sigma_q = \{\bot\} \cup (A \times \{1, 2, 3, 4\})$:
    - from a non-pending state $s \in \{\bot\} \cup (A \times \{1, 2, 3\})$ on input $x \in A$: transition to $(x, r + 1)$ if $s = (x, r)$, else to $(x, 1)$, adding output length $\Delta = 1$;
    - from a pending state $(a, 4)$ on input $x \in A$: transition to $\bot$ (idle), adding output length $\Delta = x$ (the input letter acts as a repeat count).
    For $q = 256$, this is the founding RLE1 boundary-state model; the definition and all proofs below are completely self-contained and require no external codec context.
  - $E(w) : \Sigma_q \to \Sigma_q \times \mathbb{Z}_{\ge 0}$: the full state-and-length evaluation of $w \in A^+$ (a monoid homomorphism under composition of weighted state transformations).
  - $\mathrm{tag}(w)$: the finite interval tag, equal to $(\mathrm{run}, b, r \bmod 5)$ if $w = b^r$, or $(\mathrm{break}, b, r \bmod 5, A_{\mathrm{exit}}, B_{\mathrm{exit}})$ if $w = b^r c u$ ($c \ne b$), where $A_{\mathrm{exit}}$ and $B_{\mathrm{exit}}$ are the exit states of $u$ entered from $(c, 1)$ and $\bot$ respectively.
  - $\mathrm{head}(w)$: the right-stable head coordinate, equal to $(\mathrm{run}, b, |w| \bmod 5)$ if $w = b^{|w|}$, or $(\mathrm{head}, b, r \bmod 5)$ if $w = b^r c u$ ($c \ne b$).
  - $\overline{\varphi}_d$: the **finest convex coarsening** of an evaluation $\varphi$ on the lexicographically ordered floor $A^d$, defined as the partition of $A^d$ into connected components of the union of fibre interval hulls $[\min \varphi^{-1}(y), \max \varphi^{-1}(y)]$.
- **standing:** `independently-proved`, `computational-evidence` (general-$q$ full-evaluation certificates verified across all $4q + 1$ states for $q \in \{2, 3, 4, 5, 10, 256\}$; floorwise coarsening and extremal singletons exhaustively verified for $q = 2, 3$; palindromic head spine exhaustively verified for $q = 2, 3, 4$; exponential lower bounds verified across all $q!$ alphabet orders for $q = 2, 3$).
- **statement:** For $\mathrm{RLE}_4$ over $A = \{0, 1, \dots, q - 1\}$ ($q \ge 2$):
  1. **Finite-tag convex coarsening collapse:** For every depth $d \ge 7$, $\overline{\mathrm{tag}}_d$ has **exactly $q + 2$ classes**: the two extremal homogeneous singletons $\{0^d\}$ and $\{(q-1)^d\}$, the two punctured extreme buckets $0 A^{d-1} \setminus \{0^d\}$ and $(q-1) A^{d-1} \setminus \{(q-1)^d\}$, and the $q - 2$ full interior buckets $b A^{d-1}$ ($0 < b < q - 1$).
  2. **Full state-and-length convex coarsening collapse:** For every depth $d \ge 8$, $\overline{E}_d$ has **exactly $2q + 1$ classes**: the $q$ smallest words $\{0^{d-1} x : x \in A\}$ as singletons, **one giant central class** of size $q^d - 2q$ spanning $[0^{d-2} 1 0,\; (q-1)^{d-2} (q-2) (q-1)]$ (forgetting even the first letter!), and the $q$ largest words $\{(q-1)^{d-1} x : x \in A\}$ as singletons. For $q = 256$, $2q + 1 = 513$.
  3. **Linear palindromic head spine vs exponential tail/full fragmentation:**
     - On broken words, $\mathrm{head}(w s) = \mathrm{head}(w)$ is right-stable. On every complete floor $A^d$ ($d \ge 1$), $\mathrm{head}$ partitions each interior bucket $b A^{d-1}$ ($0 < b < q - 1$) into $2d - 1$ palindromic spine blocks and each extreme bucket ($b \in \{0, q - 1\}$) into $d$ blocks, giving exact total fragmentation
       $$G_{\mathrm{head}}(A^d) = 2(q - 1) d - q + 2 \qquad (\text{linear, degree } m = 1).$$
     - In contrast, under **every** total order on $A$, the full evaluation and exit-only evaluation suffer exponential floor fragmentation:
       $$G_E(A^d) \ge (q - 1) q^{d - 1} + 1 \quad (d \ge 1), \qquad G_{\mathrm{exit}}(A^d) \ge q^{d - 3} + 1 \quad (d \ge 4).$$
     - Moreover, five explicit length-$8$ ternary words share the same bucket, frozen exit $A_{\mathrm{exit}} = B_{\mathrm{exit}}$, both normal-form counters $(N, D)$, and the giant convex coarsening class, yet have $5$ distinct full evaluations $E$ separated solely by head-run residue $r \bmod 5$ across $5$ consecutive spine blocks.
- **hypotheses:** $\mathrm{RLE}_4$ on $A = \{0, 1, \dots, q - 1\}$ ($q \ge 2$) under standard numerical order $0 < 1 < \dots < q - 1$ for (1)–(3a), and under arbitrary alphabet permutations for the exponential lower bounds in (3b).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2` commit `a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`) and `mibz2-cut-cocycle` (`0f095e397fbddd94cd295439a6784f917b0d9dd8`): founding RLE1 state-and-length model and two-counter normal form.
  - Newer `lmmx/mibz2` journal snapshot (commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:28Z, 14:43Z, 15:07Z, plus `rle1_floor_convexity.py` and `rle1_head_spine_check.py`): 513-class byte coarsening collapse, palindromic head spine, and five-way residual; generalised here to all $q \ge 2$ (including the separate binary $q = 2$ four-pair certificate) with a complete elementary proof of the $2q$ extremal singletons and the $q + 2$ finite-tag collapse.
- **dependencies:** `library/laws/floor-fragmentation-trichotomy.md` (contextualises degree $m = 1$ for $\mathrm{head}$ vs exponential growth for $E$ and exit).

---

## 1. Proof of (1): Finite-Tag Collapse to $q + 2$ Classes ($d \ge 7$)

Because $\mathrm{tag}(w)$ records the first letter $w_0$, no two words from distinct first-letter buckets can share a tag, so $\overline{\mathrm{tag}}_d$ refines the bucket partition $\{b A^{d-1} : b \in A\}$. Furthermore, $b^d$ is the unique homogeneous word in bucket $b$; since $0^d$ is the minimum of $0 A^{d-1}$ and $(q-1)^d$ is the maximum of $(q-1) A^{d-1}$, $\{0^d\}$ and $\{(q-1)^d\}$ cannot be straddled by any equal-tag pair and remain singletons.

At depth $d = 7$, direct evaluation verifies the following equal-tag pairs inside each bucket $b \in A$ (writing $M = q - 1$):
- **Bucket $b = 0$:**
  - `0^6 1` and `0 M^5 1` both have tag $(\mathrm{break}, 0, 1, (1, 1), \bot)$ (since $6 \equiv 1 \pmod 5$, and from $(M, 1)$ or $\bot$, $M^4 1$ exits at $(1, 1)$ or $\bot$).
  - `0^6 M` and `0 M^6` both have tag $(\mathrm{break}, 0, 1, (M, 1), \bot)$.
  For $q = 2$ ($M = 1$), the single pair `0^6 1` .. `0 1^6` already spans $0 A^6 \setminus \{0^7\}$. For $q \ge 3$, `0^6 1 < 0^6 M <= 0 M^5 1 < 0 M^6` overlap and span $0 A^6 \setminus \{0^7\}$.
- **Interior bucket $0 < b < M$:**
  - `b 0^6` and `b M^5 0` share tag $(\mathrm{break}, b, 1, (0, 1), \bot)$.
  - `b^6 M` and `b M^6` share tag $(\mathrm{break}, b, 1, (M, 1), \bot)$.
  Because $0 < b < M$, `b 0^6 < b^6 M < b M^5 0 < b M^6` overlap and straddle $b^7$, collapsing the entire bucket $b A^6$ into one class.
- **Bucket $b = M$:**
  - `M 0^6` and `M^6 0` share tag $(\mathrm{break}, M, 1, (0, 1), \bot)$.
  - For $q \ge 3$: `M 0^5 (M-1)` and `M^6 (M-1)` share tag $(\mathrm{break}, M, 1, (M-1, 1), \bot)$, and `M 0^6 < M 0^5 (M-1) < M^6 0 < M^6 (M-1)` overlap and span $M A^6 \setminus \{M^7\}$. For $q = 2$, the single pair `1 0^6` .. `1^6 0` already spans $1 A^6 \setminus \{1^7\}$.

For $d > 7$, since $\mathrm{tag}$ is a right- and left-compatible monoid congruence on $A^+$, prepending or appending a constant letter preserves both lexicographic order and tag equality. Specifically, if $J_d^{(b)}$ denotes the collapsed interval of bucket $b$ at depth $d$:
- for $0 < b < M$: $J_d^{(b)} 0 \cup J_d^{(b)} M = [b 0^d, b M^{d-1} 0] \cup [b 0^{d-1} M, b M^d] = b A^d$ (they overlap since $b 0^{d-1} M < b M^{d-1} 0$);
- for $b = 0$: $0 J_d^{(0)} \cup J_d^{(0)} 0 \cup J_d^{(0)} M = [0^d 1, 0 M^d] = 0 A^d \setminus \{0^{d+1}\}$;
- for $b = M$: $J_d^{(M)} 0 \cup J_d^{(M)} M \cup M J_d^{(M)} = [M 0^d, M^d (M-1)] = M A^d \setminus \{M^{d+1}\}$.

Hence $\overline{\mathrm{tag}}_d$ has exactly $q + 2$ classes for all $q \ge 2$ and all $d \ge 7$. $\square$

---

## 2. Proof of (2): Full Evaluation Collapse to $2q + 1$ Classes ($d \ge 8$)

### Step 2a: Extremal Singletons ($2q$ words, for all $q \ge 2$ and $d \ge 5$)
We prove that every word of the form $0^{d-1} x$ or $M^{d-1} x$ ($M = q - 1$, $x \in A$) is a singleton fibre of $E$ on $A^d$.

First, any homogeneous word $b^d$ is the unique word in $A^d$ whose $5$ entering phases $(b, k)$ ($k \in \{0, 1, 2, 3, 4\}$, writing $(b, 0) = \bot$) yield $5$ distinct exit phases $(d + k) \bmod 5$; hence $0^d$ and $M^d$ are singletons.

Now consider $w_0 = 0^{d-1} x$ with $x \ne 0$, and suppose $w \in A^d$ satisfies $E(w) = E(w_0)$. On $w_0$, let $k^* \in \{0, 1, 2, 3, 4\}$ be the unique phase with $k^* + d \equiv 0 \pmod 5$. For every $k \ne k^*$, every count byte consumed from $(0, k)$ is $0$ (saving $1$ relative to a literal), and all $\lfloor (d + k)/5 \rfloor$ possible count-byte slots are used, achieving the global minimum possible output length $L_{\min}(d, k) = d - \lfloor (d + k)/5 \rfloor$ over all of $A^d$, while exiting in $(x, 1)$. At $k^*$, position $d$ is consumed as a count byte, exiting in $\bot$.

Suppose for contradiction that $w \ne w_0$. Then $w$ cannot be $0^d$ (wrong exit states), so write $w = 0^r y u$ with $0 \le r \le d - 2$, $y \ge 1$, and $|u| = d - 1 - r \ge 1$. Let $k \in \{0, 1, 2, 3, 4\}$ be the unique phase with $k + r + 1 \equiv 0 \pmod 5$, so position $r + 1$ (holding $y \ge 1$) is consumed as a count byte from $(0, k)$:
- If $k \ne k^*$, then at least one count byte in the run of $w$ from $(0, k)$ has value $y \ge 1$ rather than $0$, so $L_{(0, k)}(w) \ge d - \lfloor (d + k)/5 \rfloor + y > L_{\min}(d, k) = L_{(0, k)}(w_0)$, contradiction.
- If $k = k^*$, then $d - 1 - r = 5s$ for some integer $s \ge 1$. From $(0, k^*)$, after consuming $y$ as a count byte into $\bot$, the remaining suffix $u$ of length $5s$ must exit in $\bot$ (matching $w_0$), which forces $u$ to decompose into $s$ consecutive 5-letter blocks $v_1^4 c_1 \cdots v_s^4 c_s$. Now enter $w$ from phase $k' \equiv k^* - 1 \pmod 5$ (so $k' \ne k^*$ and $y$ is read as a literal entering $(y, 1)$):
  - if $v_1 \ne y$, then $u$ starts at $v_1$ in $(v_1, 1)$ exactly as from $\bot$, so $w$ exits in $\bot$ from $(0, k')$, contradicting exit $(x, 1)$ of $w_0$;
  - if $v_1 = y$, then $y$ plus the first three $y$'s of $v_1^4$ trigger a count byte at the fourth $y$ (value $y \ge 1$), giving $L_{(0, k')}(w) > L_{\min}(d, k') = L_{(0, k')}(w_0)$, contradiction.

Thus $w = 0^{d-1} x$. For the upper extreme $M^{d-1} x$ ($x \ne M$), the exact symmetric argument applies: for $q \ge 3$ ($M \ge 2$), $M^{d-1} x$ attains the global maximum output length $d + (M - 1)\lfloor (d + k)/5 \rfloor$ at all $k \ne k^*$ (forcing every interior count byte to equal $M$); for $q = 2$ ($M = 1$, $x = 0$), $1^{d-1} 0$ attains the global maximum length $d$ at all $k \ne k^*$ (forbidding any $0$ count byte) and exits in $\bot$ with length $d - 1$ at $k^*$, and the same $k$ vs $k'$ argument rules out every $w = 1^r 0 u$ with $r \le d - 2$.

### Step 2b: Base Case $d = 8$ — Spanning Certificates for the Giant Central Class
Let $I_d = [0^{d-2} 1 0,\; M^{d-2} (M-1) M] \subset A^d$.
- **For every $q \ge 3$** (writing $a = 0, b = 1, c = q - 2, M = q - 1$), the three overlapping pairs of length $8$:
  1. $a^6 b a$ and $a b M^4 a a$ (equal on all $4q + 1$ states: idle $((0, 1), 7)$, pending $((0, 1), 6)$);
  2. $a b a^4 M c$ and $M^5 a M c$ (equal on all $4q + 1$ states, **crossing from bucket $0$ to bucket $M$**: idle $((c, 1), 7 + M)$, pending $((c, 1), 6 + M)$, and identical on all same-letter phases $(a, 1..3)$ and $(M, 1..3)$ because $b = 1$ matches a literal when consumed as a count byte and $M^5$ absorbs phase shifts);
  3. $M c a^4 M^2$ and $M^6 c M$ (equal on all $4q + 1$ states: idle $((M, 1), 7 + M)$, pending $((M, 1), 6 + 2M)$);
  satisfy $u_1 < u_2 \le v_1$ and $u_3 \le v_2 < v_3$ with $u_1 = 0^6 1 0$ and $v_3 = M^6 (M-1) M$, collapsing all of $I_8$ into one class.
- **For $q = 2$ ($A = \{0, 1\}$)**, pair 1 and pair 3 degenerate because $b = M$ and $c = a$, and are replaced by the four overlapping equal-evaluation pairs on all $9$ states:
  1. `00000010` and `01000000`;
  2. `00000110` and `10000010`;
  3. `01000010` and `11111010`;
  4. `10000101` and `11111101`;
  which satisfy $u_1 < u_2 < v_1$, $u_3 < v_2$, and $u_4 < v_3 < v_4$, collapsing all of $I_8 = [0^6 1 0, 1^6 0 1]$ into one class.

### Step 2c: Induction $d \to d + 1$ for All $d \ge 8$
Because $E$ is a monoid homomorphism, prepending or appending a fixed letter preserves both lexicographic order and $E$-equality. Assuming $I_d$ lies in one convex coarsening class on $A^d$ ($d \ge 8$), each of the three intervals $0 I_d$, $I_d 0$, and $M I_d$ lies in one convex coarsening class on $A^{d+1}$. Comparing at index $1$ (0-based):
- $\min(I_d 0) = 0^{d-2} 1 0 0 < 0 M^{d-2} (M-1) M = \max(0 I_d)$, so $0 I_d$ overlaps $I_d 0$;
- $\min(M I_d) = M 0^{d-2} 1 0 < M^{d-2} (M-1) M 0 = \max(I_d 0)$, so $I_d 0$ overlaps $M I_d$.

Hence $0 I_d \cup I_d 0 \cup M I_d = [0^{d-1} 1 0,\; M^{d-1} (M-1) M] = I_{d+1}$ is a single class, leaving exactly $q + 1 + q = 2q + 1$ classes. $\square$

---

## 3. Proof of (3): Palindromic Head Spine vs Exponential Tail/Full Fragmentation

### Palindromic Head Spine
Fix a bucket $b A^{d-1}$ ($d \ge 1$). Every word in $b A^{d-1}$ is either the homogeneous word $b^d$ or of the form $b^r c u$ with $1 \le r \le d - 1$ and $c \ne b$. In lexicographic order, the words in $b A^{d-1}$ split cleanly into consecutive blocks around $b^d$:
$$b \{c < b\} A^{d-2} \;\prec\; b^2 \{c < b\} A^{d-3} \;\prec\; \dots \;\prec\; b^{d-1}\{c < b\} \;\prec\; \{b^d\} \;\prec\; b^{d-1}\{c > b\} \;\prec\; \dots \;\prec\; b \{c > b\} A^{d-2}.$$
Every block $b^r \{c < b\} A^{d-1-r}$ (resp. $b^r \{c > b\} A^{d-1-r}$) has constant head value $(\mathrm{head}, b, r \bmod 5)$. Consecutive blocks have $r$ changing by $\pm 1$ (distinct mod $5$), and at the centre $b^d$ has tag $(\mathrm{run}, b, d \bmod 5)$ distinct from $(\mathrm{head}, \cdot)$.
- For $b = 0$: $\{c < 0\} = \emptyset$, so there are $1 + (d - 1) = d$ runs.
- For $b = q - 1$: $\{c > q - 1\} = \emptyset$, so there are $(d - 1) + 1 = d$ runs.
- For each of the $q - 2$ interior letters $0 < b < q - 1$: both sides are nonempty, giving $(d - 1) + 1 + (d - 1) = 2d - 1$ runs.

Since adjacent buckets have distinct first letters $b$, no runs merge across bucket boundaries, yielding
$$G_{\mathrm{head}}(A^d) = 2d + (q - 2)(2d - 1) = 2(q - 1) d - q + 2.$$

### Order-Invariant Exponential Lower Bounds
Let $<$ be **any** total order on $A$.
- **Full evaluation $E$:** For any prefix $u \in A^{d-1}$ and any two distinct letters $a \ne b$ in $A$, $E(u a) \ne E(u b)$: even if $u$ reaches pending state $(x, 4)$ from some entering state, from the idle state or a non-pending phase of $u$'s last letter at least one entering state reads the final letter as a literal (or distinct count $a \ne b$), separating $(u a)$ and $(u b)$ either in exit state or in output length. Therefore, within every sibling block $u A$ ($|u| = d - 1$), all $q - 1$ adjacent transitions $(u a_j, u a_{j+1})$ are mismatches, giving at least $(q - 1) q^{d - 1}$ mismatches in $A^d$, so $G_E(A^d) \ge (q - 1) q^{d - 1} + 1$.
- **Exit-only evaluation:** For any word $u \in A^{d-3}$ ($d \ge 4$) and any two distinct letters $a \ne b$, consider the length-$3$ suffixes $a b a$ vs $a b b$ (or simpler: for each $u \in A^{d-3}$, pick two consecutive words in $u A^3$ whose final letter differs and is never consumed as a count byte from at least one phase; specifically, if $a_0 < a_1$ are the two smallest letters, then in $u A^3$ the word $u a_0 a_1 a_0$ ends in a single $a_0$ after a break $a_1 \ne a_0$, and its immediate lexicographic successor $u a_0 a_1 a_1$ ends in $a_1^2$; from at least one of the $5$ phases entering the suffix $a_0 a_1$, the last letter is read as a literal, so their exit states differ: $(a_0, 1)$ vs $(a_1, 2)$ or $(a_1, 1)$). Each of the $q^{d-3}$ disjoint blocks $u A^3$ therefore contains at least one adjacent exit mismatch, giving $G_{\mathrm{exit}}(A^d) \ge q^{d-3} + 1$.

### Five-Way Residual
On $A = \{0, 1, 2\}$ at depth $d = 8$, the five words
`10222121`, `11022201`, `11102221`, `11110221`, `11111001`
all lie inside the giant central coarsening class $I_8$, all share $(b, A_{\mathrm{exit}}, B_{\mathrm{exit}}, N, D) = (1, (1, 1), (1, 1), 8, -1)$ in the two-counter normal form (where $N = r + (b - 1)\lfloor r/5 \rfloor + 1 + L_A$ and $D = (c - 1) + L_B - L_A$), yet have $5$ distinct full evaluations $E$ (their unique length-$7$ exceptional entering phase cycles through all $5$ phases of letter $1$) and sit in the $5$ consecutive palindromic spine blocks $[8, 9, 10, 11, 12]$ of bucket $1$. Thus $\overline{E}_d$ collapses away the entire head-run residue, whereas the linear palindromic head spine separates it cleanly in $O(q d)$ intervals.

---

## 4. Computational Evidence

Verified by `library/constructions/floor-fragmentation-trichotomy-checker/check_all.py` (Part 3):
- General-$q \ge 3$ three-pair $d = 8$ certificate verified across all $4q + 1$ states for $q \in \{3, 4, 5, 10, 256\}$; binary $q = 2$ four-pair certificate verified across all $9$ states.
- Exhaustive floorwise coarsening verified: $|\overline{\mathrm{tag}}_d| = q + 2$ ($d = 7, 8, 9$ for $q = 2$; $d = 7, 8$ for $q = 3$) and $|\overline{E}_d| = 2q + 1$ ($d = 8, 9$ for $q = 2$; $d = 8$ for $q = 3$).
- Palindromic head spine $G_{\mathrm{head}}(A^d) = 2(q - 1) d - q + 2$ exhaustively verified for $q = 2$ ($d = 1..10$), $q = 3$ ($d = 1..7$), $q = 4$ ($d = 1..6$).
- Five-way residual and order-invariant exponential lower bounds verified across all $q!$ alphabet orders for $q = 2, 3$.
