# Phase-Native Shared-Prefix Straight-Line Program (Phase-SLP)

- **id:** `phase-native-shared-prefix-slp`
- **kind:** `structure`
- **notation:** $\mathcal{G} = (\Sigma, \mathcal{A}, \mathcal{P}, r)$ with inline threshold $L \ge 1$; phase rules $p = \langle u_p;\, v_{p,1}, \dots, v_{p,k_p} \rangle$; phase children $(p, i)$ expanding to $\operatorname{val}(p, i) = \operatorname{val}(u_p) \cdot \operatorname{val}(v_{p,i})$; virtual binary expansion DAG $\widehat{\mathcal{G}}$; reached non-terminal set $V_{\text{reach}}$; reached multiplicity $m_p$; weighted sequential transducer action $\Phi : \Sigma^* \to \operatorname{Act}(Q, M)$.
- **standing:** `proved` (definitional structure with proved structural correspondence to binary SLPs; checked computationally across 2,000+ instances in `library/realisations/phase-slp-checker/check_phase_slp.py`).
- **statement:** An $n$-ary shared-prefix straight-line program (phase-SLP) factors a family of $k_p$ binary concatenations sharing a common left operand $u_p$ into a single production $\langle u_p;\, v_{p,1}, \dots, v_{p,k_p} \rangle$ while inducing an exact virtual binary expansion DAG $\widehat{\mathcal{G}}$ on the same non-terminal strings and supporting both string materialisation and monoid-valued / weighted-transducer evaluation.
- **hypotheses:** Finite alphabet $\Sigma$; inline length threshold $L \ge 1$; acyclic topological ordering of phases $p_1, \dots, p_m$ in which every operand of $p_t$ is either a leaf in $\mathcal{A}$ or a child $(p_{t'}, i')$ with $t' < t$.
- **sources:**
  - `docs/REMIT.md` (`d9720dc088f6eaa9b5a2cefbbac2cd95f395e8ea`, founding questions 4–5).
  - `lmmx/mibz2@e1ddf5e45e2821d3bdddd0810bca894460e9c610`, `docs/journal/2026-12-08-exchange/0212-claude.md` (Question 1: phase-native grammar $\langle U; V_1, \dots, V_k \rangle$) and `0212-chatgpt.md` (§2–§3: same-winner batches and one-scan writer).
  - `mibz2-routing-spelling` (`sources/registry.tsv`, commit `a621a00bc5359c3001d306da8e421c226519dc4b`).
- **dependencies:** None (standalone); consumed by `phase-slp-reverse-scan-and-inlining-laws`, `right-end-induction-births-and-phase-widths`, and `phase-slp-checker`.

---

## 1. Formal Definition

Let $\Sigma$ be a finite alphabet and let $L \ge 1$ be an **inline length threshold** (every word of length at most $L$ may be stored directly as a leaf). A **phase-native shared-prefix straight-line program (phase-SLP)** is a quadruple $\mathcal{G} = (\Sigma, \mathcal{A}, \mathcal{P}, r)$ consisting of:

1. **Terminal (inlined) leaves $\mathcal{A}$:** a finite index set equipped with an explicit spelling map $\operatorname{val} : \mathcal{A} \to \Sigma^+$ satisfying $1 \le |\operatorname{val}(a)| \le L$ for all $a \in \mathcal{A}$.
2. **Phase rules $\mathcal{P} = (p_1, \dots, p_m)$:** a finite ordered list of $n$-ary shared-prefix productions
   $$p_t = \langle u_t;\, v_{t,1}, \dots, v_{t,k_t} \rangle, \qquad k_t \ge 1,$$
   where the **shared prefix operand** $u_t$ and each **suffix (loser) operand** $v_{t,i}$ ($1 \le i \le k_t$) lie in
   $$\mathcal{V}_{<t} := \mathcal{A} \;\sqcup\; \{(p_{t'}, i') : 1 \le t' < t,\; 1 \le i' \le k_{t'}\}.$$
3. **Root $r \in \mathcal{V} := \mathcal{A} \sqcup \{(p_t, i) : 1 \le t \le m,\; 1 \le i \le k_t\}$.**

The **expansion** $\operatorname{val} : \mathcal{V} \to \Sigma^+$ is uniquely defined by structural recursion:
$$\operatorname{val}(p_t, i) := \operatorname{val}(u_t) \cdot \operatorname{val}(v_{t,i}), \qquad |\operatorname{val}(p_t, i)| = |\operatorname{val}(u_t)| + |\operatorname{val}(v_{t,i})|.$$
A **binary SLP** is the special case $k_t = 1$ for every $t \in \{1, \dots, m\}$.

## 2. Virtual Binary Expansion DAG and Storage Footprint

Every phase-SLP $\mathcal{G}$ induces a canonical **virtual binary expansion DAG** $\widehat{\mathcal{G}} = (\mathcal{V}, E, r)$ whose internal vertices are the phase children $\mathcal{V}_{\text{nt}} := \mathcal{V} \setminus \mathcal{A}$ and in which each $(p_t, i) \in \mathcal{V}_{\text{nt}}$ has ordered binary children $(\text{left}, \text{right}) = (u_t, v_{t,i})$.

- Let $V_{\text{reach}} \subseteq \mathcal{V}_{\text{nt}}$ be the set of non-terminal phase children reachable from $r$ in $\widehat{\mathcal{G}}$ (empty when $r \in \mathcal{A}$).
- For each phase $p_t \in \mathcal{P}$, its **reached multiplicity** is
  $$m_t := \bigl|\{i \in \{1, \dots, k_t\} : (p_t, i) \in V_{\text{reach}}\}\bigr| \in \{0, \dots, k_t\}.$$
- **Dense child indexing:** Enumerating $\mathcal{V}_{\text{nt}}$ in ascending phase order $(p_1, 1), \dots, (p_1, k_1), (p_2, 1), \dots, (p_m, k_m)$ gives a topological order on $\widehat{\mathcal{G}}$: every operand of $(p_t, i)$ has strictly smaller index than every child of $p_t$, and distinct children of the same phase $p_t$ are mutually independent.
- **Operand-slot comparison:** Storing $p_t = \langle u_t; v_{t,1}, \dots, v_{t,k_t} \rangle$ uses **$k_t + 1$ operand slots** (one header slot for $u_t$ plus $k_t$ single-operand child slots for $v_{t,i}$), saving $k_t - 1$ operand slots compared to $k_t$ binary rules ($2k_t$ operand slots). This factor-of-2 reduction in per-child slot width is the exact source of the in-place queuing capacity boundary proved in `phase-slp-reverse-scan-and-inlining-laws`.

## 3. Weighted Sequential Transducer Semantics on a Phase-SLP

Let $\mathcal{T} = (Q, \Sigma, \delta, \omega)$ be a complete deterministic weighted sequential transducer with finite state set $Q$, transition function $\delta : Q \times \Sigma \to Q$, and weight function $\omega : Q \times \Sigma \to M$ into a monoid $(M, \cdot, 1)$ (for exact output-length accounting, $M = (\mathbb{Z}_{\ge 0}, +, 0)$). Extending $\delta$ and $\omega$ to $\Sigma^*$ gives the monoid homomorphism
$$\Phi : \Sigma^* \longrightarrow \operatorname{Act}(Q, M), \qquad \Phi(w)(q) = \bigl(\delta(q, w),\, \omega(q, w)\bigr),$$
with left-to-right composition $(\Phi(u) \triangleright \Phi(v))(q) = \bigl(\delta(\delta(q, u), v),\, \omega(q, u) \cdot \omega(\delta(q, u), v)\bigr)$.

On a phase rule $p = \langle u; v_1, \dots, v_k \rangle$, the $k$ child actions form the shared-prefix family
$$\Phi(p, i) = \Phi(u) \triangleright \Phi(v_i) \qquad (1 \le i \le k).$$
Crucially, **two distinct computational semantics** live on the same phase-SLP:
1. **Whole-word materialisation (reverse topological scan):** expanding $\operatorname{val}(r)$ into an output buffer once, where every reached $(p, i)$ is visited once.
2. **Random-access transducer evaluation:** answering queries $\Phi(x)(q)$ for arbitrary internal nodes $x = (p, i)$ and entering states $q \in Q$ without expanding $\operatorname{val}(x)$ to characters.

`phase-slp-reverse-scan-and-inlining-laws` establishes the exact laws and obstructions separating these two regimes.

## 4. Relations

- **from:** `phase-native-shared-prefix-slp` → **to:** `phase-slp-reverse-scan-and-inlining-laws`
  - **relation:** `governs-evaluation-of`
  - **hypotheses:** Acyclic phase-SLP with $L \ge 1$ and complete deterministic weighted transducer $\mathcal{T}$.
  - **argument:** The virtual binary DAG $\widehat{\mathcal{G}}$ carries the exact reverse-scan copy balance $Q = s + 1 - F - A$, while the $k_p + 1$ phase storage layout and nested transducer chains govern storage capacity, $L$-threshold splitting, and dispatch depth.
  - **consequences:** Separates properties that extend directly from binary SLPs from those where $n$-ary prefix sharing introduces new obstructions.
  - **evidence:** Proved in `library/laws/phase-slp-reverse-scan-and-inlining-laws.md`; verified in `library/realisations/phase-slp-checker/check_phase_slp.py`.
