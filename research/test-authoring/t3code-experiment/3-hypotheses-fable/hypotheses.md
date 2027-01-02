# Hypotheses (step 1)

Recorded on 2026-12-29 before the first agent run. Later edits are marked with the line `CHANGED:`.
Skills were taken from `origin/main` = `86ee2b90`. Line numbers refer to that revision.

The numbers below were recomputed from the studies' `results/`, not taken from the reports. Discrepancies with the
reports:

- "In 15 of 60 PRs, tests doubled without any gain." The report's rule (`audit_skill_rules.py:55`):
  `rw_tests >= max(2*orig, orig+6)` and `rw_caught <= orig_caught`. The number 15 reproduces. However, in 14 of
  those 15 PRs the original already caught 4 of 4 defects, so there was nothing left to measure a gain against.
  Under the rule "doubled and no gain" without `orig+6`, there are 21 such PRs.
- Own-module mocks and breakages from internal changes at +14d (`arm_r_paired.csv`, 60 PRs, of which 48 rewrites
  and 48 originals are free of merge artifacts): rewrites with at least one own-module mock broke with cause
  `internals_only` in 8 of 16 PRs, versus 4 of 32 without such mocks. Originals: 5 of 8 versus 6 of 40. This link
  is absent from the report; the report compares the reviewer's verdict rather than the counted mocks.

## Table

