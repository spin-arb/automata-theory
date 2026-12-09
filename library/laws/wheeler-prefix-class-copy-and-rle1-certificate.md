# Wheeler prefix-class copy discovery: primary-seam laws, run-end obstructions, and RLE1 output-byte certificates

- **id:** `wheeler-prefix-class-copy-and-rle1-certificate`
- **kind:** `law` (exact characterisations, minimal counterexample witnesses, and RLE1 certificate reduction)
- **notation:**
  - $T = T[0..n-1] \in \Sigma^n$: primitive cyclic word of length $n \ge 2$ over $\Sigma = \{0, \dots, q-1\}$; fixed copy length $L \in \{1, \dots, n-1\}$.
  - $I_L(p) \subseteq [0, n)$, $\mathrm{cid}_L(p)$, $\mu_L(p) := \min_{x \in I_L(p)} \mathrm{SA}[x]$: length-$L$ Wheeler (cyclic suffix-order) prefix class, 1-based class ID, and global earliest text occurrence (see `library/constructions/phi-inv-tropical-prefix-class-monoid.md`).
  - $\mathcal{T}_{\mathrm{RLE1}} = (Q, \Sigma, \delta, \lambda)$ (`mibz2-rle1-pilot`): deterministic sequential RLE1 decoder with $|Q| = 4q + 1$, $Q = \{S\} \cup \{(c, m) : c \in \Sigma, m \in \{1,2,3\}\} \cup \{P(c) : c \in \Sigma\}$; entering state $s(p) := \delta(S, T[0..p))$ ($s(0) = S$); decoded output offset $\mathrm{out\_pos}(p) := |\lambda(S, T[0..p))|$; count-byte positions $K := \{k \in [0, n) : s(k) = P(c) \text{ for some } c\}$, $\zeta := |K|$.
  - Universal entering-state tag for first byte $a = w_0$: $\tau_a(s) := \mathrm{Lit}(m)$ if $s = (a, m)$ ($m \in \{1,2,3\}$), $\mathrm{Cnt}(c)$ if $s = P(c)$, and $\mathrm{Lit}(0)$ otherwise ($s = S$ or $s = (c, m)$ with $c \ne a$).
  - RLE1 hazard set: $H_{\mathrm{RLE1}}(T) := \bigcup_{k \in K} \{k-3, k-2, k-1, k\} \subseteq [0, n)$.
- **standing:** `independently-proved` (Laws 1–5 proved below) with `computational-evidence` (`library/realisations/phi_inv_tropical_prefix_class_checker.py`, `research/composition-and-summaries/phi-inv-tropical-prefix-class-monoid/report.txt`, Checks 4–7).
- **statement:** (1) For encoded-byte copy discovery at fixed length $L$ on a primitive cyclic word $T$, the primary seam reduces to the single guard $p \le n - L$, under which $\mu_L(p) < p$ (overlap) and $\mu_L(p) \le p - L$ (ordinary) are exact necessary and sufficient conditions for an earlier usable non-wrapping source — completely independent of grammar boundaries. (2) Bare prefix-class IDs plus all BWT run-end SA positions (and primary rank) fail in two distinct ways, witnessed minimally at $n = 7, L = 2$ by `0001001` (zero run ends in class) and `0101001` (run ends present in class, all $> p$, while interior source $q < p$ exists); the exact missing aggregate is $\mu_L(p)$ (not run-end samples or $k$-local neighbours). (3) Upgrading an encoded-byte copy certificate to an RLE1 output-byte copy certificate requires four exact extra quantities: entering-state compatibility (universal $(q+4)$-tag $\tau_a$, collapsing further to $\mathrm{SafeLit}(h)$ for $m \le 3-h$), decoded source offset $\mathrm{out\_pos}(q)$, decoded length $|\lambda(s(q), w)|$, and exit state $\delta(s(p), w)$; equal decoded length does not imply equal bytes (`1112222112`), equal bytes do not imply equal exit state (`11`), and overlap mode admits zero-progress self-copying (`0^{10}`, $q=4, p=5, L=5$, $\mathrm{out\_pos}(4)=\mathrm{out\_pos}(5)=4$). (4) RLE1 entering-state compatibility resists both bounded backward context (mod-5 run parity) and Wheeler convexity inside a single prefix class (minimal witness `00000001`, $L=2$, factor `00`). (5) Nevertheless, masking out the $4\zeta$-support RLE1 hazard set $H_{\mathrm{RLE1}}(T)$ ($\le \zeta$ text intervals, $\le 2\zeta$ extra $\Phi^{-1}$ cuts, zero extra monoid coordinates in $\mathcal{M}_{\mathrm{trop}}$) certifies exact output-byte equality AND strict decoded forward progress $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ for ALL safe pairs $q < p \le n-L$ and ALL $L \ge 1$, plus exact exit-state equality for ALL $L \ge 3$.
- **hypotheses:** Primitive cyclic word $T \in \Sigma^n$ for Laws 1–2 and 4b; valid RLE1-encoded block (ending outside $\{P(c)\}$) for Laws 3, 4, and 5.
- **sources:**
  - `appendens/exp@c90ffe52222528f1523a02a92bc271a3bc1ae80a` (`2026/12/mus-staircase.md`, `#post-9`)
  - `lmmx/mibz2@3d8fbc10f0cf231fcd0b10ece7ada8af8eb746d8` (`docs/journal/2026-12-08-exchange/2225-chatgpt.md`, `k_local_emitter_witnesses.py`)
  - `lmmx/mibz2@e0ceb4319f23228431597297a40980c9823fc508` (`docs/journal/2026-12-08-exchange/0029-chatgpt.md`)
  - `mibz2-rle1-pilot` (`lmmx/mibz2@a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781`, `research/synthesis/rle1-boundary-state-pilot/README.md`)
