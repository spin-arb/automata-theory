claim: monoids-and-congruences--rle-summary-monoid-greens
by: agy
outcome: done
utility: 3
evidence: library/structures/run-length-summary-monoid.md; library/laws/rle-summary-monoid-greens-structure.md; library/derivations/rle-syntactic-transition-transducer-comparison.md; library/constructions/rle-summary-monoid-check/check.py; library/constructions/rle-summary-monoid-check/report.txt; research/monoids-and-congruences/rle-summary-monoid-greens/README.md; sources/registry.tsv (mibz2-rle1-pilot@a14a5a66, mibz2-cut-cocycle@0f095e39, mibz2-routing-spelling@a621a00b, mibz2-p1-p3@6ddc0cf2b); reconciled against lmmx/mibz2@5a0146ee (14:01Z, 14:28Z, 14:43Z)

Turned the founding RLE1 summary-monoid and syntactic-versus-transition-versus-transducer leads (REMIT Questions 3–4; docs/campaigns/2026-12-08.md) into standalone, reusable automata-theory records for general threshold r >= 2 (L = r + 1) and alphabet size q >= 2, usable without bzip2 knowledge, with a deterministic Python standard-library checker reproducing report.txt byte-for-byte.

Established and proved:
1. Five-monoid commutative surjection diamond M_r^tag -> M_r^wtag -> (T(A_byte^(r)), M_r^wtag-len) -> T(A_len^(r)) with exact closed-form cardinalities, showing that collapsing the unobservable head letter at m = 0 (mod L) is an exact two-sided congruence of the full weighted summary monoid W_r^byte(A, w) (reducing r=4 faithful byte tags from 70q^2+10q+1 = 4,590,081 to 56q^2+23q+2 = 3,675,906, universally witnessed on a binary alphabet by a^L b^L a == b^L a^(L+1)).
2. Complete Green's-relation decomposition (regularity, J=D, q+3 D-classes, exact group H-cell counts 4q^2+2(r-1)q, 2q^2+2rq, q^2+2rq+1) and exact Rees matrix isomorphism D_2^0 ~= M^0(C_2; I, Lambda; P) with coboundary sandwich matrix P[lambda, i] = [v_lambda in E(i)] - [u_lambda in E(i)] (exhaustively verified on 476,316 pairs).
3. Idempotent-generation parity dichotomy: <E(M)> is aperiodic (M in EA, with P diagonally normalisable to {0,1} and |<E(D_2)> cap D_2| = |D_2|/2) iff r is odd (L even); for even r (including RLE1 r=4, L=5), D_2 is idempotent-generated with holonomy -1 around every L-cycle and M not in EA.
4. Exact closed-form three-action affine prepend-cascade law (keep (0,1), swap (+1,-1), copyA (0,0)) in minimal Rees coordinates (i, A, B; N, D), reconciling the fourth linear form (-1,-1) in mibz2 14:43Z as an idle-indexed counter convention, plus full 7-representation comparison, w(a)=1 edge analysis, and independent verification of T_2^sel and selector tightness witnesses (r=4 len 22 and minimal r=2 len 8).

Next: independent second-reader check of the new library records if desired, or downstream use of the Rees/EA classification in Krohn–Rhodes / cascade complexity and fragmentation-order investigations.
