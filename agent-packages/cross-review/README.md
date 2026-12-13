# cross-review

A skill that reviews one change with two reviewers that never see each other's work: the
[Codex CLI](https://github.com/openai/codex) and a Claude subagent. A merge step scores where they
agree and where they contradict each other, the session that wrote the code decides what to fix, and
the next round starts with a record of what was fixed and what was rejected.

The skill is `cross-review`. The user invokes it by name, and
`.apm/instructions/cross-review.instructions.md`, merged into `AGENTS.md` / `CLAUDE.md` by `apm compile`, has the
agent run it automatically in Claude Code after a large block of implementation and on a plan written to a file.
Each run costs Codex and Claude tokens for up to six rounds. For a single-reviewer pass, use
[`codex-review`](../codex-review/). It costs less and needs no subagents.

## What it does

1. Picks the review target: a branch diff, the uncommitted changes, a specific commit, or a document
   such as a plan, a design, or an ADR, reviewed before the code it describes exists.
1. Builds changed code and runs relevant tests, or checks the document. Until required checks pass,
   the run provides early feedback only, even if the reviewers approve.
1. Opens a round: pins the head commit and a snapshot of the working tree, and fences the tree's
   dirty state so a finding written against code that has since moved is marked stale.
1. Runs both reviewers concurrently. Codex writes to files; the Claude reviewer is a subagent whose
   transcript never enters the orchestrating session. What reaches the session is one merged file.
1. Merges the two reports: pairs findings by anchor, takes the highest severity across reviewers,
   marks agreement, and flags contradictions.
1. Before any code is written, has a fresh subagent review the plan for the fixes: the invariant each
   fix restores, the assumptions it rests on and how each was checked, and the test that shows it
   fails without the fix.
1. After the fixes, has another subagent check the diff against that plan, and checks that each new
   test fails with its fix reverted (`scripts/teeth.py`).
1. Records every decision in a ledger — fixed, rejected, or deferred, each with the evidence that
   settles it. A later round shows a refiled finding next to the evidence that retired it.
1. Reviews every fix again while rounds remain, including fixes to repeated or minor findings.
   `ledger-apply` decides when the loop stops; [step 6](.apm/skills/cross-review/SKILL.md#6-loop-or-stop) says what
   follows. The report lists
   what was fixed, what was rejected, and on what grounds.

`scripts/review_run.py` performs every step that needs no judgment: run directories, snapshots,
schema validation, merging, and the ledger. Run state lives outside the repository, so the review
never appears in the diff it reviews.

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/cross-review
```

Or add it to your `apm.yml` by hand, pinned to a commit of this repository: no marketplace release
tag contains the package yet.

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/cross-review#<sha>
```

Then run `apm install` and `apm compile`. The skill deploys to the location your agent reads
(`.claude/skills/`, `.cursor/`, ...). APM installs [final-review](../final-review/) and its dependencies alongside
`cross-review`. The optional `natural-language-sweep` workflow is external. Without it, the agent checks
comments directly.

## Requirements

- The [Codex CLI](https://github.com/openai/codex) installed and authenticated, with `codex` on the
  `PATH`.
- Python 3 on the `PATH`, for `scripts/review_run.py`. The script uses the standard library only.
- Claude Code. The steps call its `Agent` and background Bash tools to run the second reviewer, the
  merger, the plan reviewer, and the diff checker, so the codex and cursor targets get the files but
  cannot run the loop as written. Without `AskUserQuestion`, as in `claude -p`, the run asks
  nothing and names in its summary the questions it would have asked.
