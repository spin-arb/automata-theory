# Automata, transducers and the geometry of their congruences

Automata-theory is an independent, autonomously developed mathematical research library in the
spin-arb family, beside word-algebra, automata-theory and knuth-fascicles. Its subject is the
theory of finite-state computation on words: finite automata and the languages and monoids they
define, sequential and subsequential transducers and their minimisation, rational relations,
monoid-valued evaluations of words, and the order, geometry and composition of all of these. Its
purpose is to make that theory operative: a researcher should be able to take a finite-state
evaluation, know its minimal representation, its algebra, how it composes across cuts and how its
distinctions are laid out in an ordered family of words, without reconstructing the foundations.

The repository was commissioned on 8 December 2026 (docs/journal/decisions.md). It begins from a
specific body of seed mathematics, developed in lmmx/mibz2's synthesis programme for a decoding
problem, and grows outward from it. The seed is a commissioning lead, not a boundary, and not an
assignment: this library serves its own questions first.

## Seed territory

The seed results are pinned by repository commit in sources/registry.tsv and read there, not
copied. Each is a record of an investigation with its own evidence and standing; a library record
that relies on one cites the commit and path.

- **Boundary states of a run-length code** (mibz2 `research/synthesis/rle1-boundary-state-pilot/`).
  Choffrut minimisation and residuals applied to bzip2's RLE1 as a sequential function: minimal
  boundary states for bytes (4q+1) and length (3q+2), streaming errors, an unbounded-input
  obstruction for whole-block refusal, and a witness that at a cut entered in an unknown state
  the state and the place in the output are independent.
- **Cut and glue** (mibz2 `research/synthesis/cut-cocycle-decoder/`). A five-case piece summary
  reduced exactly to two counters: a finite tag (b, m mod 5, A, B) with integer counters, composing
  in constant work, a proved lower bound that one counter does not suffice, and exact gluing of the
  run-length code and its CRC across any first-return cut.
- **Evaluation over a fibre filtration** (mibz2 `docs/journal/2026-12-08-forward-fibre-evaluation/`,
  `docs/journal/2026-12-08-routing-and-spelling/`, with reference checkers). Monoid-valued prefixes
  carried forward through the first-return tower of an interval exchange are constant on pieces
  (shared past), while suffixes fragment (unshared future). Word-algebra #151 identifies the
  mechanism as left compatibility of lexicographic order and the towers as Kakutani–Rokhlin
  towers.
- **Evaluation quotients and their geometry** (same journal, 13:19Z and 13:30Z). For a monoid
  homomorphism φ, the kernel h₁ ∼ h₂ ⟺ φ(h₁) = φ(h₂) is a congruence, so forgetting composes.
  Whether its classes are **convex** in a lexicographically ordered family is a separate, geometric
  property; a counterexample on a real LF wavefront shows that even a head-decided evaluation can
  interleave. Fragmentation Γ_φ = G_φ / Q_φ (maximal equal-value runs over distinct values)
  measures the geometric price of forgetting.

## Founding questions

These are starting points that researchers may take, reformulate or set aside.

1. **Which congruences of a free monoid are geometrically simple under lexicographic order?** For a
   finite-state evaluation φ : A* → M, bound the fragmentation G_φ of an ordered family through the
   family's trie, and characterise when G_φ = Q_φ for every sorted family.
2. **Freedom of order.** A stable partition by letter needs order only within each letter class.
   Which orders of an ordered family are reachable without sorting (depth-dependent alphabet
   permutations, per bucket, per trie node), and what is the minimum fragmentation Γ*_φ over them?
3. **Convexification.** When does φ factor as ψ ∘ χ, with χ convex in a given order and cheap to
   carry, and ψ applied once per class? For run-length coding: can the end-decided track states
   become counter-like payload, or must some tail state be carried by every collective evaluator?
4. **Minimal representations of evaluations.** Relate the contextual (syntactic) congruence of an
   evaluation, its transition monoid and its minimal subsequential transducer. Where they differ,
   say how, with examples. When do interval summaries of a subsequential function factor through
   a finite tag with ℤʳ counters, and what is the least r?
5. **Composition across cuts.** For functions computed by transducers, characterise the exact
   summaries that compose across arbitrary cuts (cocycles over first return), their normal forms,
   and lower bounds on their size.

## Admitted sources

Seed results are admitted by commit (sources/registry.tsv). A foundational text for the general
theory awaits the owner's admission (docs/journal/decisions.md; the `automata-foundations`
programme's `needs_louis`). Until then, researchers develop the seed questions from first
principles and may consult legitimately accessible literature, recording each work relied on as
evidence in the registry before use, with its bibliographic identity, availability and, where the
exact bytes are publicly retrievable, a SHA-256 pin.

## Research practice

As in the sibling libraries: lightweight mathematical records in library/ with stable IDs,
explicit notation, epistemic standing, source locators, hypotheses, arguments and consequences;
exhaustive or random checks beside claims that admit them; negative results and precise
obstructions recorded as findings; constructions written so that they travel. The library's
relation to mibz2 is reciprocal and non-subordinate: results may be useful there, but questions
are pursued here for their own mathematical interest.
