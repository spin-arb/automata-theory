# Reverse-Scan Ownership, Copy Balance, Threshold Inlining, and Dispatch Laws for Phase-SLPs

- **id:** `phase-slp-reverse-scan-and-inlining-laws`
- **kind:** `law`
- **notation:** Phase-SLP $\mathcal{G} = (\Sigma, \mathcal{A}, \mathcal{P}, r)$ with inline threshold $L \ge 1$, virtual binary DAG $\widehat{\mathcal{G}}$, reached non-terminals $V_{\text{reach}}$, step counter $s$, frontier size $F$, leaf writes $A$, deferred copies $Q$, phase reached multiplicity $m_p$, non-terminal arity $d \in \{0, 1, 2\}$, weighted sequential transducer $\mathcal{T} = (Q_{\mathcal{T}}, \Sigma, \delta, \omega)$.
- **standing:** `proved` (all five laws, exact identities, tightness witnesses, and obstructions proved below; checked exhaustively on minimal witnesses and across 2,000 randomized phase-SLPs / 6,126 virtual expansions in `library/realisations/phase-slp-checker/check_phase_slp.py`).
- **statement:** Five exact laws governing evaluation of $n$-ary shared-prefix straight-line programs:
  1. **Exact Reverse-Scan Copy Balance and Disjoint LIFO Replay:** First-encounter reverse-scan ownership works identically on any phase-SLP with exact invariant $Q = s + 1 - F - A \le s$ (tightly attained with $Q = s$ by the squaring chain), strictly disjoint copy spans, and exact LIFO reconstruction; conversely, local consecutive-operand/last-use ownership fails already at $k = 2$.
  2. **Multiplicity Copy-Delta Law:** Merging $m \ge 2$ identical single-use definitions with $d \in \{0, 1, 2\}$ non-terminal operands changes total deferred copies by exactly $\Delta Q = (m - 1)(1 - d)$.
  3. **Storage-Capacity Separation:** A single phase of $k$ reached children can emit $2k$ local deferred copies (failing per-phase header queuing by $\Theta(k)$); globally $Q \le s_{\text{children}}$ still holds, but reusing single-operand phase-child slots as an in-place queue overflows whenever command width exceeds one operand slot, and ownership offsets require one slot per reached child $(p, i)$ rather than per phase $p$.
  4. **Three-Regime $L$-Threshold Inlining Law:** For $|U| < L$, a phase splits cleanly into inline leaves ($|U| + |V_i| \le L$) and a trimmed phase rule with $U \in \mathcal{A}$ incurring **zero** deferred copies of $U$; for $|U| = L$, no child is inline yet $U \in \mathcal{A}$ still incurs **zero** deferred copies of $U$; for $|U| > L$, $U \notin \mathcal{A}$ and $m_p$ reached children incur at least $m_p - 1$ deferred copies of $U$.
  5. **$O(1)$ Expansion Dispatch vs. Nested Weighted-Transducer Chain-Depth Obstruction:** Reverse-scan string expansion achieves strict $O(1)$ dispatch per reached child independent of nesting depth, whereas random-access evaluation of a weighted sequential transducer over unmaterialized nested phase chains of depth $d$ incurs an $\Omega(d)$ adversary lower bound even for a 2-state parity transducer.
- **hypotheses:** Acyclic phase-SLP $\mathcal{G}$ with $r \notin \mathcal{A}$ (the trivial leaf case $r \in \mathcal{A}$ has $s = 0, A = 1, Q = 0$), positive leaf lengths, and complete deterministic weighted sequential transducer $\mathcal{T}$ for Law 5.
- **sources:**
  - `library/structures/phase-native-shared-prefix-slp.md`.
  - Motivating questions: `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-chatgpt.md` (§3: $Q = s + 1 - F - A$ and $1 - d$ for binary DAGs) and `0212-claude.md` (Question 1: one-scan writer, W16 composition, and $O(1)$ dispatch for phase-native grammars).
  - Companion single-phase child-payload investigation (provenance only): `composition-and-summaries--shared-prefix-transducer-actions`.
