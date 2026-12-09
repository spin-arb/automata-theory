# Bad-stretch localisation, uniform-cycle-mean affine collapse, and RLE1 pair-graph SCC classification

- **id:** `wfst-localisation-and-uniform-mean`
- **kind:** `law` (with constructive algorithms, counterexample separation, and worked RLE1 classification)
- **notation:**
  - $T = (Q, \Sigma, \delta, w)$: finite deterministic additive-weight transducer with state set $Q$, finite alphabet $\Sigma$, transition function $\delta: Q \times \Sigma \to Q$, and integer edge weight $w: Q \times \Sigma \to \mathbb{Z}$, extended additively to $\Sigma^*$ by $w(s, \varepsilon) = 0$ and $w(s, ua) = w(s, u) + w(\delta(s, u), a)$.
  - $X_\$ = X\$$: length-$n$ text $X \in \Sigma^n$ terminated by a unique least sentinel $\$ \notin \Sigma$ at index $n$; $\mathrm{SA}[0 \dots n]$ its suffix array, $\mathrm{rank} = \mathrm{SA}^{-1}$, $\mathrm{BWT}[i] = X_\$[\mathrm{SA}[i] - 1 \bmod (n+1)]$, $r$ the number of maximal equal-letter runs in $\mathrm{BWT}$.
  - $Z(0) = 0$, $Z(p+1) = Z(p) + w(s_p, X[p])$: cumulative decoded output offsets along the global run $s_0 = q_0$, $s_{p+1} = \delta(s_p, X[p])$.
  - $G_{\mathrm{pair}}$: comparable-pair graph on ordered state pairs $(s, t) \in Q^2$ with labelled edges $(s, t) \xrightarrow{a} (\delta(s, a), \delta(t, a))$ carrying relative weight $\Delta((s, t) \xrightarrow{a} \cdot) = w(t, a) - w(s, a) \in \mathbb{Z}$; $P = |V(G_{\mathrm{pair}}^{\mathrm{reach}})|$ the number of reachable comparable-pair vertices.
  - $M(\pi) = \{j : \Delta(e_j) \neq 0\}$: marked edges of a pair-graph walk $\pi$; $B(\pi)$: union of all closed subwalks $[a, b)$ containing a marked edge; $U(\pi) = M(\pi) \setminus B(\pi)$: uncovered marked edges; $\mathcal{C}(\pi)$: maximal contiguous intervals partitioning $B(\pi)$.
  - $T_B$: concatenation of the pairwise-disjoint retained text factors across all LF chains; $g_B$ (resp. $g_B^{\mathrm{RL}}$): size of a straight-line program (SLP) (resp. run-length SLP) generating $T_B$.
  - $H$ (or $H_{\mathrm{lin}}$): number of maximal equal-letter blocks $x^L$ of length $L \ge 4$ in $X$; $H_{\mathrm{cyc}}$: cyclic backward-search count $\sum_x (|I_{\mathrm{cyc}}(x^4)| - |I_{\mathrm{cyc}}(x^5)|)$.
- **standing:** `independently-proved` (Theorems 1–4 and all propositions proved in full below) and `computational-evidence` (all 7 frozen verification suites pass in 3.21 s via `library/realisations/wfst_localisation_and_uniform_mean_check.py`).
- **statement:** Four interlocking results govern relative-offset sampling across multi-stretch LF adjacency chains of deterministic additive-weight transducers, separating what a reader already knows at a cut from what a record must supply:
  1. **Closed-walk-union localisation (Theorem 1):** Retaining $B(\pi)$ equals the union of active first-to-last vertex spans, decomposes into $\le P$ maximal intervals and $\le P - 1$ uncovered marked edges per chain (both bounds simultaneously sharp on an explicit WFST+LF family), projects pairwise disjointly to lower-SA text coordinates across all $\le r - 1$ chains, and gives exact reconstruction in $O(Pr + |Q| g_B)$ words with $O(\log P)$ Model-B chain-boundary lookup.
  2. **Uniform-cycle-mean affine collapse & 3-rung cohomology (Theorem 2):** On any nontrivial strongly connected component $C$ of $G_{\mathrm{pair}}$, an exact affine + potential law $\Delta(\pi) = \lambda j + h(v_j) - h(v_0)$ holds on **every** walk (periodic or aperiodic) iff every directed (equivalently simple) cycle has mean $\lambda$, iff $[\Delta] = \lambda[\mathbf{1}] \in H^1(C; \mathbb{R})$. This trichotomises every SCC into Rung 0 (zero holonomy), Rung 1 (aperiodic uniform-mean affine collapse), and Rung 2 (multi-slope cocycle, reducible via a rooted spanning arborescence to $\le \beta_1(C) - 1$ active co-tree Birkhoff sums), decidable with exact integer or two-cycle certificates in **$O(|V_C| + |E_C|)$ linear time**.
  3. **Four-run Fibonacci separation (Theorem 3):** On the doubled terminated Fibonacci family $T_k = V_k \# V_k \$$ ($r = 4$ for every $k \ge 5$, $V_k$ fourth-power-free, $g^{\mathrm{RL}} \ge 1 + \log_5 |V_k| = \Omega(\log m)$), the exact same marked bad stretch collapses to $O(1)$ space and $O(1)$ Model-C BWT-row queries under a Rung-1 transducer, while forcing $\Omega(\log m)$ RLSLP rules in any increment-grammar representation under a Rung-2 transducer.
  4. **RLE1 pair-graph SCC classification and seam sensitivity (Theorem 4):** For every alphabet $\Sigma \subset \mathbb{Z}_{\ge 0}$ of size $q \ge 2$, the off-diagonal pair graph of the minimal $(3q+2)$-state RLE1 length transducer has **exact** $2q + 1$ nontrivial SCCs: $2q$ isolated unary Rung-0 5-cycles (phase $\pm 2 \bmod 5$) and one central Rung-2 SCC $C_{\mathrm{cen}}$ with $|V| = 8q + 2$, $|E| = 2q^2 + 8q$, $\beta_1 = 2q^2 - 1$, and exact extreme cycle-mean spectrum $\mu_{\max} = -\mu_{\min} = (x_{\max} - x_{\min}) / 8$ (certified by an explicit closed-form potential). Internal runs of length $1, 2, 3$ unconditionally synchronise every entering pair, localising RLE1 to $H$ long homopolymers ($\le r - 1 + 6H$ segments). On cyclic blocks, $H_{\mathrm{lin}}$ differs from $H_{\mathrm{cyc}}$ by $[a \ge 4] + [b \ge 4] - [a + b \ge 4]$, and primary-row rotation witnesses prove that $(r, H_{\mathrm{cyc}}, H_{\mathrm{lin}})$ is an upper bound rather than an exact sample invariant.
