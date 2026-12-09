# Investigation: WFST Rank-Bounded Affine-Period Collapse, Relative-Increment Moore Quotients, and Optimal Multi-Stretch Coverings

- **Investigation:** `transducers-and-sequential-functions--wfst-affine-period-collapse-and-cover`
- **Mechanisms:** `wfst-affine-quotient:rank-period-collapse-and-moore-minimality`, `wfst-affine-cover:optimal-greedy-dp-and-rle1-phase-budget`
- **Base:** `origin/master` `3db3af159eba169653ac0c216ec282725454514d`
- **Draws on:** `sources/registry.tsv@3db3af159eba169653ac0c216ec282725454514d`, `library/laws/weighted-transducer-affine-sampling.md@3db3af159eba169653ac0c216ec282725454514d`

---

## Frozen Protocol

### 1. Question
Building on the periodic-stretch affine law, one-sided transfer theorem, access-model ledger, and four obstructions in `library/laws/weighted-transducer-affine-sampling.md`:

1. How tightly does the one-lap action rank $k_u = |\mathrm{im}(f_u)|$ bound $(\mu, h, K)$ for deterministic additive-weight finite-state transducers, and what is the exact collapse for bzip2 RLE1 across all alphabet sizes $q \ge 2$?
2. How are the exact minimal affine period $p_{\min}$ and minimal transient $\tau_{\min}$ extracted from the canonical relative-increment Moore quotient $\overline{\mathcal{D}}(M) = (Q \times Q)/\!\approx_\Delta$, how large can the gap between state-orbit period $h\ell$ and $p_{\min}$ be, and what is the exact size $|\overline{\mathcal{D}}(\mathrm{RLE1}_q)|$?
3. Along multi-stretch BWT forward chains, is greedy maximum-reach covering optimal for minimum bounded-period record count $S^*_{\le P}$ (Model A predecessor keys) and/or minimum total word storage $\sum (c_{\text{hdr}} + p_i)$, and how do optimal covers compare against text-partition bounds ($r - 1 + 2H$, $r + \rho$) on RLE1 families?
4. Across arbitrary repeated crossings of a periodic stretch $u^e$ at distinct entry phases $\phi$ and entering pairs $(s, t)$, how many distinct eventual periodic tail profiles can arise versus first partial-lap transient profiles?

### 2. Completeness and Accuracy Rule (Stop Test)
- Complete, self-contained mathematical proofs for every stated theorem and corollary in `library/laws/wfst-affine-period-collapse-and-minimal-cover.md`.
- Self-contained, deterministic Python 3 standard-library checker `library/realisations/wfst_affine_period_collapse_check.py` (runtime under 60 s) independently verifying:
  1. Rank-bounded collapse & rank-2 trichotomy across random FSTs plus explicit sharpness witnesses for $\mu = k_u$ and $h = \lfloor k_u / 2 \rfloor \lceil k_u / 2 \rceil$.
  2. Exhaustive RLE1 collapse on $q = 2$ ($L \le 11$, 4,094 words), $q = 3$ ($L \le 7$, 3,279 words), plus random larger alphabets up to $q = 256$ ($|Q_{\text{len}}| = 770$).
  3. Canonical quotient $\overline{\mathcal{D}}(M)$ + KMP minimal period/transient extraction vs independent brute-force oracle across 3,750 random triples, coprime-cycle & sub-lap collapse witnesses, linear quotient collapse ($2|Q| - 1$), and exact RLE1 rigidity $|\overline{\mathcal{D}}(\mathrm{RLE1}_q)| = 9q^2 + 9q + 3$ (both $3q+2$ and $4q+1$ models) with constructive length-$\le 4$ orthogonal probes across all off-diagonal pair-pairs for $q = 2, 3, 4$.
  4. Greedy segment-count optimality vs independent DP oracle across 1,500 sequences, exact min-word DP separation witness $\Delta_k = 0^k 1 0^k$, RLE1 drifting phase-transition family, multi-bridge keep/swap/merge chain, and 200 seeded RLE1 texts verified end-to-end via Model A predecessor queries.
  5. Eventual-tail 3-profile collapse across all entry phases and entering pairs on five RLE1 period classes plus a multi-crossing RLE1 text.
- `python3 frontier/tools/frontier.py check` passes with 0 errors.
- No decoder patch; budget strictly one working session.

---

## Investigation Log

