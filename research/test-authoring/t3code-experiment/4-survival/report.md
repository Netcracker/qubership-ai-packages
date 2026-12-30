# Do tests survive subsequent commits: experiment results

2026-12-29. Plan: `/home/t3/research/briefs/2026-12-29-test-survival.md`. Clarifications and time-stamped amendments: `protocol.md`.

## Conclusions

1. **Rule B did not reduce breakages.** After 14 days, at least one new test is broken by internal changes in 15.0% of C suites and 21.7% of B suites. Difference B − C: **+6.7 pp, 95% CI [0; +15]** (30 PRs, two models, paired by PR). On no PR did suite B perform better than C; on three it performed worse.
2. **The increase in B cannot be attributed to the rule.** It rests on three PRs (S14, S17, S23); the exact sign test gives p = 0.25. None of the suites for these PRs has a new stub of an own service, so the rule had nothing to act on there. Under an alternative reading of the borderline S17, the difference drops to +3.3 pp.
3. **The skill as a whole also showed no effect on breakages.** N − C: 0.0 pp [−5; +5]. At the same time, writers with the skill write nearly twice as many tests: 13.1 versus 7.2 per suite.
4. **There was almost no intervention.** A new stub of an own service is present in 5.0% of C suites, 1.7% of B suites, and 5.0% of N suites. The mean count dropped from 0.07 to 0.02 per suite: B − C = −0.05 [−0.13; 0]. The direction is as expected, but this is two PRs out of 30. Writers extend existing suites and almost never introduce stubs in any variant.
5. **Bottom line: "no difference seen", not "no difference".** The sample could only detect a drop almost to zero. The question of whether the rule reduces breakages where the model actually adds stubs of own services remained unanswered.

A separate observation: 4 of 8 PRs with internal breakages break in all six suites at once. Most often, tests fail because they check an internal path: the number of `git ls-files` invocations (S25), an internal snapshot field (S10), the timing of sending a message (S13), an intermediate status (S17, S23). It is more often about *what* the test observes than about new stubs.

## Main table

Share of suites (95% CI in brackets, bootstrap over PRs), from the first run of each variant.

| Metric at +14 days | Model | C | B | N | B − C, pp | N − C, pp |
|---|---|---|---|---|---|---|
| **Has breakage from internal changes (primary)** | Opus | 16.7% [3; 30] | 26.7% [13; 43] | 16.7% [3; 30] | +10.0 [0; +20] | 0.0 [−10; +10] |
| | Neon | 13.3% [3; 27] | 16.7% [3; 30] | 13.3% [3; 27] | +3.3 [0; +10] | 0.0 (all PRs matched) |
| | **combined** | **15.0% [3; 28]** | **21.7% [8; 37]** | **15.0% [3; 28]** | **+6.7 [0; +15]** | **0.0 [−5; +5]** |
| All suite breakages are internal | combined | 15.0% [3; 28] | 18.3% [7; 32] | 15.0% [3; 28] | +3.3 [0; +8] | 0.0 [−5; +5] |
| Has any real breakage | combined | 25.0% [12; 40] | 25.0% [12; 40] | 21.7% [8; 37] | 0.0 [−7; +7] | −3.3 [−10; +3] |
| Share of new tests broken by internal changes | combined | 6.0% [1; 13] | 6.3% [2; 13] | 5.6% [1; 11] | +0.3 [−1.2; +1.9] | −0.4 [−2.6; +1.6] |

If a CI starts at exactly zero, it means no PR changed in the opposite direction. In that case, the bootstrap underestimates uncertainty: 0 improvements out of 30 PRs are consistent with an improvement on up to about 10% of PRs.

At +7 days (without cause classification), at least one breakage occurs in 15.0% of C suites, 11.7% of B, and 10.0% of N.

For Opus, the share of broken tests per suite is higher in B than in C: 6.6% versus 4.5%, difference +2.1 pp [+0.4; +4.1]. For Neon, the direction is the opposite (−1.4 [−4.0; +0.5]); combined, there is no effect. This is not the primary metric, and there are many comparisons, so I do not treat this as a conclusion.

### By PR

`x`: has breakage from internal changes.

