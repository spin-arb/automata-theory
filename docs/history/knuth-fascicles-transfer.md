# The transfer from mibz2

On 4 December 2026, at Louis's direction (`docs/journal/decisions.md`), the autonomous research and
swarm protocol of **lmmx/mibz2 at master `cf19d5d62a0558e5f946f142367d1971f27d6026`** was
reproduced here and adapted to this project. It is a copy by meaning and implementation, not a
dependency: nothing here reads from mibz2, and mibz2 was not changed. This file records what was
carried, what was adapted, what was left out, and how it was verified.

## Carried unchanged in meaning

The vocabulary (`take one`, `swarm`, `pref swarm`, `regulatory swarm`, `re-swarm`, `flux`,
`pulse`, `pencils down`, `recover`), the entry loop (`frontier.py brief --rules --can ...`),
atomic compare-and-swap holds on `hold/<id>` with the shared admission epoch, programmes as
non-exclusive entry points with independently acquired investigations, `--draws-on` provenance,
continuations on `wait/<key>`, run records on `swarm/run/<tag>`, presence, consolidation,
convergence, sensed recovery and CODE RED projections, generative research conditions, quiet and
drain, custody and clean departure, exact-head integration, append-only deltas and flags, and the
no-AI-attribution rule with its footer-stripping workflow.

Code: `frontier/tools/` (`frontier.py`, `swarm.py`, `continuation.py`, `research_conditions.py`,
`pressure_relief.py`, `convergence.py`, `ci_checks.py`, `ledger.py`, `experiment_lifecycle.py`,
`workstation_receipts.py`), `.github/coordination/coord.py`, `.github/workflows/frontier.yml`,
`.github/workflows/no-ai-attribution.yml`, `.github/strip_ai_footer.py`, and their regression
suites under `tests/` and `.github/`. Runbooks: `frontier/README.md`, `SWARM.md`, `CAPABILITIES.md`,
`OPERATIONS.md`, `CONTINUATIONS.md`, `sensate-backpressure.md`, `HARNESS-PROFILES.md`; entry files
`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CHATGPT.md`; `docs/team/RULES.md`.

## Adapted

| what | mibz2 | here | why |
|---|---|---|---|
| destination | 10 GB/s decoding | the complete faceted inventory and resolved errata (`CAPABILITIES.md`, `inventory/README.md`) | the project's purpose |
| programmes | permutation atlas, constructors, decoder composition, `explore` | `fascicle-inventory`, `errata-resolution`, `classification-crosswalk`, `ontology-design`, `explore`; recurring `synthesise` | entry points for this domain, not departments |
| surface | decoder parts, room at 1 and 8 workers | source units, `inventoried` and `errata_resolved` coverage | `research_conditions.regime_contrasts` now contrasts the two coverages per unit |
| canonical shared paths | `research/`, `frontier/atlas/` (three-part minimum) | also `inventory/<kind>/` (two parts) | the inventory's record sets |
| release machinery | hard-coded `src/`, `Cargo.*`, worker-count recalibration files | `release_paths`, `performance_input_paths`, `recalibration_paths` in `config.toml`; defaults `software/`, `pyproject.toml`, none | dormant until software and a release tag exist; the transferred release tests declare mibz2's paths in their own fixture and pass unchanged |
| workstation queue | a missing queue file read as unknown | a missing `bench/workstation-queue.txt` on a readable master is "not configured": no supply, no pressure, one line in `brief` | there is no hardware queue; unknown would have propagated fail-closed noise, and starvation would have manufactured work |
| merge check | `coord.py` fixed to `lmmx/mibz2`, unauthenticated urllib | repository from `origin` or `$GITHUB_REPOSITORY`; `gh api` when installed | the old file would have checked mibz2's PRs; this repository is private |
| mirrors | issues #943, #944 | issues #1 (Frontier status), #2 (Needs Louis) | new repository |
| limits | 80 holds, swarm 80/49, flux and pulse on | 16 holds, swarm 8/8 (Louis), flux and pulse off | not inherited; raising them is Louis's |
| protected paths | included `bench/`, `docs/RELEASING.md` | this repository's instruction, config and tool paths | those files do not exist here |
| rules | decoder safety (byte-exactness, `unsafe`, Miri), workstation timing, decoder acceptance | faithfulness, source integrity, copyright, second reading (`docs/team/RULES.md` B, C4) | the same meaning, applied to knowledge records |
| release state with no tag | "unknown", fail-closed | "none" when origin verifiably has no `v*` tag and master has no release paths; otherwise unchanged | an honest reading of a project that has never released |
| installing the frontier | `check` errors when master's configuration is unreadable | the one change that installs it (master readable, no `frontier/` at all) warns instead; a broken frontier on master still fails | the bootstrap PR could not otherwise pass its own check |
| owner questions | `needs_louis` | the same, in plain words and only for real decisions (Louis, 4 December) | owner direction |

## Left out, deliberately

- `model_pressure.py`, `permutation_atlas.py`, `editorial_pressure.py`, `performance_tradeoff.py`
  and their tests, `frontier/DECODER.md`, `MODEL.md`, `EDITORIAL.md`, the atlas, model and
  editorial data: decoder-, permutation- and blog-specific. `pressure_relief.py` no longer loads
  them. `research_conditions.py` still reads an optional `frontier/atlas/catalog.json` if one is
  ever created.
- The workstation runner and cooperative experiment scripts (`bench/`), `run-signal.yml` and
  `docs/RELEASING.md`: no hardware experiments or releases yet. The lifecycle and receipt readers
  are installed so adoption needs only the scripts and a queue ([OPERATIONS.md](OPERATIONS.md)).
  Tests that exercise the absent scripts are skipped with that reason.
- The site, blog and lab notebook: dormant; the blog board's rules remain in the README.
- mibz2's live state: claims, holds, wait refs, run records, flags, incidents, deltas, evidence,
  ledger rows, queue, owner blockers and authorisations. This repository started empty.
- Copied as test fixtures only: `frontier/flux/` (frozen traces for the flux flow rule) and
  `frontier/convergence/` (replays for the convergence sensor). They describe mibz2 history and
  are read only by their tests.

Historical citations inside the runbooks (incident ids, run tags, PR numbers, dated owner
directions) are mibz2's records and are marked as such; they are the evidence the procedures were
learned from.

## Verified

See the delta `frontier/deltas/2026-12-04-transfer.md`. In short: every
transferred regression suite passes (skips only for the absent bench scripts and pre-commit
workflow); `tests/test_transfer.py` runs this repository's actual frontier state on a disposable
bare remote: `check` passes, `brief --rules` on a fresh clone prints the loop and live state with
the workstation "not configured", two agents racing for the same investigation get exactly one
hold, two investigations coexist in one programme, a conflicting path is refused, `verify` and
`release` behave, and `swarm.py settings` reads 8/8 with flux and pulse off. No operation touched
mibz2's refs, issues or claims.
