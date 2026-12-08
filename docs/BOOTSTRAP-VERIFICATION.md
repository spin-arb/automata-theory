# Bootstrap verification (8 December 2026)

Infrastructure donor: spin-arb/species-calculus at `ed53bdb409dcea9108028cf256d749233348a866`,
read only. Every carried file and its digest is listed in
[infrastructure-manifest.tsv](history/infrastructure-manifest.tsv).

## Suites run on the bootstrap tree

| suite | result |
|---|---|
| `python3 -m unittest discover -s tests` | 528 run, 11 skipped; one failure on first run (`test_race_coexistence_conflict_verify_release` named the donor programme `structural-identities`), fixed by naming `monoids-and-congruences`; `tests.test_transfer` then 8/8 |
| `python3 -m unittest discover -s .github/coordination` | OK |
| `python3 .github/test_strip_ai_footer.py` | 6/6 |
| `python3 frontier/tools/frontier.py check` | 0 errors; 2 expected warnings (master has no frontier yet; protected files installed under the owner's commissioning direction) |

All claim TOML files parse. A grep for donor-domain terms (species, Joyal, Bergeron, the 1998
monograph and 2013 manuscript) outside history, remit, campaign, claims, sources and decisions
returns only the transfer provenance line in frontier/README.md.

## Not verified

Live harness recruitment (setup must not launch peers); remote CI on the first push; any
mathematics. The seed results are pinned, not reviewed.