1. **Initial RLE1 probing and two sharpened observations:**
   - Checking `u = 2^4 5^4` from `("IDLE", "PENDING")` caught that `IDLE` transitions to `(5, 3)` (not `IDLE`) on lap 1, making the state-orbit preperiod $\mu = 1$ (sharp witness of $\mu = 1$ in the drifting regime!) while the minimal increment transient collapses to $\tau_{\min} = 0$ (an explicit RLE1 strict transient drop $\mu\ell = 8 \to \tau_{\min} = 0$).
   - Checking `u = 2^4 5^5` ($\ell = 9$) revealed a binary ($q = 2$) swapping period swapping `IDLE` $\leftrightarrow$ `PENDING` directly with $\mu = 0, h = 2, K = 0$.
   - Testing RLE1 off-diagonal distinguishing probes revealed that $c^4 x^*$ is never needed: the $3q + 1$ probes $\pi(\mathrm{PENDING}) = x^*$ and $\pi((c, k)) = c^{4-k} x^*$ (length $\le 4$, for any fixed $x^* \in A \setminus \{1\}$) act as exact orthogonal indicator probes on $Q_{\text{len}} \setminus \{\mathrm{IDLE}\}$, giving a 4-line proof of $|\overline{\mathcal{D}}(\mathrm{RLE1}_q)| = 9q^2 + 9q + 3$ for all $q \ge 2$.
   - On the greedy vs min-word DP separation witness $\Delta_k = 0^k 1 0^k$, checking $k = 10$ with $c_{\text{hdr}} = 4$ surfaced the exact tie threshold $k = 2 c_{\text{hdr}} + 2 = 10$ ($15 = 15$ words), with strict $\Omega(k)$ word savings for all $k > 2 c_{\text{hdr}} + 2$.
   - On the RLE1 drifting periodic family, using separator `9 > 5` broke the drifting chain at lap 1 (length 8) because $u^j 9$ interleaves with $u^k\$$; switching to separator `1` ($\$ < 1 < 2 < 5 < 7$) preserves the unbroken $8k$-byte drifting chain and exposes the exact phase transition from $S^*_{\le 5} = \Theta(k)$ to $S^*_{\le 8} = r - 1 = 7$ ($49$ words, invariant in $k$).

2. **Verification run (`python3 library/realisations/wfst_affine_period_collapse_check.py`):**
   ```text
   [Check 1 PASS] Rank-bounded collapse & rank-2 trichotomy: 85892 triples (71602 same-cycle K=0, 28453 rank-<=2); mu-tight=[(5, 2, 2), (6, 3, 3), (7, 4, 4), (8, 5, 5)]; h-tight=[(7, 5, 6), (9, 7, 12), (12, 10, 21)]
   [Check 2 PASS] RLE1 exact collapse: q=2 (4094 words L<=11), q=3 (3279 words L<=7), 1461 random q=4,8,16 + 20 q=256 words; mu<=2 (sharp at u=(2,5)), h in {1,2,5}, K!=0 => (mu<=1, h=1)
   [Check 3 PASS] Moore quotient & minimal affine params: 3750 triples (strict period drops=2526, transient drops=2358); coprime collapse=[(7, 6, 1, 3), (9, 12, 1, 3), (12, 21, 1, 3), (15, 36, 1, 3)]; sub-lap=(0, 2, 4); linear collapse=[(3, 5), (5, 9), (8, 15), (12, 23)]; RLE1 rigidity (q,|D_bar|)=[(2, 57), (2, 57), (2, 57), (3, 111), (3, 111), (4, 183), (5, 273), (6, 381)]; 31541 off-diagonal pair-pairs separated (max probe len=4)
   [Check 4 PASS] Optimal affine coverings & tradeoffs: 1500 sequences (greedy == DP segment count, 0 errors); min-word separation=[(12, 1, 17, 3, 15), (20, 1, 25, 3, 15), (40, 1, 45, 3, 15)]; RLE1 drift family (k,r,H,r-1+2H,S_5,S_8,W_8)=[(4, 8, 17, 41, 15, 7, 49), (8, 8, 33, 73, 26, 7, 49), (16, 8, 65, 137, 47, 7, 49)]; multi-bridge (r=15, H=101, rho=113, P=8->(21, 166, 21, 145)); 200 seeded RLE1 texts verified end-to-end
   [Check 5 PASS] Entry-phase multiplicity & RLE1 3-profile tail collapse: words(ell,tails,first_laps)=[(8, 3, 106), (9, 3, 127), (12, 3, 168), (13, 3, 189), (5, 1, 37)]; multi-crossing text=(133, 17, 32, 80, (18, 114, 18, 106))
   ALL CHECKS PASSED
   ```

## Deliverables
- [`library/laws/wfst-affine-period-collapse-and-minimal-cover.md`](../../../library/laws/wfst-affine-period-collapse-and-minimal-cover.md)
- [`library/realisations/wfst_affine_period_collapse_check.py`](../../../library/realisations/wfst_affine_period_collapse_check.py)
- [`findings.tsv`](findings.tsv)
- [`frontier/deltas/2026-12-09-transducers-and-sequential-functions--wfst-affine-period-collapse-and-cover.md`](../../../frontier/deltas/2026-12-09-transducers-and-sequential-functions--wfst-affine-period-collapse-and-cover.md)