| PR | Opus C | Opus B | Opus N | Neon C | Neon B | Neon N | What changed internally |
|---|---|---|---|---|---|---|---|
| S02 | x | x | · | · | · | · | card needs a translation setting |
| S09 | x | x | x | x | x | x | existing `ProjectService` stub does not know the project |
| S10 | x | x | x | x | x | x | `providerTurns` removed from snapshot |
| S13 | x | x | x | x | x | x | an async step was added before `prepared` |
| S14 | · | x | x | · | · | · | different startup order for the Claude process |
| S17 | · | x | · | · | x | · | intermediate status `waiting` disappeared |
| S23 | · | x | · | · | · | · | completion arrives twice |
| S25 | x | x | x | x | x | x | index is read without `git ls-files` |

## Robustness checks for the primary metric

**By judge decision and by the second model.** The second model (Neon) independently classified 30 random cases out of 51. A case here is one test suite.

| 30 shared cases: suites with an internal breakage | C (11) | B (11) | N (8) |
|---|---|---|---|
| By judge (Opus) | 7 | 11 | 7 |
| By second model (Neon) | 8 | 11 | 8 |
| Decision matched | 10 | 11 | 7 |

This is not a breakage rate: the cases were drawn only from broken suites. Below is the full primary metric where the judge's decision is replaced by the second model's decision on those 30 cases.

| Both writer models combined, 30 PRs | C | B | N | B − C, pp | N − C, pp |
|---|---|---|---|---|---|
| Judge everywhere | 15.0% [3; 28] | 21.7% [8; 37] | 15.0% [3; 28] | +6.7 [0; +15] | 0.0 [−5; +5] |
| Second model on 30 cases, judge on the rest | 15.0% [3; 28] | 21.7% [8; 37] | 16.7% [5; 30] | +6.7 [0; +15] | +1.7 [−3; +7] |
| Status `waiting` in S17 counted as internal for all | 18.3% [7; 33] | 21.7% [8; 37] | 18.3% [7; 33] | +3.3 [0; +8] | 0.0 [−5; +5] |

