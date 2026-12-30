# Can final-review find tests that pin internals?

2026-12-30. Plan: `/home/t3/research/briefs/2026-12-30-final-review-internals.md`. Changes to it: `protocol.md`.

## Conclusions

1. **Item 3b found 2 of the 17 tests that broke, and only with one reviewer.** Opus with R1 flagged two tests of one pull request (S25). Opus with R0 and Neon in both arms flagged none. On five pull requests this means "no difference seen", not "no difference".
2. **Without the item, no reviewer raises the objection at all.** None of the 40 R0 reports says that a test pins internals.
3. **The item does change what Opus reports.** Opus made such a finding in 4 of 16 R1 reviews. Besides the two tests that broke, it flagged 11 of the 165 tests that did not break. After reading the code, I hold 9 of those 11 objections to be right. They are sound findings that 14 days of history did not confirm.
4. **Neon almost never uses the item.** It answered `none` in all 16 first runs, usually with a list of every test and a reader for each value. In the four repeats it made two such findings.
5. **The item's text cannot reach most of these breakages.** It asks about the value a test asserts. Nine of the 17 tests broke because of a wait, and three more assert a count that the task promises, which the item expressly allows.
6. **No cost was seen.** Other substantive findings, length, time, and tokens are about the same in both arms.

The data do not support adding the item in this form as a way to prevent these breakages. They give a reason to test a version that also covers what a test waits for.

## Main table

First run of each review. Tests that broke within 14 days by `assertion` or `timing`: 17 tests in five pull requests.

| Reviewer | Tests flagged, R0 | Tests flagged, R1 | Sets with a flag, R0 | Sets with a flag, R1 | R1 − R0, mean per set [95% CI] |
| --- | --- | --- | --- | --- | --- |
| Opus | 0 of 17 | 2 of 17 | 0 of 5 | 1 of 5 | +8 pp [0; +24] |
| Neon | 0 of 17 | 0 of 17 | 0 of 5 | 0 of 5 | 0 pp |
| Both | 0 of 34 | 2 of 34 | 0 of 10 | 1 of 10 | +4 pp [0; +12] |

Interval: bootstrap over pull requests. Exact sign-flip p = 1.0 in each row. An interval of zero width for Neon only reflects that every value was 0. All flags in the first runs are labelled substantive.

By cause of the breakage, both reviewers together, R1: `assertion` 2 of 16, `timing` 0 of 18, `setup` 0 of 18 (reported apart, as planned). R0: 0 everywhere.

## Tests that did not break

| Tests flagged `pins internals` | Opus R0 | Opus R1 | Neon R0 | Neon R1 |
| --- | --- | --- | --- | --- |
| Broken sets | 0 of 83 | 10 of 83 | 0 of 83 | 0 of 83 |
| Quiet sets | 0 of 82 | 1 of 82 | 0 of 82 | 0 of 82 |

The plan asked for a sample of 20 flags. There are only 24, counting repeats, on 11 distinct tests, so all were read. Opus and Neon also checked them separately, with the repository and the objection but no arm or outcome, and gave the same verdicts.

| Set | Tests | Objection | Holds |
| --- | --- | --- | --- |
| S13 | 6 | `installBinDir` on the returned plan, which nothing outside `bootService.ts` reads | 6 of 6 |
| S17 | 3 | number of `writeIfRunCurrent` calls | 1 of 3 |
| S21 | 1 | a `submodule` command in the list of git commands; it also contradicts the task statement | 1 of 1 |
| S25 | 1 | three `git ls-files` launches | 1 of 1 |

In S17, two tests expect one call. The rewrite that the reviewer describes also makes one call, so it would not break them. Counted with repeats, 18 of the 24 flags hold.

A fourth S17 test drew the same objection. It broke through an intended change of behavior, so it is in neither measure.

## Why the item missed 15 of the 17

| Tests | Set | What happened with R1 |
| --- | --- | --- |
| 9, `timing` | S13 (7), S17 (1), S23 (1) | A single `yieldNow`, a wait for the status `waiting`, or the first `completed` event stands for "done". The asserted values are results, so the item passes them. No report in either arm objected to the wait. |
| 3, `assertion` | S25 | One `git ls-files` launch across two probes. Opus: "The task promises that count, so it passes." The item's last sentence allows this. |
| 2, `assertion` | S13 | `readLink` on the moved command. Both reviewers call the link target something the user's shell depends on. The task speaks of links, and the study's second judge called this change intended. |
| 1, `assertion` | S14 | The `resume` option of a reopened process. Both reviewers take it for a check that the scenario took place. |

