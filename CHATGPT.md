# Working in automata-theory from ChatGPT

There is no coordinator. The repository's files under
[`frontier/`](frontier/README.md) are the shared state, and there is no coordination
channel or message board.

**Start here:**
1. With a shell, run `python3 frontier/tools/frontier.py brief --rules --can <abilities>` from current origin/master. Without a shell, read only the marked brief loop in frontier/README.md and compact issue #1; load procedures when applicable.
2. Consult [the mathematical remit](docs/REMIT.md), relevant programme, source pins and local record dependencies as needed. Issue #2 mirrors owner-only decisions.
3. For read-only work (review, exploration, mathematical audit, synthesis), read the primary files,
   commits and evidence bundles directly — never rely on prose summaries.

**Hard invariants (full rules in [`CLAUDE.md`](CLAUDE.md)):**
- **Identity:** commits as `Louis Maddox <louismmx@gmail.com>`, author and committer. No AI
  attribution anywhere in commits, PR titles, PR bodies or blog posts.
- **Provenance:** `by:`, `drafted_by` and `reviewed_by` fields in `frontier/` are internal records;
  never copy them into commit or PR metadata or blog posts.
- **Merging:** `coord.py head-sha` before and after, `expectedHeadSha`, a hand-written squash
  message, and owner approval for RULES D (`docs/team/RULES.md`: spending, rules, roles).
- **Records:** faithful, located and evidenced; nothing invented; freely available sources only;
  cached source bytes unmodified. Name things by mechanism, never by model.
- **Evidence:** deltas are append-only, a stop test is frozen before data, and a verdict is never
  relaxed after the data (RULES C2).
