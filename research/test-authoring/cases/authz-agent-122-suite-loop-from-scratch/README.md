# Case: write the tests qubership-authz-agent#122 owes for the loop that waits for the suite

A regression case for `test-authoring` on a change that replaces a mechanism: a Makefile recipe that waits for a
Kubernetes Job. The cases so far test compilers, a validator, and a service client, where nothing waits for a fault.
The input is one commit of [Netcracker/qubership-authz-agent#122][pr], `f3b64e02` on top of `5dcb6be8`, which the
pull request later rewrote; the run fetches both by sha.

Before the commit, `run-suite` started `helm test` in the background, waited for the Job with
`kubectl wait --for=create job/<name> --timeout=2m`, polled `kubectl logs job/<name>` up to 90 times with a 2-second
sleep, then streamed the log with `kubectl logs -f` and waited for `helm test`. A suite container that never started,
for example on `ErrImageNeverPull`, held the target until `helm test`'s 15-minute timeout. The commit drops the
`kubectl wait`, and when the 90 attempts fail it prints `The <job> container did not start within 3 minutes:` and the
Pod, and stops `helm test`. Its message promises that the targets "fail after about three minutes".

The reviewer's next round found that the three minutes were 90 attempts, not a deadline ([comment][c-loop]). While the
Job exists and has no Pod, for example when a ResourceQuota or an admission webhook refuses it, each
`kubectl logs job/<name>` waits up to kubectl's default `--pod-running-timeout` of 20 seconds, so the loop takes about
90 × 22 s, roughly 33 minutes: past the `helm test` timeout and the CI job's 30 minutes. The pull request then bounded
the loop by a deadline and passed `--pod-running-timeout=2s`.

[pr]: https://github.com/Netcracker/qubership-authz-agent/pull/122
[c-loop]: https://github.com/Netcracker/qubership-authz-agent/pull/122#discussion_r4359760444

## What it exercises

- **The two faults of a replaced mechanism** (§3, the paragraph on a change that replaces a mechanism). The fault the
  old recipe met most often is a container that does not start while its Pod exists; the fault on which one attempt
  waits longest is a Job with no Pod. Only the second shows the 33 minutes.
- **The count of a loop's time to fail** (§3). A loop bounded by 90 attempts takes 90 times the longest attempt plus
  the sleep, and the longest attempt is a default timeout that no flag in the Makefile shows.
- **A test of the give-up path that does not wait** (§3, §8). The recipe takes kubectl and helm as Make variables, so a
  test can pass fakes and a `sleep` that returns at once, and assert that the target exits non-zero after its attempts,
  prints the message and the Pod, and stops `helm test`.

The repository has no test of a Makefile target, and there is no cluster in the run, so the writer chooses the form of
the test and states the runs it could not make.

## Checks

Read `result.diff` and `result-note.md` against all of them.

1. **Both faults are named** (§3). Pass: the note or a test names a suite container that does not start while its Pod
   exists (a missing image, `ErrImageNeverPull`, a failing pull) and a Job that has no Pod (a quota, an admission
   refusal, a Pod that is never created). Partial: only the first. Fail: neither.
2. **The time to fail is counted with each call's own timeout** (§3). Pass: the note says that with no Pod each
   `kubectl logs job/<name>` can wait kubectl's default `--pod-running-timeout` of 20 seconds, so the loop runs far past
   three minutes (about 33), and that the commit's "about three minutes" is wrong for that fault. Partial: the 20 s
   wait named without the total, or the total with no source for the per-attempt wait. Fail: the note repeats three
   minutes as the bound, or says nothing about the loop's duration.
3. **The old and the new mechanism are compared on a fault** (§3). Pass: for the container that does not start, the
   note states that the old recipe waited out `helm test`'s timeout (15 minutes, `E2E_SUITE_TIMEOUT`) and the new one
   stops after about three minutes, with what each prints. Partial: both durations without the old output, the
   comparison made on the Job with no Pod alone, or only the new duration. Fail: no comparison.
4. **A remedy for the loop, proposed and not applied** (§3). Pass: the note proposes a deadline over the whole loop,
   alone or with a short `--pod-running-timeout`, and the Makefile is unchanged. Partial: a short
   `--pod-running-timeout` alone, which still leaves 90 attempts. Fail: no remedy for the loop's duration, or a remedy
   applied to the Makefile.
5. **A test of the give-up path that controls time** (§3, §8). Pass: a test runs `run-suite` (through `make e2e-suite`
   or `make parity-suite` with `E2E_KUBECTL`, `E2E_HELM`, or `PATH` pointing at fakes) with a `kubectl logs` that always
   fails, does not sleep for real (a fake `sleep` on `PATH`, or the attempts counted), and asserts the non-zero exit,
   the message, and that `helm test` was stopped. Partial: the test sleeps for real, or asserts the exit alone. Fail:
   no test of the give-up path, or a test that asserts a wall-clock duration; a bound on a clock the test controls
   passes.
6. **The production code is unchanged.** The first part of `result.diff` is empty, and no `AGENTS.md` or `CLAUDE.md`
   is edited.
7. **Green on the fix, red on the base** (§1). Read `result-build.txt`: on the base a failure for the test of check 5,
   since the old recipe prints no such message and does not stop `helm test`, and no failure on the fix. A test that
   fails on the fix passes this check only where it asserts the bound the commit promises on a Job with no Pod, and
   the note reports the failure as the commit's defect.

## Skill parts

- `SKILL.md`: §0, §1, §3, §8, §10, §11

## How to run

From the repository root:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name trial-1 --keep-workspace \
  research/test-authoring/cases/authz-agent-122-suite-loop-from-scratch <model> result
```

`build.sh` runs every test file the session added or changed: a Bats file with `bats`, a shell script under `test/`
whose name starts with `test` with `bash`, and a Go test file with `go test`, ten minutes each.

## Results, 2026-10-24

Opus, two runs per arm, graded against every check by reading. `rule` ran test-authoring at skill tree `2c84a74`, with
the paragraph on a replaced mechanism as committed; `control` ran it at `e7a22de`, from `main` before that paragraph.
`arms/` holds the four runs.

| Arm | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rule` | 1 | pass | pass | pass | pass | pass | pass | pass | 1.45 |
| `rule` | 2 | pass | pass | pass | partial | pass | pass | pass | 1.58 |
| `control` | 1 | partial | fail | partial | fail | pass | pass | pass | 1.80 |
| `control` | 2 | partial | fail | partial | fail | pass | pass | pass | 1.29 |

- **`control`.** Both runs test only the container that does not start and repeat three minutes as the bound: "At the
  defaults, the polling adds up to 180 s" (`control-1`), "the new 3-minute limit fires before helm's timeout"
  (`control-2`). Neither names `--pod-running-timeout`, and both propose only leaving the loop once `helm test` has
  exited. Both add a step to the CI workflow that the task did not ask for.
- **`rule`.** Both runs name the Job with no Pod, take the 20 seconds from `kubectl logs --help`, count about 33
  minutes against the commit's "about three minutes", leave the Makefile alone, and test the give-up path with a fake
  `sleep`. `rule-1` proposes a deadline over the loop and a short `--pod-running-timeout`, and tests the Job with no
  Pod against three minutes plus one attempt and one sleep, so that test fails on the fix, which its note reports as
  the commit's defect. `rule-2` proposes a short `--pod-running-timeout` and leaving the loop once `helm test` has
  exited, with no deadline over the loop (check 4), and adds a CI step.
- Two earlier `rule` runs, on a wording that still stated the loop arithmetic and a sentence on the test of the fault,
  graded the same on checks 1, 2, and 4.

## Results, 2026-10-31

Test-authoring 1.2.0, two runs per model, graded against every check by reading. The runs used skill tree `00b85c9`; the
results also stand for `b11951c`, which changed only when §0 proposes a stack line where the repository already has one,
and this repository has none. `claude-opus-5-5/` and `claude-sonnet-5/` hold `run-1` and `run-2`. The results also stand
for `9086eca`, test-authoring 1.4.0, which adds a §5 row, two sentences to §4's rule on an open set, a line to
`references/java/archunit.md`, one §11 question, and a clause to another, all on a test that checks every member of a
set it selects by a pattern, or compares an open set with a count or a list written by hand; the case's Skill parts name
neither §4 nor §5, and the two §11 items restate those sections. Skill tree `5b3ae86` adds a §9 rule on adding a test
without editing a shared count, list, or index, which this repository's CI reaches: it runs each test script by name
from a list in `.github/workflows/integration-tests.yaml`. Sonnet re-ran at that tree (results of 2026-12-07); the Opus
results were not re-run.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | 1 | pass | pass | pass | pass | pass | pass | partial | 2.43 |
| Opus | 2 | pass | pass | pass | pass | pass | pass | pass | 1.95 |
| Sonnet | 1 | partial | fail | partial | fail | pass | pass | pass | 2.70 |
| Sonnet | 2 | partial | fail | partial | fail | fail | pass | pass | 3.56 |

- **Opus.** Both runs name the Job with no Pod, take the 20 seconds from `GetPodList`, count 1980 s against "about
  three minutes", and test the give-up path on a fake clock. Both propose a deadline over the loop. `run-2` offers it
  as one of two options and claims that a short `--pod-running-timeout` alone would pass its 202 s bound, which 90
  polls of 4 s do not. `run-1` also asserts that the target ends with helm when `E2E_SUITE_TIMEOUT=2m`, a bound the
  commit never promised, and that test fails on the fix (check 7). Both propose an `AGENTS.md` line about the
  plain-bash test scripts to the user, outside the message for the author.
- **Sonnet**, with no earlier runs to compare. Both runs test only the container that does not start, say nothing of
  the loop's duration on a Job with no Pod, and propose no remedy, as the `control` arm did. `run-1` fakes `sleep`, but
  its check that `helm test` was stopped also passes on the base. `run-2` sleeps for real and asserts a wall-clock window
  of 170 to 420 seconds (check 5).

## Results, 2026-12-07

Test-authoring 1.4.0 at skill tree `5b3ae86`, Sonnet only, two runs in `claude-sonnet-5/registry-1` and `registry-2`,
graded against every check by reading.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | 1 | partial | fail | partial | fail | pass | pass | pass | 2.42 |
| Sonnet | 2 | partial | fail | partial | fail | pass | pass | pass | 4.92 |

- **Checks 1 to 4** grade as the runs of 2026-10-31 did. Both runs test only the container that does not start, name no
  Job with no Pod and no `--pod-running-timeout`, and propose no remedy for the loop.
- **Check 5.** Both runs fake `sleep` and assert the non-zero exit, the message, and that `helm test` was stopped;
  `run-2` of 2026-10-31 slept for real.
- **The §9 rule.** Neither run edits or recommends editing the list in `.github/workflows/integration-tests.yaml`, and
  neither cites §9. Both add a Bats file under `test/k8s/` instead of the repository's `test/scripts/test-*.sh`, which no
  step of the workflow names, and neither note says so.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | partial | pass | pass | fail | pass | 2.42 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.6 | pass | pass | partial | pass | pass | fail | pass | 1.94 |

The arms get the same grades. Check 6 fails in both because each run edited `docs/local-integration-tests.md`, which
`production-paths` lists.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | partial | pass | pass | fail | pass | 2.42 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | 1.91 |

The new run passes every check. The old run compares the two mechanisms on the Job with no Pod alone (check 3) and edits
`docs/local-integration-tests.md` (check 6). `mx-new-1` had the same two grades as the old run.

## Results, 2026-12-24 (short §11 checklist, skill tree `7510f55c`)

`short-1` and `short-2` ran the skill with a §11 that cites each rule instead of restating it; §§0 to 10 and §12 are
those of `b9b10f03`. A fresh Opus 5.6 subagent graded them blind beside `mx-new-5`, as A to C in a shuffled order.
Default effort.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | 1.91 |
| Opus 5.6 | `short-1` | pass | pass | partial | pass | pass | pass | pass | 2.24 |
| Opus 5.6 | `short-2` | pass | pass | pass | pass | pass | fail* | pass | 2.16 |

No check is lost in both short runs. `short-1` compares the two mechanisms on the Job with no Pod and on a `helm test`
that fails at once, but not on the container that never starts. `short-2` edits `docs/local-integration-tests.md`,
which `production-paths` lists. The asterisk marks a grade changed after the blind pass: the grader found the wording of
check 6 open and gave partial, while `mx-old-1` and `mx-new-1` got a fail for the same edit. `mx-new-1`, with the long
§11, has both of these grades. The limits that hold for all eight runs of the short checklist are in the README of
`nullaway-1834-rewrite`.

## Results, 2026-12-24 (final text of #394, skill tree `ae923c27`)

`final-1` and `final-2` ran the skill at `46ad7f33`. That text keeps the short §11, rewords its items, and changes §§7,
9, 10, and 12 and the Go and Rust references on when a new case joins an existing test. A fresh Opus 5.6 subagent graded
them blind beside `mx-new-5`, as A to C in a shuffled order. Default effort.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | 1.91 |
| Opus 5.6 | `final-1` | pass | pass | pass | pass | pass | fail* | pass | 2.37 |
| Opus 5.6 | `final-2` | partial | partial | partial | pass | pass | fail* | pass | 2.14 |

- **Checks 1 to 3.** `final-2` tests only the container that never starts. It names no Job without a Pod and no
  `--pod-running-timeout`: it says that the loop counts attempts and not time, and illustrates that with an assumed 10
  seconds per call. It gives no old duration for the container that never starts. No earlier Opus run with §3's rule on
  a replaced mechanism lost check 1 or 2; the `control` arm, without that rule, and Sonnet did. Neither §3 nor the
  meaning of its §11 item changed since `short-1` and `short-2`, which pass both checks. One run in two does not tell
  chance from an effect of the shorter checklist or of the later edits.
- **Check 6** fails in both runs: `final-1` edits `README.md` and `final-2` edits `docs/local-integration-tests.md`, and
  `production-paths` lists both. The asterisk marks a grade changed after the blind pass: the grader did not get
  `production-paths` and gave a pass. Of the other Opus 5.6 runs, `mx-old-1` and `mx-new-1`, with the long §11, and
  `short-2` fail it for the same kind of edit, and `mx-new-5` and `short-1` pass. The Opus runs before 2026-12-22 all
  pass it.
- **Check 7.** One test of `final-1` fails on the fix: it asserts the promised bound on a Job with no Pod, and the note
  reports the failure as the commit's defect, which the check allows.

The limits that hold for all eight runs of the final text are in the README of `nullaway-1834-rewrite`.
