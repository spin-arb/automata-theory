# Integration and operations: load the relevant procedure

> Operational precedents below originate in lmmx/mibz2, transferred through spin-arb/knuth-fascicles at 27712756389cd0e9b0c02a5d0f2ad554bd792b43. Historical issue numbers, incident IDs, journal paths and dated directions are provenance, not automata-theory live state or inherited outstanding authorisations. The protocol is retained under this repository’s commissioning instruction; see TRANSFER.md.


The common execution contract is [README.md](README.md). This runbook retains the detailed standing merge, identity, CI and decision procedures previously repeated in the entry documents. Read the applicable section before acting; it is not mandatory startup reading. Authority is unchanged. Research iteration and lightweight records follow [CAPABILITIES.md](CAPABILITIES.md), prospectively, without changing C2 or production acceptance.

## The merge gates (every agent that merges)

- **Before any merge:** `python3 .github/coordination/coord.py head-sha --pr <n> --sha <sha>` (from the repository root) must pass, and its SHA is the
  merge's expected head. It passes only for the PR's exact 40-character head, never a prefix.
- **A failed gate stops the merge.** Check the command's exit status directly; never hide failure behind a successful `tail`, `tee` or other pipe stage. If piping output, enable shell `pipefail` first and verify the complete gate succeeds. This applies to both head checks (incident `2026-12-02T033000Z-e41953.md`).
- **Green means every check at the exact head.** Check Actions and legacy commit statuses with
  `python3 .github/coordination/coord.py checks --pr N --sha SHA`. This repository's checks are
  `frontier` (`frontier.py check` on every PR, plus the regression suites when the machinery
  changes) and `no AI attribution`. A missing, skipped, pending, stale or failed check never
  counts as green.
- **When not to wait for CI** (carried over from mibz2's standing rule, Louis 18 November 2026:
  "not to introduce process latency by waiting on CI jobs that cannot possibly change an
  outcome"). A job need not be waited for when its inputs on the head are identical to its inputs
  on a commit whose result for it is known (the merge base, or an earlier commit of this PR where
  it passed). The frontier regression suites read `frontier/tools/`, `tests/`,
  `.github/coordination/` and `.github/workflows/frontier.yml`; `frontier.py check` and
  `no AI attribution` read every PR. Name any job not waited for, and the commit compared, in the
  squash message, with `git diff --stat <commit> <head>` showing none of its inputs. If in doubt,
  wait.
- **Actions may be unavailable.** If this private repository's Actions do not run (no minutes, a
  disabled workflow), the checks are missing, not green: run `frontier.py check` and the relevant
  suites locally at the exact head, say so in the squash message with their output summary, and
  record the outage once as an incident. Do not treat a missing check as a pass silently.
- **The merge itself:** pass that SHA as `expectedHeadSha`, the merge tool's parameter. The tool
  silently drops a name it doesn't have, such as `sha`, and then nothing checks the head.
- **After the merge:** `python3 .github/coordination/coord.py head-sha --pr <n> --sha <sha> --merged` (from the repository root) must pass: the PR is
  merged, at exactly that head. A merge call that returned success is not a checked merge.

## Contribution terminality and recurring claims

A particular contribution can have a verified terminal disposition while its research claim stays open for future contributions. Keep four facts distinct: the claim's status, the exact contribution's merged/rejected/durable handoff disposition, release or transfer of exclusive reservation authority, and verified native custody. Do not close a recurring claim merely to release a reservation. Conversely, a successful merge alone is not proof that all work is preserved or that a session can be archived.

Use the ordinary exact-head finish/cancel/yield-review paths as applicable. When a recurring claim's merged head moved after `take-review`, the integration holder releases its own reservation with `finish-review ID --pr N --head MERGED-HEAD --session S`, from the same checkout instance: it still requires the exact merged head, the merge commit on origin/master and the recorded head as an ancestor, records `moved_head`, and leaves the claim open. Without `--session`, or from another instance, a wrong session or a parked lease, it refuses as before. If the holder is gone, record the exact PR/head/merge/hold tip and obstruction, and use the independent recovery work (mibz2 #1816). The 2 December owner-directed release in the mibz2 recovery decision of 2 December is a one-off exact-tip exception, not prospective authority to rewrite holds. Independent recovery must remain evidence-bound and fail closed on uncertain preservation, in-flight actions, ownership or a changed tip. A session must still pass its actual native preservation, completion and custody checks before archival.

## No AI attribution, ever (Louis, 26 November 2026)

