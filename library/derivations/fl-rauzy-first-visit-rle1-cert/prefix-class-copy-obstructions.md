# Minimal Obstructions and Separations for Wheeler Prefix-Class Copy Discovery

- **id:** `wheeler-prefix-class-copy-obstructions`
- **kind:** `counterexample`
- **notation:** Same as `fl-rauzy-endpoint-refined-first-visit-cocycle` and `rle1-output-certificate-and-fl-product-cocycle`. Let $E = \{0, n-1, x_0\} \cup \{x - 1, x : 1 \le x < n,\; L_{\mathrm{BWT}}[x] \neq L_{\mathrm{BWT}}[x-1]\}$ denote the full set of BWT run heads, run tails, and the primary rank.
- **standing:** `proved` and `checked` (all minimality claims over binary words verified by exhaustive enumeration in `check.py` Suites C1–C3; provisional pending independent second-reader check).
- **statement:** Six explicit minimal counterexamples and obstructions delimit what sparse Wheeler prefix-class information can and cannot certify:
  1. **Primary-seam wrapping false positive ($n = 4, L = 2$).** Omitting the primary-seam gate $p \le n - L$ causes $\mu_L(I_L(w)) \le p - L$ to falsely certify a wrapping cyclic match.
  2. **Mono-run run-end (+ primary) insufficiency ($n = 7, L = 2$ and $L = 3$).** Even knowing the exact prefix class $C = I_L(w)$ and all run-end and primary positions $\{\mathrm{SA}[e] : e \in E\}$, $E \cap C$ can be empty while $p$ has a valid earlier disjoint source.
  3. **Left-maximal run-end (+ primary) insufficiency ($n = 7$ for all ends $\ge p$; $n = 11, L=2$ and $n = 12, L=3$ for all ends strictly $> p$).** Even when $C$ contains a BWT run boundary separating $q^*$ from $p$ (so $(q^*, p)$ is already left-maximal, $q^* > 0$, $T[q^*-1] \neq T[p-1]$, preventing any $\mathrm{LF}$-backup rescue), every run-end inside $C$ can have $\mathrm{SA} \ge p$ (or strictly $> p$). The exact missing aggregate is $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y]$.
  4. **Unrefined $r$-piece FL Rauzy false-positive obstruction ($n = 3, L = 2$).** Without refining the FL interval exchange at prefix-class endpoints, taking $\min_{y \in P} \mathrm{SA}[y]$ over the unrefined FL leaf piece $P \supsetneq C$ produces false positives pointing to a different length-$L$ prefix.
  5. **Grammar-boundary independence witness ($n = 8, L = 3$).** Two disjoint occurrences $q^* < p$ of the same prefix $w$ can have incompatible parse-tree alignments in the unrefined $r$-piece FL Rauzy SLP (one an exact nonterminal of length $L$, the other straddling the root concatenation), yet both lie in $I_L(w)$ and are connected immediately by $\mu_L(I_L(w))$.
  6. **RLE1 non-convexity and certificate separations.** Inside a single forward Wheeler prefix class $C = I_L(w)$, non-wrapping decoded RLE1 outputs are non-convex (already on the 10-byte 22:25 `mibz2` witness `1112222112`, $\Gamma = 3/2$). Furthermore, $\equiv^{\mathrm{trans}}_w \;\subsetneq\; \equiv^{\mathrm{step}}_w \;\subsetneq\; \equiv^{\mathrm{tot}}_w$ are strictly separated (both generally and in canonical bzip2 RLE1), and in overlap mode $q < p \land s(q) \equiv^{\mathrm{tot}}_w s(p)$ does not imply $D(q) < D(p)$ (already in canonical bzip2 on `raw = 1^4 0^4`, `enc = 1111000000`, $L = 5, q = 4, p = 5, D(4) = D(5) = 4$).