- **hypotheses:** Finite deterministic total additive-weight transducers over $\mathbb{Z}$ (no $\varepsilon$-transitions); terminated texts $X_\$ = X\$$ with unique least sentinel $\$$ for LF chains (cyclic primitive words without sentinel for Theorem 4(3)).
- **sources:**
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781:research/synthesis/rle1-boundary-state-pilot/README.md`)
  - `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568:docs/journal/2026-12-08-exchange/1538-claude.md`, `1600-chatgpt.md`, `1600-claude.md`, `1621-chatgpt.md`, `1621-claude.md`
  - `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568:docs/journal/2026-12-08-routing-and-spelling/affine_toehold_check.py`, `bad_stretch_check.py`
- **dependencies:** `sources/registry.tsv`, `docs/REMIT.md`, `library/realisations/wfst_localisation_and_uniform_mean_check.py`.

---

## 0. Preliminaries: LF Adjacency Chains and Reader Access Models

### 0.1 Exact LF chain decomposition

For a terminated text $X_\$ = X\$$ ($|X| = n \ge 0$, $\$ < a$ for all $a \in \Sigma$), define the directed **forward adjacency graph** on vertex set $V_{\mathrm{adj}} = \{0, \dots, n - 1\}$ (where vertex $i$ represents the SA-adjacent pair $(p_i, q_i) = (\mathrm{SA}[i], \mathrm{SA}[i+1])$): draw a directed edge $i \to \mathrm{rank}[p_i + 1]$ whenever $p_i, q_i < n$, $X[p_i] = X[q_i]$, and $\mathrm{rank}[q_i + 1] = \mathrm{rank}[p_i + 1] + 1$.

**Proposition 0.1 (Chain and edge counts, Proved).**
The forward adjacency graph is a disjoint union of exactly $r - 1$ directed paths (counting length-0 isolated vertices as chains), with exactly $(n + 1) - r$ directed edges in total.

*Proof.* Along any edge $i \to k = \mathrm{rank}[p_i + 1]$, we have $\mathrm{SA}[k] = p_i + 1$ and $\mathrm{SA}[k + 1] = q_i + 1$, with $\mathrm{BWT}[k] = X[p_i] = X[q_i] = \mathrm{BWT}[k + 1]$. Conversely, whenever $k \in \{0, \dots, n - 1\}$ satisfies $\mathrm{BWT}[k] = \mathrm{BWT}[k + 1]$, uniqueness of $\$$ ensures both $\mathrm{SA}[k], \mathrm{SA}[k+1] \ge 1$, so $p = \mathrm{SA}[k] - 1 < n$ and $q = \mathrm{SA}[k+1] - 1 < n$ share $X[p] = X[q]$, and order-preservation of $\mathrm{LF}$ on equal BWT symbols yields $\mathrm{rank}[q] = \mathrm{rank}[p] + 1$, giving the unique edge $\mathrm{rank}[p] \to k$. Hence edges biject with equal-letter BWT adjacencies $\{k \in [0, n-1] : \mathrm{BWT}[k] = \mathrm{BWT}[k+1]\}$, whose cardinality is $n - (r - 1) = (n + 1) - r$. Since every vertex has in-degree $\le 1$ and out-degree $\le 1$, and $p_i$ strictly increases along every edge (acyclic), the graph is a vertex-disjoint union of $n - ((n + 1) - r) = r - 1$ directed paths. $\blacksquare$

Along any chain of length $m \ge 1$ starting at $(p, q)$, its $j$-th vertex ($0 \le j \le m$) is $(p + j, q + j)$ with common factor $u = X[p \dots p+m-1] = X[q \dots q+m-1]$, realised pair walk $\pi = (v_0, \dots, v_m)$ where $v_j = (s_{p+j}, s_{q+j})$, and **relative offset**
$$D(j) := Z(q + j) - Z(p + j) = D(0) + w(s_q, u[0 \dots j-1]) - w(s_p, u[0 \dots j-1]).$$

### 0.2 Reader Access Models (charging every hidden lookup)

Any claim about "evaluating $D(j)$ or $Z(p)$ from a record" must state explicitly what the reader already holds at query time:

| Model | What the reader already knows at a cut | What the record supplies | Hidden costs explicitly charged |
|---|---|---|---|
| **Model A (Single known stretch)** | `(stretch_id, local_offset_j)` inside one known stretch | Base offset + within-stretch law (constant, periodic-affine, uniform-mean, or SLP) | None for stretch lookup; for a periodic stretch of period $\ell$, lap $k = \lfloor (j - \mu\ell)/(h\ell) \rfloor$ and phase $v = (j - \mu\ell) \bmod (h\ell)$ cost $O(1)$ arithmetic |
| **Model B (Known chain coordinate)** | `(chain_id, j)` along a multi-stretch chain of length $m$ | Chain boundary table + per-segment descriptors + shared $G_B$ (if any) | Predecessor search on the chain's boundary array ($O(\log K_c)$ for $K_c$ segments; $O(\log P)$ under Theorem 1) + within-segment evaluation + endpoint state lookup if potential $h$ is non-constant |
| **Model C (BWT row $i$ or text cut $p$)** | Only a BWT row $i \in [0, n]$ or text position $p \in [0, n]$ | Everything in Model B plus navigation/localisation index | Mapping $i$ or $p \mapsto (\text{chain\_id}, j)$ (e.g. sampled SA/ISA, LF walk, or Rauzy/grammar navigation) and recovering $v_j$ when needed; **never free** unless LF has closed-form inversion |

---

## 1. Theorem 1: Closed-Walk-Union Localisation and Single-State SLP Reconstruction

**Statement (Proved, Sharp).**
Let $\pi = (v_0 \xrightarrow{e_0} v_1 \xrightarrow{e_1} \cdots \xrightarrow{e_{m-1}} v_m)$ be a walk of length $m \ge 0$ in a finite weighted digraph $G$ with $P$ vertices, marked edge set $M(\pi) = \{j : \Delta(e_j) \neq 0\}$, visited vertex set $V_{\mathrm{vis}} = \{v_0, \dots, v_m\}$, and first/last visit indices $\mathrm{first}(v) = \min\{i : v_i = v\}$, $\mathrm{last}(v) = \max\{i : v_i = v\}$. Define the **recurrent-drift set**
$$B(\pi) := \bigcup \bigl\{ [a, b) : 0 \le a < b \le m,\; v_a = v_b,\; [a, b) \cap M(\pi) \neq \emptyset \bigr\},$$
its decomposition $\mathcal{C}(\pi)$ into maximal contiguous integer intervals, and the **uncovered marked edges** $U(\pi) := M(\pi) \setminus B(\pi)$.

1. *(Vertex-span identity and linear-time extraction.)*
   $$B(\pi) = \bigcup_{\substack{v \in V_{\mathrm{vis}} \\ [\mathrm{first}(v),\, \mathrm{last}(v)) \cap M(\pi) \neq \emptyset}} [\mathrm{first}(v),\, \mathrm{last}(v)).$$
   Consequently $\mathcal{C}(\pi)$ and $U(\pi)$ are computable in $O(m)$ time by one scan and a difference-array sweep.
2. *(Exact component and exception bounds.)*
   $$|\mathcal{C}(\pi)| \le |V_{\mathrm{vis}}| \le P, \qquad |U(\pi)| \le |V_{\mathrm{vis}}| - 1 \le P - 1.$$
   Moreover, every $j \in U(\pi)$ is a vertex-cut of $\pi$: $\{v_0, \dots, v_j\} \cap \{v_{j+1}, \dots, v_m\} = \emptyset$.
3. *(Simultaneous sharpness on WFST LF chains.)* For every $P \ge 1$, there exists a deterministic additive-weight transducer $T_P$ over a fixed 3-letter alphabet $\{0, 1, \#\}$ ($|Q| = P + 1$) and text $W_P \# W_P \$$ ($W_P = (01)^{P-1} 0$) whose unique matched LF chain visits $P$ comparable-pair vertices and attains **both** $|\mathcal{C}(\pi)| = P$ **and** $|U(\pi)| = P - 1$ simultaneously.
4. *(Pairwise-disjoint text projection and single-state SLP bound.)* Across all $\le r - 1$ nonempty LF chains of $X_\$$:
   - The lower-SA text projections $[p_c + l, p_c + r) \subseteq \{0, \dots, n - 1\}$ of all retained components $[l, r) \in \mathcal{C}(\pi_c)$ across all chains $c$ are **strictly pairwise disjoint**.
   - Concatenating the retained text factors $X[p_c + l \dots p_c + r - 1]$ into a single string $T_B$ and annotating each symbol $A$ of an SLP $G_B$ (size $g_B$) for $T_B$ with its **single-state** action $(\delta(\cdot, \mathrm{val}(A)), w(\cdot, \mathrm{val}(A))) : Q \to Q \times \mathbb{Z}$ yields an exact Model-B data structure of
     $$O\bigl(P r + |Q| g_B\bigr) \text{ words}$$
     answering any known chain coordinate `(chain_id, j)` in $O(\log P)$ boundary predecessor time plus either $O(1)$ (outside $B$) or $O(\mathrm{height}(G_B))$ (inside $B$).
   - *(RLSLP extension.)* If $G_B$ is an RLSLP of size $g_B^{\mathrm{RL}}$ with power rules $A \to B^k$, each power rule stores the single-state functional-graph rho-decomposition of $\delta(\cdot, B)$ in $O(|Q|)$ words, supporting $w(s, B^t)$ evaluation in $O(\log t)$ squarings (or $O(\min(t, |Q|))$ transient steps plus $O(1)$ cycle multiplication), preserving $O(P r + |Q| g_B^{\mathrm{RL}})$ total space.

### Proof

*(1)* If $v \in V_{\mathrm{vis}}$ has $[\mathrm{first}(v), \mathrm{last}(v)) \cap M(\pi) \neq \emptyset$, then since $v_{\mathrm{first}(v)} = v = v_{\mathrm{last}(v)}$, this interval is itself a closed subwalk containing a mark, hence a subset of $B(\pi)$. Conversely, any closed subwalk $[a, b)$ with $v_a = v_b = v$ and a mark $j \in [a, b)$ satisfies $\mathrm{first}(v) \le a \le j < b \le \mathrm{last}(v)$, so $j \in [\mathrm{first}(v), \mathrm{last}(v))$ and $[a, b) \subseteq [\mathrm{first}(v), \mathrm{last}(v))$.

*(2)* By (1), $B(\pi)$ is a union of at most $|V_{\mathrm{vis}}|$ intervals, hence has at most $|V_{\mathrm{vis}}| \le P$ connected components. For any $j \in U(\pi)$, if some vertex $v$ occurred at both $a \le j$ and $b \ge j + 1$, then $[a, b)$ would be a closed subwalk containing the marked edge $j$, contradicting $j \notin B(\pi)$. Thus $\{v_0, \dots, v_j\} \cap \{v_{j+1}, \dots, v_m\} = \emptyset$. Ordering $U(\pi) = \{j_1 < \dots < j_u\}$, the $u + 1$ nonempty segments $[0, j_1], [j_1+1, j_2], \dots, [j_u+1, m]$ have pairwise disjoint nonempty vertex sets, giving $u + 1 \le |V_{\mathrm{vis}}|$, i.e. $|U(\pi)| \le |V_{\mathrm{vis}}| - 1 \le P - 1$.

*(3)* Order the alphabet $\$ < \# < 0 < 1$, let $W_P = (01)^{P-1} 0$ (length $2P - 1$), and set $X = W_P \# W_P$. Let $Q = \{0, 1, \dots, P\}$, start state $q_0 = 0$, with transitions/weights: from state $0$, letters $0, 1$ give $(0, 0)$ and $\#$ gives $(1, 0)$; from state $k \in \{1, \dots, P\}$, letter $0$ gives $(k, 1)$, letter $1$ gives $(\min(k+1, P), 1)$, and $\#$ gives $(k, 1)$. Because $\# < 0, 1$ and $\$$ is unique least, suffixes $W_P[j:]\$$ and $W_P[j:]\# W_P \$$ are adjacent in $\mathrm{SA}$ for all $0 \le j \le 2P - 1$, producing one matched LF chain of $2P - 1$ edges along $W_P$. Copy 1 stays in state $0$ (weight $0$); copy 2 enters $W_P$ in state $1$ and visits $1, 1, 2, 2, \dots, P, P$ (weight $1$ on every edge). Every edge is marked; the pair vertices are $(0,1),(0,1),(0,2),(0,2),\dots,(0,P),(0,P)$, whose active spans are $[2k, 2k+1)$ for $k = 0, \dots, P - 1$. Thus $\mathcal{C}(\pi) = \{[0,1), [2,3), \dots, [2P-2, 2P-1)\}$ ($|\mathcal{C}| = P$) and $U(\pi) = \{1, 3, \dots, 2P-3\}$ ($|U| = P - 1$).

*(4)* Every chain edge at SA rank $i$ has first coordinate $p = \mathrm{SA}[i]$. Because $\mathrm{SA}$ is a bijection on $\{0, \dots, n\}$, each text position $p \in \{0, \dots, n-1\}$ appears as $\mathrm{SA}[i]$ for a unique rank $i = \mathrm{rank}[p]$, so $p$ can serve as the first coordinate of at most one edge across all chains. Since $p$ advances by $+1$ along each chain, every component $[l, r)$ projects to the contiguous interval $[p_c + l, p_c + r)$, and these intervals are strictly pairwise disjoint across all components and all chains. Outside $B(\pi_c) \cup U(\pi_c)$, every edge has $\Delta = 0$, so $D(j)$ is constant on every maximal gap; storing the $\le P$ retained-component descriptors `(l, r, D(l), cpos, (s, t))` and $\le P$ constant-gap anchors per chain gives $\le 2P$ boundary entries per chain (hence $O(Pr)$ total words across $\le r - 1$ chains and $O(\log P)$ binary search per Model-B query). Inside component $[l, r)$ starting at `cpos` in $T_B$ with entering pair $(s, t)$, for any $j \in [l, r]$,
$$D(j) = D(l) + w\bigl(t,\, T_B[\mathrm{cpos} \dots \mathrm{cpos} + j - l - 1]\bigr) - w\bigl(s,\, T_B[\mathrm{cpos} \dots \mathrm{cpos} + j - l - 1]\bigr),$$
evaluated by two single-state descents in $G_B$ (costing $O(\mathrm{height}(G_B))$ time and $O(|Q| g_B)$ total storage, since pair states are stored only in the $O(Pr)$ component descriptors). $\blacksquare$

**Verification (Checked):** Suites 1 and 2 of `wfst_localisation_and_uniform_mean_check.py` verify (1)–(2) exhaustively on all $167{,}961$ abstract 3-vertex walks of length $0 \dots 6$, verify (3) on the explicit WFST+LF family for $P = 1 \dots 12$, and verify (4) on $31{,}670$ random-WFST trace offsets plus $5{,}400$ full-text multi-chain BWT offsets across $2{,}039$ chains ($167$ pairwise-disjoint retained components).

---

## 2. Theorem 2: Uniform-Cycle-Mean Affine Collapse, Linear-Time Certifier, and 3-Rung Cohomology

**Statement (Proved).**
Let $C = (V_C, E_C)$ be any nontrivial strongly connected component ($E_C \neq \emptyset$) of $G_{\mathrm{pair}}$, with integer edge weights $\Delta: E_C \to \mathbb{Z}$. Let $\mu_{\min}(C)$ and $\mu_{\max}(C)$ denote the minimum and maximum directed cycle means in $C$, and let $H^1(C; \mathbb{R}) := \mathbb{R}^{E_C} / \operatorname{im}(\partial^0)$ be the first cellular cohomology of $C$ (where $(\partial^0 h)(u \to v) = h(v) - h(u)$), of dimension $\beta_1(C) = |E_C| - |V_C| + 1$.

1. *(Uniform-cycle-mean affine criterion.)* The following are equivalent:
   - **(i)** There exist $\lambda \in \mathbb{R}$ and $h: V_C \to \mathbb{R}$ such that every directed walk $\pi: v_0 \xrightarrow{u} v_j$ of length $j \ge 0$ in $C$ satisfies $\Delta(\pi) = \lambda j + h(v_j) - h(v_0)$.
   - **(ii)** Every directed cycle $\gamma$ in $C$ has mean weight $\Delta(\gamma) / |\gamma| = \lambda$.
   - **(iii)** Every simple directed cycle $\gamma$ in $C$ has mean weight $\Delta(\gamma) / |\gamma| = \lambda$ (i.e. $\mu_{\min}(C) = \mu_{\max}(C) = \lambda$).
   - **(iv)** $[\Delta] = \lambda [\mathbf{1}]$ in $H^1(C; \mathbb{R})$, where $\mathbf{1}(e) = 1$ for all $e \in E_C$.

   When (i)–(iv) hold, $\lambda = a / b \in \mathbb{Q}$ ($\gcd(a, b) = 1$, $b > 0$) has denominator $b$ dividing $\gcd\{|\gamma| : \gamma \text{ cycle in } C\}$ (in particular $b \le |V_C|$), and fixing $h(v^*) = 0$ makes $h$ unique with $b \cdot h(v) \in \mathbb{Z}$ for all $v \in V_C$.
2. *(3-rung cohomological classification & rooted-arborescence Birkhoff normal form.)* Every nontrivial SCC $C$ lies in exactly one rung:
   - **Rung 0 (Twinning / zero holonomy):** $\mu_{\min} = \mu_{\max} = 0$, $[\Delta] = 0$; $\Delta(\pi) = h(v_j) - h(v_0)$ with $h: V_C \to \mathbb{Z}$ (bounded relative offset, gauge-removable).
   - **Rung 1 (Aperiodic uniform-mean affine collapse):** $\mu_{\min} = \mu_{\max} = \lambda \neq 0$, $[\Delta] = \lambda[\mathbf{1}]$; $\Delta(\pi) = \lambda j + h(v_j) - h(v_0)$ for **every** walk in $C$, including completely aperiodic inputs, requiring **zero** period table and **zero** input grammar. (If $h$ is constant, $\Delta(\pi) = \lambda j$ needs only $j$; if $h$ is non-constant, endpoint state localisation $v_j$ must be charged in Models B/C.)
   - **Rung 2 (Multi-slope cocycle):** $\mu_{\min} < \mu_{\max}$, $\dim \operatorname{span}\{[\Delta], [\mathbf{1}]\} = 2$. Choosing any rooted directed spanning arborescence $T$ from a root $v^* \in V_C$ and any root-entering edge $e^* = (u^* \to v^*) \in E_C \setminus T$ (guaranteed to exist since $C$ is strongly connected and nontrivial), setting $\lambda_0$ to the mean of the directed cycle $P_{u^*} \cdot e^*$ and $h_T(v) := \Delta(P_v) - \lambda_0 |P_v|$ gauges $\kappa'(e) := (\Delta(e) - \lambda_0) + h_T(\mathrm{src}(e)) - h_T(\mathrm{dst}(e))$ to vanish on all $|V_C| - 1$ edges of $T$ **and** on $e^*$, yielding for every walk $\pi: v_0 \to v_j$ of length $j$:
     $$\Delta(\pi) = \lambda_0 j + h_T(v_j) - h_T(v_0) + \sum_{e \in E_C \setminus (T \cup \{e^*\})} \kappa'(e)\, N_e(\pi),$$
     a Birkhoff sum of **at most $\beta_1(C) - 1$** co-tree edge-traversal counts $N_e(\pi)$.
3. *(Linear-time certifying decision algorithm.)* The rung of $C$ is decidable in **$O(|V_C| + |E_C|)$ time** (without $O(|V_C||E_C|)$ Karp iteration): build the BFS arborescence $T$ from $v^*$, take any root-entering edge $e^* = (u^* \to v^*)$ forming directed cycle $\gamma_0 = P_{u^*} \cdot e^*$ of mean $\lambda_0 = a/b$, set $b h(v) := b \Delta(P_v) - a |P_v|$, and scan every $e = (x \to y) \in E_C$ for $b \Delta(e) - a = b h(y) - b h(x)$.
   - If all edges pass, return Rung 0 ($a = 0$) or Rung 1 ($a \neq 0$) with exact integer certificate $(a, b, b h)$.
   - If an edge $e = (x \to y)$ fails, reverse-BFS from $v^*$ gives a directed path $Q_y : y \to v^*$ in $O(|V_C| + |E_C|)$ time, and at least one of the two directed cycles $P_x \cdot e \cdot Q_y$ or $P_y \cdot Q_y$ has mean $\neq \lambda_0$, returning an explicit two-cycle Rung-2 discrepancy certificate $(\gamma_0, \gamma_1)$.

### Proof

*(1)* (i) $\Rightarrow$ (ii) $\Rightarrow$ (iii) is immediate by evaluating (i) on directed cycles. For (iii) $\Rightarrow$ (ii), decompose any directed cycle into edge-disjoint simple cycles $\gamma_1, \dots, \gamma_t$ by iteratively excising simple subcycles; then $\Delta(\gamma) = \sum \Delta(\gamma_i) = \lambda \sum |\gamma_i| = \lambda |\gamma|$. For (ii) $\Rightarrow$ (i), set $\tilde{\Delta}(e) := \Delta(e) - \lambda$; every directed cycle has $\tilde{\Delta}(\gamma) = 0$. Fix $v^* \in V_C$. By strong connectivity, for each $v \in V_C$ there exist walks $\alpha: v^* \to v$ and $\beta: v \to v^*$. Any two walks $\alpha_1, \alpha_2: v^* \to v$ satisfy $\tilde{\Delta}(\alpha_1) + \tilde{\Delta}(\beta) = \tilde{\Delta}(\alpha_1 \beta) = 0 = \tilde{\Delta}(\alpha_2 \beta) = \tilde{\Delta}(\alpha_2) + \tilde{\Delta}(\beta)$, so $h(v) := \tilde{\Delta}(\alpha)$ is well-defined and satisfies $h(y) - h(x) = \tilde{\Delta}(x \to y)$ for every edge, telescoping to (i). Equivalence (i) $\Leftrightarrow$ (iv) is the definition $\Delta - \lambda \mathbf{1} = \partial^0 h$. Rationality follows since $\lambda = \Delta(\gamma)/|\gamma|$ for every cycle $\gamma$, so $b \mid |\gamma|$ for all cycles (hence $b \le |V_C|$ via any simple cycle), and $b \tilde{\Delta}(e) = b\Delta(e) - a \in \mathbb{Z}$ forces $b h(v) \in \mathbb{Z}$.

*(2)* Since $C$ is strongly connected and $E_C \neq \emptyset$, BFS from $v^*$ spans $V_C$ with unique tree paths $P_v : v^* \to v$ of length $d(v) \ge 0$, and $v^*$ has at least one incoming edge $e^* = (u^* \to v^*) \notin T$ (since $v^*$ is the root of an out-tree). Setting $\lambda_0 = (\Delta(P_{u^*}) + \Delta(e^*)) / (d(u^*) + 1)$ and $h_T(v) = \Delta(P_v) - \lambda_0 d(v)$, every tree edge $e = (x \to y) \in T$ has $d(y) = d(x) + 1$ and $\Delta(P_y) = \Delta(P_x) + \Delta(e)$, giving $\kappa'(e) = 0$; for $e^* = (u^* \to v^*)$, $d(v^*) = 0$ and $h_T(v^*) = 0$, so $\kappa'(e^*) = \Delta(e^*) - \lambda_0 + \Delta(P_{u^*}) - \lambda_0 d(u^*) = 0$. Rearranging $\Delta(e) = \lambda_0 + h_T(\mathrm{dst}(e)) - h_T(\mathrm{src}(e)) + \kappa'(e)$ and summing along $\pi$ telescopes to the claimed Birkhoff sum over at most $|E_C| - (|V_C| - 1) - 1 = \beta_1(C) - 1$ edges.

*(3)* If (i) holds, then evaluating on $\gamma_0$ forces $\lambda = \lambda_0 = a/b$, and telescoping along $P_v$ forces $b h(v) = b\Delta(P_v) - a d(v)$ (up to the additive constant $h(v^*) = 0$). Conversely, if every edge satisfies $b\Delta(e) - a = bh(y) - bh(x)$, then (i) holds. If some edge $e = (x \to y)$ fails, then setting $\tilde{\Delta} = \Delta - \lambda_0 \mathbf{1}$ gives $\tilde{\Delta}(P_x \cdot e \cdot Q_y) - \tilde{\Delta}(P_y \cdot Q_y) = h(x) + \tilde{\Delta}(e) - h(y) \neq 0$, so at least one of the two directed cycles has nonzero $\tilde{\Delta}$-weight, hence cycle mean $\neq \lambda_0$. All steps are linear in $|V_C| + |E_C|$. $\blacksquare$

**Verification (Checked):** Suite 3 of `wfst_localisation_and_uniform_mean_check.py` cross-checks the linear-time certifier against Karp's $O(|V||E|)$ exact cycle-mean oracle on 500 strongly connected digraphs (167 Rung 0, 171 Rung 1 including nontrivial half-integer slopes, 162 Rung 2), confirming 100% agreement, valid integer/two-cycle certificates, $\le \beta_1 - 1$ co-tree counts, and exact 80-step walk reconstruction on all 500 instances.

---

## 3. Theorem 3: Four-Run Fibonacci Separation (Rung-1 Collapse vs Rung-2 Grammar Lower Bound)

**Statement (Proved).**
For $k \ge 5$, let $u = F_{k-2}$, $v = F_{k-1}$, $m = u + v = F_k$, and let $V_k \in \{a, b\}^{m-1}$ be the terminated Fibonacci word obtained by replacing the first $a$ in the two-run cyclic BWT $b^u a^v$ with a unique least sentinel $\$$ (yielding $\mathrm{BWT}(V_k\$) = b^u \$ a^{v-1}$). Form $T_k = V_k \# V_k \$$ over $\$ < \# < a < b$.

1. *(Exact 4-run BWT and modular SA.)* For every $k \ge 5$, $\mathrm{SA}_{V_k\$}[j] = (u - j) v^{-1} \bmod m$, $\mathrm{SA}_{T_k}[2j] = \mathrm{SA}_{V_k\$}[j] + m$, $\mathrm{SA}_{T_k}[2j+1] = \mathrm{SA}_{V_k\$}[j]$ for $0 \le j < m$, and
   $$\mathrm{BWT}(T_k) = b^{2u}\, \#\, \$\, a^{2(v-1)}, \qquad r(T_k) = 4.$$
2. *(RLSLP lower bound for fourth-power-free factors.)* Every RLSLP (allowing binary rules $A \to BC$ and power rules $A \to B^t$) generating any string $S$ that contains a fourth-power-free factor $V$ satisfies
   $$g^{\mathrm{RL}}(S) \ge 1 + \log_5 |V| = \Omega(\log |V|)$$
   (and any binary SLP without power rules satisfies $g(S) \ge 1 + \log_2 |V|$). Because $V_k$ is fourth-power-free (a factor of the square of the $k$-th Fibonacci word, hence of the infinite Fibonacci Sturmian word), any compacted bad-stretch string $T_B$ containing $V_k$ has $g_B^{\mathrm{RL}} = \Omega(\log m)$.
3. *(Rung-1 collapse vs Rung-2 tightness on the identical bad stretch.)*
   - **Rung-1 machine $T^{(1)}$** ($Q = \{0, 1\}$, $q_0 = 0$; $\#$ flips $0 \to 1$, all other letters preserve state; $w(0, \cdot) = 1$, $w(1, \cdot) = 2$): the matched chain on $V_k$ has $m - 1$ marked self-loop edges at $(0, 1)$ (so $B = [0, m-1)$ and $T_B = V_k$ has $g_B^{\mathrm{RL}} = \Omega(\log m)$), **yet** the SCC $\{(0, 1)\}$ sits at Rung 1 ($\lambda = 1, h = 0$), giving $Z(p) = p + \max(0, p - m)$ and exact **Model-C BWT-row queries in $O(1)$ space and $O(1)$ arithmetic operations** via $\mathrm{SA}_{T_k}[i] = ((u - \lfloor i/2 \rfloor) v^{-1} \bmod m) + m \cdot [i \text{ even}]$. Thus no matching $\Omega(g_B^{\mathrm{RL}})$ lower bound holds across transducers.
   - **Rung-2 machine $T^{(2)}$** (identical states, transitions, and marked edges, changing only $w(1, a) = 2, w(1, b) = 3$): the SCC $\{(0, 1)\}$ moves to Rung 2 (two self-loops of means $1 \neq 2$), and the observed increment sequence along the chain spells $c(V_k)$ ($a \mapsto 1, b \mapsto 2$), which is isomorphic to $V_k$. Therefore **every RLSLP representing the observed increment sequence requires at least $1 + \log_5(m - 1) = \Omega(\log m)$ rules**, showing Theorem 1's grammar bound is tight within increment-grammar representations (while noting that non-grammar arithmetic/Rauzy-induction evaluators can still compute prefix $a$-counts of $V_k$ in $O(\log m)$ time and $O(1)$ space via Euclidean floor-sums).

### Proof

*(1)* In $\mathrm{BWT}(V_k\$) = b^u \$ a^{v-1}$ with first column $\$ a^{v-1} b^u$, $\mathrm{LF}$ maps $j \in [0, u-1]$ to $v + j$, $j = u$ to $0 = (u+v) \bmod m$, and $j \in [u+1, m-1]$ to $j - u = (j+v) \bmod m$; hence $\mathrm{LF}(j) = (j+v) \bmod m$ everywhere. Since $\mathrm{SA}[\mathrm{LF}(j)] = (\mathrm{SA}[j] - 1) \bmod m$ and $\mathrm{SA}[u] = 0$ (as $L[u] = \$$), induction gives $\mathrm{SA}_{V_k\$}[j] = (u - j) v^{-1} \bmod m$ (well-defined because $\gcd(F_{k-1}, F_k) = 1$). In $T_k = V_k \# V_k \$$, every suffix $V_k[p:]\$$ immediately precedes $V_k[p:]\# V_k \$$ because $\$ < \#$ and no other suffix shares $V_k[p:]$ followed by a character between $\$$ and $\#$. Hence $\mathrm{SA}_{T_k}$ interleaves $(p + m, p)$ in $\mathrm{SA}_{V_k\$}$ order, yielding $\mathrm{BWT}(T_k) = b^{2u} \# \$ a^{2(v-1)}$ ($r = 4$).

*(2)* Order the $g = g^{\mathrm{RL}}(S)$ grammar symbols topologically $A_1, \dots, A_g$ (terminals first, root last), and define $M(A) := \max\{|W| : W \text{ is a fourth-power-free factor of } \mathrm{val}(A)\}$. For a terminal, $M(A) = 1$. For a binary rule $A \to BC$, any fourth-power-free factor $W$ of $\mathrm{val}(B)\mathrm{val}(C)$ splits as $W_1 W_2$ inside $\mathrm{val}(B)$ and $\mathrm{val}(C)$, so $M(A) \le M(B) + M(C) \le 2 \max(M(B), M(C))$. For a power rule $A \to B^t$ ($t \ge 2$), a fourth-power-free factor $W$ of $\mathrm{val}(B)^t$ cannot contain $\mathrm{val}(B)^4$ and therefore intersects at most $5$ consecutive copies of $\mathrm{val}(B)$ (at most $3$ full copies flanked by $2$ partial copies); splitting $W$ at copy boundaries yields $M(A) \le 5 M(B)$. Induction on $i$ gives $M(A_i) \le 5^{i-1}$ (and $2^{i-1}$ without power rules), whence $|V| \le M(A_g) \le 5^{g-1}$ and $g \ge 1 + \log_5 |V|$.

*(3)* Immediate from (1), (2), and the definitions of $T^{(1)}$ and $T^{(2)}$: in $T^{(1)}$, every position $p < m$ adds $1$ and every position $p \ge m$ adds $2$, so $Z(p) = p + \max(0, p - m)$; in $T^{(2)}$, terminal relabelling $1 \mapsto a, 2 \mapsto b$ converts any RLSLP for the increment sequence $c(V_k)$ into an RLSLP of identical size for $V_k$. $\blacksquare$

**Verification (Checked):** Suite 4 of `wfst_localisation_and_uniform_mean_check.py` verifies fourth-power-freeness, exact $r = 4$, exact modular SA, exact Model-C $O(1)$ Rung-1 queries, and exact Rung-2 increment spelling for $|V_k| \in \{7, 20, 54, 232, 609\}$.

---

## 4. Theorem 4 (Worked Example): RLE1 Pair-Graph SCC Decomposition, Exact Cycle-Mean Spectrum, Short-Run Synchronisation, and Seam Sensitivity

Consider the minimal bzip2 RLE1 length transducer $T_{\mathrm{RLE1}}$ over any finite byte alphabet $\Sigma \subset \mathbb{Z}_{\ge 0}$ of size $q = |\Sigma| \ge 2$, with $3q + 2$ states $Q = \{S, P\} \cup \{(c, k) : c \in \Sigma,\; k \in \{1, 2, 3\}\}$, transitions $\delta(P, x) = S$ (weight $x$), $\delta((c, 3), c) = P$ (weight $1$), $\delta((c, k), c) = (c, k+1)$ for $k \in \{1, 2\}$ (weight $1$), and $\delta(s, x) = (x, 1)$ (weight $1$) otherwise. Let $x_{\min} = \min(\Sigma)$ and $x_{\max} = \max(\Sigma)$.

**Statement (Proved).**

1. *(Exact $2q + 1$ SCC decomposition and extreme cycle-mean spectrum.)* The off-diagonal comparable-pair graph $G_{\mathrm{pair}} \setminus \Delta_Q$ of $T_{\mathrm{RLE1}}$ has **exact** $2q + 1$ nontrivial SCCs:
   - **$2q$ isolated unary 5-cycles** (two per letter $c \in \Sigma$, corresponding to phase differences $+2$ and $-2 \bmod 5$ along the unary $c$-cycle $S \to (c,1) \to (c,2) \to (c,3) \to P \to S$). Each sits at **Rung 0** ($\mu_{\min} = \mu_{\max} = 0$, period-5 bounded relative correction) and is strictly transient on any letter change $y \neq c$ (either synchronising to $((y,1),(y,1))$ or jumping irreversibly into $C_{\mathrm{cen}}$).
   - **One central Rung-2 SCC** $C_{\mathrm{cen}}$, consisting of the two shared hub vertices $(P, S), (S, P)$ plus the $8q$ letter-tagged phase-$\pm 1$ vertices $(S, (c,1)), ((c,1),(c,2)), ((c,2),(c,3)), ((c,3), P)$ and their reversals:
     $$|V(C_{\mathrm{cen}})| = 8q + 2, \qquad |E(C_{\mathrm{cen}})| = 2q^2 + 8q, \qquad \beta_1(C_{\mathrm{cen}}) = 2q^2 - 1,$$
     with **exact extreme cycle-mean spectrum**
     $$\mu_{\max}(C_{\mathrm{cen}}) = -\mu_{\min}(C_{\mathrm{cen}}) = \frac{x_{\max} - x_{\min}}{8}$$
     (for full bzip2 bytes $\Sigma = \{0, \dots, 255\}$: $|V| = 2{,}050$, $|E| = 133{,}120$, $\mu_{\max} = 255 / 8 = 31.875$, attained on alternating runs $0^4 255^4$).
2. *(Unconditional short-run synchronisation and $O(r + H)$ localisation.)* For every $a, x, b \in \Sigma$ with $a \neq x$ and $b \neq x$ and every $L \in \{1, 2, 3\}$, reading $a x^L b$ sends **every** state $s \in Q$ to $(b, 1)$. Consequently, no off-diagonal closed subwalk can cross a complete internal run of length $\le 3$; every marked closed subwalk is confined to maximal runs of length $\ge 4$ (and their adjacent boundary bytes). Marking the endpoints and follower byte of each of the $H$ long homopolymers introduces $\le 3H$ text cuts; since each text cut splits at most $2$ LF chains (by Proposition 0.1 / SA bijectivity), every terminated text admits exact relative-offset reconstruction in at most **$r - 1 + 6H$** constant-size period-5 segments.
3. *(Cyclic-seam correction and primary-row sensitivity.)* On a cyclic (sentinel-free) block $W \in \Sigma^n$:
   - If $W = x^n$ is constant, $H_{\mathrm{cyc}} = 0$ and $H_{\mathrm{lin}} = [n \ge 4]$.
   - If $W$ is non-constant with $W[0] \neq W[n-1]$, $H_{\mathrm{lin}} = H_{\mathrm{cyc}}$.
   - If $W$ is non-constant with $W[0] = W[n-1]$, prefix run length $a$, and suffix run length $b$, then
     $$H_{\mathrm{lin}} = H_{\mathrm{cyc}} + [a \ge 4] + [b \ge 4] - [a + b \ge 4].$$
   - Furthermore, $(r, H_{\mathrm{cyc}}, H_{\mathrm{lin}})$ is an upper bound, not an exact sample invariant: the primitive rotations $W_1 = (2^5, 9, 17)$ and $W_2 = (2^4, 9, 17, 2)$ have identical cyclic BWT and identical $(r, H_{\mathrm{cyc}}, H_{\mathrm{lin}}) = (3, 1, 1)$, yet raw weighted BWT run counts $4$ and $3$ respectively.

### Proof

*(1)* Partition off-diagonal pairs $(s, t)$ by whether they lie inside a single letter's 5-cycle $\{S, (c,1), (c,2), (c,3), P\}$. On any letter $y \in \Sigma$: every state except $P$ and $(y, k)$ maps to $(y, 1)$, while $P$ maps to $S$. Hence:
- Any cross-letter pair $((c_1, k_1), (c_2, k_2))$ ($c_1 \neq c_2$) has neither coordinate equal to $P$ and can never be entered from any unary cycle without first passing through $P$; reading $y \notin \{c_1, c_2\}$ synchronises it immediately, while reading $c_1$ sends it to $((c_1, k_1+1), (c_1, 1))$ (inside the $c_1$-cycle), so cross-letter pairs have no incoming paths from unary cycles and lie in no nontrivial SCC.
- Inside a single $c$-cycle, reading $c$ preserves the cyclic phase difference $d \in \{1, 2, 3, 4\} \pmod 5$, forming 4 disjoint directed 5-cycles per letter $c$ (of zero net weight: each 5-cycle emits one count $c$ and four literals $1$ on both coordinates).
- Reading $y \neq c$ from a pair $(s, t)$ in the $c$-cycle: if $P \notin \{s, t\}$, both coordinates map to $(y, 1)$ (synchronisation); if one coordinate is $P$, the image is $(S, (y, 1))$ or $((y, 1), S)$, which ALWAYS has phase difference $\pm 1 \pmod 5$ in the $y$-cycle!
Therefore, the $2q$ phase-$\pm 2$ 5-cycles (with $d \in \{2, 3\} \pmod 5$) can never be entered from outside themselves (each has exactly 5 internal edges, Rung 0), while all $2q$ phase-$\pm 1$ 5-cycles share $(P, S)$ and $(S, P)$ and connect strongly via cross-letter edges from $((c, 3), P)$ and $(P, (c, 3))$ ($2(q-1)$ cross-letter edges per $c$, plus $10q$ same-letter edges $= 2q^2 + 8q$ edges on $8q + 2$ vertices, $\beta_1 = (2q^2 + 8q) - (8q + 2) + 1 = 2q^2 - 1$).

To prove $\mu_{\max}(C_{\mathrm{cen}}) = \lambda := (x_{\max} - x_{\min}) / 8$:
- *(Lower bound.)* Starting at $(S, (x_{\min}, 1))$, the 8-letter word $x_{\min}^3 x_{\max} x_{\max}^3 x_{\min}$ returns to $(S, (x_{\min}, 1))$ with relative weight $(x_{\max} - 1) - (x_{\min} - 1) = x_{\max} - x_{\min}$, giving cycle mean $\lambda$.
- *(Upper bound via explicit potential certificate.)* Set $M := (x_{\max} + x_{\min}) / 2 - 1$, so $x_{\max} - 1 = M + 4\lambda$ and $x_{\min} - 1 = M - 4\lambda$. Define $h: V(C_{\mathrm{cen}}) \to \mathbb{Q}$ by:
  - $h(P, S) = M - 4\lambda$, $h(S, P) = -4\lambda$;
  - for each $c \in \Sigma$ and $k \in \{0, 1, 2, 3\}$, on the positive-orientation chain $(S, (c,1)) \to ((c,1),(c,2)) \to ((c,2),(c,3)) \to ((c,3), P)$ set $h_k^+(c) = M - (c - 1) - k\lambda$;
  - on the negative-orientation chain $((c,1), S) \to ((c,2),(c,1)) \to ((c,3),(c,2)) \to (P, (c,3))$ set $h_k^-(c) = (c - 1) - k\lambda$.
  Checking every edge family in $C_{\mathrm{cen}}$:
  1. Zero-weight streak advances ($k \to k+1$): $\lambda + h_{k+1}^\pm(c) - h_k^\pm(c) = 0 = \Delta$.
  2. $((c, 3), P) \xrightarrow{c} (P, S)$ ($\Delta = c - 1$): $\lambda + (M - 4\lambda) - (M - (c - 1) - 3\lambda) = c - 1 = \Delta$.
  3. $(P, S) \xrightarrow{y} (S, (y, 1))$ ($\Delta = -(y - 1)$): $\lambda + (M - (y - 1)) - (M - 4\lambda) = -(y - 1) + 5\lambda \ge \Delta$.
  4. $((c, 3), P) \xrightarrow{y} ((y, 1), S)$ ($y \neq c$, $\Delta = y - 1$): $\lambda + (y - 1) - (M - (c - 1) - 3\lambda) = (y - 1) + ((c - 1) - (M - 4\lambda)) \ge y - 1$ since $c \ge x_{\min}$.
  5. $(P, (c, 3)) \xrightarrow{c} (S, P)$ ($\Delta = -(c - 1)$): $\lambda + (-4\lambda) - ((c - 1) - 3\lambda) = -(c - 1) = \Delta$.
  6. $(S, P) \xrightarrow{y} ((y, 1), S)$ ($\Delta = y - 1$): $\lambda + (y - 1) - (-4\lambda) = (y - 1) + 5\lambda \ge \Delta$.
  7. $(P, (c, 3)) \xrightarrow{y} (S, (y, 1))$ ($y \neq c$, $\Delta = -(y - 1)$): $\lambda + (M - (y - 1)) - ((c - 1) - 3\lambda) = -(y - 1) + ((M + 4\lambda) - (c - 1)) \ge -(y - 1)$ since $c \le x_{\max}$.
  Summing $\Delta(u \to v) \le \lambda + h(v) - h(u)$ around any directed cycle $\gamma$ gives $\Delta(\gamma) \le \lambda |\gamma|$, so $\mu_{\max}(C_{\mathrm{cen}}) = \lambda$. Reversing pairs $(s, t) \mapsto (t, s)$ negates $\Delta$ and maps $C_{\mathrm{cen}}$ onto itself, giving $\mu_{\min}(C_{\mathrm{cen}}) = -\lambda$.

*(2)* After reading $a \in \Sigma$ from any state $s \in Q$, the state lies in $\{S, (a, 1), (a, 2), (a, 3), P\}$. On the first $x \neq a$, every state except $P$ maps to $(x, 1)$ and $P$ maps to $S$, so the image of $Q$ after $ax$ is $\{S, (x, 1)\}$. Reading $x^{L-1}$ ($1 \le L \le 3$) maps $\{S, (x, 1)\}$ to $\{S, (x, 1)\}$ ($L=1$), $\{(x, 1), (x, 2)\}$ ($L=2$), or $\{(x, 2), (x, 3)\}$ ($L=3$). None of these sets contains $P$, so the following byte $b \neq x$ maps every state to $(b, 1)$. For the physical-cut bound, marking the start, end, and immediate follower byte of each of the $H$ maximal blocks of length $\ge 4$ places at most $3H$ interior text cuts; each text cut $t$ can fall inside at most one first-projection interval and at most one second-projection interval across all LF chains (since $\mathrm{SA}$ is bijective), splitting at most $2$ chains per text cut, yielding $\le (r - 1) + 6H$ segments.

*(3)* Every maximal cyclic block $x^L$ with $L \ge 4$ contributes $L - 3$ occurrences of $x^4$ and $L - 4$ occurrences of $x^5$, netting $1$ in $|I_{\mathrm{cyc}}(x^4)| - |I_{\mathrm{cyc}}(x^5)|$ (except a constant word $x^n$, where every position starts both $x^4$ and $x^5$ cyclically, netting $0$). Cutting the circle between indices $n - 1$ and $0$ changes no interior block; when $W[0] = W[n-1]$, the single cyclic block of length $a + b$ crossing the seam is replaced by two linear boundary blocks of lengths $a$ and $b$, changing the count by $[a \ge 4] + [b \ge 4] - [a + b \ge 4]$. The rotation witness $W_1, W_2$ is verified directly by computation. $\blacksquare$

**Verification (Checked):** Suites 5, 6, and 7 of `wfst_localisation_and_uniform_mean_check.py` verify (1) across 8 alphabets ($q = 2 \dots 5$, all $352$ central edges certified by $h$), verify (2) on $1{,}956$ short-run synchronisation checks plus $3{,}140$ exhaustive and $500$ seeded texts ($12{,}007$ segments, all $\le r - 1 + 6H$), and verify (3) exhaustively on $4{,}094$ binary + $1{,}092$ ternary words plus the rotation witness.

---

## 5. Reproduction

```sh
python3 library/realisations/wfst_localisation_and_uniform_mean_check.py
```

Runs deterministically in ~3.2 s using Python 3.10+ standard library only.