- **dependencies:** `library/constructions/phi-inv-tropical-prefix-class-monoid.md`, `sources/registry.tsv`

---

## Law 1 (Primary-seam exactness for encoded-byte copy discovery — `independently-proved`; Check 4)

Fix $L \in \{1, \dots, n-1\}$ and $p \in \{0, \dots, n-1\}$.
1. If $p > n - L$, no non-wrapping encoded copy of length $L$ can start at $p$.
2. If $p \le n - L$, then $\mu_L(p) \le p \le n - L$ automatically (so $\mu_L(p)$ is never a wrap-around position), and for every $q < p$ we have $q + L < p + L \le n$, hence
   $$T[q..q+L) = T[p..p+L) \iff \mathrm{ISA}[q] \in I_L(p) \iff \mathrm{cid}_L(q) = \mathrm{cid}_L(p).$$
3. Consequently, for every $p \le n - L$:
   - **Overlap-allowing mode:** an earlier non-wrapping length-$L$ encoded source exists $\iff \mu_L(p) < p$, and $q^* = \mu_L(p)$ is always the earliest usable source.
   - **Ordinary (non-overlapping) mode:** an earlier non-overlapping non-wrapping length-$L$ encoded source ($q + L \le p$) exists $\iff \mu_L(p) \le p - L$, and $q^* = \mu_L(p)$ is always a valid earliest usable source (maximising source distance $p - q$).
4. **Grammar-boundary independence:** Because $I_L(p)$ and $\mu_L(p)$ depend solely on cyclic rotations in Wheeler order, $q^* = \mu_L(p)$ is recovered identically whether $T[q^*..q^*+L)$ and $T[p..p+L)$ align with or straddle arbitrary SLP/grammar rule cuts (verified explicitly in Check 3 with $q = 1$ inside rule $X_0 = (1,2,3,4,5,6)$ and $p = 8$ straddling $X_1|X_2 = (7,8,2,3)|(4,5,9,10)$ for $w = (2,3,4,5)$).

*Proof.* Since $p \in \mathrm{SA}[I_L(p)]$, $\mu_L(p) \le p \le n - L$. Any $q < p$ has $q + L < n$, so the length-$L$ prefixes of $\mathrm{rot}(q)$ and $\mathrm{rot}(p)$ coincide with the linear slices $T[q..q+L)$ and $T[p..p+L)$. Since $\mu_L(p)$ is the minimum of $\{q : \mathrm{ISA}[q] \in I_L(p)\}$, an element $< p$ (resp. $\le p - L$) exists iff the minimum satisfies that inequality. $\square$

---

## Law 2 (Run-end insufficiency and $k$-local blindness — `independently-proved`; Check 4)