- **hypotheses:** Primitive cyclic words $T \in \Sigma^n$ (binary $\{0, 1\}$ for minimality searches in Items 1–5; valid/canonical bzip2 RLE1 blocks for Item 6).
- **sources:**
  - `lmmx/mibz2@3d8fbc10f0:docs/journal/2026-12-08-exchange/2225-chatgpt.md` (§1: primary seam and `1112222112` RLE1 witness)
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/fl-endpoint-refined-first-visit-cocycle.md`
  - `library/constructions/fl-rauzy-first-visit-rle1-cert/rle1-output-certificate-and-product-cocycle.md`
- **dependencies:**
  - `research/transducers-and-sequential-functions/fl-rauzy-first-visit-rle1-cert/check.py` (Suites C1–C3)

## Catalog of Verified Minimal Witnesses

### Witness 1 — Primary-Seam Wrapping False Positive (`T = 0010`, $n = 4, L = 2$)
- Primitive word $T = \texttt{0010}$ has lexicographically sorted cyclic rotations $R(3) = \texttt{0001} < R(0) = \texttt{0010} < R(1) = \texttt{0100} < R(2) = \texttt{1000}$, so $\mathrm{SA} = [3, 0, 1, 2]$.
- Prefix class $I_2(\texttt{00}) = [0, 1]$ contains positions $\{3, 0\}$, so $\mu_2([0, 1]) = 0$.
- At target $p = 3 > n - L = 2$, $\mu_2 = 0 \le 3 - 2 = 1$ passes even the disjoint inequality, yet $T[3:]$ has only $1$ byte remaining; $R(3)[:2] = \texttt{00}$ wraps across the primary seam. Thus the explicit gate $p \le n - L$ is indispensable.

### Witness 2 — Mono-Run Run-End (+ Primary) Obstruction (`0001001`, $n = 7, L = 2$; `0010010`, $n = 7, L = 3$)
- Exhaustively verified minimal length $n = 7$ over binary primitive words (simultaneously for overlap and ordinary disjoint mode):
  - $L = 2$: $T = \texttt{0001001}$, $w = \texttt{01}$, $p = 5$, $q^* = 2$ ($p - q^* = 3 \ge 2$). Class $I_2(\texttt{01}) = [3, 4]$ lies strictly inside a single $L_{\mathrm{BWT}}$-run and excludes $x_0$, so $E \cap [3, 4] = \emptyset$.
  - $L = 3$: $T = \texttt{0010010}$, $w = \texttt{010}$, $p = 4$, $q^* = 1$ ($p - q^* = 3 \ge 3$). Class $I_3(\texttt{010}) = [3, 4]$ has $E \cap [3, 4] = \emptyset$.

### Witness 3 — Left-Maximal Run-End (+ Primary) Obstruction (`0101101`, $n = 7$; `00110100101`, $n = 11$; `010110101011`, $n = 12$)
- Even requiring $(q^*, p)$ to be **left-maximal** ($q^* > 0$ and $T[q^*-1] \neq T[p-1]$), so $I_L(w)$ **must** contain a BWT run boundary separating $\mathrm{ISA}[q^*]$ and $\mathrm{ISA}[p]$:
  - Minimal with all run-ends in $C$ having $\mathrm{SA} \ge p$: **$T = \texttt{0101101}$ ($n = 7$)** works simultaneously for $L = 2$ ($w = \texttt{10}$) and $L = 3$ ($w = \texttt{101}$), with $p = 4$, $q^* = 1$ ($T[0] = \texttt{0} \neq \texttt{1} = T[3]$, disjoint $p - q^* = 3 \ge L$), class $C = [3, 5]$, and $\{\mathrm{SA}[e] : e \in E \cap C\} = \{4, 6\}$ (both $\ge p = 4$).
  - Minimal with **every** run-end in $C$ strictly **later** than $p$ ($\mathrm{SA}[e] > p$):
    - $L = 2$: **$T = \texttt{00110100101}$ ($n = 11$)**, $w = \texttt{01}$, $p = 4$, $q^* = 1$ ($T[0] = \texttt{0} \neq \texttt{1} = T[3]$), class $C = [2, 5]$, run-end positions in $C$ are $\{9, 7\}$ (all $> 4$).
    - $L = 3$: **$T = \texttt{010110101011}$ ($n = 12$)**, $w = \texttt{101}$, $p = 4$, $q^* = 1$ ($T[0] = \texttt{0} \neq \texttt{1} = T[3]$), class $C = [5, 9]$, run-end positions in $C$ are $\{11, 6\}$ (all $> 4$).
- **Missing aggregate:** Knowing $C = I_L(w)$ and $\{\mathrm{SA}[e] : e \in E\}$ fails because the earliest occurrence $q^*$ can sit strictly inside a BWT run flanked by later occurrences in the same run. The exact missing aggregate is the class-wide minimum $\mu_L(C) = \min_{y \in C} \mathrm{SA}[y]$.

### Witness 4 — Unrefined $r$-Piece FL Rauzy False-Positive Obstruction (`T = 001`, $n = 3, L = 2$)
- $T = \texttt{001}$ has $\mathrm{SA} = [0, 1, 2]$, $\psi = [1, 2, 0]$, and unrefined FL IET pieces $P_0 = [0, 1]$ ($F = \texttt{0}$) and $P_1 = [2, 2]$ ($F = \texttt{1}$).
- Thus $\min_{y \in P_0} \mathrm{SA}[y] = 0$, whereas $P_0$ splits into two distinct length-$2$ prefix classes $I_2(\texttt{00}) = [0, 0]$ ($\mu_2 = 0$) and $I_2(\texttt{01}) = [1, 1]$ ($\mu_2 = 1$).
- Querying $p = 1$ ($T[1:3] = \texttt{01}$, rank $1 \in P_0$) against the unrefined leaf minimum $0$ falsely claims $q = 0$ ($T[0:2] = \texttt{00} \neq \texttt{01}$) is a match. Refining the FL IET at the endpoints of queried prefix intervals eliminates this obstruction completely.

### Witness 5 — Grammar-Boundary Independence (`T = 00001000`, $n = 8, L = 3$)
- In the unrefined $r$-piece FL Rauzy power-SLP of $T = \texttt{00001000}$, the length-$3$ factor $w = \texttt{000}$ occurs disjointly at $q^* = 0$ and $p = 5$:
  - $[5, 8)$ is an **exact** nonterminal of length $3$ in the Rauzy SLP.
  - $[0, 3)$ has minimal enclosing nonterminal equal to the entire root of length $8$ (straddling the top-level split).
- Despite incompatible parse boundaries, both occurrences lie in $I_3(\texttt{000})$ (acquired by Wheeler backward search), and the endpoint-refined FL first-visit cocycle immediately returns $\mu_3(I_3(\texttt{000})) = 0$ for target $p = 5$.

### Witness 6 — RLE1 Non-Convexity and Certificate Separations
- **Non-wrapping canonical RLE1 non-convexity inside one Wheeler prefix class:** On the 10-byte canonical bzip2 block `enc = [1, 1, 1, 2, 2, 2, 2, 1, 1, 2]` (encoding `raw = 1112222212`, from `22:25` mibz2), at $L = 2$ the prefix class $I_2(\texttt{11}) = [0, 2]$ has non-wrapping positions $\mathrm{SA}[0..2] = [0, 7, 1]$, RLE1 entry states $[(\bot, 0), (2, 4), (1, 1)]$, and decoded outputs $[[1, 1], [2, 1], [1, 1]]$ — fragmented with $\Gamma = 3/2$ in forward BWT order.
- **Strict certificate hierarchy $\equiv^{\mathrm{trans}}_w \;\subsetneq\; \equiv^{\mathrm{step}}_w \;\subsetneq\; \equiv^{\mathrm{tot}}_w$:**
  - $\equiv^{\mathrm{trans}}_w \subsetneq \equiv^{\mathrm{step}}_w$: $w = [0]$ ($L = 1$), entry states $(\bot, 0)$ vs $(0, 1)$ both emit $([0],)$ yet exit to $(0, 1) \neq (0, 2)$.
  - $\equiv^{\mathrm{step}}_w \subsetneq \equiv^{\mathrm{tot}}_w$ (general valid RLE1): $w = [0, 0]$ ($L = 2$), states $(0, 3)$ vs $(0, 4)$ have per-step emissions $([0], [])$ vs $([], [0])$, identical total output $[0]$, and distinct exit states $(\bot, 0) \neq (0, 1)$.
  - $\equiv^{\mathrm{step}}_w \subsetneq \equiv^{\mathrm{tot}}_w$ (strictly canonical bzip2 RLE1): $w = [251, 251]$ ($L = 2$, inside canonical encoding of $251^{256}$), states $(251, 3)$ at position $3$ vs $(251, 4)$ at position $4$ have per-step emissions $([251], [251]^{251})$ vs $([251]^{251}, [251])$, identical total output $251^{252}$, and distinct exits $(\bot, 0) \neq (251, 1)$.
- **Zero-count overlap separation ($q < p \land s(q) \equiv^{\mathrm{tot}}_w s(p) \not\implies D(q) < D(p)$):**
  - Valid RLE1: `enc = [0]*10`, $L = 5$, $q = 4, p = 5$, $w = 0^5$, $s(4) = (0, 4)$, $s(5) = (\bot, 0)$, both emit $0^4$, yet $D(4) = D(5) = 4$.
  - Strictly canonical bzip2 RLE1 (full byte alphabet): `raw = [1]*4 + [0]*4` encodes canonically as `enc = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]`; at $L = 5$, $q = 4, p = 5$, $w = 0^5$, $s(4) = (1, 4)$ and $s(5) = (\bot, 0)$ both emit $0^4$, yet $D(4) = D(5) = 4$. Thus decoded overlap safety requires $D(q) < D(p)$ explicitly.