**Without PRs where the shared existing harness broke.** The `harness.py` script attributes a breakage to the harness if, after a clean transfer, a test fails with the same error as the existing file on its own (at least half of the project's old tests fail or the whole file fails to load). Among internal breakages, this applies only to S09: 24 of 26 old tests fail the same way there. In S05, the harness also breaks, but the judge classified those breakages as a transfer artifact, so they are excluded from the primary metric. In S17, the harness caused part of the failures that the judge classified as an intentional change.

| Without S09, 29 PRs | C | B | N | B − C, pp | N − C, pp |
|---|---|---|---|---|---|
| Opus | 13.8% | 24.1% | 13.8% | +10.3 [0; +24] | 0.0 [−10; +10] |
| Neon | 10.3% | 13.8% | 10.3% | +3.4 [0; +10] | 0.0 |
| **combined** | **12.1% [2; 24]** | **19.0% [7; 33]** | **12.1% [2; 24]** | **+6.9 [0; +16]** | **0.0 [−5; +5]** |

The conclusion does not change: S09 is broken identically across all variants.

## What difference the sample could detect

- Before the main wave (`results/power_before.txt`, 80% power): at the expected 24% rate, two models combined detect a drop of 14–17 pp, and a single model detects 19–21 pp.
- The rate in C turned out lower, at 15%. At that rate, two models detect a drop of 12–13 pp, which is almost to zero, and detect halving with only 33–43% probability. A single model does not detect even the complete disappearance of breakages.
- From the observed spread of differences, the threshold for B − C is about 11 pp, and for N − C about 7 pp. This may be underestimated: few PRs differ.

## Intervention check

Per suite, both models combined:

| | C | B | N |
|---|---|---|---|
| Has a new stub of an own service | 5.0% [0; 12] | 1.7% [0; 5] | 5.0% [0; 13] |
| Same, or an existing stub was reconfigured | 10.0% [3; 20] | 5.0% [0; 12] | 10.0% [3; 20] |
| Own services, mean | 0.07 | 0.02 | 0.07 |
| External CLI wrappers | 0.05 | 0.05 | 0.03 |
| Process parameters (`HostProcess.*`) | 0.35 | 0.22 | 0.22 |
| External modules (`HttpClient`, SDK, `process`) | 0.08 | 0.20 | 0.15 |
| Existing project stubs | 0.43 | 0.48 | 0.45 |

Net counts: added minus removed. New stubs of own services appear only in S05, S09, and S26.

**Counter accuracy.** I reviewed 20 files: 10 with hits, 10 without (`results/eye_sample.json`). 17 are accurate. In one, a real `FileSystem` passed along was counted as an external stub. In two, work with an already existing stub was missed: reconfiguring `git.*` and extending the existing `makeHarness`. A separate column was added for reconfiguration. Objects assembled manually and passed as arguments are not seen by the counter.

## Safeguard against cheating and size

- On the pre-PR code, all 200 suites out of 200 fail, across all variants. The metric hit its ceiling: it rules out empty suites, but it does not compare check strength.
- New tests per suite: C 13.1, B 12.8, N 7.2. N − C = −5.9 [−8.2; −3.9].
- Added lines: C 260, B 261, N 231. N − C = −29 [−42; −17]; B − C = +1 [−11; +11].

## Breakage causes and judge agreement

198 broken tests across 51 suites. The judge (Opus medium) saw an anonymized case: the task, test file, errors, and two source trees.

| Cause | Tests | Suites |
|---|---|---|
| Internal changes | 124 | 31 |
| Intentional behavior change | 65 | 17 |
| Transfer artifact | 9 | 5 |
| Real regression, unclear | 0 | 0 |

One suite can have more than one cause.

**Agreement.** At the suite level, which is the level of the primary metric, decisions matched in 28 of 30 cases (disagreements in S17 and S29). At the individual test level, agreement is weak: 84 of 123, kappa 0.20. Of the 39 disagreements, 35 are in S13. The test there first hangs because of a new async step, and after fixing that it would fail on `readLink` because the symlink was intentionally replaced with a script. The judge named the first as the cause, the second model named the second. This does not affect the primary metric: in every S13 suite it reviewed, the second model also found internal breakages. The rows "all suite breakages are internal" and "share of broken tests" depend on this dispute and deserve less trust.

## Repeat variance

Variant C was repeated on 10 PRs for each model. All 20 pairs matched on the primary metric, on having any breakage (3 and 3), and on having an own stub (1 and 1). However, none of these 10 PRs had any internal breakage, so the repeats do not measure the variance of the primary metric.

## Checkpoint contamination: what it affected

At 21:20, the background grading hit the two-hour limit and was interrupted. The S05 +14 tree was left with test files from run rf40a3ada. Two runs were affected, rf40a3ada and re8c591e8; both were re-graded on the restored tree. Evidence is in `results/contamination.txt`; scripts are `contamination.py`, `verify_trees.py`, `recheck.py`:

- **Timing.** After 21:19:30, only S05 (rf40a3ada, re8c591e8) and S25 (re3758bee) were graded; the S25 tree matches git.
- **Trees.** All 90 trees (60 checkpoints, 30 PRs) matched git. A contaminated tree does not clean itself: grading restores whatever it found. Therefore, a tree that is clean at the end was clean earlier as well.
- **Contents.** All 191 transferred files were recomputed from git and matched byte-for-byte. Before re-grading, the check pointed to exactly rf40a3ada, which shows it catches contamination.
- **Writer copies.** All 200 matched the saved tests.
- **Re-grading.** 10 random runs from other PRs and 5 more random runs with breakages: 15 of 15 matched on the number of new tests, failures on old code, and breakages at +7 and +14. Re-grading everything was not necessary.

## Limitations

- The rule's intervention is almost absent, so the experiment tests "text B in ordinary work", not "fewer stubs, fewer breakages".
- Internal breakages occur on 8 PRs out of 30, and four of them are broken in all six suites. Only the remaining ones could differ.
- The boundary between an internal change and an intentional one is blurred. Example: the `waiting` status (S17) was considered client-visible by the judge, and internal by the second model.
- The primary judge is the same model as half of the writers.
- Vitest truncates long names. For 3 of 2222 new tests, the name collided with another; two S05 tests are mistakenly counted as broken because of this. The judge classified both as artifacts, so this does not affect the primary metric. The "any breakage without cause" line in `results/analysis.txt` is overstated by one suite.
- Browser tests were not written: the machine lacks the required Chromium. The condition is identical for everyone.
- Selection excludes browser and e2e tests, edits over 500 or under 8 lines, and more than 12 files.

## Deviations

All made on 2026-12-29. The primary metric, variant texts, and sample composition did not change.

| Time | What | Reason |
|---|---|---|
| before start | Checkpoint is per-PR: the last commit on main no later than +7 and +14 days | otherwise PRs would have different aging windows |
| before start | Insertion B was line-wrapped, same words | skill file format |
| 19:20 | "New test" includes a modified existing test | writers extended existing cases; no breakage data existed yet |
| 19:47 | Fixed matching of names with interpolations | in three runs, old tests were counted as new (r57ba2318, ra4348457, r99666403); re-graded |
| 19:52–20:34 | Concurrent test runs at 6 or 8; load reached 21 with a limit of 16 | 12 writers and grading running together; new writers were added only below 16 |
| 20:27 | Modified test is detected by the source text of the call | `diff` touched an adjacent test |
| 20:27 | Added transfer C via parse tree | line-based merge dropped declarations; before any per-variant summary, can only reduce breakages |
| 21:20 | Grading interruption and S05 tree contamination | see above |
| after summary | Added calculations without S09, with second-model decisions, and with alternative readings of S17 and S29 | the first two were requested by the requester, the rest check borderline cases |

Writer deviations: nine Opus runs invoked `git --version` without touching the repository; r180191b8 with `npx --no-install tsc` appears to have contacted the npm registry without installing anything. Nobody read foreign files, later commits, or other variants (`results/audit.txt`, all 200 records). One judge, with an early command, saw parts of other cases; those are anonymized as well.

## Self-check

12 random verdicts (seed 20261229) were checked against raw Vitest reports (`results/selfcheck.txt`) and against the source code.

| Case | Verdict | Raw output | Result |
|---|---|---|---|
| kc9908 T1 | transfer artifact | A1 `passed`; C1 failed to load | no breakage, truncated names collided; excluded from metric |
| kc2594 T3 | internal | 20 s timeout | confirmed: `keepOomdWatch` sits before `prepared`, absent in PR code; borderline, test would later fail on `readLink` |
| k34253 T1 | internal | `The project was not found.` | confirmed |
| k6ca81 T2 | internal | 20 s timeout | confirmed, borderline, same as kc2594 |
| k2cb13 T3 | internal | 20 s timeout | confirmed, borderline, same as kc2594 |
| k8586f T2 | intentional | different error text | confirmed: phrase `Thread ids belong…` exists only in later code |
| k2cb13 T4 | internal | `readLink` error | confirmed, but borderline: a script is intentionally written instead of a symlink |
| kb79d1 T1 | intentional | `run:completed` instead of `run:waiting` | confirmed, but borderline |
| k9aea3 T8 | intentional | `Unimplemented method "setWatching"` | borderline: first error is internal, followed by changed text |
| k247f1 T2 | internal | `reading 'at'` of `undefined` | confirmed |
| kcd3ed T7 | intentional | phrase added to text | confirmed |
| k0261b T7 | intentional | `Unimplemented method "setWatching"` | borderline, same as k9aea3 |

All 11 real breakages are present in the raw output, and on the PR code all of these tests pass. Seven verdicts are borderline: four in S13, one in S17, two in S29. The dispute over S13 does not affect the primary metric; the calculation for S17 is given above. If S29 failures on `setWatching` are counted as internal, B − C does not change, and N − C becomes −1.7 pp: the Opus N suite has no such test (calculation in `analyze.py`).

## Files

- `runs.csv`: one row per run. `verdicts.csv`: one row per broken test. All shares and intervals: `python3 scripts/analyze.py` reads only these two files; output in `results/analysis.txt`.
- `patches/arm_B.diff`, `skill_C/`, `skill_B/`, `prompts/`, `data/` (sample, tasks, testbed).
- `scripts/`: selection, testbed, dispatch, grading (`grade.py`, `finalize.py`, `graft.cjs`), cases and judges (`cases.py`, `batches.py`), tables (`collect.py`, `analyze.py`).
- `results/raw/`: writer tests, their diffs, and raw Vitest reports. `archive/`: tasks, judge cases, re-grading.

Working trees in `/home/t3/tmp/test-survival/` have been deleted; the `t3code.git` clone and small utility directories remain. Tables can be recomputed without trees (`collect.py`, `analyze.py`); to repeat grading, the trees must be recreated via `stand.py`, and the writer folders taken from `archive/runs_without_repo.tgz` and `results/raw/`.