- **dependencies:** `phase-native-shared-prefix-slp`.

---

## Law 1: Exact Reverse-Scan Copy Balance, Disjoint LIFO Replay, and Ownership Obstruction

### Algorithm (First-Encounter Reverse-Scan Ownership)
Given $\mathcal{G} = (\Sigma, \mathcal{A}, \mathcal{P}, r)$ with $r \notin \mathcal{A}$ and precomputed lengths $\ell(x) = |\operatorname{val}(x)|$:
1. Allocate an output buffer `buf[0 .. ell(r))`, an ownership table `owner_pos[x] = UNSET` for every $x = (p, i) \in \mathcal{V}_{\text{nt}}$, and an empty copy list `copies`.
2. Claim the root: `owner_pos[r] = 0`. Initialise counters $s = 0$, $F = 1$, $A = 0$, $Q = 0$.
3. Scan phases $p_m, p_{m-1}, \dots, p_1$ in descending topological order; for each child $x = (p_t, i)$ with `owner_pos[x] != UNSET`:
   - Pop $x$ from the frontier ($s \leftarrow s + 1$, $F \leftarrow F - 1$), let $o = \text{owner\_pos}[x]$, $u = u_t$, $v = v_{t,i}$.
   - For each operand $(c, \text{dst}) \in \{(u, o),\; (v, o + \ell(u))\}$:
     - If $c \in \mathcal{A}$: write $\operatorname{val}(c)$ directly into `buf[dst .. dst + ell(c))` and set $A \leftarrow A + 1$.
     - If $c \notin \mathcal{A}$ and `owner_pos[c] == UNSET`: claim `owner_pos[c] = dst` and set $F \leftarrow F + 1$.
     - If $c \notin \mathcal{A}$ and `owner_pos[c] != UNSET`: append `(src = owner_pos[c], dst = dst, len = ell(c))` to `copies` and set $Q \leftarrow Q + 1$.
4. Execute `copies` in **LIFO (reverse-enqueue) order**: copy `buf[src .. src + len)` to `buf[dst .. dst + len)`.

### Proof of Invariant, Tightness, Disjointness, and Exactness

1. **Exact balance $Q = s + 1 - F - A$:**
   Initially $s = 0, F = 1, A = 0, Q = 0$, so $Q = 0 = 0 + 1 - 1 - 0$.
   Expanding one frontier node $x$ increments $s$ by $1$, decrements $F$ by $1$, and processes $2$ operand references. Each operand reference increments exactly one of $A$, $F$, or $Q$ by $1$. Therefore $\Delta(A + F + Q) = -1 + 2 = +1 = \Delta s$, preserving $Q + F + A - s = 1$, i.e.
   $$Q = s + 1 - F - A.$$
   At termination, every reachable non-terminal has been expanded ($s = |V_{\text{reach}}|$, $F = 0$), so
   $$Q_{\text{total}} = |V_{\text{reach}}| + 1 - A_{\text{total}} = \sum_{x \in V_{\text{reach}}} (\operatorname{indeg}_{\text{reach}}(x) - 1),$$
   where $\operatorname{indeg}_{\text{reach}}(r)$ includes $+1$ for the external root claim.

2. **Upper bound $Q \le s$ and exact tightness ($Q = s$):**
   Before the final expansion step, $F \ge 1$ so $F + A \ge 1$. At the final expansion step ($F = 0$), the minimum-index reached non-terminal has both operands in $\mathcal{A}$, so $A \ge 2 \ge 1$. Hence $F + A \ge 1$ at **every** step $s \ge 0$, proving $Q \le s$.
   **Tightness witness (squaring chain):** Let $\mathcal{A} = \{a, b\}$, $x_1 = \langle a; b \rangle$, and $x_t = \langle x_{t-1}; x_{t-1} \rangle$ for $t = 2, \dots, n$, with root $r = x_n$. For every $s \in \{1, \dots, n - 1\}$, expanding $x_{n+1-s}$ claims $x_{n-s}$ on its left operand and enqueues a copy of $x_{n-s}$ on its right operand, giving $F = 1, A = 0$, and **$Q = s$ identically** (at $s = n$, $x_1$ writes two leaves, giving $Q_{\text{total}} = n - 1$).