Knowing $\mathrm{cid}_L(p)$ together with the SA values of **all** BWT run heads, BWT run tails, and the primary rank $x_0 = \mathrm{ISA}[0]$ is **insufficient** to decide copy eligibility or produce an earlier usable source, via two distinct obstructions (both verified minimal over all primitive binary words):

1. **Obstruction 2a (Interior-of-run class with zero run ends):**
   - Minimal primitive binary witness: $T = \texttt{0001001}$ ($n = 7, r = 2, L = 2$), cyclic BWT `1100000` (run ends $\{0, 1, 2, 6\}$, primary rank $x_0 = 0$).
   - The length-2 prefix class of `01` is ranks $\{3, 4\}$ with $\mathrm{SA}[3..4] = [5, 2]$: strictly inside the `0`-run $[2, 6]$, containing **zero** run ends and excluding $x_0 = 0$. Yet target $p = 5$ has valid non-overlapping non-wrapping source $q = 2 \le 5 - 2$.
2. **Obstruction 2b (Populated-boundary class with interior earliest source):**
   - Minimal primitive binary witness: $T = \texttt{0101001}$ ($n = 7, r = 2, L = 2$), cyclic BWT `1110000` (run ends $\{0, 2, 3, 6\}$, primary rank $x_0 = 2$).
   - The length-2 prefix class of `10` is ranks $\{4, 5, 6\}$ with $\mathrm{SA}[4..6] = [3, 1, 6]$. It **does** contain run end $6$ ($\mathrm{SA}[6] = 6 > p = 3$), yet for target $p = 3$ every run end in the class is later than $p$, while the unique earlier usable source $q = 1 \le 3 - 2$ sits at interior rank $5$.
3. **Arbitrary-radius $k$-local blindness:**
   - For any radius $k \ge 1$ and motif $U = (20, 21, 22)$ ($L = 3$), forming $U 0 \cdot U (k+1) \cdot \prod_{j=1}^{k} U j \cdot \prod_{j=k+2}^{2k+1} U j$ ($n = 8k + 8$) places target $p = 4$ at rank distance $k+1$ from source $q = 0$, surrounded on both sides by $k$ later occurrences ($> 4$). Every $k$-local neighbour sweep misses $q = 0$, while $\mathcal{M}_{\mathrm{trop}}$ recovers $\mu_3(4) = 0$ directly (verified for $k = 1, 2, 4$ in Check 4).
4. **Exact missing aggregate:** The minimal aggregate missing from $(\mathrm{cid}_L(p),\; \mathrm{SA}[\text{run ends}])$ is the **prefix-class minimum orbit position** $\mu_L(p) = \min_{x \in I_L(p)} \mathrm{SA}[x]$ (or $\mu_L^A(p)$ for a masked eligible source set $A$), which `library/constructions/phi-inv-tropical-prefix-class-monoid.md` computes in one $\mathcal{M}_{\mathrm{trop}}$ contraction.

---

## Law 3 (Exact extra RLE1 information for an output-byte copy certificate — `independently-proved`; Check 5)

Suppose $q < p \le n - L$ satisfy the encoded-byte certificate $T[q..q+L) = T[p..p+L) = w = a^h u$ ($a = w_0$, $h \ge 1$, $u = \varepsilon$ or $u_0 \ne a$). To emit $\lambda(s(p), w)$ by copying from the decoded output buffer at $q$ and continue decoding safely at $p+L$, an output-byte certificate requires **exact four extra RLE1 quantities**:

1. **Entering-state compatibility** (certifying $\lambda(s(q), w) = \lambda(s(p), w)$):
   - **Universal $(q+4)$-tag sufficiency:** Given only $a = w_0 = F[\mathrm{ISA}[p]]$, the $4q + 1$ RLE1 states collapse to at most $q + 4$ canonical tags $\tau_a(s) \in \{\mathrm{Lit}(0), \mathrm{Lit}(1), \mathrm{Lit}(2), \mathrm{Lit}(3)\} \cup \{\mathrm{Cnt}(c) : c \in \Sigma\}$. Whenever $\tau_a(s(q)) = \tau_a(s(p))$, BOTH $\lambda(s(q), w) = \lambda(s(p), w)$ AND $\delta(s(q), w) = \delta(s(p), w)$ hold for every $w$ starting with $a$ (verified over 14,196 `(w, state)` pairs for $q = 3, L \le 6$ in Check 5).
   - **Sharper $h$-dependent collapse:** Whenever $h < L$, all literal tags $\mathrm{Lit}(m)$ with $0 \le m \le 3 - h$ merge into a single safe class $\mathrm{SafeLit}(h)$ (e.g. for $h = 1$, $\mathrm{Lit}(0), \mathrm{Lit}(1), \mathrm{Lit}(2)$ all give identical output and exit state; verified over 1,692 checks).
