# Clarifications to the plan recorded before the first writer run (2026-12-29)

- **"Own service"**: a class `extends Context.Service` in the repository; the changed module imports it and obtains it via `yield*`. Browser and e2e tests, edits over 500 or under 8 lines, and more than 12 product files are excluded, as in the earlier study. Seed 20261229, order in `data/order.json`; the first 30 on which the testbed works are taken.
- **Checkpoints**: the last commit on main no later than +7 and +14 days from merge, separately for each PR.
- **New test**: the full name is present after the writer's work and absent before it; only tests that pass on the PR code are counted.
- **Placement on a later commit**: (1) three-way merge with base "file at the PR commit"; on conflict, the writer's side is taken; (2) the writer's file as is. A test is broken if it fails in every placement and in both repeats.
- **Primary metric**: a run at +14 days has at least one broken new test with cause `internals_only`. Sensitivity check: all broken tests in the run have this cause.
- **Intervals**: percentile bootstrap over PRs, 10 000 resamples, seed 20261229.
- **C repeats**: 10 PRs out of 30, `random.Random(20261229).sample`. Only the first C run enters the main comparison.
- **Sample sensitivity** (`scripts/power.py`, `results/power_before.txt`): at a 24% breakage rate in C (earlier study: 10 of 42), 30 PRs × 2 models detect a 14–17 pp drop with 80% power, and a single model detects 19–21 pp. Halving is detected with 51–67% probability.
- **Clarification before first grading (19:20)**: "new test" also includes an existing test whose body the writer modified (TypeScript parse tree, `scripts/spans.cjs`). Reason: all three Opus runs on S01 extended an existing case and added no new name. No breakage results existed at this point.
- **Pilot outcome (19:35)**: isolation without violations; running on later commits and the counter work; conditions for writers did not change, so the pilot enters the sample. Observed: on S01–S04, writers almost never add stubs of own services in any arm, because they extend existing suites. I am not changing the sample because of this.
- The required Chromium version for browser tests is not available; the condition is identical across all arms, and the testbed did not change.

## 2026-12-29 19:47: fix in counting modified tests
A test whose name consisted entirely of an interpolation (`$name`) marked all old tests in the file as modified: r57ba2318 ended up with 146 extra "new" tests and 15 false breakages. Now an old test's name is matched to the most specific heading, and ties are broken by the row from the table itself. All already graded runs were re-checked; two differed (r57ba2318, S03 B neon: 191 → 45; ra4348457, S04 C neon: 102 → 10), and both are re-graded. A batch started before the fix will finish with the old code, so `check_changed.py` is run again across all runs before analysis. The previous grading is in `logs/superseded/`. The rule is identical for all variants, and the primary metric did not change.

## 2026-12-29: notes during the wave
- r180191b8 (Opus): the writer itself reported that `npx --no-install tsc` appears to have contacted the npm registry. Nothing was installed, and no PR data can be obtained from there; the run stays in the sample, and the incident should be noted in the report.
- Load rose to 20–21 with 12 writers and 8 concurrent test runs. From 19:52, concurrent runs are back to 6, and writers are added only when load is below 16.
- 19:59: load 6–8, concurrent runs back to 8; rule for writers unchanged (replacement only when load is below 16).
- 20:03: load 17, concurrent runs set to 6 until the end of the wave.

## 2026-12-29 20:27: two grading fixes, before any per-variant summary
Reason: inspecting breakages by message type (without variants) showed that part of them are created by the grading itself.
1. **Modified test.** `diff` can shift an insertion onto the tail of an adjacent test, mistakenly marking it as modified. Now an old test is modified if the source text of its `it`/`test` call is not present among such calls in the previous version of the file. New tests by name are detected as before.
2. **Transfer C.** Line-based merge sometimes produces a file that fails to parse or loses helper functions. For tests that failed in A1, B1, A2, B2, C1 and C2 are added: the checkpoint file is taken, and only the writer's new and modified tests, along with the imports and declarations they need, are inserted into it via the TypeScript parse tree. A test is broken if it fails in all six runs. This can only reduce the number of breakages and applies identically to all runs.
- 20:34: 5 writers left, load 9; concurrent runs set to 8 (change made before the end of the wave, earlier than promised in the 20:03 entry).
- 20:39: main wave finished, all 200 runs written. Isolation check across all 200 agent logs (`results/audit.txt`): no foreign files, other runs, skills, or helpers. Nine Opus runs invoked `git --version` (not a single command against the repository); see above for r180191b8.
- The modified-test rule from the 19:47 entry also affected a third run, r99666403 (167 → 18); it was re-graded as well.

## 2026-12-29 21:20–21:30: grading stopped on the 199th run
Background grading hit the two-hour limit and was interrupted. The interrupted run rf40a3ada (S05) was re-graded, but the S05 +14 checkpoint was left with its test files. The first tree check showed this, while the repeat check accidentally checked a different part. Two results were affected: rf40a3ada (+14 in full) and re8c591e8 (transfer C only). The files were restored from git, all 90 trees were re-verified against git, and both runs were re-graded; previous results are in `logs/superseded/dirty_S05_14/`. The judge for group S05 was stopped before verdicts and restarted on the new cases.

## Stub counter
- Target classes are defined in `data/stub_classes.json` before any per-variant summary. `BootService` is counted as an own service, `VcsProcess` and `OpenCodeRuntime` as external CLI wrappers, and `HostProcess.*` and the read observer as process parameters. `vi.spyOn(BootService, "layer")` sets the same stub as `Layer.succeed(BootService…)`, so it is not counted a second time.
- Manual review of 20 files (10 with hits, 10 without, seed 20261229, `results/eye_sample.json`): 17 accurate. In one, a real `FileSystem`/`Path` passed along was counted as an external stub; in two, reconfiguration of an existing stub was missed. A separate column `own_stub_reconfigured` was added for it.

## 21:43: wrap-up
- Contamination check: `results/contamination.txt`. Re-grading 15 runs matched; a full re-grade is not needed.
- Identical truncated test names: `scripts/collisions.py`; two S05 tests are affected, no effect on the primary metric.
- Working trees `runs`, `pr`, `ckpt`, `iso`, `recheck` were deleted after verifying archives against originals. Trees are recreated by `stand.py` from `t3code.git`; scripts `grade.py`, `finalize.py`, `verify_trees.py`, `contamination.py`, `recheck.py`, and `cases.py` do not work without them. `collect.py` and `analyze.py` work.
