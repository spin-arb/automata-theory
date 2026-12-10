# Comparable pairs and forward closure

## Frozen scope and rule (2026-12-10)

Question: independently test Theorem 2(1) at
`spin-arb/automata-theory@48b39bb1926756b6d3fc06733584c148206619e0`,
`library/laws/wfst-affine-slope-spectrum-and-covers.md`, and the proposed
forward-synchronous-closure repair. The source was read during exploratory
scoping before this rule; no computational verdict has been measured yet.
Theorem 1 and other PR claims are outside this investigation.

Finite budget: 45 minutes; two explicit witnesses, exact rational arithmetic,
all binary period words of lengths 1 through 10 on those witnesses, and RLE1
reachability for alphabet sizes 2 through 8. Accept a general repair only with
both inclusions proved, including the reachability-to-periodic-entry step.
Distinguish purely periodic `u^omega` from ultimately periodic `z u^omega`.
Enumeration may refute a statement but never establish its universal proof.
Deliver a standalone correction and executable checker; preserve the source
verdict instead of silently editing it. Material objection review remains an
independent-reader gate for changing the original claim.

## Results under the frozen rule

The four-state witness refutes the induced-graph formula. The five-state
binary witness refutes forward closure as a repair for purely periodic
inputs; it has exact pure spectrum {-1,0,1}, but closure cycle means add ±2.
The accompanying law proves a sandwich, the exact ultimately-periodic
closure theorem, and equality for forward-closed admissible pair sets.
RLE1 satisfies that last hypothesis because its state graph is strongly
connected. Theorem 1 was not reviewed or edited.

Validation: `report.txt` records all 4,092 binary periods checked, exact
rational arithmetic, and seven RLE1 alphabets. The source assertions retain
their original pinned standing; this separate correction is independently
proved but awaits a second reader. Original PR #26 cannot be acquired through
`take-review`: its claim is not admitted on master. This investigation does
not change or bypass that admission gate.
