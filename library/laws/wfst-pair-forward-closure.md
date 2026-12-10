# Comparable-pair drift: periodic versus ultimately periodic inputs

- **id:** `wfst-pair-forward-closure`
- **kind:** law and counterexample
- **notation:** A deterministic complete finite-state transducer has states
  $Q$, finite alphabet $A$, initial state $q_0$, transition $\delta$, and integer
  edge weight $w$. Its synchronous pair graph has vertices $Q^2$ and edges
  $(s,t)\xrightarrow{a}(\delta(s,a),\delta(t,a))$ of weight
  $w(t,a)-w(s,a)$. Let $P$ be the ordered pairs of reachable states comparable
  under directed reachability, and let $R=\delta_2(P,A^*)$ be its forward
  synchronous closure. For $X\subseteq Q^2$, $G[X]$ is the induced pair graph.
  Define $I(X)$ as the union, over SCCs of $G[X]$ containing a directed cycle,
  of the rational intervals between their minimum and maximum cycle means.
  A singleton without a self-loop contributes nothing.
- **standing:** independently-proved correction, independently second-reader checked;
  bounded computational evidence is reported separately below.
- **statement:** If $\Lambda_{\mathrm{per}}(P)$ is the spectrum of limits from
  seeds in $P$ under $u^\omega$, $u\ne\epsilon$, and
  $\Lambda_{\mathrm{ult}}(P)$ allows $z u^\omega$, then
  $$I(P)\subseteq\Lambda_{\mathrm{per}}(P)
    \subseteq\Lambda_{\mathrm{ult}}(P)=I(R).$$
  Both outer comparisons with the purely periodic spectrum can be strict.
  If $P$ is forward closed, the three spectra equal $I(P)$.
- **hypotheses:** finite complete deterministic machine; additive integer
  weights; asymptotic weight per input letter; finite prefixes are allowed
  only in the explicitly ultimately-periodic spectrum.
- **sources:** independent arguments below; correction target is
  `spin-arb/automata-theory@48b39bb1926756b6d3fc06733584c148206619e0`,
  `library/laws/wfst-affine-slope-spectrum-and-covers.md`, notation and
  Theorem 2(1). That source's original verdict is preserved at its pin.
- **dependencies:** [exact checker](../realisations/wfst_pair_forward_closure_check.py)
  and [investigation log](../../research/transducers-and-sequential-functions/wfst-pair-forward-closure/README.md).

## 1. Why the induced comparable-pair graph misses slopes

Consider states $s,t,x,y$, initial state $s$, and the following transitions.
Both letters have weight 1 at $y$ and weight 0 at every other state.

| State | a | b |
|---|---|---|
| s | x | t |
| t | y | x |
| x | x | x |
| y | y | y |

All states are reachable. The only incomparable ordered pairs are $(x,y)$
and $(y,x)$. The comparable pair $(s,t)$ leaves $P$ on $a$, reaching $(x,y)$;
under $a^\omega$ it therefore has slope $+1$. Track swap gives $-1$ and a
diagonal pair gives 0. Every run eventually absorbs, so these are all slopes.
The only directed cycles of $G[P]$ are diagonal loops, all with mean 0.
Consequently $I(P)=\{0\}$ but
$\Lambda_{\mathrm{per}}(P)=\{-1,0,1\}$.

This refutes Theorem 2(1) as stated with an induced comparable-pair graph.
Merely drawing edges from $P$ to vertices outside $P$ would cease to define
that induced graph; it does not resolve the input-model issue below.

## 2. Why forward closure alone is still insufficient

Now take states $s,t,x,y,z$, initial state $s$, with weights shown for each
letter. Every $a$ edge has weight 0.

| State | a target | b target | b weight |
|---|---|---|---:|
| s | x | t | 1 |
| t | y | z | 1 |
| x | z | x | 0 |
| y | z | y | 2 |
| z | z | z | 1 |

$P$ excludes exactly $(x,y),(y,x),(t,x),(x,t)$, so $|P|=21$. The pair
$(s,t)$ reaches $(x,y)$ on $a$, while $(s,x)$ reaches $(t,x)$ on $b$;
their reverses reach the reversed missing pairs. Thus $R=Q^2$. The $b$ loop at $(x,y)$ has mean 2; its reverse
has mean $-2$.

Nevertheless the exact purely periodic spectrum is only $\{-1,0,1\}$.
To see completeness without a length bound, split period words into two cases:

1. If a period contains $a$, every state eventually reaches $z$. States $x,y$
   reach $z$ at the next $a$; $t$ reaches $y$ or $z$ at its next letter; and
   $s$ leaves for $x$ or $t$. Hence after finitely many letters the two tracks
   coincide, and their asymptotic drift is 0.
2. Otherwise the period is a nonempty power of $b$. The eventual per-letter
   weights at $s,t,z$ are 1, at $x$ are 0, and at $y$ are 2. The only pairs
   giving differences $\pm2$ are $(x,y),(y,x)$, which are excluded from $P$.
   Comparable pairs $(x,z)$ and $(z,x)$ realise $+1$ and $-1$.

