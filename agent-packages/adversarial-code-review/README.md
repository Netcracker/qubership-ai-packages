# adversarial-code-review

A user-invoked skill for reviewing GitHub pull requests and GitLab merge requests from an isolated Git workspace. It
finds and verifies; it does not publish. Rendering and publishing the findings is
[`review-delivery`](../review-delivery/README.md)'s, which this package depends on. It also installs the authoring
skills its axes load: the doc-comment skills, `test-authoring`, `telemetry-authoring`, `docs-page-authoring`,
`change-description-authoring`, `agent-instruction-authoring`, and `adr-authoring`. A developer-style skill is not
among them; install the one for the language the repository writes in. Nor is `helmchart-authoring`; the Helm charts
axis is skipped without it.

Each of these skills comes with a trigger, a rule the agent loads outside a review too. Six apply in every session, so
after the installation an ordinary coding task also loads `change-description-authoring`, `docs-page-authoring`,
`telemetry-authoring`, `test-authoring`, `agent-instruction-authoring`, or `problem-report-authoring` (a dependency of
`review-delivery`) when it reaches a commit message, a documentation page, a log call, a test, an instruction file, or a
bug report. The triggers of the doc-comment skills and of `adr-authoring` name the files they apply to.

A review needs `git`, Python 3, `gh` for GitHub or `glab` for GitLab, authenticated for the request's host, and an agent
harness that can spawn subagents. Where it cannot, the review records every axis as `failed` and its result is
`review_incomplete`. Coming from version 1.x, read [Upgrading from 1.x](#upgrading-from-1x) first.

How a review runs:

1. Collect the request, its revision, its discussions, the repository's agent rules (files such as `AGENTS.md` and
   `CLAUDE.md`, and the rule files that apply to the change in directories such as `.claude/rules/`, `.cursor/rules/`,
   and `.github/instructions/`), what the change must agree with beyond its own tests, such as a specification, a golden
   suite, or the implementation it replaces, and, where the change links an issue or claims a benefit to users, the
   other open requests and issues that address the same need, into a review directory that stays after the run, under
   `${XDG_CACHE_HOME:-~/.cache}/adversarial-code-review/`.
2. Recheck the earlier review threads, and every finding sent in a review body, against the current code: the `major`
   findings first, then the findings that share a root cause, one cause at a time. An open thread that another reviewer
   started and no earlier finding continues goes to the axes instead.
