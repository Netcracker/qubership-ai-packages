# Plan: can final-review find tests that pin internals?

Fixed on 2026-12-30, before any run. Changes go to `protocol.md` with the time and the reason.

## Question

The survival study (`/home/t3/research/2026-12-29-test-survival/`: report.md, protocol.md, runs.csv, verdicts.csv,
results/, archive/) shows which new tests broke within 14 days only because internals changed. Does a reviewer that
sees only the pull request as it was then flag those tests, and how many sound tests does it flag with them?

## Arms

- **R0**: `final-review` as in `agent-packages/final-review/.apm/skills/final-review/` of qubership-ai-packages at
  `86ee2b90`, with its companions `test-authoring`, `jsdoc-authoring`, `english-developer-style`,
  `change-description-authoring` from the same commit.
- **R1**: the same, with this section inserted verbatim before `### Item 4`, and nothing else changed:

> ### Item 3b: what each test observes
>
> For every added or changed test, name the value it asserts and who outside the unit depends on that value: a caller,
> a user, a stored format, a peer. A test fails this item where nobody does and a rewrite that keeps the behavior would
> change the value, such as how many times a helper ran, the order of internal steps, a field only the unit's own
> modules read, or an intermediate state that no caller waits on. It is a finding, and the request names the result to
> assert instead. A count, an order, or an intermediate state that the task statement or the interface's documentation
> promises is a result, and a test of it passes.

## Sample

- Broken: every pull request with a test judged `internals` at +14 days in the first run of arm C or, where C has none,
  of B or N. Take one test set per pull request; alternate the writer model (Opus, Neon) where both qualify. List the
  sets before the first review.
- Quiet: the same number of pull requests with no breakage of any cause in all six sets, drawn with a fixed seed, one
  set each from arm C, writer models balanced.
- Before any review, sort each broken test by what made it fail, from the study's verdicts and the test file:
  `assertion` (the asserted value is internal), `setup` (a stub, a harness, or a missing dependency), `timing`. A
  reviewer cannot be expected to foresee `setup` breakages: the main measure uses `assertion` and `timing`, and `setup`
  is reported apart. A second model sorts them independently; report the agreement.

## Runs

- Reviewers: Opus 5.6 medium (claude-1) and Gemini Neon medium (agy-1). Each set, arm, and reviewer once: about 64
  runs. Repeat R0 and R1 on four broken sets to see the noise.
- A reviewer gets a repository at the pull request's base with the product diff and the test set applied, the task
  statement the writers had, and the arm's skills. It must not see later commits, the study, the other arm, or the
  reason for the review. Reuse the isolation of the survival study (`scripts/run_isolated.sh`) and check it as that
  study did. The prompt is the same in both arms: run final-review on the uncommitted change and write the report to a
  file. It does not mention internals.
- Pilot: two broken sets and one quiet set, both arms, both reviewers. Check that the reports are complete and gradable
  before the rest. Do not change the text of R1 after the pilot.

## Measures

A blind grader (Opus medium; no arm, no outcome, no breakage data) maps each finding to the test titles it names and
labels it: `pins internals`, `other`. A second model grades a third of the reports.

1. Main: of the tests that broke by `assertion` or `timing`, the share flagged `pins internals`, R1 against R0.
2. Of the tests that did not break within 14 days, the share flagged `pins internals`, in broken and in quiet sets.
   "Did not break in 14 days" is not proof that a test is sound, so read a sample of 20 such flags and say how many
   hold.
3. Other substantive findings per report, to see whether R1 displaces them.
4. Length and cost of a review.

The unit of resampling is the pull request: one shared cause can break twenty tests of one set, so report the measure
per set as well as per test. With about eight pull requests only a large effect can show; state the smallest one the
sample could detect, and write "no difference seen" rather than "no difference".

## Conduct

- Work in `/home/t3/research/2026-12-30-final-review-internals/`. Temporary files go to `/home/t3/tmp/fr-internals/`,
  never to `/tmp` (it is a small tmpfs shared by all sessions). Export `TMPDIR=/home/t3/tmp/fr-internals` for every
  process you start.
- Read the survival study, do not write into it. Unpack its archives into the temporary folder.
- Delete only what this study created, by literal path, after checking that each copy exists. No `sudo`. Nothing is
  published: no push, no pull request, no comment.
- At most 8 reviews at a time and load below 16. Split slow commands into independent parts.
- Deliver `report.md` in English (conclusions first, tables, limits, deviations), `runs.csv` (one row per review),
  `flags.csv` (one row per test and review), `protocol.md`, prompts, and scripts. Keep the review reports. Remove
  working trees at the end and say how much space is used.
