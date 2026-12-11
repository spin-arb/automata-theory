# Endpoint entropy and the model boundary for affine-offset location

- **id:** `wfst-offset-lower-bound-regimes`
- **kind:** law and counterexample
- **notation:** K≥M≥2 are the number of five-byte units and nonempty stretches in the native RLE1 family; L=5K; N=K−1; d=min(M−1,K−M). A stretch query returns the index of the interval containing j.
- **standing:** independently proved below; bounded executable evidence in the linked verifier. The two source overclaims identified below are refuted; this does not admit the remaining source theorems.
- **statement:** The native family's fixed-width distinguishing information is ceil(log₂ binom(N,d)), equal to zero for d=0 and Θ(d log₂(N/d)) for d>0. A general Ω(M log(L/M)) consequence holds with the additional regime K≥2M, but fails near K=M. The comparison-model Ω(log M) location bound does not imply the source's claimed word-RAM impossibility: there are arbitrary boundary sets with both M and L/M unbounded that admit O(1) location in O(M log(L/M)) bits.
- **hypotheses:** Fixed K,M and fixed-width exact encoding for the family-counting argument. For the location construction, a word-RAM with word size Θ(log L), constant-time integer arithmetic, bit shifts and memory lookup; all query tables count toward storage. The representation receives a text/chain coordinate j. It does not obtain j from a BWT row or output offset.
- **sources:** PR #27 at `275d8ffc3f3fa7811a161cc3308547e772117f18`, `library/laws/wfst-affine-bit-bounds-and-bwt-cochain.md`, Theorems 1–2 and the following word-RAM remark. This pin is the object of review, not an admitted dependency for the proofs below.
- **dependencies:** [verifier](../realisations/wfst_offset_lower_bound_regimes_check.py); [investigation](../../research/transducers-and-sequential-functions/wfst-offset-lower-bound-regimes/README.md).

## 1. The entropy parameter is the smaller side of the binomial

The source constructs one profile for each composition of K into M positive
parts. There are binom(K−1,M−1)=binom(N,d) such compositions. Conditional on its
injectivity argument, a fixed-width exact representation needs at least
ceil(log₂ binom(N,d)) bits. This counting expression remains valid; it is the
simplification using L/M that fails.

If d=0, then K=M, every part is one, and there is exactly one profile. If d>0,
1≤d≤N/2 and the elementary binomial estimates give

    d log₂(N/d) ≤ log₂ binom(N,d) ≤ d log₂(eN/d).

The lower estimate follows by writing binom(N,d) as the product over i=0,...,d−1
of (N−i)/(d−i), each at least N/d. For the upper estimate use binom(N,d)≤N^d/d!
and d!≥(d/e)^d (the latter follows by integrating log x from 1 to d).
Since log₂(N/d)≥1, the bounds differ by at most the fixed factor 1+log₂ e.
Thus the all-regime expression is Θ(d log₂(N/d)); adding the ceiling does not
change this for d>0. Enumerative indexing of the compositions also attains the
ceiling as a distinguishing code, without making an efficient-query claim.

At K=M+1, d=1 and the code length is ceil(log₂ M), whereas
M log₂(L/M)=M log₂(5+5/M)=Θ(M). The ratio tends to zero. This gives a nondegenerate
counterexample family as well as the K=M boundary case.

If K≥2M, then d=M−1 and (K−1)/(M−1)≥K/M≥2. Consequently the lower bound is
Ω(M log₂(K/M)), and log₂(5K/M)≤(1+log₂5)log₂(K/M), so the source's
Ω(M log₂(L/M)) consequence is valid in this restricted regime. Near K=M, retain
the exact binomial or the d expression instead.

## 2. What the comparison bound proves

If j is inspected solely by binary order comparisons and every one of the M
nonempty intervals must have its own output index, a correct decision tree has
at least M leaves. Its worst-case depth is at least ceil(log₂ M), achieved by
balanced binary search on the interval index. This remains true irrespective of
whether two intervals happen to carry the same affine correction. The target is
the interval index; a lower bound for that target alone is not automatically a
lower bound for a different output function D(j).

Once the interval is known, its transient table or periodic formula can be
selected in constant time under the source's unit-cost arithmetic assumptions.
The cycle divmod formula applies only after the transient; earlier coordinates
use the prefix table. Costs of acquiring j, the interval records, and their
periods remain separate inputs/preprocessing costs.

## 3. A compressed constant-time word-RAM location construction

The source remark says that O(1) location requires Θ(L) bits, and that
O(M log(L/M))-bit structures cannot give O(1) when M and L/M both grow. Here is
a counterexample regime supporting **all** choices of M−1 internal boundaries,
not merely equally spaced boundaries.

Put a one at each internal boundary in a length-L bitvector B. The interval
index at j is rank₁(B,j+1), counting boundaries at positions at most j. Let
b=floor((log₂ L)/2), and group Θ(log L) consecutive b-bit blocks into a
superblock. Pad the final block with zeros. For each block store its class c
(number of ones) and the index of its bit pattern among the binom(b,c) patterns
of that class. This uses ceil(log₂ binom(b,c)) bits for the pattern. Concatenate
these codes. Store total preceding rank and code-bit offset at every superblock
(O(log L) bits each), and their relative values at every block within its
superblock (O(log log L) bits each). Classes use O(log log L) bits per block.

A query computes its block and superblock, reads these directories, extracts its
code (using a precomputed class-to-width table) from at most a constant number
of words, and consults a table indexed by
(class,code,within-block position) to obtain the block-prefix rank. Adding the
two stored ranks answers the query in O(1) time. The table has
O(2^b poly(b)) bits, hence O(sqrt(L) polylog(L)) bits. It is included in storage.

The product of the block-class binomial counts is at most the number of
bitvectors with the same total one count. Summing code lengths therefore costs
at most log₂ binom(L+O(log L),M−1)+O(L/log L) bits. Directory and class storage
is O(L log log L/log L); padding and the table are lower order. The overall
space is

    log₂ binom(L,M−1) + O(L log log L/log L)

bits (padding changes the logarithm by at most O(log² L), absorbed in this redundancy). This construction
uses word operations rather than comparisons alone.

Choose M=floor(L/log₂ log₂ L) as L tends to infinity. Both M and L/M grow;
log₂ binom(L,M−1)=O(M log₂(L/M)); and the redundancy is o(M log₂(L/M)). Therefore
all such boundary sets have constant-time location using O(M log(L/M)) bits,
which is o(L). This explicitly refutes the remark's unrestricted word-RAM
claim. It does not claim constant-time succinct predecessor for every sparse
parameter regime, nor infer any access to text coordinates from other models.

The executable uses the same class/index code, packed offset stream, two-level
rank/offset directories and included finite decoding table, comparing every
query with direct prefix counting. Its bounded enumeration checks mechanics;
the asymptotic claims follow from the storage calculation above.
