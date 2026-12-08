# Mathematical records

Use stable descriptive IDs and plain Markdown arguments, accompanied where useful by TOML records.
This is a lightweight convention, not an exhaustive ontology. No mathematical records are
established at bootstrap.

Start a record with `id`, `kind`, `notation`, `standing`, `statement`, `hypotheses`, `sources` and
`dependencies`. Kind may be structure (an automaton, transducer, monoid or ordered family),
operator, law, construction, derivation, counterexample or realisation; extend it when mathematics
requires. Standing distinguishes source statements, proved results, results checked exhaustively
or at random within stated bounds, conjectures and refuted claims.

Source locators name the registry ID and its pin: a SHA-256 for retrieved bytes, or a repository
and commit for seed results, with the path and any section, proposition or example identifier. A
substantive record includes enough definitions, notation and argument to work with it locally.

Relations are directed records with `from`, `to`, `relation`, `hypotheses`, `argument`,
`consequences` and evidence. A minimisation or equivalence states both constructions and what is
preserved or forgotten. A counterexample records the smallest instance found, how it was found,
and what it refutes.

Use library/structures/, library/operators/, library/laws/, library/constructions/,
library/derivations/ and library/realisations/ as convenient record sets, not departments.
Declare exact shared paths in the investigation lease.