2. **Decoded source buffer offset** $\mathrm{out\_pos}(q) = |\lambda(S, T[0..q))|$ (with strict progress guard $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ in overlap mode).
3. **Decoded copy byte length** $\ell_{\mathrm{out}}(q, L) = |\lambda(s(q), w)| = \mathrm{out\_pos}(q+L) - \mathrm{out\_pos}(q)$ (which differs from $L$ whenever $w$ contains a count byte).
4. **Exit RLE1 state** $s(p+L) = \delta(s(p), w)$ (automatically equal to $s(q+L)$ whenever $\tau_a(s(q)) = \tau_a(s(p))$, or when $L \ge 3$ and $q, p \notin H_{\mathrm{RLE1}}(T)$ by Law 5).

**Three necessity witnesses (Check 5):**
- **Equal decoded length $\not\Rightarrow$ equal decoded bytes** (reproducing `2225-chatgpt.md`): $T = \texttt{1112222112}$, $q = 1, p = 7, L = 3$, $w = \texttt{112}$: $\lambda((1,1), w) = \texttt{112}$ vs $\lambda(P(2), w) = \texttt{212}$ (both length 3, different bytes).
- **Equal decoded bytes $\not\Rightarrow$ equal exit state:** $w = \texttt{11}$ ($L = 2$): from $S$ vs $(1, 2)$, both emit `11`, yet exit states are $(1, 2)$ vs $P(1)$.
- **Zero-progress equal-output self-copy pathology in overlap mode:** $T = \texttt{0}^{10}$ (valid RLE1 block: two `0000`+count `0` packets), $q = 4, p = 5, L = 5$, $w = \texttt{00000}$: $s(4) = P(0)$, $s(5) = S$, $\lambda(P(0), w) = \texttt{0000} = \lambda(S, w)$ (exact same output bytes!), yet $\mathrm{out\_pos}(4) = \mathrm{out\_pos}(5) = 4$ (because byte $4$ is a `0` count byte emitting $\varepsilon$). An overlap-allowing output copy would read unwritten bytes at its own write cursor!

---

## Law 4 (RLE1 obstructions: unbounded context and Wheeler non-convexity — `independently-proved`; Check 6)

1. **Unbounded backward-context (mod-5) obstruction:** For every context length $k \ge 1$, taking $m = \lfloor k/5 \rfloor + 1$, the prefixes $1^{5m}$ and $1^{5m+4}$ share the exact $k$-byte suffix $1^k$, yet $1^{5m}$ enters $S$ ($\mathrm{Lit}(0)$) while $1^{5m+4}$ enters $P(1)$ ($\mathrm{Cnt}(1)$), producing different outputs on $w = \texttt{21}$ (`21` vs `111`). Thus RLE1 entering-state compatibility cannot be determined from $I_L(w)$ plus any fixed number of backward LF steps.
2. **Wheeler non-convexity inside a single prefix class:** Even restricted to non-wrapping positions of a single length-$L$ prefix class $I_L(w)$, RLE1 output equivalence need NOT be convex in Wheeler (suffix) order.
   - Minimal primitive binary witness: $T = \texttt{00000001}$ ($n = 8$, valid RLE1, $L = 2$, factor $w = \texttt{00}$). In Wheeler order, the six non-wrapping positions in $I_2(\texttt{00})$ sit at ranks $0, 1, 2, 3, 4, 5$ ($p = 0, 1, 2, 3, 4, 5$) with RLE1 outputs `00`, `00`, `00`, `0`, `0`, `00` — an exact $A, B, A$ interleaving.

---

## Law 5 (Universal $4\zeta$-support RLE1 hazard mask theorem — `independently-proved`; Check 7)