All state transitions either remain at a state or move down the acyclic
levels $\{s\},\{t\},\{x,y\},\{z\}$, in that order.
Thus every pair SCC containing a cycle is a singleton with a loop, and
$I(R)=\{-2,-1,0,1,2\}$. In particular this is not the interval $[-2,2]$:
no connectivity between the different loop SCCs is being assumed.
The ultimately periodic input $a b^\omega$ from $(s,t)$ realises $+2$.
Repeating a word containing the prefix $a$ cannot realise that slope.

This is a five-state counterexample, not a claim of minimality. It refutes
the proposed replacement of $G[P]$ by $G[R]$ while leaving the original
purely periodic definition of $\Lambda$ unchanged.

## 3. Proof of the corrected statements

For any finite integer-weighted directed graph, the means of nonempty closed
walks in one SCC are exactly the rational interval between its extreme cycle
means. One inclusion follows by decomposition into simple cycles. For the
other, endpoints are attained by extreme cycles. For an interior rational
$p/r$, choose extreme cycles with lengths $L_1,L_2$ and weights $W_1,W_2$;
choose a path each way between their base vertices, with combined length
$L_B$ and weight $W_B$. Put
$$\alpha=pL_1-rW_1>0,\quad\beta=rW_2-pL_2>0,
\quad c=pL_B-rW_B,\quad g=\gcd(\alpha,\beta).$$
There are integers $A,B$ with $\beta B-\alpha A=gc$, and adding a sufficiently
large multiple of $(\beta/g,\alpha/g)$ makes both positive. Traverse the first
cycle $A$ times, bridge to the second, traverse it $B$ times, bridge back,
then repeat the bridge round trip $g-1$ times. The resulting closed walk has
$rW-pL=-A\alpha+B\beta-gc=0$. The equal-extrema case needs only one cycle.

Every closed walk of $G[P]$ starts in $P$. Repeating its edge-label word is a
purely periodic input returning to that start each lap, so its mean belongs
to $\Lambda_{\mathrm{per}}(P)$. Applying the preceding construction within
each SCC proves $I(P)\subseteq\Lambda_{\mathrm{per}}(P)$.

Every ultimately periodic input from $P$ eventually runs on a closed walk
of $G[R]$ (observe the pair state together with its period phase). Its mean
therefore lies in $I(R)$. Conversely, take a closed walk based at $v\in R$.
By definition of closure there are $p\in P$ and a finite word $z$ sending
$p$ to $v$. If $u$ labels the closed walk, $z u^\omega$ has its exact mean;
the finite prefix contributes zero in the asymptotic limit. The interval
construction supplies all rational means in $I(R)$. This proves the equality
for ultimately periodic inputs. The empty prefix gives the middle inclusion.
If $P=R$, the sandwich collapses, proving the purely periodic theorem under
the additional forward-closure hypothesis.

Track swap preserves $P$ and $R$ and negates every weight, so all displayed
spectra are symmetric. Closure is computable by graph search from $P$ in at
most $|Q|^2$ vertices and $|A||Q|^2$ edges; no change to the finite pair-orbit
bounds or Theorem 1 is involved.

## 4. RLE1 and the precise repair choices

For the length-minimal RLE1 automaton over an alphabet of size $q\ge2$, the
states are $S,P,(c,1),(c,2),(c,3)$. From $P$, one letter reaches $S$; from
$(c,k)$, $5-k$ copies of $c$ reach $S$. From $S$, $c^k$ reaches $(c,k)$ and
$c^4$ reaches $P$. Hence every state reaches every state, and $P=Q^2=R$.
The graph-domain obstruction does not alter the RLE1 specialisation. This
statement checks that hypothesis only; it is not a new review of the RLE1
extremal-drift argument or Theorem 1.

There are two valid general replacements for the disputed formula:

- Keep the original purely periodic spectrum and assume that the admissible
  pair set is forward closed (in particular, all reachable state pairs).
- Keep the original comparable seeds, use their forward closure for the graph,
  and explicitly change the spectrum to allow a finite input prefix.

Without either change, the sandwich is proved here; an exact general
characterisation of $\Lambda_{\mathrm{per}}(P)$ beyond this sandwich is left
open by this investigation.

## 5. Computational evidence

The standard-library checker uses exact `Fraction` arithmetic and observes
state-plus-input-phase orbits. It enumerates all 2,046 nonempty binary words
of length at most 10 on each witness, checks every comparable initial pair,
and independently enumerates simple cycle means in each small induced graph
and its closure. It also checks all-state reachability for RLE1 alphabet
sizes 2 through 8. The universal witness conclusions rest on the proofs
above; bounded enumeration is a regression check, not their proof.

```sh
python3 library/realisations/wfst_pair_forward_closure_check.py
```