3. **Strict disjointness and LIFO exactness:**
   Maintain the family $\mathcal{I}$ of intervals consisting of (i) all leaf-write spans already filled, (ii) all deferred-copy destination spans enqueued so far, and (iii) the claimed spans `[owner_pos[y], owner_pos[y] + ell(y))` for all $y$ currently on the frontier. Initially $\mathcal{I} = \{[0, \ell(r))\}$ is a partition of $[0, \ell(r))$. Expanding a frontier node $x$ removes `[owner_pos[x], owner_pos[x] + ell(x))` from $\mathcal{I}$ and replaces it with its two contiguous disjoint sub-intervals `[o, o + ell(u))` and `[o + ell(u), o + ell(u) + ell(v))`, each assigned to a leaf write, a new frontier claim, or a deferred-copy destination. By induction, $\mathcal{I}$ remains a **partition** of $[0, \ell(r))$ into pairwise disjoint intervals at every step.
   When a deferred copy `(src = owner_pos[c], dst, ell(c))` is enqueued while expanding $x$: because the scan is reverse-topological and $c < x$, $c$ is **still on the frontier**, so `[owner_pos[c], owner_pos[c] + ell(c))` is a frontier interval distinct from $x$'s interval (which contains `dst`). Hence `[src, src + ell(c))` and `[dst, dst + ell(c))` are **strictly disjoint** (no overlapping `memmove` ever arises).
   Finally, every leaf write and every deferred copy whose destination lies inside `owner_pos[c]` is generated while expanding $c$ or a descendant of $c$, which occurs **strictly later** in the reverse scan than any ancestor $x$ that enqueued a copy with source `owner_pos[c]`. Replaying `copies` in LIFO order therefore ensures that whenever `(owner_pos[c], dst, ell(c))` executes, `buf[owner_pos[c] .. owner_pos[c] + ell(c))` already contains the complete final string $\operatorname{val}(c)$. By induction on topological order of $c$, the output equals $\operatorname{val}(r)$. $\square$

### Obstruction: Failure of Consecutive-Operand / Last-Use Ownership
A stateless last-use / consecutive-operand owner test (which claims a node on its first seen side-consecutive block without a persistent discovery table) **fails** on phase-SLPs as soon as $k = 2$ and a shared prefix $U$ is also used outside the phase.

- **Minimal witness ($k = 2$, 4 alphabet leaves):** $\mathcal{A} = \{a, b, c, d\}$, $U = \langle a; b \rangle$, $p_1 = \langle U; c, d \rangle$ (children $(p_1, 0) = Uc$, $(p_1, 1) = Ud$), $X = \langle c; d \rangle$, $Y = \langle U; X \rangle$, $Z = \langle (p_1, 0); (p_1, 1) \rangle$, $r = \langle Y; Z \rangle$ expanding to `abcdabcabd`.
- In reverse topological order $r, Z, Y, X, (p_1, 1), (p_1, 0), U$, left-operand references to $U$ occur at $Y$, then $(p_1, 1)$, then $(p_1, 0)$, with $X = \langle c; d \rangle$ intervening between $Y$ and $(p_1, 1)$. A consecutive-side test double-claims $U$ at $(p_1, 1)$ instead of enqueuing a copy from $Y$'s claim. First-encounter ownership via `owner_pos` enqueues both copies and reproduces `abcdabcabd` exactly (`check_last_use_consecutive_failure_witness`).

---

## Law 2: Exact Multiplicity Copy-Delta Law

