# Two-Way Separation Between Fragmentation and Co-Lexicographic Width

- **id:** `fragmentation-vs-colex-width`
- **kind:** `law`
- **notation:**
  - $(A, <)$: finite totally ordered alphabet.
  - $\le_{\mathrm{colex}}$: co-lexicographic order on $A^*$ ($u <_{\mathrm{colex}} v \iff u^R <_{\mathrm{lex}} v^R$, where $w^R$ is the reversal of $w$). Under prepending of letters to histories, prefix-first lexicographic order on prepended histories is identical to co-lexicographic order on histories read in acquisition order.
  - $\mathrm{Pref}(L)$: the set of prefixes of a regular language $L \subseteq A^*$.
  - $\mathrm{width}^D(L)$: the deterministic co-lexicographic width of $L$ (Cotumaccio, D'Agostino, Policriti, Prezza): the minimum $p \ge 1$ for which $L$ is accepted by a $p$-sortable DFA; equivalently, by their characterising theorem, the largest integer $p$ such that $p$ distinct states of the trimmed minimal DFA of $L$ all recur infinitely often along a single monotone co-lexicographic sequence in $\mathrm{Pref}(L)$ (in particular, $\mathrm{width}^D(L) = 1$ iff $L$ is a Wheeler language).
  - $G_\varphi(F)$, $Q_\varphi(F)$, $\Gamma_\varphi(F) = G_\varphi(F) / Q_\varphi(F)$: fragmentation, distinct value count, and fragmentation ratio of an evaluation $\varphi$ (such as the Myhill–Nerode residual map on $\mathrm{Pref}(L)$) on a finite family $F$ sorted in co-lexicographic order.
- **standing:** `independently-proved`, `computational-evidence` (both explicit witness families verified for $d = 1..8$ and $m = 2..8$ in `check_all.py`; fixed-language equivalence connects to Cotumaccio et al. via `source-stated` citation from `mibz2` 14:01Z, with independent self-contained proof for the Wheeler prefix-domain correspondence).
- **statement:** Deterministic co-lexicographic width $\mathrm{width}^D(L)$ and equal-length floor fragmentation $\Gamma$ are **numerically incomparable in both directions** across regular languages, while agreeing qualitatively on a single fixed language's prefix domain:
  1. **Width $1$ does not uniformly bound $\Gamma$ across languages:** For every $d \ge 1$, the finite language
     $$L_d = \{0, 1\}^d \;\cup\; \{w \# : w \in \{0, 1\}^d,\; w_1 = 1\}$$
     over $0 < 1 < \#$ is a Wheeler language ($\mathrm{width}^D(L_d) = 1$, witnessed directly by its finite prefix trie), yet on the complete floor $F = \{0, 1\}^d \subset \mathrm{Pref}(L_d)$ sorted in co-lexicographic order, its Myhill–Nerode residual evaluation has $Q = 2$, $G = 2^d$, and $\Gamma = 2^{d-1}$.
  2. **Arbitrarily large width is compatible with $\Gamma = 1$ on every equal-length floor:** For every $m \ge 2$, the regular language
     $$M_m = \{w \in \{0, 1\}^* : |w| \equiv 0 \pmod m\}$$
     over $0 < 1$ has deterministic co-lexicographic width $\mathrm{width}^D(M_m) = m$ (its $m$ minimal-DFA states all recur infinitely often along the strictly increasing co-lexicographic sequence $\varepsilon <_{\mathrm{colex}} 0 <_{\mathrm{colex}} 00 <_{\mathrm{colex}} \cdots$), yet on **every** equal-length floor $\{0, 1\}^d$ ($d \ge 1$), all words share the same residual, giving $Q = G = \Gamma = 1$.
  3. **Fixed-language qualitative link (domain-corrected):** Fix a single regular language $L \subseteq A^*$ and equip $\mathrm{Pref}(L)$ with its Myhill–Nerode minimal-DFA state colouring $\rho_L : \mathrm{Pref}(L) \to Q_{\min}(L)$ under $\le_{\mathrm{colex}}$. Then $\mathrm{width}^D(L) = 1$ (i.e. $L$ is Wheeler) **if and only if** the mixed-length fragmentation $\sup_{F \subset \mathrm{Pref}(L) \text{ finite}} G_{\rho_L}(F)$ is finite (bounded by the state count of a Wheeler DFA accepting $L$). For a total colouring $\varphi : A^* \to C$ observed on every word, the corresponding language encoding is $L_\varphi = \{w \#_{\varphi(w)} : w \in A^*\}$ over $A \cup \{\#_c : c \in C\}$, which preserves the full domain $A^*$ as $\mathrm{Pref}(L_\varphi) \cap A^*$ while separating distinct outputs by fresh terminal markers.
- **hypotheses:** Finite totally ordered alphabet $(A, <)$ and regular languages / finite-state evaluations on $A^*$.
- **sources:**
  - `docs/campaigns/2026-12-08.md` (lines 34–37: commissioning open question on the relation between $\Gamma$ and co-lex width, referencing Alanko–D'Agostino–Policriti–Prezza on Wheeler languages and Cotumaccio–D'Agostino–Policriti–Prezza on co-lex width).
  - `mibz2-p1-p3` (`lmmx/mibz2` commit `6ddc0cf2b`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 13:45Z).
  - Newer `lmmx/mibz2` journal snapshot (commit `5a0146ee89a5aa7a59e857f7fbfb3a1baee21568`, `docs/journal/2026-12-08-routing-and-spelling/README.md`, 14:01Z, and `docs/journal/2026-12-08-exchange/1401-chatgpt.md`: both separation witnesses and the terminal-marker domain condition; independently verified and proved here).
- **dependencies:** `library/laws/coloured-finite-convex-refinement.md` and `library/laws/floor-fragmentation-trichotomy.md` (separates mixed-length $|\chi|$ from fixed-floor $G(A^d)$).

---

## 1. Independent Proof

### Proof of (1): Wheeler Languages with Exponential Floor $\Gamma$
Fix $d \ge 1$ and $L_d = \{0, 1\}^d \cup \{w \# : |w| = d, w_1 = 1\}$ over $0 < 1 < \#$.
1. **$\mathrm{width}^D(L_d) = 1$ (Wheeler):** Consider the finite prefix trie $T_d$ of $L_d$, whose states are the prefixes $u \in \mathrm{Pref}(L_d)$, each having in-degree $1$ (except $\varepsilon$, in-degree $0$). Because every non-root state has a unique incoming edge, $T_d$ is automatically input-consistent. Order the states of $T_d$ by the co-lexicographic order of their unique reaching words: $u \prec v \iff u <_{\mathrm{colex}} v$.
   - The root $\varepsilon$ is minimum in $\le_{\mathrm{colex}}$.
   - If $u$ ends with letter $a$ and $v$ ends with letter $b$ with $a < b$, then $u^R$ begins with $a < b$, so $u <_{\mathrm{colex}} v$.
   - If $u' <_{\mathrm{colex}} v'$ and both have outgoing edge $a$, then $(u' a)^R = a (u')^R <_{\mathrm{lex}} a (v')^R = (v' a)^R$, so $u' a <_{\mathrm{colex}} v' a$.
   Thus $T_d$ is a Wheeler DFA accepting $L_d$, proving $\mathrm{width}^D(L_d) = 1$.
2. **$\Gamma = 2^{d-1}$ on $\{0, 1\}^d$:** For any $w = w_1 w_2 \cdots w_d \in \{0, 1\}^d$, its right residual in $L_d$ is $\{\varepsilon\}$ if $w_1 = 0$ and $\{\varepsilon, \#\}$ if $w_1 = 1$, giving $Q = 2$. In co-lexicographic order on $\{0, 1\}^d$, words are ordered by their reversal $w_d w_{d-1} \cdots w_1$ (equivalently as $d$-bit binary integers with $w_1$ as the **least significant bit**). Hence $w_1$ strictly alternates $0, 1, 0, 1, \dots, 0, 1$ across all $2^d$ words, giving $G = 2^d$ and $\Gamma = G / Q = 2^{d-1}$.

Notice why this does not contradict Wheeler boundedness: the Wheeler trie $T_d$ has $|T_d| = 2^{d+1} - 1 + 2^{d-1}$ states, which grows with $d$; $\mathrm{width}^D(L_d) = 1$ only bounds fragmentation by the size of a Wheeler DFA for $L_d$ (not by a universal constant independent of $L_d$).

### Proof of (2): Large Co-Lex Width with Trivial Floor $\Gamma = 1$
Fix $m \ge 2$ and $M_m = \{w \in \{0, 1\}^* : |w| \equiv 0 \pmod m\}$ over $0 < 1$.
1. **$\mathrm{width}^D(M_m) = m$:** The trimmed minimal DFA of $M_m$ has $m$ states $q_0, q_1, \dots, q_{m-1}$ with $\delta(q_i, 0) = \delta(q_i, 1) = q_{(i+1) \bmod m}$ and accepting state $q_0$. Along the strictly increasing co-lexicographic sequence $\varepsilon <_{\mathrm{colex}} 0 <_{\mathrm{colex}} 00 <_{\mathrm{colex}} 000 <_{\mathrm{colex}} \cdots$ in $\mathrm{Pref}(M_m) = \{0, 1\}^*$, the reached state is $q_{n \bmod m}$, so all $m$ minimal-DFA states recur infinitely often along one monotone co-lex sequence. Since $|Q_{\min}(M_m)| = m$, the width cannot exceed $m$; by the monotone-recurrence lower bound (at least one state per recurring class must lie in every chain of any co-lex chain cover of the minimal DFA), $\mathrm{width}^D(M_m) = m$.
2. **$Q = G = \Gamma = 1$ on every equal-length floor:** Every word $w \in \{0, 1\}^d$ reaches the single state $q_{d \bmod m}$, so every equal-length floor is monochromatic: $Q = G = \Gamma = 1$.

### Proof of (3): Fixed-Language Equivalence on $\mathrm{Pref}(L)$
Fix a single regular language $L \subseteq A^*$.
- ($\Rightarrow$) Suppose $\mathrm{width}^D(L) = 1$, so $L$ is accepted by some finite Wheeler DFA $\mathcal{W} = (W, A, \delta_W, w_0, F_W)$ with Wheeler order $\prec$ on $W$. By the defining axioms of a Wheeler order, for every $u, v \in \mathrm{Pref}(L)$ reaching states $p, q \in W$ with $p \prec q$, we have $u <_{\mathrm{colex}} v$ (proved immediately by induction on the longest common suffix of $u$ and $v$). Consequently, the fibres of the state map $\sigma_W : \mathrm{Pref}(L) \to W$ are **convex intervals** in $(\mathrm{Pref}(L), \le_{\mathrm{colex}})$! Since $\sigma_W$ refines the Myhill–Nerode residual colouring $\rho_L$, every finite family $F \subset \mathrm{Pref}(L)$ satisfies $G_{\rho_L}(F) \le G_{\sigma_W}(F) \le |W| < \infty$.
- ($\Leftarrow$) Conversely, if $\sup_{F \subset \mathrm{Pref}(L) \text{ finite}} G_{\rho_L}(F) \le B < \infty$, then no two distinct minimal-DFA states can alternate more than $B$ times along any monotone co-lexicographic sequence in $\mathrm{Pref}(L)$. Hence at most one minimal-DFA state can recur infinitely often along any monotone co-lexicographic sequence in $\mathrm{Pref}(L)$, giving $\mathrm{width}^D(L) = 1$ (Alanko–D'Agostino–Policriti–Prezza / Cotumaccio et al. characterisation of Wheeler languages).

**Reconciliation of commissioning lead:** `docs/campaigns/2026-12-08.md` (line 37) left the relation between $\Gamma$ and co-lex width open. The three parts above settle it cleanly: numerically they separate in both directions across families (width $1$ allows $\Gamma = 2^{d-1}$ on $A^d$, while width $m$ allows $\Gamma = 1$ on every $A^d$), whereas qualitatively on a fixed language's prefix domain, $\mathrm{width}^D(L) = 1$ is equivalent to finite mixed-length $|\chi|$ of the minimal-DFA state colouring.

---

## 2. Computational Evidence

Verified by `library/constructions/floor-fragmentation-trichotomy-checker/check_all.py` (Part 4):
- Family 1 ($L_d$, $d = 1..8$): directly builds the finite prefix trie, verifies all Wheeler axioms (input-consistency, label order, co-lex monotonicity) so $\mathrm{width}^D(L_d) = 1$, and verifies $Q = 2$, $G = 2^d$, $\Gamma = 2^{d-1}$ on $\{0, 1\}^d$ in co-lex order.
- Family 2 ($M_m$, $m = 2..8$): verifies all $m$ minimal states recur periodically along $0^n$, $|\chi| = \infty$ via $\mathcal{G}_{\mathrm{mix}}$, and $G(A^d) = Q = \Gamma = 1$ on all floors $d = 1..10$.