Let $T \in \Sigma^n$ be any valid RLE1-encoded block with $\zeta$ count-byte positions $K = \{k_1, \dots, k_\zeta\}$, and define the **RLE1 hazard mask**
$$H_{\mathrm{RLE1}}(T) := \bigcup_{k \in K} \{k - 3,\; k - 2,\; k - 1,\; k\} \subseteq [0, n)$$
(size $|H_{\mathrm{RLE1}}(T)| \le 4\zeta$, a union of at most $\zeta$ contiguous text intervals). Then for **every** $L \in \{1, \dots, n-1\}$ and **every** pair of safe positions $q, p \in [0, n - L] \setminus H_{\mathrm{RLE1}}(T)$ with $q < p$ and $T[q..q+L) = T[p..p+L) = w$:
1. **Exact output-byte equality:** $\lambda(s(q), w) = \lambda(s(p), w)$ for all $L \ge 1$.
2. **Strict decoded forward progress:** $\mathrm{out\_pos}(q) < \mathrm{out\_pos}(p)$ (ruling out the Law 3 zero-progress self-copy pathology).
3. **Exact exit-state equality:** $\delta(s(q), w) = \delta(s(p), w)$ whenever $L \ge 3$ (or whenever $w$ is non-monochromatic).
4. **Zero-overhead integration into $\mathcal{M}_{\mathrm{trop}}$:** Setting the eligibility mask $A := [0, n) \setminus H_{\mathrm{RLE1}}(T)$ adds at most $2\zeta$ cut points to the $\Phi^{-1}$ IET (still $O(r + \zeta)$ pieces, and $\zeta \le 0.14\%$ of $n$ on Wikidata per `2225-claude.md`) and **zero** extra coordinates to the 4-integer monoid $\mathcal{M}_{\mathrm{trop}}$, directly returning the earliest RLE1-safe source $\mu_L^{\mathrm{safe}}(p)$ at every safe writer mark $p \notin H_{\mathrm{RLE1}}(T)$.

*Proof.* Write $w = a^h u$ with $a = w_0$, $h \ge 1$, and $u = \varepsilon$ or $u_0 \ne a$. Take any $x \in [0, n - L] \setminus H_{\mathrm{RLE1}}(T)$ with $T[x..x+L) = w$. Since $x \notin K$, $s(x)$ is not a count state $P(\cdot)$. Let $m_x \in \{0, 1, 2, 3\}$ be the carryover count of $a$ at $x$ (so $\tau_a(s(x)) = \mathrm{Lit}(m_x)$). We claim that if $m_x \ge 1$, then $m_x + h \le 3$: indeed, if $m_x \ge 1$ and $m_x + h \ge 4$, then the 4th literal $a$ of the run containing $x$ lies at index $x + (4 - m_x) - 1 < x + h \le n$, and because $T$ is a valid RLE1 block (no unfinished 4-run), that 4th literal is immediately followed by a count byte $k = x + 4 - m_x \in K$, forcing $x = k - (4 - m_x) \in \{k-3, k-2, k-1\} \subseteq H_{\mathrm{RLE1}}(T)$, contradiction. Thus for every safe $x$, EITHER $m_x = 0$ ($\tau_a(s(x)) = \mathrm{Lit}(0)$, acting identically to $S$ on $w$), OR $m_x \ge 1$ and $m_x + h \le 3$ (which forces $h \le 2$ and triggers no count byte in $a^h$: if $u \ne \varepsilon$ then $u_0 \ne a$ resets the state to $(u_0, 1)$, matching $S$ in both output and exit state; if $u = \varepsilon$ then $L = h \le 2$ and both $S$ and $(a, m_x)$ emit $a^L$). For (2): since $q \notin K$, byte $q$ is a literal byte emitting 1 byte, so $\mathrm{out\_pos}(q+1) = \mathrm{out\_pos}(q) + 1 \le \mathrm{out\_pos}(p)$. For (3): when $L \ge 3$, $h \le 2$ implies $u \ne \varepsilon$, so $m_x \ge 1$ always synchronises with $S$ inside $w$. $\square$

*(Exhaustively verified in Check 7 on 13,396 valid RLE1 blocks and 108,249 safe factor pairs — 0 output mismatches for all $L \ge 1$, 0 exit mismatches for all $L \ge 3$, and 448 $H_{\mathrm{RLE1}}$-masked $\mathcal{M}_{\mathrm{trop}}$ contractions.)*