3. Run the review axes that apply to the change in subagents, as the profile below decides. The axes are files under
   [`references/axes/`](.apm/skills/adversarial-code-review/references/axes/): intent and scope, correctness,
   compatibility, security, reliability, telemetry, performance, architecture, simplicity, least surprise, formats, Helm
   charts, change reach, tests, comments, vocabulary, naive reader, documentation pages, change description and branch,
   problem fit, result fidelity, concurrency and resource lifecycle, and agent instructions and decision records.
   Instructions for AI agents (`SKILL.md`, `AGENTS.md`, `CLAUDE.md`, the Markdown files of a skill or of a harness's
   `rules`, `agents`, `commands`, or `skills` directory, such as `.claude/rules/`) and decision records (ADRs) go to the
   agent instructions axis, not to the documentation pages axis. A repository adds axes of its own by naming axis files
   in its agent rules; the review reads them, and the rules that name them, at the base revision, so a change cannot
   rewrite the checks it is reviewed by. Whoever asks for the review can add axes, narrow it to some, and put surfaces
   out of scope. Where the tests or the correctness axis runs, one more subagent starts alongside the first axes and
   looks for a build tool that reports diff coverage and mutation testing (cribro, for example). With such a tool, it
   runs the changed modules' tests and the mutation tool; without one, it stops there. The tests and correctness axes
   start once it reports. This runs the request's code on your machine, whoever wrote it, and starts the
   databases and other services its tests need, in containers for example. To prevent that, say in the request that the
   code must not run, or name what may.

   Every profile orders the axes first: the two the reviewer judges most likely to find a `major` finding in this
   change, then a fixed order ranked by the findings of earlier reviews. The default profile, `medium`, runs the first
   three axes one per subagent, the next five in one subagent, and the rest in one more; `high` runs one subagent per
   axis; `low` runs two subagents, the first four axes and the rest. A subagent that holds several axes checks each
   less deeply. On two pull requests reviewed at all three profiles, the axis subagents of `medium` cost 39–45% less
   than one subagent per axis and found 3 of the 6 `major` findings; those of `low` cost 64–77% less and found 1 of 6.
   A rerun of single axes missed some of the same findings, so part of the loss is run-to-run variance. A change of
   more than 1000 lines, not counting generated and lock files, runs `medium` where the request asked for `low`.

   One subagent reads only so much code line by line. Where a change adds more than 4000 lines of code, not counting
   tests, agent instructions, decision records, deployment files, API contracts, documentation, data, configuration, and
   generated or lock files, `medium` and `high` shard the first two axes that read code a function at a time, such as
   correctness and tests: a script maps the changed files and the declarations they share, two planners on the cheapest
   model split the code into parts of 1500–3500 lines, one subagent per part holds the axis, and a seam reviewer checks
   the contracts between the parts, with differential tests where it can. Every axis reports the line ranges it read,
   and the ranges it only searched for a pattern; a script counts what each axis left unread, all of its parts and the
   seam reviewer included. A read-gap pass then reads those ranges for the axes whose findings decide a merge:
   correctness and security in full, and performance and reliability where the code runs per request or per item,
   handles a failure, enforces a limit, or parses outside input. It holds at most four subagents at `medium`, every
   range at `high`, and none at `low`. On a pull request that added 19000 lines to one package, the single correctness
   subagent read about 2% of it; the same axis in six parts with a seam reviewer found seven `major` defects the review
   had missed, for about 1.8 million tokens with the verifier. The script outlines declarations with `sb` from
   [ast-bro](https://github.com/aeroxy/ast-bro) where it is on `PATH`; without it, the map has no declarations, and the
   planners partition the files without them.

   Where the same request was reviewed before on this machine, the earlier round plans this one, from the `review.json`
   in its review directory. Without that file, the review rechecks the earlier threads and plans its axes as in a first
   round. At `medium` and `high` an axis that found a `major` finding in it gets a subagent of its own, even where that
   adds subagents to the profile; every other axis keeps its shards, slot, or group, because what a subagent found in
   part of a large change says little about the rest. The risk planner's brief lists the hot files: the code files the
   branch's own commits changed since the earlier round, and the files of the defects still open. Where an earlier
   defect came from two code paths that have to agree and that fall in different shards, such as a check and the filter
   that must admit no more than it, the seam reviewer gets that contract as a seam. Every axis that applies still runs,
   and no reviewer's brief names an earlier finding or says why a file is hot: the recheck in step 2 and the verifier
   handle those findings. Over 23 reviews with more than one round, an axis that found a `major` finding in one round
   found one in the next in 14 of 61 cases; an axis that had found none did so in 23 of 592.
4. A fresh subagent verifies every finding against the code, merges duplicates, and groups the rest into root-cause
   classes and into defect families: findings, across rounds, that compute one property wrongly.
5. Where a family recurs, because its fixes each added a case, or has two members in this round, one subagent per
   family, or per group of families that share a site, searches the whole code for every site that computes the
   property, checks each, and writes the wrong sites it finds and one finding for the root cause, which lists every site
   for one fix. A second verifier pass merges these into the review. `medium` runs up to three sweeps, `high` every one,
   `low` none. On a change that added 26000 lines of code, in its fifth round, four sweeps found nine `major` findings
   that the axes and the read-gap pass had not.
6. The result, `review.json`, goes to `review-delivery`: a chat report and a ledger by default, or an email, a GitHub
   review, or GitLab discussions on request.

Severity is `major`, `minor`, or `nit`, decided by what happens if the author does not fix the finding: the change does
not merge, the reviewer fixes it, or it stays. The result is `approve`, `request_changes` (at least one `major`), or
`review_incomplete`; only the findings the change makes count.

A defect the change did not make does not decide the result. One that another open request in the stack makes belongs
to that request, and a review of several dependent requests moves it there. One that already exists on the target
branch is either proposed for this change, where the change's purpose reaches it, or left to a follow-up issue that
`review-delivery` files with the user's agreement and links from the comment.

Invoke `adversarial-code-review` with a pull or merge request URL, or an unambiguous repository and request number. For
a local branch or revision that has no request, name the checkout, the base, and the head.

## Upgrading from 1.x

Update in two steps, because some APM versions (0.26.0 and 0.35.0 among them) leave out dependencies the installed
version did not have: run `apm install --update`, then a plain `apm install`, and check that `apm deps list` names
`review-delivery`.

What changes:

| | 1.x | 2.x |
| --- | --- | --- |
| Who reviews | one context walks every area and judges its own findings | subagents hold the axes, and a separate one verifies every finding |
| Findings | `blocking` or `non-blocking`, at most three `non-blocking` | `major`, `minor`, or `nit`, with no limit on their number |
| Publishing | posts comments and leaves the state of the request as it is | also approves the request or requests changes; on GitLab, approves it or revokes the account's approval |
| GitHub access | any GitHub integration | `gh` only |
| Compatibility | also protects installation and deployment parameters valid two years before the head | compares with the newest release |
| Review files | the workspace is removed | the input, `review.json`, and the ledger stay in the review directory |

Cost and time of reviews on Claude Opus 5.5, measured with earlier 2.x versions than this one:

| Change | Cost | Time |
| --- | --- | --- |
| [About 6 lines](../../research/adversarial-code-review/cases/textkit-page-count-review/README.md), 3 runs | $3.40–3.64 | 3–4 minutes |
| [One reworded warning](../../research/adversarial-code-review/cases/retrylint-retry-warning-control/README.md), 4 runs | $5.37–6.03 | 4–9 minutes |
| [2585 lines, second round](../../research/adversarial-code-review/cases/nullaway-2080-r2-short-nits/README.md), 1 run | $27.41 | 69 minutes |
| [uber/NullAway#2069](../../research/adversarial-code-review/results/nullaway-2069/README.md#cost) with one subagent per axis, 1 run | $25.13 | 80 minutes |

On a small change, Claude Sonnet often skips part of the pipeline or all of it, so its review can be incomplete.