The two tests Opus caught are the S25 cases that count two launches. It gave the reason for which they later broke, and did so in both runs.

## Other findings, length, and cost

Mean per review, first runs, 16 sets.

| | Opus R0 | Opus R1 | Neon R0 | Neon R1 |
| --- | --- | --- | --- | --- |
| Other substantive findings | 10.9 | 10.3 | 5.9 | 5.8 |
| Words in the report | 2710 | 2705 | 2009 | 2047 |
| Seconds | 211 | 210 | 264 | 250 |
| Output tokens | 23633 | 23617 | 31500 | 31021 |
| List price, USD | 2.30 | 2.37 | not reported | not reported |

Every interval for R1 − R0 includes zero. For other substantive findings it is −0.6 [−1.7; +0.5] with Opus and −0.1 [−0.8; +0.6] with Neon, so a loss of about two findings per Opus report is not excluded.

## Noise

R0 and R1 were repeated on S13, S14, S17, and S25.

- **Opus:** the same tests were flagged in both runs of every pair.
- **Neon:** two of the four R1 pairs differ. The second run flagged four S17 tests, with the same objection as Opus, and one S13 test. That S13 test did break, but the finding is about a temporary-file prefix, not about the wait that broke it. It is not in the main table, which uses first runs.

## What the sample could detect

- The main measure rests on five pull requests, not eight, because S02, S09, and S10 broke only by `setup`.
- An exact two-sided test on five pairs cannot give p below 0.0625, whatever the effect.
- With R0 at zero, the bootstrap interval excludes zero only if R1 flags tests in at least three of the five. The chance of that reaches 80% when the item works on about two thirds of such pull requests. That is the smallest effect the sample could detect.
- One of five is compatible with a true rate of up to 72% (exact 95% limit), and zero of five with up to 52%. The study rules out an item that works nearly always, and little else.

## Agreement

- **Sorting the breakages:** two models agree on all 26 tests. The second one saw the study judge's explanation, which makes agreement easier.
- **Grading the reports:** Opus graded all 80, Neon 27. They agree on all 347 pairs of test and report, 16 of them flagged.
- **Blinding is partial.** Item numbers and the heading of Item 3b were masked, but its content stays in an R1 report. The grader was told of no arms. I also searched the R0 reports for wording about internals and found no missed objection.

## Limits

- One repository, one language, and tests written by the same two models that reviewed them.
- 17 tests are not 17 independent cases: nine come from S13 and five from S25.
- "Broke within 14 days" is a narrow sign of a bad test. Most right objections were to tests that did not break.
- I sorted the breakages with the study's verdicts in view, and knew the arms when I read the flags.
- Some task statements describe the original author's checks, although not the writers' tests. Both arms saw the same text.

## Deviations from the plan

| What | Reason |
| --- | --- |
| Reviews ran in a private mount namespace (`scripts/jail.sh`), not under `run_isolated.sh` | That script isolates test runs. The namespace hides the studies, other runs, repositories, and installed skills. |
| Reviewers could not run the tests | Dependencies were not installed. The prompt says so in both arms. |
| `english-us-developer-style` stands for `english-developer-style` | The package of that name has no skill of its own at `86ee2b90`. |
| Two flag checkers were added | I knew the arms, so my own reading was not blind. |
| All 24 flags read instead of a sample of 20 | There were only 24. |

The text of R1 and the prompt did not change after the pilot. The 12 pilot reviews are in the sample. All 80 reviews finished with a complete report, and none changed its repository. The record of tool calls (`results/audit.txt`) shows no network use beyond the models and no reading of the study.

One smoke test before the pilot made a small background call to Haiku. That setting was fixed before any review, and the review records list only Opus 5.6 and Neon.

## Files

- `runs.csv`: one row per review. `flags.csv`: one row per test and review. `python3 scripts/analyze.py` computes the tables from these two; its output is `results/analysis.txt`.
- `data/`: sets, tests, both sorts, the order of the runs. `skills/R0`, `skills/R1`: the two arms. `prompts/`, `scripts/`.
- `results/reviews/`: the 80 reports. `results/grades/`: the grades. `results/streams/`: the full records. `results/check_*.json`: the checks of the flags.

The study takes 24 MB. The working trees in `/home/t3/tmp/fr-internals/` (26 GB) are removed; `scripts/build.py` recreates them from the archive of the survival study.