**Theorem.** Let $\mathcal{G}_0$ be a reachable binary or phase-SLP in which a non-terminal definition $U = X \cdot Y$ with $d \in \{0, 1, 2\}$ non-terminal operands (and $2 - d$ leaf operands) appears as $m \ge 2$ distinct single-use physical nodes $U^{(1)}, \dots, U^{(m)}$, each referenced once by distinct reached parents (for instance, $m$ separate binary rules $U^{(i)} \cdot V_i$). Let $\mathcal{G}_1$ be obtained by merging $U^{(1)}, \dots, U^{(m)}$ into one shared node $U$ (with all $m$ parents now pointing to $U$, as in an $m$-child phase rule $\langle U; V_1, \dots, V_m \rangle$). Assuming the remaining subgraph is unchanged and reachable, the change in total deferred copies under first-encounter reverse-scan ownership is **exactly**
$$\Delta Q := Q_{\text{total}}(\mathcal{G}_1) - Q_{\text{total}}(\mathcal{G}_0) = (m - 1)(1 - d).$$

**Proof.** Merging $m$ identical single-use definitions into one removes $m - 1$ reached non-terminal nodes ($\Delta |V_{\text{reach}}| = -(m - 1)$) and removes $m - 1$ copies of the $2 - d$ leaf references inside $U$'s definition ($\Delta A_{\text{total}} = -(m - 1)(2 - d)$). By Law 1 ($Q_{\text{total}} = |V_{\text{reach}}| + 1 - A_{\text{total}}$),
$$\Delta Q = \Delta |V_{\text{reach}}| - \Delta A_{\text{total}} = -(m - 1) + (m - 1)(2 - d) = (m - 1)(1 - d). \quad \square$$

