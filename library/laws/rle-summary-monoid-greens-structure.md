# Law: Complete Green's-relation picture, Rees matrix isomorphism, idempotent-generation parity dichotomy, and prepend-cascade law of the threshold-$r$ run-length summary monoid

- **id:** `rle-summary-monoid-greens-structure`
- **kind:** `law`
- **notation:** Threshold $r \ge 2$, cycle length $L = r + 1$, alphabet $A$ with $|A| = q \ge 2$, weight function $w : A \to \mathbb{Z}_{\ge 0}$, state bouquet $G_r(A)$ of $q$ $L$-cycles sharing idle vertex $I$, five finite monoids $M_r^{\text{tag}}, M_r^{\text{wtag}}, T(\mathcal{A}_{\text{byte}}^{(r)}), M_r^{\text{wtag-len}}, T(\mathcal{A}_{\text{len}}^{(r)})$ as defined in `run-length-summary-monoid.md`; Green's relations $\mathcal{J}, \mathcal{D}, \mathcal{R}, \mathcal{L}, \mathcal{H}$; cyclic group $C_m$; Rees matrix semigroup $\mathcal{M}^0(G; I, \Lambda; P)$; idempotent set $E(M)$ and idempotent-generated submonoid $\langle E(M) \rangle$; pseudovariety $\mathbf{EA}$ of finite monoids whose idempotent-generated submonoid is aperiodic.
- **standing:** All four main theorems (Complete Green's-relation structure, Rees matrix isomorphism with coboundary sandwich matrix $P_{\lambda, i}$, Idempotent-generation parity dichotomy, Closed-form three-action prepend-cascade law) are `independently-proved` for all $r \ge 2, q \ge 2$ and arbitrary $w : A \to \mathbb{Z}_{\ge 0}$; verified exhaustively (`computational-evidence`, Checks 1–4 and 6 of `rle-summary-monoid-check`) over $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ (plus $D_2$ for $r = 5$).
- **statement:**
  1. **Complete Green's decomposition:** Every monoid $M$ in the five-monoid diamond is a finite **regular** monoid with $\mathcal{J} = \mathcal{D}$ and exactly $q + 3$ $\mathcal{D}$-classes forming a four-level $\mathcal{J}$-order $D_\varepsilon > \{D_{\text{run}}(a)\}_{a \in A} > D_2 > K$: the identity $D_\varepsilon \cong C_1$, $q$ pairwise $\mathcal{J}$-incomparable homogeneous cyclic groups $D_{\text{run}}(a) \cong C_L$, a single rank-2 $\mathcal{D}$-class $D_2$ with $\mathcal{H}$-groups $C_2$, and a rectangular-band (or right-zero) minimal ideal $K$ with $|\mathcal{H}| = 1$.
  2. **Rees matrix isomorphism:** In every monoid of the diamond, the principal factor $D_2^0$ is isomorphic to the Rees matrix semigroup $\mathcal{M}^0(C_2; I, \Lambda; P)$, with signed coboundary sandwich matrix
     $$P_{\lambda, i} = \mathbf{1}[v_\lambda \in E(i)] - \mathbf{1}[u_\lambda \in E(i)] \in \{-1, 0, +1\} = C_2 \cup \{0\},$$
     where $\lambda^+ = (u_\lambda, v_\lambda)$ is the $+1$-oriented cyclic edge on $G_r(A)$ and $E(i)$ is the exceptional entering-state preimage of head $i \in I$.
  3. **Idempotent-generation parity dichotomy ($\mathbf{EA}$ membership):** For every monoid $M$ in the five-monoid diamond, the following are equivalent:
     - $r$ is odd (equivalently $L = r + 1$ is even);
     - the state bouquet $G_r(A)$ is bipartite;
     - the sandwich matrix $P$ is balanced and diagonally normalisable to $\{0, +1\}$;
     - $|\langle E(D_2) \rangle \cap D_2| = \frac{1}{2}|D_2|$ (rather than $|D_2|$);
     - the idempotent-generated submonoid $\langle E(M) \rangle$ is aperiodic ($M \in \mathbf{EA}$).
     In particular, for even $r$ ($L$ odd, including the founding RLE1 case $r = 4, L = 5$), $D_2$ is idempotent-generated and $M \notin \mathbf{EA}$.
  4. **Closed-form prepend-cascade law:** Under left multiplication (prepending $c \in A$) on broken words written in minimal Rees coordinates $(i, A, B; N, D)$ with $i \in I_{\min} = \{(*, 0)\} \cup (A \times \{1, \dots, r\})$, the head $i$ is right-stable ($\mathcal{R}$-index), the unordered exit edge $\lambda = \{A, B\}$ (sharpening to the frozen exit $s$ in $K$) is persistent ($\mathcal{L}$-index), and the active payload $(A, B; N, D)$ updates through exactly three affine actions depending only on $(c, i)$: `keep` with linear part $(0, 1)$, `swap` with linear part $(+1, -1)$, and `copyA` (synchronise) with linear part $(0, 0)$.
- **hypotheses:** $r \ge 2$, $L = r + 1$, $q = |A| \ge 2$, $w : A \to \mathbb{Z}_{\ge 0}$.
- **sources:**
  - `mibz2-cut-cocycle` (`lmmx/mibz2@0f095e397fbddd94cd295439a6784f917b0d9dd8`, `research/synthesis/cut-cocycle-decoder/README.md`, Sections 1–2)
  - `mibz2-p1-p3` (`lmmx/mibz2@6ddc0cf2b30e733ec49be759811eabb8de414371`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z)
  - Commissioning lead `docs/campaigns/2026-12-08.md` line 38 ("a complete Green's-relation picture of the RLE1 summary monoid")
  - Reconciled with newer journal notes: `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md` (14:01Z, 14:28Z, 14:43Z) and `rle1_prepend_cascade_check.py`
  - Reference theory: Jean-Éric Pin, *Mathematical Foundations of Automata Theory* (`pin-mfat` in `sources/registry.tsv`; standard Rees theorem, Green's relations, and Graham's theorem on idempotent-generated subsemigroups; section numbers not cited without retrieved bytes)
- **dependencies:**
  - `library/structures/run-length-summary-monoid.md`
  - `library/constructions/rle-summary-monoid-check/`

---

## 1. Realisability of all tags and complete Green's-relation table (`independently-proved`)

### Lemma 1 (Full realisability of $D_2$ and $K$ for all $r \ge 2, q \ge 2$)

Every element of $M_r^{\text{tag}}(A)$ (and hence of every quotient in the five-monoid diamond) is realised by a word over $A$.

*Proof.* The empty word realises $\varepsilon$, and $a^m$ ($1 \le m \le L$) realises $(\text{run}, a, m \bmod L)$. Fix any head $(b, m \bmod L)$ with $m \in \{1, \dots, L\}$ and choose any $d \in A \setminus \{b\}$ (possible since $q \ge 2$). After $b^m d$, the two tracks stand at $((d, 1), I)$, which is the $+1$-oriented edge $\lambda_{(d, 0)}^+$ on $d$'s $L$-cycle.
- **All $2Lq$ oriented cyclic edges (rank 2):** Appending $d^k$ ($0 \le k < L$) visits all $L$ $+1$-oriented edges on $d$'s cycle. From $((d, r), (d, r-1))$ (at $k = r - 1$), appending any $e \neq d$ sends $(d, r) \mapsto I$ and $(d, r-1) \mapsto (e, 1)$, giving the $-1$-oriented edge $(I, (e, 1))$ on $e$'s cycle. From $(I, (d, r))$ (at $k = r$), appending $e \neq d$ sends $I \mapsto (e, 1)$ and $(d, r) \mapsto I$, giving the $+1$-oriented edge $((e, 1), I)$ on $e$'s cycle. Symmetrically, from $(I, (e, 1))$, appending $e^{r-1} f$ ($f \neq e$) flips to $((f, 1), I)$ and $e^r f$ keeps $(I, (f, 1))$. Since $q \ge 2$, every symbol $e \in A$ is reachable in both orientations $+1$ and $-1$, hence all $2Lq$ ordered adjacent pairs are realised.
- **All $rq + 1$ synchronised exits (rank 1):** Appending $d b$ after $b^m d$ moves $((d, 1), I) \xrightarrow{d} ((d, 2), (d, 1))$ (or $(I, (d, 1))$ if $r = 2$: in general, wait until neither track is at phase $r$, namely $b^m d b$ when $r \ge 2$! Check: at $((d, 1), I)$, since $1 < r$, neither $(d, 1)$ nor $I$ is pending, so reading $b \neq d$ immediately sends BOTH $(d, 1)$ and $I$ to $(b, 1)$!). From the synchronised state $(b, 1)$, appending $b^{k-1}$ reaches $(b, k)$ ($1 \le k \le r$), $b^r$ reaches $I$, and $e^k$ reaches $(e, k)$ for every $e \in A$. $\square$

*(Note: In `mibz2-cut-cocycle`, bounded enumeration up to $|w| \le 12$ at $r = 4, q = 2$ observed only 228 of the 290 break tags because reaching $m = 5$ plus an orientation-preserving transition back to the same symbol requires words of length up to 16; Lemma 1 closes the realisability question for all $r, q \ge 2$.)*

### Theorem 1 (Complete Green's-relation decomposition of the five monoids)

For every $r \ge 2$ ($L = r + 1$) and $q \ge 2$, each monoid $M$ in the five-monoid diamond is finite (hence $\mathcal{J} = \mathcal{D}$) and **regular**, with exactly $q + 3$ $\mathcal{D}$-classes ordered by
$$D_\varepsilon \;>\; D_{\text{run}}(a) \; (a \in A,\text{ pairwise incomparable}) \;>\; D_2 \;>\; K,$$
and exact parameters given below:

| Monoid $M$ | $|M|$ (general $r, q$) | $|M|$ ($r = 4$) | $D_2$: $(|\mathcal{R}| \times |\mathcal{L}|,\; |\mathcal{H}|)$ | Group $\mathcal{H}$-cells in $D_2$ | $K$: $(|\mathcal{R}| \times |\mathcal{L}|,\; |\mathcal{H}|)$ | Total idempotents $|E(M)|$ |
|---|---|---|---|---|---|---|
| $M_r^{\text{tag}}$ | $L(2L+r)q^2 + 2Lq + 1$ | $70q^2 + 10q + 1$ | $Lq \times Lq,\; C_2$ | $4q^2 + 2(r-1)q$ | $Lq \times (rq+1),\; 1$ | $1 + q + |E(D_2)| + |K|$ |
| $M_r^{\text{wtag}}$ | $(2rL+r^2)q^2 + (3L+2r)q + 2$ | $56q^2 + 23q + 2$ | $(rq+1) \times Lq,\; C_2$ | $2q^2 + 2rq$ | $(rq+1) \times (rq+1),\; 1$ | $1 + q + |E(D_2)| + |K|$ |
| $T(\mathcal{A}_{\text{byte}}^{(r)})$ | $2rLq^2 + (3L+r)q + 2$ | $40q^2 + 19q + 2$ | $(rq+1) \times Lq,\; C_2$ | $2q^2 + 2rq$ | $1 \times (rq+1),\; 1$ | $1 + q + |E(D_2)| + |K|$ |
| $M_r^{\text{wtag-len}}$ | $(3r^2-r)q^2 + 8rq + 5$ | $44q^2 + 32q + 5$ | $(rq+1) \times (rq+1),\; C_2$ | $q^2 + 2rq + 1$ | $(rq+1) \times ((r-1)q+2),\; 1$ | $1 + q + |E(D_2)| + |K|$ |
| $T(\mathcal{A}_{\text{len}}^{(r)})$ | $2r^2q^2 + 6rq + 5$ | $32q^2 + 24q + 5$ | $(rq+1) \times (rq+1),\; C_2$ | $q^2 + 2rq + 1$ | $1 \times ((r-1)q+2),\; 1$ | $1 + q + |E(D_2)| + |K|$ |

In every monoid: $D_\varepsilon = \{\varepsilon\}$ is $1 \times 1$ with group $C_1$ (1 idempotent); each $D_{\text{run}}(a) = \{a^1, \dots, a^L\}$ is $1 \times 1$ with group $C_L$ and unique idempotent $a^L$ ($q$ idempotents in total); and every element of $K$ is an idempotent.

*Proof.*
- **$\mathcal{J}$-order and top layers:** Only $\varepsilon$ can generate $\varepsilon$. A homogeneous element $(\text{run}, a, m)$ generates $(\text{run}, a, m')$ for all $m'$ by multiplying by powers of $a$, while multiplying on either side by any $b \neq a$ produces a broken tag; hence $D_{\text{run}}(a) \cong C_L$ are pairwise $\mathcal{J}$-incomparable with idempotent $a^L$.
- **Minimal ideal $K$:** Synchronised elements $(i, s, s)$ satisfy $(i_1, s_1, s_1)(i_2, s_2, s_2) = (i_1, s_2, s_2)$ in $M_r^{\text{tag}}, M_r^{\text{wtag}}, M_r^{\text{wtag-len}}$ (a rectangular band of size $|I| \times |Q|$), and $\kappa_{s_1}\kappa_{s_2} = \kappa_{s_2}$ in $T_{\text{byte}}, T_{\text{len}}$ (a right-zero semigroup $1 \times |Q|$). In every case $K$ is a single regular $\mathcal{D}$-class with $|\mathcal{H}| = 1$ and all elements idempotent.
- **Rank-2 class $D_2$:** Right multiplication of a broken element $(i, A, B)$ never alters the head $i$, and by Lemma 1 can carry any oriented cyclic edge $(A, B)$ to any other oriented cyclic edge $(A', B')$ (never back to a homogeneous tag); hence two elements of $D_2$ are $\mathcal{R}$-equivalent iff they share the same head index $i \in I$. Symmetrically, left multiplication of $(i, A, B)$ by any element $x$ whose exits are separated by $E(i)$ preserves the unordered exit edge $\lambda = \{A, B\}$ (keeping or swapping its orientation) and can set the head to any $i' \in I$; hence two elements of $D_2$ are $\mathcal{L}$-equivalent iff they share the same unordered exit edge $\lambda \in \Lambda$. Thus $D_2$ is a single $\mathcal{D}$-class of size $2|I||\Lambda|$, with each $\mathcal{H}$-class $H_{i, \lambda} = \{(i, \lambda^+), (i, \lambda^-)\}$ of size $2$.
- **Group $\mathcal{H}$-cells and regularity:** By Theorem 2 below, $H_{i, \lambda}$ is a group (isomorphic to $C_2$, containing one idempotent) iff $P_{\lambda, i} \neq 0$, i.e. iff $E(i)$ contains **exactly one** endpoint of $\lambda$. Counting nonzeros of $P$ directly:
  1. In $M_r^{\text{tag}}$ ($I = A \times \mathbb{Z}_L$, $\Lambda =$ $Lq$ edges on $G_r(A)$): Fix $i = (b, m \bmod L)$ and edge $\lambda$ on symbol $e$'s cycle.
     - If $b = e$ ($q$ choices): the $L$ states on $b$'s cycle have all $L$ distinct phases $0, \dots, r$, so each of the $L$ edges $\lambda$ contains two distinct phases and is separated by exactly 2 values of $m \bmod L$: subtotal $2Lq$.
     - If $b \neq e$ ($q(q - 1)$ choices): on $e$'s cycle, $(e, r)$ has phase $r$ and the remaining $r$ states have phase $0$, so exactly 2 edges (those incident to $(e, r)$) connect phase $r$ to phase $0$, and each is separated by exactly 2 values of $m \bmod L$ ($m \equiv 0$ giving $i^* = r$ and $m \equiv r$ giving $i^* = 0$): subtotal $4q(q - 1)$.
     - Total for $M_r^{\text{tag}}$: $4q(q - 1) + 2Lq = 4q^2 + 2(r - 1)q$. (At $r = 4$: $4q^2 + 6q$.)
  2. Collapsing the $q$ identical rows $(b, 0)$ ($b \in A$) into one row $(*, 0)$ in $M_r^{\text{wtag}}$ and $T_{\text{byte}}$: each row $(b, 0)$ has $E(b, 0) = P_r = \{(e, r) : e \in A\}$, which cuts the 2 edges incident to $(e, r)$ on every cycle $e \in A$ ($2q$ group cells per row). Removing $q - 1$ duplicate rows removes $2q(q - 1)$ group cells, leaving $(4q^2 + 2(r-1)q) - 2q(q-1) = 2q^2 + 2rq$. (At $r = 4$: $2q^2 + 8q$.)
  3. Projecting $Q_{\text{byte}} \twoheadrightarrow Q_{\text{len}}$ in $M_r^{\text{wtag-len}}$ and $T_{\text{len}}$ merges the $q$ wrap-around edges $\{(e, r), I\}$ into the single edge $\{P, I\}$. Each column $\{(e, r), I\}$ in $M_r^{\text{wtag}}$ has $q + 1$ group cells (the row $(*, 0)$ and all $q$ rows $(b, r)$). Removing $q - 1$ duplicate columns removes $(q - 1)(q + 1) = q^2 - 1$ group cells, leaving $(2q^2 + 2rq) - (q^2 - 1) = q^2 + 2rq + 1$. (At $r = 4$: $q^2 + 8q + 1$.)
  Every row $i$ and every column $\lambda$ has at least $2$ nonzeros of $P$, so every $\mathcal{R}$-class and $\mathcal{L}$-class of $D_2$ contains an idempotent; hence every monoid in the diamond is regular. $\square$

---

## 2. Exact Rees matrix isomorphism for $D_2^0$ (`independently-proved`)

Orient every undirected cyclic edge $\lambda$ on symbol $e$'s cycle in $G_r(A)$ as $\lambda^+ = (u_\lambda, v_\lambda)$ where $u_\lambda$ is the $+1$-successor of $v_\lambda$ around $e$'s $L$-cycle:
$$((e, 1), I),\; ((e, 2), (e, 1)),\; \dots,\; ((e, r), (e, r-1)),\; (I, (e, r)),$$
with opposite orientation $\lambda^- = (v_\lambda, u_\lambda)$ (and in $Q_{\text{len}}$, replace $(e, r)$ by $P$, yielding one shared edge $(I, P)$). Identify each broken element $(i, A, B) \in D_2$ with $(i, g, \lambda) \in I \times C_2 \times \Lambda$, where $C_2 = \{+1, -1\}$ and $(A, B) = \lambda^g$. Let $E(i)$ denote the exceptional entering-state preimage of head $i \in I$:
- $E(*, 0) = P_r = \{(e, r) : e \in A\}$ (or $\{P\}$ in $Q_{\text{len}}$);
- $E(b, m) = \{(b, r - m)\}$ for $1 \le m \le r - 1$;
- $E(b, r) = \{I\} \cup \{(e, k) : e \neq b,\; 1 \le k \le r - 1\}$.

### Theorem 2 (Coboundary sandwich matrix)

Define the $\Lambda \times I$ matrix $P$ over $C_2 \cup \{0\} = \{-1, 0, +1\}$ by
$$P_{\lambda, i} \;=\; \mathbf{1}[v_\lambda \in E(i)] \;-\; \mathbf{1}[u_\lambda \in E(i)].$$
Then the map $(i, g, \lambda) \mapsto (i, g, \lambda)$ (and $0 \mapsto 0$) is a semigroup isomorphism $D_2^0 \cong \mathcal{M}^0(C_2; I, \Lambda; P)$:
$$(i_1, g_1, \lambda_1)\cdot(i_2, g_2, \lambda_2) = \begin{cases} (i_1,\; g_1 P_{\lambda_1, i_2} g_2,\; \lambda_2) & \text{if } P_{\lambda_1, i_2} \neq 0, \\ 0 & \text{if } P_{\lambda_1, i_2} = 0. \end{cases}$$

*Proof.* Write $(A_1, B_1) = \lambda_1^{g_1}$ and $(A_2, B_2) = \lambda_2^{g_2}$. Applying $(i_2, A_2, B_2)$ to $(A_1, B_1)$ yields $A_{\text{out}} = B_2$ if $A_1 \in E(i_2)$ else $A_2$, and $B_{\text{out}} = B_2$ if $B_1 \in E(i_2)$ else $A_2$.
- If $u_{\lambda_1}, v_{\lambda_1}$ are both in $E(i_2)$ or both outside $E(i_2)$, then $P_{\lambda_1, i_2} = 0$ and $A_{\text{out}} = B_{\text{out}}$, so the product drops into $K$ ($0$ in $D_2^0$).
- If $v_{\lambda_1} \in E(i_2)$ and $u_{\lambda_1} \notin E(i_2)$, then $P_{\lambda_1, i_2} = +1$. When $g_1 = +1$, $(A_1, B_1) = (u_{\lambda_1}, v_{\lambda_1})$ gives $(A_{\text{out}}, B_{\text{out}}) = (A_2, B_2) = \lambda_2^{+g_2}$; when $g_1 = -1$, $(A_1, B_1) = (v_{\lambda_1}, u_{\lambda_1})$ gives $(B_2, A_2) = \lambda_2^{-g_2}$. In both cases the output orientation is $g_1 (+1) g_2$.
- If $u_{\lambda_1} \in E(i_2)$ and $v_{\lambda_1} \notin E(i_2)$, then $P_{\lambda_1, i_2} = -1$. Checking $g_1 = \pm 1$ symmetrically gives output orientation $g_1 (-1) g_2$. $\square$

Exhaustively verified on all 476,316 ordered pairs in $D_2 \times D_2$ across $(r, q) \in \{2, 3, 4\} \times \{2, 3\}$ for both byte-exit and length-exit variants (Check 3 of `rle-summary-monoid-check`).

---

## 3. Idempotent-generation parity dichotomy (`independently-proved`)

### Theorem 3 (Membership in $\mathbf{EA}$ iff $r$ is odd)

For every monoid $M$ in the five-monoid diamond ($r \ge 2, q \ge 2$):

1. **Odd $r$ (even cycle length $L = r + 1$):** The state bouquet $G_r(A)$ is bipartite with vertex bipartition $\pi(I) = +1$, $\pi(e, k) = (-1)^k$ (and $\pi(P) = (-1)^r = -1$ in $Q_{\text{len}}$), so $\pi(u_\lambda) = -\pi(v_\lambda)$ on every edge $\lambda^+ = (u_\lambda, v_\lambda)$. Setting $\phi(\lambda) = \pi(v_\lambda) \in \{+1, -1\}$ and
   $$\psi(i) = \begin{cases} +1 & \text{if } i = (b, r) \text{ or } i = (b, m) \text{ with } r - m \text{ even}, \\ -1 & \text{if } i = (*, 0) \text{ (or } (b, 0)\text{) or } i = (b, m) \text{ with } r - m \text{ odd}, \end{cases}$$
   satisfies $P_{\lambda, i} = \phi(\lambda)\psi(i)$ for every nonzero entry of $P$. Under the rescaled Rees coordinate $\tilde{g} = \psi(i) g \phi(\lambda) \in \{+1, -1\}$, the sandwich matrix becomes $\{0, +1\}$-valued:
   $$(i_1, \tilde{g}_1, \lambda_1)\cdot(i_2, \tilde{g}_2, \lambda_2) = (i_1,\; \tilde{g}_1 \tilde{g}_2,\; \lambda_2) \qquad \text{whenever } P_{\lambda_1, i_2} \neq 0.$$
   Moreover, every idempotent in $D_2$ has $\tilde{g} = +1$, and every product of two distinct homogeneous idempotents $a^L b^L = (\text{brk}, (*, 0), I, (b, r))$ has raw orientation $g = +1$, $\psi(*, 0) = -1$, and $\phi((I, (b, r))) = \pi((b, r)) = -1$, hence normalised coordinate $\tilde{g} = (-1)(+1)(-1) = +1$ as well! Therefore:
   - every element of $\langle E(M) \rangle \cap D_2$ lies strictly in the $\tilde{g} = +1$ sheet, giving $|\langle E(D_2) \rangle \cap D_2| = \frac{1}{2}|D_2|$;
   - every product in $\langle E(M) \rangle \cap D_2$ satisfies $x^2 \in \{x\} \cup K$, and every other element of $\langle E(M) \rangle$ is idempotent ($\varepsilon$, $a^L$, or in $K$), so **$\langle E(M) \rangle$ is aperiodic** ($M \in \mathbf{EA}$).

2. **Even $r$ (odd cycle length $L = r + 1$, including the founding RLE1 case $r = 4, L = 5$):** Walking around any single symbol $b$'s $L$-cycle in the bipartite incidence graph of $P$ via the alternating sequence of $L$ edges and $L$ heads
   $$\lambda_0 = ((b, 1), I) \xrightarrow{(b, r)} \lambda_{L-1} = (I, (b, r)) \xrightarrow{(*, 0)} \lambda_{L-2} = ((b, r), (b, r-1)) \xrightarrow{(b, 1)} \cdots \xrightarrow{(b, r-1)} \lambda_0$$
   picks up one $+1$ entry and one $-1$ entry at each of the $L$ heads, so the product of signs around the cycle is $(-1)^L = -1$. Consequently:
   - $P$ cannot be diagonally normalised to $\{0, +1\}$;
   - forming the product of the $L$ idempotents along this cycle reverses orientation and generates the non-identity element of $C_2$ inside every group $\mathcal{H}$-cell of $D_2$, so $\langle E(D_2) \rangle \cap D_2 = D_2$ ($D_2^0$ is idempotent-generated);
   - $\langle E(M) \rangle$ contains $C_2$ subgroups, so **$\langle E(M) \rangle$ is not aperiodic** ($M \notin \mathbf{EA}$), and $|\langle E(M) \rangle| = |M| - q(L - 1)$ (missing only the non-idempotent homogeneous powers $a^1, \dots, a^{L-1}$). $\square$

*Remark (algebraic consequence).* In all cases $M$ contains $C_L$ and $C_2$ subgroups and is therefore non-aperiodic (outside $\mathbf{A}$, $\mathbf{R}$, $\mathbf{L}$, $\mathbf{DA}$). The parity dichotomy sharpens its pseudovariety placement: odd-$r$ run-length summary monoids lie in $\mathbf{EA}$ (every non-trivial group action is invisible to idempotent products), whereas even-$r$ monoids — including RLE1 at $r = 4$ — lie outside $\mathbf{EA}$ because the odd $L$-cycle supports genuine $\mathbb{Z}_2$ holonomy generated purely by idempotents. Verified exhaustively in Check 4 of `rle-summary-monoid-check`.

---

## 4. Closed-form prepend-cascade and Rees-coordinate law (`independently-proved`)

Write a broken word $u = b^m d v$ ($d \neq b$) in minimal weighted-tag normal form $(i, A, B; N, D)$ where $i \in I_{\min} = \{(*, 0)\} \cup (A \times \{1, \dots, r\})$ is the minimal head index (collapsing $b$ when $m \equiv 0 \pmod L$), $(A, B) \in Q_{\text{byte}}^2$ are the ordinary and exceptional exits, and $(N, D) \in \mathbb{Z}^2$ are the ordinary-track length and exceptional-minus-ordinary difference.

### Theorem 4 (Exact three-action affine prepend-cascade)

For every broken word $u$ with minimal normal form $(i, A, B; N, D)$ and every symbol $c \in A$, the normal form $(i', A', B'; N', D')$ of the prepended word $c u$ depends on $u$ only through $(i, A, B; N, D)$, with the head update $i' = \alpha_c(i)$ depending solely on $(c, i)$, and the payload $(A, B; N, D)$ updated by one of exactly three affine actions determined solely by $(c, i)$:

| Condition on $(c, i)$ | New head $i' = \alpha_c(i)$ | Exit-pair action $(A', B')$ | Counter update $(N', D')$ | Linear part $(a, b_{\text{lin}})$ on $(N, D)$ |
|---|---|---|---|---|
| $i = (*, 0)$, any $c \in A$ | $(c, 1)$ | `keep`: $(A, B)$ | $(N + 1,\; D)$ | $(0, 1)$ |
| $i = (b, m)$, $c = b$, $1 \le m < r$ | $(b, m + 1)$ | `keep`: $(A, B)$ | $(N + 1,\; D)$ | $(0, 1)$ |
| $i = (b, r)$, $c = b$ | $(*, 0)$ | `keep`: $(A, B)$ | $(N + w(b),\; D)$ | $(0, 1)$ |
| $i = (b, r)$, $c \neq b$ | $(c, 1)$ | `swap`: $(B, A)$ | $(N + D + 1,\; -D + w(b) - 1)$ | $(+1, -1)$ |
| $i = (b, m)$, $c \neq b$, $1 \le m < r$ | $(c, 1)$ | `copyA`: $(A, A)$ | $(N + 1,\; w(b) - 1)$ | $(0, 0)$ |

*Proof.*
- **Case $i = (b, m), c = b$:** Prepending $b$ increments the head run from $m$ to $m + 1$ without changing the break $d$ or tail $v$, so $(A, B)$ and $D$ are unchanged. The carry $\lfloor (m + 1)/L \rfloor - \lfloor m / L \rfloor$ equals $0$ when $m < r$ (giving $N' = N + 1$) and $1$ when $m = r$ (giving $N' = N + 1 + (w(b) - 1) = N + w(b)$ and head $(*, 0)$).
- **Case $i = (*, 0)$:** If $c = b$, the same calculation with $m \equiv 0 \pmod L$ gives carry $0$, head $(c, 1)$, $(A', B') = (A, B)$, and $(N', D') = (N + 1, D)$. If $c \neq b$, the new break occurs at the first letter of $u$: ordinary track $A'$ enters $u$ at $(c, 1)$ (phase $0 \neq r$, length $1 + L_0(u) = 1 + N$, exit $A$), and exceptional track $B'$ enters $u$ from $(c, r)$ (phase $r = i^*$, length $1 + L_r(u) = 1 + N + D$, exit $B$), since $\varepsilon_0 = \varepsilon_r = 0$ at $m \equiv 0 \pmod L$. Both $c = b$ and $c \neq b$ yield the identical result $((c, 1), A, B; N + 1, D)$.
- **Case $i = (b, m), c \neq b, 1 \le m \le r$:** The new head is $c^1$ (so $i' = (c, 1)$ and $i^*_{\text{new}} = r - 1$). Ordinary track $A'$ enters $u$ at phase $0$ (length $1 + L_0(u)$) and exceptional track $B'$ enters $u$ at phase $r$ (length $1 + L_r(u)$). Since $1 \le m \le r$, we have $m + 0 < L$ ($\varepsilon_0 = 0$) and $m + r \ge L$ ($\varepsilon_r = w(b) - 1$), while $i^* = r - m$.
  - When $m = r$: $i^* = 0$, so phase $0$ is exceptional (exit $B$, $L_0(u) = N + D$) and phase $r$ is ordinary (exit $A$, $L_r(u) = N + w(b) - 1$), giving $(A', B') = (B, A)$, $N' = 1 + N + D$, and $D' = L_r(u) - L_0(u) = -D + w(b) - 1$.
  - When $1 \le m < r$: $i^* \in \{1, \dots, r - 1\}$, so both phase $0$ and phase $r$ are ordinary (exit $A$, $L_0(u) = N$, $L_r(u) = N + w(b) - 1$), giving $(A', B') = (A, A)$, $N' = 1 + N$, and $D' = w(b) - 1$. $\square$

### Reconciliation with `lmmx/mibz2` 14:43Z (`rle1_prepend_cascade_check.py`)

In `lmmx/mibz2@5a0146ee89a5aa7a59e857f7fbfb3a1baee21568` (`docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:43Z, and `rle1_prepend_cascade_check.py`), random sampling at $r = 4$ reported **four** linear forms $(a, b_{\text{lin}}) \in \{(0, 1), (+1, -1), (-1, -1), (0, 0)\}$ and a `copyB` action. That extra form $(-1, -1)$ (and `copyB`) arose solely from indexing the counter $N$ as $L_I(u)$ (length from idle $I$) rather than the ordinary-track length $N_{\text{ord}}$: whenever $m = r$ ($i^* = 0$), idle $I$ is the exceptional track, so $L_I = N_{\text{ord}} + D$ and switching into or out of $m = r$ shifts the sign of $D$. In the canonical normal-form coordinates $(N_{\text{ord}}, D)$ of `mibz2-cut-cocycle`, Theorem 4 proves that **only three** actions occur (`keep`, `swap`, `copyA`), corresponding precisely to the Rees-coordinate cascade $(i, g, \lambda) \mapsto (\alpha_c(i), \gamma_c(i) g, \lambda)$ where $\lambda$ (the unordered exit edge, sharpening to the frozen exit $s$ in $K$) is invariant once formed, $i$ is the right-stable $\mathcal{R}$-index, and $(g, N, D)$ is the active payload that synchronises on the first internal break of length $m \not\equiv 0, r \pmod L$. Exhaustively verified over all 29,322 transitions of lengths $2 \le |w| \le 7$ across $r \in \{2, 3, 4\}$ in Check 6 of `rle-summary-monoid-check`.
