# T3 Code Test Policy Comparison After PR #49319: FULL (A) vs. KEEP BAR (B) and SAMPLE (C)

**Repository:** `pingdotgg/t3code` · **Base (before #49319):** `70ec4c2d7379` (`2026-12-05 09:23Z`) · **PR #49319:** `c4c0b716c2e` (`2026-12-05 09:32Z`, deleted 20 851 of 38 817 tests) · **Window end (`+23d`):** `cd484708b0f` (`2026-12-28 07:42Z`, +7 509 commits, 330.14 PRs/day).  
**Companion CSVs:** `part1_deleted_tests_failures.csv` (558 rows / 2 719 failed deleted tests), `part2_ci_failures.csv` (139 CI failures), `part4_test_maintenance.csv` (80 test-edit commits).  
**Number labels:** **[measured]**, direct measurement or census; **[sampled]**, random sample with `n` and 95% Wilson CI or p05–p95 across 100 seeds; **[assumption]**, parametric model assumption.

---

## 1. Conclusion and Summary Table of Policies A / B / C

**Short answer:** Policy **B (KEEP BAR)** beats **A (FULL)** and **C (SAMPLE, per test)** in T3 Code's regime (330 PRs/day, active agent development). Over 23 days and 7 509 commits after `#49319`, among the 20 832 deleted tests only **2 low-severity class `a` regressions** are confirmed (`#49750`, `#65162`; +1 disputed `a/b` case `#52646`), whereas **83.6%** of new failures (2 273 tests) were caused by broken internal details/mocks/DI, and **66.3%** [sampled, n=80] of edits to existing tests are pure mock and setup maintenance. **C-test (30% of tests)** is paradoxically **slower and more expensive than B** in PR time (125.6 s vs. 121.6 s; +9.2% runner-seconds), because 58–78% of Vitest time is fixed file startup and a 30% test sample still runs 81.5% of files; **C-file (30% of files)** is faster than B by 24.5 s, but at 330 PRs/day it leaks missed bugs into other people's PRs (26% before the 3-min `main` run finishes, 79% over a 15-min fix window) and keeps the full maintenance cost of 38.8k tests.

| Metric (post-#49319, 330.14 PRs/day) | **A: FULL** (all 38.8k) | **B: KEEP BAR** (18.0k) | **C-test: SAMPLE** (HC + rel + 30% tests) | **C-file: SAMPLE** (HC + rel + 30% files) | Source / type |
| --- | ---: | ---: | ---: | ---: | --- |
| Tests / files at base (`70ec4c2d` / `c4c0b716`) | 38 817 / 2 629 | 17 967 / 2 194 | 38 817 / 2 629 (starts 2 142 f.) | 38 817 / 2 629 (starts 1 182 f.) | [measured] / [sampled, 100 seeds] |
| CI critical path (full-suite, CI-log model) | 173.4 s (1 412 r-s) | 153.8 s (1 224 r-s) | 146.4 s [141.6–151.1] (1 296 r-s) | 113.8 s [110.3–119.5] (1 110 r-s) | [measured]+[sampled, 100 seeds] |
| Mean PR CI time with `ci-changes.cjs` | 141.9 s (802 r-s) | **121.6 s (697 r-s)** | 125.6 s [81.1–151.1] (761 r-s) | **97.1 s [55.2–119.5] (662 r-s)** | [sampled, 60 PRs × 100 seeds] |
| Pre-merge catch: 6 undisputed bugs (Pt.1+Pt.2) | **6 / 6 (100%)** | 4 / 6 (66.7%) | 5.25 / 6 (87.5%) [p05–p95: 5–6] | 5.25 / 6 (87.5%) [p05–p95: 5–6] | [measured]+[sampled, 100 seeds] |
| Sensitivity: with all 3 disputed (9 bugs) | **9 / 9 (100%)** | 5 / 9 (55.6%) | 7.53 / 9 (83.7%) [p05–p95: 7–9] | 7.53 / 9 (83.7%) [p05–p95: 7–9] | [measured]+[sampled, 100 seeds] |
| Extra delay if bug (`m=1`) is outside HC/related | 0 PRs | ∞ (if deleted) | 3.3 PRs without `main` [p05–p95: 1–9]; 0.69 PRs during 3-min `main` | same | [sampled, 100 seeds]+[assumption] |
| Probability of hitting another PR (3-min / 15-min fix) | 0% | 0% (deleted) | **26.0% / 79.2%** (at `m=1`, outside HC/rel) | **26.0% / 79.2%** | [sampled, 100 seeds]+[assumption] |
| Test maintenance tax (mocks/DI/setup) | Full (~2.16× tests) | Baseline (1×) | Full (~2.16× tests) | Full (~2.16× tests) | [measured] + Pt.4 [sampled, n=80] |

*Sensitivity note:* 6 undisputed bugs = 2 confirmed `a` from Part 1 (`#49750`, `#65162`, both deleted by `#49319`) + 4 confirmed PR bugs from Part 2 (`#44311`, `#44387`, `#56957`, `#65109`, all kept by `#49319`). 3 disputed cases = `#52646` (Pt.1 `a/b`, deleted) + `#47800` (Pt.2 `pre_pr`, the only test deleted by `#49319`) + `#43631` (Pt.2 `pre_pr`, test kept). In Policy C without the cross-package `--related` graph (`HC + same-dir + 30%` only), catch rate drops to 3.84/6 (64.0%) and 5.39/9 (59.9%).

---

## 2. Part 1: What the Deleted Tests Would Actually Have Caught

### 2.1 Baseline and Measurability Across 6 Checkpoints

From the full run of `#49319`'s parent (`70ec4c2d7379`: **38 817** tests / 2 629 files; 38 783 passed, 9 failed, 25 skipped **[measured]**) and `#49319` itself (`c4c0b716c2e`: **17 967** tests / 2 194 files **[measured]**), **20 851 deleted tests** were identified exactly (0 renamed/moved). After excluding 2 initially failing tests (`AntigravityInstallation.test.ts` arm64 4KiB, `withAndroidWindowDisplayMetrics.test.mjs`) and 17 skipped tests, **20 832 valid deleted tests** remained in the denominator (1 019 from 436 completely deleted files + 19 813 from 1 858 trimmed files). At `+0` (`c4c0b716c2e`), 422 tests failed and 86 did not load due to `#49319`'s own cleanups (knip un-exports, trimming `reactTests` in `apps/mobile/vite.config.ts`, deleting `fakeWsl.ts`), leaving **20 324 cleanly passing tests** at the start of the post-`#49319` period.

| Checkpoint | Commit (`origin/main`) | +Commits | Measurable out of 20 832 [measured] | Passed | Failed | Unmeas. (file load errors) | New failures (f. / tests) | Class `a` / `disp(a/b)` / `b` / `c` / `d` (tests) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `+0` | `c4c0b716c2e` (`12-05`) | 0 | **20 746 (99.59%)** | 20 324 | 422 | 86 (10 f.) | base | `#49319`'s own cleanups |
| `+1d` | `8623a6c9c60` (`12-06`) | +178 | **20 060 (96.29%)** | 19 494 | 566 | 772 (94 f.) | 42 / 145 | `0` / `0` / `25` / `119` / `1` |
| `+3d` | `3f8d8961ea4` (`12-08`) | +587 | **15 365 (73.76%)*** | 14 814 | 551 | 5 467 (11 f.) | 55 / 205 | **`1`** / `0` / `31` / `173` / `0` |
| `+7d` | `d5d812c3c08` (`12-12`) | +1 918 | **19 686 (94.50%)** | 17 774 | 1 912 | 929 (20 f.) | 166 / 1 166 | `0` / **`1`** / `137` / `1 028` / `0` |
| `+14d` | `4594b118432` (`12-19`) | +4 585 | **13 371 (64.18%)** | 11 764 | 1 607 | 7 383 (413 f.) | 166 / 654 | `0` / `0` / `127` / `523` / `4` |
| `+23d (tip)` | `cd484708b0f` (`12-28`) | +7 509 | **8 169 (39.21%)** | 7 040 | 1 129 | 12 661 (1 165 f.) | 101 / 549 | **`1`** / `0` / `105` / `430` / `13` |
| **Total (`+1d..+23d`)** | — | **7 509** | **99.6% → 39.2%** | — | — | — | **558 rows / 2 719** | **`2` (0.07%) / `1` (0.04%) / `425` (15.6%) / `2 273` (83.6%) / `18` (0.7%)** |

*\*At `+3d`, measurability temporarily dipped to 73.76% because 3 `apps/server` shards and `web-unit` hit the 600-s timeout before `--testTimeout=15000` was added; at `+7d` after the fix, measurability returned to 94.50%. The drop in measurability at `+14d` (64.18%) and `+23d` (39.21%) was caused by real bitrot of unmaintained tests: moving `testkit/` (`#55708`), a mass Effect DI refactor (`#53761` broke 437+144=581 tests at `+7d`), and removing the root barrel `"."` in `@t3tools/contracts` (`#64051` `22d0e1d6e1b`, which broke loading of **817 of 1 165** uncompilable files at `tip`).*

### 2.2 Confirmed Class `a` Regressions and Disputed `a/b` Case

All class `a` candidates were independently and blindly checked by two models (Neon + Opus) and re-verified against the source code at `cd484708b0f`:

1. **Confirmed `a` #1 (`+3d`, low severity):** `packages/client-runtime/src/state/fileMetadata.test.ts`: *`file metadata an offscreen invalidation waits until that path is read again`*.
   - **Commit/PR:** `fc9af1f9480` / [PR #49750](https://github.com/pingdotgg/t3code/pull/49750) (`perf(client,server): stop idle polling and duplicate status and config requests`).
   - **Failed assertion:** line 235: `AssertionError: expected null to deeply equal { kind: 'directory' }`.
   - **Mechanism and why unintentional:** `#49750` moved `refreshOnSignalWhileRead` outside `Atom.setIdleTTL(60_000)` to stop background polling, but a comment in `runtime.ts:609-611` explicitly requires a rebuilt node to see a missed signal change. Meanwhile, the `revisions` atom in `fileMetadata.ts:81-83` has no `Atom.keepAlive`/TTL and is destroyed right after the chip unmounts; offscreen invalidation after a file write is lost, and returning within 60 s shows stale metadata.
   - **Fixed before `cd484708b0f`:** **No** (`fileMetadata.ts:81-83` and `runtime.ts:606-630` at `cd484708b0f` still have the same defect; the deleted test itself no longer loads at `tip` due to `#64051`). **Caught by a surviving test:** **No** (`runtime.test.ts` uses `keepAlive` triggers, `refreshPath` is not covered).
2. **Confirmed `a` #2 (`+23d`, very low severity / borderline `b`):** `packages/client-runtime/src/pullRequestMarkdown.test.ts`: *`pull request body segmentation only lets a list starting at 1 open a fence inside prose`*.
   - **Commit/PR:** `c2fda133563` / [PR #65162](https://github.com/pingdotgg/t3code/pull/65162) (`refactor(markdown): file previews split long Markdown with a parser instead of regexes`).
   - **Failed assertion:** line 315: `AssertionError: expected [ 'markdown' ] to deeply equal [ 'markdown', 'attachment' ]` on input `"a".repeat(17_000) + "\n2. ~~~\n   https://example.com/demo.mp4"`.
   - **Mechanism and why unintentional:** In `markdownChunks.ts:197-199`, the new `markdownFlowLineLookup` cuts a block at `parseBudget = 16 KiB`: `cut = scanned.lastIndexOf("\n", start + parseBudget) + 1`. For a paragraph >16 KiB with no line break, `lastIndexOf` returns `-1`, `cut = 0`, the line `2. ~~~` is not classified as a paragraph continuation, and it opens an unclosed fence that swallows the video attachment. This regresses a case explicitly fixed in `#45776` (`1fb3b520902`); although the 16 KiB limit is commented in code, losing video in a PR description was not a goal of the file-preview refactor. Impact is minimal (requires a continuous paragraph >16 KiB directly before `2. ~~~` + a video URL).
   - **Fixed before `cd484708b0f`:** **No.** **Caught by a surviving test:** **No** (`long-pr-description-keeps-video-preview.e2e.ts` uses 320 short paragraphs).
3. **Disputed case `disputed(a/b)` (`+7d`):** `packages/source-control-azure-devops/src/shared/definition.test.ts`: `isChangeRequestReference("https://dev.azure.com/_git/web/pullrequest/17")` started returning `true` instead of `false` after `755a820b2fa` / [PR #52646](https://github.com/pingdotgg/t3code/pull/52646). Neon judged it `a` (violates the `#40436` restriction with no mention in the PR), Opus judged it `b` (the PR explicitly widened the check to any URL of the form `/_git/<repo>/pullrequest/<n>`). Included in the sensitivity calculation, not counted as a confirmed `a`.

### 2.3 Verification of the Known Bug-and-Test "Coexistence" Case (`#41362` → `#64271`)

Confirmed **[measured]**: the test `apps/server/src/orchestration-v2/ThreadPullRequestService.test.ts` (*`looks up a finished turn's branch once for all its turn-end events`*) **existed and passed** at `70ec4c2d7379` (before `#49319`), `+0`, and `+1d`, even though the bug from [PR #41362](https://github.com/pingdotgg/t3code/pull/41362) (`e3ac310920`, `2026-11-23`) had already lived in `main` for **12 days before `#49319`** (and 18 more days after, until the fix in [PR #64271](https://github.com/pingdotgg/t3code/pull/64271) `6a555d1133`, `2026-12-23`). The reason is that the test simulated events directly in memory, bypassing the real turn-completion pipeline that changed in `#41362`. This directly illustrates why the volume of mock-based unit tests correlates weakly with real regression detection.

---

## 3. Part 2: What Tests Catch in Real GitHub Actions CI

**Infrastructure and sampling bias [measured]:** GitHub Actions logs are available for ~90 days (since `2026-09-30`). Since `2026-10-15` (`2d743c2f168`, `#19587`), `.github/scripts/ci-changes.cjs` runs only affected packages on PRs and the full Linux suite on `main`; `test_server` runs in 8 shards with `vp run test:cached`, and after December 19 (`#59976`–`#65807`) the Vite+ remote cache was extended to 30+ packages. **Critical bias:** the vast majority of PRs are authored by AI agents that run local tests *before pushing*, so CI only sees the "residual": missed cross-package breakages, merge interactions, and flakes.

We analyzed **452 failed CI runs** (seed `20261228`): random samples of 180 failed PR runs before (`pre_pr`) and after (`post_pr`) `#49319`, a census of 42 failed `main` runs before (`pre_main`, Nov 27–Dec 4), a sample of 50 of 82 `main` runs after (`post_main`, Dec 6–27), plus 9 hidden flakes found among 1 600 green runs with `run_attempt >= 2`. Out of 360 failed PR runs, **only 66 (18.3%) failed on test jobs** (38/180 = 21.1% [95% CI 15.8–27.6%] before `#49319`; 28/180 = 15.6% [11.0–21.6%] after); the remaining 81.7% were caught by Lint/Typecheck/Build.

| Slice (`part2_ci_failures.csv`, n=139) | Total test failures | Real bug (product fix) | Disputed (`disputed`) | Test / expectation edit | Flake | Broken `main` (`inherited`) | Infra | Unmerged / unclear |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `pre_pr` [sample of 180] | 38 | **2** (5.3%) [1.5–17.3%] | **2** (`#47800`*, `#43631`) | 7 | 7 | 4 (10.5%) | 6 | 10 |
| `post_pr` [sample of 180] | 28 | **2** (7.1%) [2.0–22.6%] | 0 | 4 | 7 | **8 (28.6%)** | 4 | 3 |
| `pre_main` [census 11-27..12-04] | 23 | 0 | 0 | 12 | 9 | — | 2 | 0 |
| `post_main` [sample 50 of 82] | 41 | **13** (3 unique incidents) | 4 (flake→test fix) | 13 | 9 | — | 2 | 0 |
| `*_rerun` (passed on 2nd attempt) | 9 | 0 | 0 | 0 | **9** | — | 0 | 0 |

*\*Important detail:* All 4 confirmed PR bugs (`#44311` `ClaudeReplayFixtures`, `#44387` `filePreview`, `#56957` `AgentContextBudget`, `#65109` `dependency-graph`) were caught by **tests kept by `#49319`**. The only disputed PR case whose guarding test was deleted in `#49319` is `#47800` (`KeybindingsSettings.browser.test.tsx`, where it is unclear whether the combobox breakage was a real bug or an `index.css` artifact). On `post_main`, the 13 `real_failure_product_fixed` failures reduce to **3 unique merge-interaction incidents** (OpenCode `toolItems` `#57877`, 8 runs; `composerCommandKey` `#50192`, 3 runs; `readAloudMath` `#54508`/`#54512`, 2 runs). Notably, **18.2% (12/66, 95% CI [10.7–29.1%])** of all test failures on PRs were false alarms on innocent PRs caused by brief broken-`main` windows!

---

## 4. Part 3: Simulation of Policies A, B, C (CI Timings and Dynamics at 330 PRs/day)

**Policy C pre-registration:** Before looking at any failures, 41 high-consequence path patterns were fixed (`data/policy_c_high_consequence_paths.json`: security, persistence/migrations, orchestration, protocol, git/worktree, budgets/perf), covering **484 files (18.41%) / 11 728 tests (30.24%) [measured]**.  
**Time calibration from real CI logs [measured]:** From run `47504035741` (`70ec4c2d`, before `#49319`), post-`#49319` `main` runs, and 60 green PR runs, real job durations and the share of the `tests` phase inside Vitest (the rest is fixed file startup: `import + transform + setup`) were measured: **41.7%** in `web`, **28.2%** in `server`, **21.5%** in other packages; fixed CI job overhead is **29.5 s**. The model predicts the observed `main` critical path within 2.6% (model `173.4 s → 153.8 s` vs. observed `177 s → 158 s`; PR: model `141.9 s → 121.6 s` vs. observed `135.2 s → 119.9 s`). Local cross-check of summed file times shows a reduction of **2 365 s → 1 169 s (-50.6%) [measured]**.

**Two key simulation findings (100 seeds of `hash(PR, test)` / `hash(PR, file)`):**
1. **Why `C-test (30%)` loses to `B` on speed:** In files with 5–20 tests, sampling 30% of *individual tests* still activates **81.5% of files** (2 142 of 2 629 [p05–p95: 2 112–2 195]). Because 58–78% of Vitest time is file startup, `C-test` on an affected PR takes **125.6 s and 761 runner-s**, making it **slower and 9.2% more expensive than Policy B (121.6 s, 697 runner-s)**, not counting the mandatory full run on `main` 330 times a day! Only per-file sampling **`C-file (30%)`** beats B (**97.1 s, 662 runner-s**), running 1 182 files.
2. **Cost of misses at 330.14 PRs/day [measured; Poisson model is an assumption]:** If a bug is caught by `m=1` test outside HC/related (miss probability on the authoring PR = 70%), then without a `main` run it is caught after **3.3 PRs** on average (median 2, p05–p95: 1–9), **100% on someone else's PR**. Even with a 3-minute full run on `main`, an average of **0.69 PRs** merge during those 3 minutes, so **26.0%** of missed bugs hit another PR before `main`-CI finishes, and **79.2%** over a 15-minute fix/revert window (at `m=2`: 40.8% and 92.9%). This echoes Part 2, where broken-`main` windows already account for 18.2% of all PR test failures.

---

## 5. Part 4: Maintenance Tax of Existing Tests

From 8 723 commits touching test files, a random sample of **n = 80 commits** actually editing *existing* tests was drawn (seed `20261228`, 31 before and 49 after `#49319`; 117 commits that only added new tests were skipped):

| Category (`part4_test_maintenance.csv`, n=80) | Before `#49319` (n=31) | After `#49319` (n=49) | Total (n=80) | Share and 95% Wilson CI [sampled] |
| --- | ---: | ---: | ---: | --- |
| `mocks_imports_setup_only` (mocks, imports, signatures, DI) | 19 (61.3%) | 34 (69.4%) | **53** | **66.3%** [55.4%, 75.7%] |
| `explained_behavior_change` (explained behavior change) | 12 (38.7%) | 11 (22.4%) | **23** | **28.8%** [20.0%, 39.5%] |
| `test_only_cleanup_or_flake_fix` (cleanup / de-flake) | 0 | 3 (6.1%) | **3** | **3.8%** [1.3%, 10.5%] |
| `disputed` (Neon/Opus disagreement, `idx=73` `68a2567e1b`) | 0 | 1 (2.0%) | **1** | **1.3%** [0.2%, 6.7%] |
| `unexplained_expectation_change` (unexplained adjustment) | 0 | 0 | **0** | **0.0%** [0.0%, 4.6%] |

Two-thirds of all edits to existing tests are mechanical adaptation of mocks, DI layers, and signatures rather than regression checks; keeping 20.8k low-level tests scales this tax directly onto agents and reviewers in Policies A and C. No unexplained "silent" assertion edits were found in the sample (0/80).

---

## 6. Model Labeling, Inter-Rater Agreement, Self-Check, and Limitations

**Who labeled what:** Primary labeling was done by `gemini-4-neon` (`thought_level: high`); independent **blind** verification of all `a` candidates, disputed rows, and random subsamples was done by `claude-opus-5-6` (`effort: high`) without seeing Neon's labels. Scripts, test runs, simulation, and the final audit were performed by the main agent.

| Part | Neon labeling volume | Opus blind check | Exact agreement Neon ↔ Opus [sampled] | Agreement on `a` / critical class |
| --- | ---: | ---: | ---: | --- |
| Part 1 (deleted tests, `+1d..+23d`) | 530 f. (558 rows) | 76 f. (73 rand. + 3 `a`-check) | **68 / 76 (89.5%)** [80.6–94.6%] (dom.: 92.1%) | **75 / 76 (98.7%)** (1 dispute: `#52646`) |
| Part 2 (CI failures PR + `main`) | 139 runs | 26 runs (13 PR + 13 `main`) | **20 / 26 (76.9%)** [57.9–89.0%] (PR: 84.6%) | All 4 `main` disagreements: flake vs test fix |
| Part 4 (test edits) | 80 commits | 20 commits | **19 / 20 (95.0%)** [76.4–99.1%] | 20 / 20 on `unexplained_expectation` |
| **Total (Parts 1+2+4)** | **749 items** | **122 items** | **107 / 122 (87.7%)** [80.7–92.4%] | — |

**Self-check (`results/self_check_audit.json`, seed `2026122899`):** Re-verified against raw `git show`, test sources, and CI logs: **10 random rows** (5 from Pt.1, 3 from Pt.2, 2 from Pt.4) + **all 3 class `a` / `disputed(a/b)` cases** (`#49750`, `#65162`, `#52646`). **Correction rate:** **0 / 10 (0.0%, 95% CI [0.0%, 27.8%])** on the random ten and **0 / 13 (0.0%, 95% CI [0.0%, 22.8%])** including all `a` claims.

**Reproducibility (commands in `/home/t3/research/2026-12-28-t3code-tests/scripts/`):**
- Pt.1: `python3 scripts/run_checkpoint.py --label <ckpt> --sha <sha>` (in isolated `run_isolated.sh` under `machine-run`, `--testTimeout=15000`, `maxWorkers<=8`) and `python3 scripts/diff_deleted_tests.py`.
- Pt.2: `python3 scripts/collect_part2_ci.py`, `scripts/fix_part2_pr_links.py`, `scripts/reparse_part2_logs.py`.
- Pt.3: `python3 scripts/collect_part3_ci_timings.py`, `scripts/simulate_part3.py`.
- Pt.4: `python3 scripts/sample_part4_commits.py` (`seed=20261228`).

**Study limitations:** (1) Measurability of deleted tests drops from **99.59%** (`+0`) to **39.21%** (`+23d`) due to refactors (`#64051`, `#55708`), and inside `c` failures assertions are never reached, so a hidden regression could sit in the unmeasurable portion; (2) the 23-day window after `#49319` does not rule out rare high-severity regressions over a longer horizon; (3) in Part 2, the bias from agents testing pre-push understates the visible share of real bugs in CI; (4) at `+3d`, 3 server shards and `web-unit` did not finish before the 15-s timeout was introduced (their tests were checked at `+7d` at 94.5% measurability).