**Consequences:**
- $d = 0$ (both children of $U$ are leaves): $\Delta Q = +(m - 1)$ (sharing trades $2(m - 1)$ leaf writes for $m - 1$ deferred copies).
- $d = 1$ (one leaf, one non-terminal): $\Delta Q = 0$ (copy count invariant).
- $d = 2$ (both children non-terminal): $\Delta Q = -(m - 1)$ (sharing **strictly reduces** deferred copies).
- Setting $m = 2$ recovers the binary deduplication formula $1 - d$ reported in `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `0212-chatgpt.md` §3.

---

## Law 3: Storage-Capacity Separation Between Binary SLPs and Phase-SLPs

In a binary SLP, each non-terminal occupies one 2-operand record (comparable in width to a deferred-copy command `(src, dst, len)`), so $Q \le s$ guarantees that the deferred-copy queue fits in-place inside consumed binary records. On an $n$-ary phase-SLP, three exact boundaries separate phase storage from binary storage:

1. **Per-phase local burst of $2k$ copies (failure of per-phase header queuing):**
   For every $k \ge 1$, there exists a phase-SLP containing a phase $p = \langle U; V_1, \dots, V_k \rangle$ with $k$ reached children whose expansion emits **$2k$ deferred copies** during phase $p$ alone (when $U$ and every $V_1, \dots, V_k$ were already claimed by higher phases in the reverse scan). Hence any buffer scaled to the number of consumed *phase headers* overflows by a factor of $\Theta(k)$.
2. **Global child-count bound vs. slot-width obstruction:**
   Globally, $Q \le s_{\text{children}}$ still holds at every step (by Law 1, because every prior claim that causes a local copy in $p$ consumed a slot in an earlier node without emitting a copy). However, each phase child stores only **1 operand reference** $v_{p,i}$ (plus $1/k_p$ of $u_p$), whereas a deferred-copy command carries `(src, dst, len)` ($\ge 2$–$3$ words). Because $Q = s_{\text{children}}$ is tightly attained (Law 1), reusing consumed phase-child operand slots in-place overflows whenever command width exceeds single-operand slot width.
3. **Per-child ownership-table lower bound:**
   Every reached phase child $(p, i)$ expands to a distinct non-terminal occurrence with its own output offset `owner_pos[p, i]` (and potentially multiple parents copying from `owner_pos[p, i]`). Ownership offsets cannot be collapsed to one slot per phase $p$ whenever $m_p \ge 2$; the ownership table requires $\Theta(|\mathcal{V}_{\text{nt}}|)$ slots, matching a binary SLP of the same virtual size.

---

## Law 4: Three-Regime $L$-Threshold Inlining Composition Law

Fix an inline length threshold $L \ge 1$ so that every word of length $\le L$ belongs to the leaf set $\mathcal{A}$ and every word of length $> L$ is a non-terminal. For any phase $p = \langle U; V_1, \dots, V_k \rangle$ (with $|V_i| \ge 1$ for all $i$), partition $\{1, \dots, k\} = I_{\text{short}} \sqcup I_{\text{long}}$ by $I_{\text{short}} = \{i : |U| + |V_i| \le L\}$ and $I_{\text{long}} = \{i : |U| + |V_i| > L\}$. Exactly one of three regimes holds:

| Regime | $U \in \mathcal{A}$? | Short children $I_{\text{short}}$ | Long children $I_{\text{long}}$ | Deferred copies of $U$ from $m_{\text{long}}$ reached long children |
|---|---|---|---|---|
| **1. $|U| < L$** | Yes (inline leaf) | Materialise directly as leaves $U \cdot V_i \in \mathcal{A}$; decoupled from $p$ | Trimmed phase $p' = \langle U; (V_i)_{i \in I_{\text{long}}} \rangle$ | **$0$** (every reached long child writes leaf $U$ directly) |
| **2. $|U| = L$** | Yes (inline leaf) | $\emptyset$ (since $|U| + |V_i| \ge L + 1$) | All $k$ children | **$0$** (boundary case: all children long, yet $U$ is still a leaf!) |
| **3. $|U| > L$** | No (non-terminal) | $\emptyset$ | All $k$ children | **$\ge m_{\text{long}} - 1$** ($m_{\text{long}} - 1$ if $U$ first claimed inside $p$; $m_{\text{long}}$ if claimed earlier) |

**Proof.** Immediate from the threshold rule $w \in \mathcal{A} \iff |w| \le L$ and Law 1: whenever $U \in \mathcal{A}$ (Regimes 1 and 2, i.e. $|U| \le L$), every left-operand reference to $U$ in $p'$ takes the leaf-write branch ($A \leftarrow A + 1$, $Q$ unchanged), generating zero deferred copies of $U$. In Regime 1, replacing each $i \in I_{\text{short}}$ by a leaf in $\mathcal{A}$ eliminates its non-terminal node and both operand references entirely. In Regime 3 ($U \notin \mathcal{A}$), at most one of the $m_{\text{long}}$ reached children can claim `owner_pos[U]`; the remaining $\ge m_{\text{long}} - 1$ children each enqueue a deferred copy of $U$. $\square$

---

## Law 5: $O(1)$ Expansion Dispatch vs. Nested Weighted-Transducer Chain-Depth Obstruction

Suppose a phase child $(p, i)$ is referenced as an operand (either shared prefix $U'$ or loser $V'_j$) of a later phase rule $p'$. The cost of **dispatching** $(p, i)$ splits sharply between whole-word reverse-scan expansion and random-access transducer evaluation:

1. **Positive law ($O(1)$ dispatch for reverse-scan string expansion):**
   Assign each phase child $(p, i)$ a dense integer ID `cid` with flat arrays `phase_of[cid] = p`, `loser_of[cid] = v_{p,i}`, and `prefix_of[p] = u_p`. When expanding any parent rule $p'$ that contains `cid` as prefix or loser, the reverse scan checks `owner_pos[cid]` in $O(1)$ time without inspecting $p$; when the scan later reaches `cid`, it looks up `prefix_of[phase_of[cid]]` and `loser_of[cid]` in two $O(1)$ table reads. Total work across the entire scan is $\Theta(|V_{\text{reach}}|)$ — strict $O(1)$ per reached virtual child, independent of nesting depth $d$.

2. **Obstruction ($\Omega(d)$ lower bound for unmaterialized nested weighted-transducer evaluation):**
   Let $\mathcal{T} = (Q_{\mathcal{T}}, \Sigma, \delta, \omega)$ be the 2-state parity transducer with $Q_{\mathcal{T}} = \{0, 1\}$, $\Sigma = \{a, b\}$,
   $$\delta(q, a) = q,\quad \omega(q, a) = q, \qquad \delta(q, b) = 1 - q,\quad \omega(q, b) = 1 - q.$$
   For any nesting depth $d \ge 1$, form the nested phase-SLP
   $$p_1 = \langle u_1;\, a, b \rangle, \qquad p_t = \langle u_t;\, (p_{t-1}, 0),\, (p_{t-1}, 1) \rangle \quad (2 \le t \le d),$$
   so that $\operatorname{val}(p_d, 0) = u_d u_{d-1} \cdots u_1 a$, where each $u_t \in \{a, b\}$. Suppose a data structure stores only $\Phi(u_t)$ at each phase header $p_t$ and does **not** materialize child summaries $\Phi(p_t, i)$ (nor any auxiliary aggregate of deeper headers).

   **Claim:** Computing $\Phi(p_d, 0)(q)$ for any entering state $q \in \{0, 1\}$ requires inspecting **all $d$ phase headers** ($\Omega(d)$ operations).

   **Proof (adversary argument):** Start from the all-$a$ instance $u_1 = \dots = u_d = a$, which has exit state $\delta(q, a^{d+1}) = q$. If an evaluation algorithm fails to inspect phase header $p_t$ for some $t \in \{1, \dots, d\}$, flip $u_t$ from $a$ to $b$. Since $\delta(\cdot, b)$ is the involution $q \mapsto 1 - q$ commuting with $\delta(\cdot, a) = \mathrm{id}$, flipping $u_t$ flips the exit state from $q$ to $1 - q$ for **every** entering state $q \in \{0, 1\}$. No algorithm that inspects fewer than $d$ headers can distinguish the two instances. $\square$

   **Trade-off:** Restoring $O(1)$ random-access evaluation of $\Phi(p_t, i)$ requires materialising a child summary at $(p_t, i)$ of size proportional to $|\operatorname{im}(\delta_{u_t})|$ (the number of reachable exits of $u_t$): $O(1)$ when $u_t$ is synchronizing ($|\operatorname{im}(\delta_{u_t})| = 1$), and $|Q_{\mathcal{T}}|$ (zero reduction over a binary rule) whenever $\delta_{u_t}$ is bijective, as in the parity transducer above.

---

## Verification Summary

All five laws, tight witnesses, and obstructions are checked automatically by `library/realisations/phase-slp-checker/check_phase_slp.py`:
- Squaring chain ($n \in \{2, 3, 5, 10\}$): exact $Q/s = 1.0$, $Q_{\text{total}} = n - 1$.
- Minimal $k = 2$ non-consecutive left-reference witness: breaks consecutive-operand ownership, exact under first-encounter scan.
- Single-phase burst ($k \in \{1, 2, 3, 5, 8\}$): exact $2k$ local copies in one phase while global $Q \le s$ holds.
- Multiplicity copy-delta ($m \in \{2, \dots, 6\}$, $d \in \{0, 1, 2\}$): exact $\Delta Q = (m - 1)(1 - d)$ across all 15 pairs.
- $L$-threshold inlining ($L = 6$): exact match across $|U| = 3 < L$, $|U| = 6 = L$, and $|U| = 7 > L$.
- 2,000 randomized phase-SLPs (6,126 virtual expansions): 0 invariant, disjointness, or reconstruction failures.
- Nesting depth $d = 50$ expansion dispatch (`dispatch_ops == s_total`) and $d \in \{1, \dots, 20\}$ parity-chain sensitivity across every level $t$ and every entering state $q \in \{0, 1\}$.