| # | Skill, location | Summary | Testing? |
| --- | --- | --- | --- |
| H1 | test-authoring §4, stopping rule (L315–L323) | Upper bound: a case stays only if it catches a bug no other catches | yes |
| H2 | test-authoring §6, "Prefer the real dependency" (L373–L378) | Stubbing an own service is a mock regardless of how it is installed | yes |
| H3 | final-review, item 3 | A test that catches nothing of its own is a finding asking to remove it | yes |
| H4 | test-authoring as a whole | Skill versus the same task without the skill | yes (arm N) |
| H5 | test-authoring §1, §10 (maintainer's hypothesis) | Criterion "100% diff mutants and coverage" makes the skill's test count unimportant | yes, on Go |
| H6 | final-review, new question (issue 408) | List of changed expectations in existing tests | no |
| H7 | adversarial-code-review, "Verification and documentation" | Check own-module mocks and changed expectations in PR review | no |
| H8 | test-authoring §4 | Do not lock in behavior that the change did not move | no |
| H9 | test-authoring §9 | After editing a test file, compare test names before and after | no |
| H10 | test-authoring §0, §7 principle 1 | Move the stack-line protocol and runner splitting out of `SKILL.md` into reference files | if budget remains (arm S, Neon only) |
| H11 | test-authoring §6 (L382–L384) | Whole-object comparison: give an indicator visible in the diff | no |

## H1. Upper bound on the number of cases

- **Observation.** Rewrites: 16.3 tests per PR versus 4.6, 433 lines versus 141 (`arm_r_paired.csv`). Neon 529
  lines, Opus 240. Catch rate by suite size: up to 8 tests 86%, 8–14 tests 96%, 15–24 tests 99%, 25 or more tests
  100%, so the last dozens of tests add single percentage points. §4 lists what to add, while mentioning an extra
  case in one phrase in the partitioning item (L267–L269) and requiring no action.
- **Edit.** At the end of the §4 stopping rule:

  > The same rule bounds the set from above. A case stays only where some wrong implementation of the changed
  > behavior fails that case and passes every other case, the existing tests included. Before keeping a case, name
  > that implementation in a phrase. A case with none repeats another case: delete it, or, where it differs from
  > that case in one value, make it a row of the same table. A control of §7 counts with its case, and the explicit
  > case of a bug fix stays.

- **Prediction.** For Neon, lines and tests drop by at least 25%; for Opus, fewer or the same; the share of caught
  defects does not drop by more than one defect per model.
- **Metric.** Tests, lines (script), caught seeded defects, and mechanical mutants on changed lines.
- **Refutes.** Lines are not reduced by 10% for Neon, or catch count drops by 2 defects or more.
- **Harm.** The writer drops a boundary case that catches a bug it did not name; on a task with few cases the rule
  adds nothing while the text is longer.

## H2. Stubbing an own service is a mock

- **Observation.** Own-module mocks 75 → 67; without M05 (24 → 7), the count is 51 → 60. Through a DI layer
  (`Layer.succeed`, `Layer.mock`), rewrites have 33 mocks across 13 PRs, in 7 of which the original had no
  own-module mocks. For the link to breakages see above (8 of 16 versus 4 of 32). §6 says "A mock of an in-process
  collaborator tests a fiction" and defines a fake as "a working implementation with a shortcut", but does not say
  that the installation mechanism does not change the kind of double.
- **Edit.** In "Prefer the real dependency" after the definitions of fake and stub:

  > What a double is depends on what it does, not on what installs it. A replacement that returns canned values for
  > one of the project's own in-process units is a stub of an in-process collaborator, whether a mocking library, a
  > module replacement, or the dependency-injection container (a layer, a provider, a binding) supplies it. For such
  > a unit the test takes the real implementation and replaces only what that unit reaches outside the process.

- **Prediction.** The number of own-module doubles per PR drops by at least half on server PRs with Effect; the
  number of boundary fakes rises.
- **Metric.** Count by rule: `Layer.succeed|Layer.mock|Layer.effect` on a service tag declared in the repository
  itself, and `vi.mock` on a path inside the repository; counted by a script, the same for both arms.
- **Refutes.** The count does not change or increases.
- **Harm.** The test moves a level higher and becomes longer and slower; with frozen code, the writer cannot
  introduce a wrapper and simply skips the case. Watch lines, runtime, and defects.

## H3. final-review asks to remove a test that catches nothing of its own

- **Observation.** `arm_v_verdicts.csv`: across 210 existing tests, `rewrite` 118, `keep` 92, `drop` 0. The
  final-review form has no question whose answer would be "remove the test".
- **Edit.** In item 3 of final-review:

  > For every test the change adds, name the wrong implementation of the changed behavior that fails this test and
  > passes the other tests, the existing ones included. A test with none repeats another test, and is a substantive
  > finding: it fails together with that test on every change of the behavior and is edited with it. The request
  > names both tests and asks to remove the repeat or to make it a row of the other. A control that
  > `test-authoring` §7 asks for is not a repeat.

- **Prediction.** On a bloated suite, the review names tests for removal; after removing the named tests, the
  suite catches the same defects. On a compact suite, the review names nothing.
- **Metric.** Number of named tests; defects caught after removing them (script using failing test names); false
  removals, meaning a test without which a defect stops being caught.
- **Refutes.** Review with the edit names no more tests than without it, or removal loses defects.
- **Harm.** The reviewer calls a unique-partition test a repeat; the report is longer on every change.

## H4. Skill versus the same task without the skill

- **Observation.** Study 2 had no "rewrite without skill" arm. In `research/test-authoring/ab-go-prs.md`, arms
  without the skill killed as many manual mutants as arms with the skill; what differed was form (calls to
  unexported functions).
- **Edit.** None; this tests the value of the text as a whole.
- **Prediction.** Without the skill, 0–5 pp fewer defects are caught, tests and lines are fewer, and own-module
  mocks are higher.
- **Refutes.** Catch difference greater than 10 pp in favor of the skill.

## H5. Maintainer's hypothesis: diff mutation and coverage criterion

- **Claim.** If the writer is required to reach 100% coverage and mutant killing on changed lines, then how many
  tests the skill asks for no longer matters.
- **Possible edit** (issue 406 and item 1 of the second comment on issue 407). In §1 next to "A surviving mutant on
  a changed line":

  > A run with every mutant killed bounds the tests from neither side. The tool mutates code that exists, so a case
  > the code does not handle yields no mutant, and §4 still compares the cases with the specification. A test that
  > kills no mutant another test leaves alive is a candidate for removal under §4's stopping rule.

- **Prediction.** Holds partially: under the criterion, the number of killed mutants equalizes between arms with
  and without the skill, while the number of tests does not equalize (the criterion gives no upper bound), and a
  case the code does not handle is caught only by an arm reading the specification.
- **Metric.** On a Go task with `make mutation-diff`: killed and surviving mutants, tests, lines, caught defects
  of the kind "code does not handle a case".
- **Refutes.** Arms with the criterion produce the same number of tests and catch the missed-case defect equally.

## H6. Changed expectations (issue 408)

Edit: a question in item 2 of final-review, as in issue 408. Observation: in study 1, out of 80 test edits, 23
followed a behavior change, 53 changed only mocks and setup, and 0 were unexplained. Prediction: the review finds
a planted expectation edit among mock edits. Not testing: there is no ready input, and in the sample such edits
are 0 of 80, so the base rate is low.

## H7. adversarial-code-review: own-module mocks and expectations

Edit in "Verification and documentation": for each added test, state what it replaces; replacing the changed
module or an own service with canned responses is a finding, and a changed expectation without a stated behavior
change is `blocking`. Observation: 84% of breakages of deleted tests are caused by internal changes (`part1`, 2273
of 2719). Not testing: the skill needs a GitHub PR, and running it is more expensive than the others.

## H8. Do not lock in what the change did not move

Observation: at +14d, 7 rewrites and 1 original broke with cause `intended_behavior_change`. Edit in §4: a case
asserts an outcome specified by the task or specification; an outcome that the code merely happens to have today
is asserted only where the specification gives it. The metric requires running on later commits, so we are not
testing it this time; proposed as a larger experiment.

## H9. Compare test names after editing a file

Observation: M02, the rewrite deleted 3 unrelated tests while extracting a helper (1 of 60). Edit in §9: after
editing a file with existing tests, compare the list of names before and after; a missing name is acceptable only
where the change moves its behavior. The event is rare and cannot be tested on a small sample.

## H10. Shortening the text

Observation: 984 lines; §0 (the stack line, L50–L65) and §7 principle 1 on runner scheduling (L508–L529) take
about 40 lines of dense text and do not apply to most tasks. Edit: move them to `references/`, leaving the
condition and a link in `SKILL.md`. Prediction: catch rate and form do not change. Testing with one arm on Neon if
budget remains.

## H11. Whole-object comparison

Observation: M01, the rewrite compared the entire array of entities with `toEqual` and broke 7 days later from a
new field. The rule exists (L382–L384), but without an indicator in the diff. Edit: name the indicator, "deep
equality whose expected literal lists fields the test never set". One case out of 60, not testing.

## Ranking

Expected value per cost: H1 and H2 (the largest measured problems, scripted metrics, shared control arm), then H4
(one extra arm on the same tasks answers the main gap of study 2), H5 (maintainer's question, needs one Go task),
H3 (second skill, scripted check). H6–H9 and H11 cost more to test than they yield on this sample.

## Validation plan

- T3 Code tasks: server PRs where the study 2 rewrite had layer mocks and test-count growth, excluding those named
  as examples in the report (M05, M07, M15, M43, M42, M56, M30, M53, M02). Hypotheses H1 and H2 were derived from
  aggregate numbers that include these PRs; this is stated in the report.
- Arms on each task and model: C (skill as is), A (H1), B (H2), N (no skill). The agent does not know the arm.
- Outside T3 Code: one Go task in `qubership-authz-agent` for H1 and H5, evaluated with `make mutation-diff`.
- H3: test suites from study 2 as review input, two arms.
- Ceiling: 25 Opus runs, 50 Neon runs.

## Changes after step 1

- CHANGED (after the first 6 evaluations, before viewing between-arm differences on defects): on M14 all arms
  caught 4 of 4 seeded defects and the single mechanical mutant, so the metric hit a ceiling just as in study 2.
  Added a second set of defects: 8 per task, seeded by a separate Neon agent that sees the task, product code, and
  existing 4 defects, and sees none of the tests (`prompts/defect_seeder_extra.md`).
- CHANGED: the count of added tests is computed by test name without the `describe` block name, because agents
  renamed the block and counting by full name counted an old test as new.
- CHANGED (after the first paired comparisons): added arm C2, a second run of arm C on M14, M55, M58 for both
  models, to measure variance between runs of the same text. Without it, the line difference between A and C has
  nothing to compare against. For the same reason, Neon reviews on M48 and M40 (both arms) were repeated.
- CHANGED (after reading the M55 diffs): the count of own-module doubles in H2 was changed to net, added minus
  removed, because moving an existing setup within a file was counted as a new double. Both numbers remain in the
  results table.
- CHANGED (after the Go results): added a check to H5 that was not in the plan: `namespaces.go` from the next
  commit `73736c85` was substituted under each run's tests to see whether the suite locked in behavior that the
  maintainer later fixed.
- CHANGED (after the Go results): wrote the diff `patches/H5-clean-mutation-run-bounds-neither-side.diff`. It has
  not been tested with runs; it is a proposal.
- CHANGED (after scripted review scoring): all 18 review reports were read by a separate Neon agent under random
  names, without arm or model labels (`prompts/review_judge.md`), which compiled the list of requests to remove or
  merge a test anew.
- Arm S (shortened skill, H10) and hypotheses H6–H9, H11 were not run: Opus runs were exhausted on H1–H5, and the
  remaining Neon budget went to control and review repeats.