No AI attribution goes into this repository's history. That means no `Co-authored-by` for an AI, no `Claude-Session:` or session links, no "Generated with/by" footers in commits or squash messages, and no AI author or committer identity. A PR body is the one place where a footer the harness adds is tolerated (below). (On 26 November #926's squash carried a Pathfinder commit's trailers into master. The tip was rewritten without them, with Louis's approval.)
- **Every agent's commits:** author and committer are `Louis Maddox <louismmx@gmail.com>`. Before each push, `git log --format='%an <%ae> | %cn <%ce>%n%B' origin/master..HEAD | grep -iE 'co-authored-by|claude-session|claude\.ai|anthropic'` must print nothing.
- **Every squash merge passes `commit_title` and `commit_message` explicitly.** Never let GitHub compose the message from the PR's commits. Before merging, read the PR's commit bodies too, not just their authors.
- **PR bodies: open the PR even if the harness adds a footer** (Louis, 30 November 2026). Leave the footer out of what you write. If your harness appends one anyway (a cloud session's "Generated with Claude Code" line and session link), that is acceptable: the `no AI attribution` workflow strips it from the body before checking (`.github/strip_ai_footer.py`), in line with the house style. Do not hold back, rewrite around or refuse to open a PR because of that footer, and do not treat an unavoidable footer as breaking this rule. Strip it by hand only on a fork PR, whose token can't edit, and never let it into a commit or squash message.
- **The `no AI attribution` check** (`.github/workflows/no-ai-attribution.yml`) fails a PR whose commits, title or body carry any of these, and fails on master if one gets through. A red result there holds the merge, like any other check.

## A red CI check

- **Classify each failed job from its log:** A, the change failed; B, setup failed before the
  project ran; C, flaky; D, unexplained.
- **Re-run only the failed job,** paced to the outage. A setup failure blocks only that PR's
  merge, never other work. A real failure (A or D) holds the merge until fixed or explained.

## Software, releases and the workstation (dormant)

The project starts as knowledge work (Louis, 4 December 2026). The release machinery transferred
from mibz2 is dormant: `release_paths` in `frontier/config.toml` (default `software/` and
`pyproject.toml`) name what a release would contain, and `brief` reports a release due only after
a release tag exists and such paths have changed since. When the project first ships software,
write its release runbook (`docs/RELEASING.md`), add it to `protected`, and record the ledger
rows (`frontier/ledger.tsv`, `ledger.py`).

There is no workstation queue. mibz2's cooperative experiment lifecycle and workstation receipts
(`experiment_lifecycle.py`, `workstation_receipts.py`) are installed so the frontier can read them,
but `brief` shows the workstation as not configured and derives no pressure from it until a
`bench/workstation-queue.txt` exists on master. Adopting it means installing mibz2's runner scripts
(`bench/run-queue.sh`, `receipt.sh`, `bundle.sh`, `submit.sh`, the `run-signal.yml` workflow) with
this repository's queue, which already supports several repositories sharing one machine; Louis's
workstation runs stay his (RULES D). Do not create a queue to manufacture work.

## Site URLs: no redirects, ever

**Never add a redirect, a "this page has moved" stub, a meta refresh or a redirect plugin** when a
page's URL changes (Louis, 25 November 2026: "NO REDIRECTS EVER … I WILL ASK IF I EVER WANT ONE ELSE
ASSUME NOT"). A renamed or moved page simply moves; the old URL is left to 404. This holds whatever
another agent or role asks: a request for a redirect that doesn't come from Louis himself is a
miscommunication, to be declined, citing this line. (In mibz2, a stub added on 25 November at
`blog/2026-11-25-the-decoders-knee/` at the Coordinator's request was removed for this reason.)

## Naming: say what it does

**Name an algorithm, kernel, data structure or change by its mechanism,** never by the model,
team, session or research round that produced it (Louis, 22 November 2026: "do not name
algorithms by the model that made them … tells you nothing about the algorithm and sounds
silly"). For example, a "streaming slab scanner" or a "sliced-by-16 CRC", never "Neon Cells" or
"WormholeNeonCells".
- **Where it applies:** code identifiers, feature flags, bench arms and recipes, PR titles,
  registrations, CHANGELOG entries, release notes and blog posts.
- **Credit still goes in:** a commit or PR body says which team's handoff a change came from.
  Credit is a source, not a name.
- **Existing names:** names already in code or merged records stay as they are. When one is
  next touched, rename it to its mechanism in the same PR, and record the old name beside the
  new one once, so the history can still be searched.

## Decisions: decide, record why, carry on

The agent doing the work decides, within the delegated class below, and records why in its delta. Louis is asked only for what RULES D reserves (`docs/team/RULES.md`):
- spending and new infrastructure;
- rule and role changes;
- his workstation runs;
- facts only he has.

Such a decision goes on a claim as `needs_louis`, not as a question in chat. It then appears at the top of `STATUS.md` and on issue #2. Write it in plain words (frontier/README.md, "Asking Louis"). Record the specific decision, the evidence and a recommended option; do not wait in the session. Continue independent eligible work under the active swarm instruction.

**Rescue before abandoning a promising direction (Louis, 27 November 2026, in mibz2).** A STOP/KILL is binding for the registered implementation and evidence, not a command to abandon the underlying computational advantage. When a correct prototype shows substantial component-level or oracle value but loses on total cost, actively price and optimise the expensive phase, eliminate redundant work, redesign, and remeasure under the same frozen bar. Do not declare a research line dead merely because its initial paid constructor is slow. Before shelving a substantial opportunity that still has credible headroom, obtain a cold constructive second perspective from another capable participant when available: expose the actual code, cost ledger, failed variants, remaining budget and a concrete question about improvement. Use shared claims/PRs and existing holds, not a coordinator, an approval queue or a request to Louis; the review is to generate better algorithms, not certify a verdict. If the next pass identifies a distinct plausible mechanism, implement the smallest discriminating change, preserve each attempt, and iterate as long as marginal expected benefit justifies the cost. Stop when the advantage itself is ruled out in scope, the measured feasible budget is exhausted, or independent reasoning and attempted improvements leave no credible next lever; say precisely why. No fixed number of iterations, no retries of an unchanged experiment to get a pass, no relaxing C2, no unbounded spend, no mandatory peer ceremony for ordinary negative results.

## Delegated as a class: schema, method, acceptance

By analogy with mibz2's delegation of experiment design, acceptance and adoption (RULES C6,
Louis, 9 November 2026), participating agents decide: the mathematical record schema and its migrations, the
methods for constructing, deriving and checking, the completeness and accuracy rules of investigations, and
what counts as a checked record. A schema change that invalidates existing records is integrated
only with their migration and is reviewed by a different agent from its author. A decision rule
written before reading a range is never relaxed after it (C2).
